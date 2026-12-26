#!/usr/bin/env python3
"""Read-only analysis of a declared finite input/task graph, not a game or accessibility certification."""
import argparse
from collections import deque
import json
import math
from pathlib import Path
import sys

MAX_BYTES = 2_000_000
MAX_ITEMS = 10_000
MAX_ALTERNATIVES = 50_000
MAX_SEARCH = 250_000
UNKNOWN = None


class Invalid(ValueError):
    pass


def require(ok, path, message):
    if not ok:
        raise Invalid(f'{path}: {message}')


def object_(value, path):
    require(isinstance(value, dict), path, 'expected object')
    return value


def string(value, path):
    require(isinstance(value, str) and bool(value.strip()) and len(value) <= 4096,
            path, 'expected nonempty string (max 4096 characters)')
    return value


def items(value, path):
    require(isinstance(value, list) and len(value) <= MAX_ITEMS, path, 'expected bounded list')
    return value


def index(value, path):
    result = {}
    for i, row in enumerate(items(value, path)):
        p = f'{path}[{i}]'
        object_(row, p)
        key = string(row.get('id'), p + '.id')
        require(key not in result, p, 'duplicate id')
        result[key] = row
    return result


def refs(value, path, mapping):
    result = set()
    for i, key in enumerate(items(value, path)):
        string(key, f'{path}[{i}]')
        require(key in mapping, path, f'unknown reference {key!r}')
        require(key not in result, path, f'duplicate reference {key!r}')
        result.add(key)
    return result


def flag(value, path):
    require(value is None or type(value) is bool, path, 'expected true, false or null')
    return value


def number(value, path, maximum=None, minimum=0, unlimited=False):
    if value is None or (unlimited and value == 'unlimited'):
        return value
    require(type(value) in (int, float), path, 'expected number, null or explicit unlimited')
    if type(value) is float:
        require(math.isfinite(value), path, 'nonfinite number')
    require(value >= minimum and (maximum is None or value <= maximum),
            path, 'numeric value out of bounds')
    return value


def truth_and(*values):
    return False if False in values else None if None in values else True


def truth_or(*values):
    return True if True in values else None if None in values else False


def evidence_valid(ref, evidence, build):
    return bool(ref is not None and evidence[ref]['build_ref'] == build)


def check_ref(value, path, mapping, optional=True):
    if value is None and optional:
        return
    string(value, path)
    require(value in mapping, path, 'unknown reference')


def validate(data):
    object_(data, '$')
    require(type(data.get('schema_version')) is int and data['schema_version'] == 1,
            '$.schema_version', 'unsupported schema version')
    scenario = object_(data.get('scenario'), 'scenario')
    for key in ('id', 'build_ref', 'scene', 'mode'):
        string(scenario.get(key), 'scenario.' + key)
    evidence = index(data.get('evidence'), 'evidence')
    for key, row in evidence.items():
        p = 'evidence.' + key
        string(row.get('build_ref'), p + '.build_ref')
        ref = string(row.get('source_ref'), p + '.source_ref')
        # Only project-relative paths or explicitly public HTTPS URLs. Never open them.
        require(ref.startswith('https://') or
                (not ref.startswith(('/', '\\')) and ':' not in ref and
                 '..' not in ref.replace('\\', '/').split('/')),
                p, 'source_ref must be relative or public HTTPS')
        require(row.get('evidence_type') in ('declaration','static','logic','runtime','device','user'),
                p, 'unknown evidence_type')
    controls = index(data.get('controls'), 'controls')
    devices = set()
    for key, row in controls.items():
        devices.add(string(row.get('device_id'), 'controls.' + key + '.device_id'))
    profiles = index(data.get('profiles'), 'profiles')
    for key, row in profiles.items():
        p = 'profiles.' + key
        allowed = row.get('allowed_device_ids')
        if allowed is not None and allowed != 'unlimited':
            values = items(allowed, p + '.allowed_device_ids')
            for device in values:
                string(device, p + '.allowed_device_ids')
            require(len(set(values)) == len(values), p, 'duplicate device')
        count = number(row.get('max_simultaneous_controls'), p + '.max_simultaneous_controls',
                       MAX_ITEMS, unlimited=True)
        require(count in (None, 'unlimited') or type(count) is int, p, 'cap must be integer')
        for key2 in ('max_hold_ms','min_repeat_interval_ms'):
            number(row.get(key2), p + '.' + key2, 86_400_000, unlimited=True)
        # A minimum has no meaningful unbounded upper endpoint.
        require(row.get('min_repeat_interval_ms') != 'unlimited', p, 'repeat minimum must be numeric or null')
        flag(row.get('allow_precise_pointer'), p + '.allow_precise_pointer')
    actions = index(data.get('actions'), 'actions')
    for key, row in actions.items():
        check_ref(row.get('evidence_ref'), 'actions.' + key + '.evidence_ref', evidence)
    states = index(data.get('states'), 'states')
    require(bool(states), 'states', 'at least one state required')
    for key, row in states.items():
        p = 'states.' + key
        for attribute in ('context','focus','time_phase'):
            if row.get(attribute) is not None:
                string(row[attribute], p + '.' + attribute)
        object_(row.get('abstract_facts', {}), p + '.abstract_facts')
        if row.get('held_control_ids') is not None:
            refs(row['held_control_ids'], p + '.held_control_ids', controls)
        flag(row.get('complete'), p + '.complete')
        if row.get('complete') is True:
            require(all(row.get(k) is not None for k in ('context','focus','time_phase','held_control_ids')),
                    p, 'complete state must declare context, focus, time phase and held controls')
        check_ref(row.get('evidence_ref'), p + '.evidence_ref', evidence)
    start = scenario.get('start_state_id')
    check_ref(start, 'scenario.start_state_id', states, optional=False)
    targets = index(scenario.get('targets'), 'scenario.targets')
    for key, row in targets.items():
        p = 'targets.' + key
        require(bool(refs(row.get('success_state_ids'), p + '.success_state_ids', states)),
                p, 'target needs success state(s)')
        flag(row.get('required'), p + '.required')
        flag(row.get('graph_complete'), p + '.graph_complete')
        check_ref(row.get('coverage_basis'), p + '.coverage_basis', evidence)
        if row.get('graph_complete') is True:
            require(row.get('coverage_basis') is not None, p, 'complete graph needs coverage evidence')
    transitions = index(data.get('transitions'), 'transitions')
    alternative_count = 0
    for key, row in transitions.items():
        p = 'transitions.' + key
        for field, collection in [('from', states), ('to', states), ('action_id', actions)]:
            check_ref(row.get(field), p + '.' + field, collection, optional=False)
        alts = index(row.get('alternatives'), p + '.alternatives')
        alternative_count += len(alts)
        require(alternative_count <= MAX_ALTERNATIVES, p, 'too many alternatives')
        require(bool(alts), p, 'declare unknown alternative explicitly; empty alternatives forbidden')
        for alt_id, alt in alts.items():
            a = p + '.alternatives.' + alt_id
            during = alt.get('controls_during')
            if during is not None:
                held = states[row['from']].get('held_control_ids')
                after = states[row['to']].get('held_control_ids')
                active = refs(during, a + '.controls_during', controls)
                if held is not None and after is not None:
                    require(set(after) <= (set(held) | active), a,
                            'destination held controls must have been held or active')
            number(alt.get('hold_ms'), a + '.hold_ms', 86_400_000)
            windows = alt.get('repeat_windows_ms')
            if windows is not None:
                for i, window in enumerate(items(windows, a + '.repeat_windows_ms')):
                    require(isinstance(window, list) and len(window) == 2, a, 'expected [min,max] window')
                    lo = number(window[0], a + f'.window[{i}].min', 86_400_000)
                    hi = number(window[1], a + f'.window[{i}].max', 86_400_000)
                    if lo is not None and hi is not None:
                        require(lo <= hi, a, 'repeat window bounds inverted')
            for field in ('precise_pointer_required','guard','deterministic'):
                flag(alt.get(field), a + '.' + field)
            equivalent = object_(alt.get('equivalent_target_ids', {}), a + '.equivalent_target_ids')
            for target, value in equivalent.items():
                check_ref(target, a + '.equivalent_target_ids', targets, optional=False)
                flag(value, a + '.equivalent_target_ids.' + target)
            check_ref(alt.get('evidence_ref'), a + '.evidence_ref', evidence)
    require(len(profiles)*len(targets) <= 100, 'scenario', 'profile-target combinations exceed 100')
    require(len(profiles)*len(targets)*max(1, alternative_count) <= 250_000,
            'scenario', 'combined analysis input exceeds bounded alternative budget')
    return scenario, evidence, controls, profiles, actions, states, targets, transitions


def state_known(state, evidence, build):
    return True if state.get('complete') is True and evidence_valid(state.get('evidence_ref'), evidence, build) else None


def assess_alt(alt, source, dest, action, profile, target, controls, evidence, build):
    checks = []
    def add(code, value):
        checks.append((code, value))
    # A false fact without a source cannot establish a known impossibility.
    evidence_refs = (alt.get('evidence_ref'), source.get('evidence_ref'),
                     dest.get('evidence_ref'), action.get('evidence_ref'))
    if not all(evidence_valid(ref, evidence, build) for ref in evidence_refs):
        return None, ['MISSING_OR_STALE_EVIDENCE']
    add('STATE_INCOMPLETE', truth_and(state_known(source, evidence, build), state_known(dest, evidence, build)))
    add('GUARD', alt.get('guard'))
    add('NOT_EQUIVALENT', alt.get('equivalent_target_ids', {}).get(target))
    # Nondeterminism is not a proof of impossibility; success may still be possible.
    add('NONDETERMINISTIC', True if alt.get('deterministic') is True else None)
    during = alt.get('controls_during')
    held = source.get('held_control_ids')
    cap = profile.get('max_simultaneous_controls')
    allowed = profile.get('allowed_device_ids')
    active = None if during is None or held is None else set(during) | set(held)
    if active is None:
        add('CONTROL_OCCUPANCY_UNKNOWN', None)
    else:
        add('CAP_EXCEEDED', None if cap is None else cap == 'unlimited' or len(active) <= cap)
        add('DEVICE_NOT_ALLOWED', None if allowed is None else allowed == 'unlimited' or
            all(controls[key]['device_id'] in allowed for key in active))
    hold = alt.get('hold_ms')
    # A zero duration cannot substantiate an existing or newly retained hold.
    if hold == 0 and (source.get('held_control_ids') or dest.get('held_control_ids')):
        hold = None
    max_hold = profile.get('max_hold_ms')
    add('HOLD_LIMIT', True if hold == 0 or max_hold == 'unlimited' else
        None if hold is None or max_hold is None else hold <= max_hold)
    windows = alt.get('repeat_windows_ms')
    repeat_min = profile.get('min_repeat_interval_ms')
    if windows is None:
        add('REPEAT_WINDOW', None)
    else:
        for low, high in windows:
            add('REPEAT_WINDOW', None if low is None or high is None or repeat_min is None
                else max(low, repeat_min) <= high)
    precision = alt.get('precise_pointer_required')
    allow = profile.get('allow_precise_pointer')
    add('PRECISION_REQUIRED', True if precision is False else
        None if precision is None or allow is None else allow)
    if state_known(source, evidence, build) is None:
        # A missing state can make alleged occupancy or timing facts unreliable.
        return None, ['STATE_INCOMPLETE'] + [code for code, val in checks if val is None and code != 'STATE_INCOMPLETE']
    return truth_and(*(value for _, value in checks)), [code for code, value in checks if value is not True]


def search(start, goals, adjacency, possible, budget, goal_known):
    queue = deque([start])
    seen = {start}
    parent = {}
    spent = 0
    while queue:
        node = queue.popleft()
        if node in goals and (possible or goal_known[node]):
            path = []
            while node != start:
                edge = parent[node]
                path.append(edge)
                node = edge['from']
            return list(reversed(path)), seen, spent, False
        for edge in adjacency[node]:
            if spent >= budget:
                return None, seen, spent, True
            spent += 1
            value = edge['value']
            if value is False or (value is None and not possible):
                continue
            nxt = edge['to']
            if nxt not in seen:
                seen.add(nxt)
                parent[nxt] = edge
                queue.append(nxt)
    return None, seen, spent, False


def analyze(data, profile_id=None, search_budget=MAX_SEARCH):
    scenario,evidence,controls,profiles,actions,states,targets,transitions = validate(data)
    require(type(search_budget) is int and 1 <= search_budget <= MAX_SEARCH,'search_budget','out of bounds')
    if profile_id is not None:
        require(profile_id in profiles, 'profile', 'unknown profile')
        profiles = {profile_id:profiles[profile_id]}
    start = scenario['start_state_id']
    build = scenario['build_ref']
    reports = []
    total_budget = search_budget
    if not targets or not profiles:
        return {'schema_version':1,'scenario_id':scenario['id'],'build_ref':build,
                'status':'NOT_EVALUATED','reports':[],'evidence_level':'STATIC_DECLARED_GRAPH'}
    for pid, profile in profiles.items():
        for target_id,target in targets.items():
            base = {'profile_id':pid,'target_id':target_id,'required':target.get('required'),
                    'graph_complete_declared':target.get('graph_complete') is True}
            if total_budget <= 0:
                reports.append({**base,'status':'UNKNOWN','reason':'SEARCH_BUDGET','witness':[],
                                'possible_path':[],'frontier':[],'steps_examined':0})
                continue
            adjacency = {sid:[] for sid in states}
            goal_known = {sid: state_known(row,evidence,build) is True for sid,row in states.items()}
            for eid, transition in transitions.items():
                a,b = transition['from'],transition['to']
                for alt in transition['alternatives']:
                    value,reasons = assess_alt(alt,states[a],states[b],actions[transition['action_id']],
                                               profile,target_id,controls,evidence,build)
                    adjacency[a].append({'transition_id':eid,'alternative_id':alt['id'],
                                         'action_id':transition['action_id'],'from':a,'to':b,
                                         'value':value,'reasons':reasons,'evidence_ref':alt.get('evidence_ref')})
            goals = set(target['success_state_ids'])
            witness,seen,used,exhausted = search(start,goals,adjacency,False,total_budget,goal_known)
            total_budget -= used
            possible_path = None
            frontier_seen = seen
            if witness is not None and goal_known[start]:
                status,reason = 'REACHABLE','KNOWN_WITNESS'
            else:
                possible_path,frontier_seen,used2,exhausted2 = search(start,goals,adjacency,True,total_budget,goal_known)
                total_budget -= used2
                used += used2
                coverage = base['graph_complete_declared'] and evidence_valid(target.get('coverage_basis'), evidence, build)
                if exhausted or exhausted2:
                    status,reason = 'UNKNOWN','SEARCH_BUDGET'
                elif possible_path is not None:
                    status,reason = 'UNKNOWN','POSSIBLE_PATH'
                elif not coverage or not goal_known[start]:
                    status,reason = 'UNKNOWN','INCOMPLETE_COVERAGE'
                else:
                    status,reason = 'BLOCKED','NO_POSSIBLE_PATH'
            frontier = [edge for sid in sorted(frontier_seen) for edge in adjacency[sid]
                        if edge['value'] is not True]
            reports.append({**base,'status':status,'reason':reason,
                            'witness':witness or [], 'possible_path':possible_path or [],
                            'frontier':frontier[:100], 'frontier_truncated':len(frontier)>100,
                            'unknown_alternative_count':sum(edge['value'] is None for edges in adjacency.values() for edge in edges),
                            'steps_examined':used})
    return {'schema_version':1,'scenario_id':scenario['id'],'build_ref':build,
            'status':'ANALYZED','reports':reports,'evidence_level':'STATIC_DECLARED_GRAPH',
            'runtime_verified':False}


def duplicate_pairs(pairs):
    result = {}
    for key,value in pairs:
        require(key not in result,'JSON','duplicate key')
        result[key] = value
    return result


def finite_float(value):
    result = float(value)
    require(math.isfinite(result),'JSON','nonfinite number')
    return result


def load(path):
    with path.open('rb') as f:
        raw = f.read(MAX_BYTES+1)
    require(len(raw)<=MAX_BYTES,'JSON','input too large')
    return json.loads(raw.decode('utf-8'),object_pairs_hook=duplicate_pairs,
                      parse_float=finite_float,
                      parse_constant=lambda _: (_ for _ in ()).throw(Invalid('JSON: nonfinite number')))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario',type=Path)
    parser.add_argument('--profile')
    parser.add_argument('--lang', choices=['zh','en'],default='zh',
                        help='reserved for presentation; JSON enum values remain stable')
    parser.add_argument('--search-budget',type=int,default=MAX_SEARCH)
    args = parser.parse_args(argv)
    try:
        data = load(args.scenario)
        report = analyze(data,args.profile,args.search_budget)
    except (Invalid, OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','error':str(exc)},ensure_ascii=True))
        return 2
    except Exception:
        print(json.dumps({'status':'TOOL_ERROR'}))
        return 3
    print(json.dumps(report,ensure_ascii=True,indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
