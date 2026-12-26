"""Independent expected outcomes for the declared graph checker (not engine/device tests)."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT/'skills/game-playloop-validation/scripts/check_reachability.py'
SPEC = importlib.util.spec_from_file_location('reachability', CHECKER)
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


def state(id_, held=(), context='play', complete=True):
    return dict(id=id_,context=context,focus='world',time_phase='untimed',held_control_ids=list(held),
                abstract_facts={},complete=complete,evidence_ref='src')


def alt(id_, controls, **changes):
    return dict(id=id_,controls_during=controls,hold_ms=0,repeat_windows_ms=[],
                precise_pointer_required=False,guard=True,deterministic=True,
                equivalent_target_ids={'goal':True},evidence_ref='src',**{}) | changes


def edge(id_, source, dest, *options):
    return dict(id=id_,**{'from':source,'to':dest},action_id='act',alternatives=list(options))


def graph():
    return {
        'schema_version':1,
        'scenario':{'id':'fake-door','build_ref':'demo-v1','scene':'door','mode':'demo',
                    'start_state_id':'s','targets':[{'id':'goal','success_state_ids':['g'],
                    'required':True,'graph_complete':True,'coverage_basis':'src'}]},
        'evidence':[{'id':'src','build_ref':'demo-v1','source_ref':'fixture.json','evidence_type':'logic'}],
        'controls':[{'id':c,'device_id':d} for c,d in [('A','keyboard'),('B','keyboard'),('C','keyboard'),('M','pointer')]],
        'profiles':[{'id':'limited','allowed_device_ids':['keyboard'],'max_simultaneous_controls':1,
                     'max_hold_ms':500,'min_repeat_interval_ms':300,'allow_precise_pointer':False}],
        'states':[state('s'),state('g')],
        'actions':[{'id':'act','evidence_ref':'src'}],
        'transitions':[edge('go','s','g',alt('ab',['A','B']))]
    }


def report(g, **kwargs):
    return m.analyze(g, **kwargs)['reports'][0]


class ReachabilityTests(unittest.TestCase):
    def test_01_combo_blocked_and_two_allowed(self):
        g=graph(); r=report(g); self.assertEqual(r['status'],'BLOCKED')
        self.assertIn('CAP_EXCEEDED',r['frontier'][0]['reasons'])
        g['profiles'][0]['max_simultaneous_controls']=2
        self.assertEqual(report(g)['status'],'REACHABLE')

    def test_02_or_single_key_witness(self):
        g=graph(); g['transitions'][0]['alternatives'].append(alt('c',['C']))
        r=report(g);self.assertEqual(r['status'],'REACHABLE')
        self.assertEqual(r['witness'][0]['alternative_id'],'c')

    def test_03_sequential_state_via_two_edges(self):
        g=graph();g['states'].append(state('selected'))
        g['transitions']=[edge('select','s','selected',alt('a',['A'])),edge('confirm','selected','g',alt('b',['B']))]
        r=report(g);self.assertEqual(r['status'],'REACHABLE')
        self.assertEqual([e['transition_id'] for e in r['witness']],['select','confirm'])

    def test_04_retained_control_and_release(self):
        g=graph();g['states'].extend([state('held',['A']),state('released')])
        g['transitions']=[edge('hold','s','held',alt('a',['A'],hold_ms=100)),edge('confirm','held','g',alt('b',['B'],hold_ms=150))]
        self.assertEqual(report(g)['status'],'BLOCKED')
        g['transitions'].extend([edge('release','held','released',alt('release',[],hold_ms=100)),
                                edge('confirm2','released','g',alt('b',['B']))])
        self.assertEqual([x['transition_id'] for x in report(g)['witness']],['hold','release','confirm2'])

    def test_05_device_only_pointer_not_keyboard(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('m',['M'])]
        self.assertIn('DEVICE_NOT_ALLOWED',report(g)['frontier'][0]['reasons'])
        self.assertEqual(report(g)['status'],'BLOCKED')
        g['transitions'][0]['alternatives'].append(alt('a',['A']))
        self.assertEqual(report(g)['status'],'REACHABLE')

    def test_06_unknown_binding(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('unknown',None)]
        self.assertEqual(report(g)['status'],'UNKNOWN')

    def test_07_partial_graph_not_blocked(self):
        g=graph();g['scenario']['targets'][0]['graph_complete']=False;g['transitions']=[]
        self.assertEqual(report(g)['reason'],'INCOMPLETE_COVERAGE')

    def test_08_hold_limit_and_unknown(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('hold',['A'],hold_ms=1500)]
        self.assertEqual(report(g)['status'],'BLOCKED')
        g['transitions'][0]['alternatives'][0]['hold_ms']=500
        self.assertEqual(report(g)['status'],'REACHABLE')
        g['transitions'][0]['alternatives'][0]['hold_ms']=None
        self.assertEqual(report(g)['status'],'UNKNOWN')

    def test_09_repeat_windows(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('repeat',['A'],repeat_windows_ms=[[0,100]])]
        self.assertEqual(report(g)['status'],'BLOCKED')
        g['transitions'][0]['alternatives'][0]['repeat_windows_ms']=[[100,300]]
        self.assertEqual(report(g)['status'],'REACHABLE')

    def test_10_unknown_timing_guard(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('timed',['A'],guard=None)]
        self.assertEqual(report(g)['status'],'UNKNOWN')

    def test_11_pause_context_guard(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('c',['C'],guard=False)]
        self.assertEqual(report(g)['status'],'BLOCKED')
        g['states'].append(state('pause',context='pause'))
        g['transitions'].extend([edge('pause','s','pause',alt('a',['A'])),edge('unpause','pause','g',alt('c',['C']))])
        self.assertEqual([e['transition_id'] for e in report(g)['witness']],['pause','unpause'])

    def test_12_optional_target_separate(self):
        g=graph();g['states'].append(state('h'))
        g['scenario']['targets'].append({'id':'optional','success_state_ids':['h'],'required':False,
                                        'graph_complete':True,'coverage_basis':'src'})
        g['transitions']=[edge('go','s','g',alt('a',['A'],equivalent_target_ids={'goal':True,'optional':False})),
                          edge('opt','s','h',alt('ab',['A','B'],equivalent_target_ids={'optional':True,'goal':False}))]
        reports=m.analyze(g)['reports']
        self.assertEqual([(r['target_id'],r['status']) for r in reports],[('goal','REACHABLE'),('optional','BLOCKED')])

    def test_13_not_equivalent_or_unknown(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('skip',['A'],equivalent_target_ids={'goal':False})]
        self.assertEqual(report(g)['status'],'BLOCKED')
        g['transitions'][0]['alternatives'][0]['equivalent_target_ids']['goal']=None
        self.assertEqual(report(g)['status'],'UNKNOWN')

    def test_14_cycles_terminate(self):
        g=graph();g['states'].append(state('a'));g['transitions']=[
            edge('one','s','a',alt('a',['A'])),edge('cycle','a','s',alt('b',['B'])),
            edge('finish','a','g',alt('c',['C']))]
        self.assertEqual(report(g)['status'],'REACHABLE')
        g['transitions'].pop()
        self.assertEqual(report(g)['status'],'BLOCKED')

    def test_15_invalid_input_fields(self):
        for problem in ('dup','ref','version','number','after','window'):
            with self.subTest(problem=problem):
                g=graph()
                if problem=='dup':g['states'].append(state('s'))
                if problem=='ref':g['transitions'][0]['to']='missing'
                if problem=='version':g['schema_version']=2
                if problem=='number':g['profiles'][0]['max_hold_ms']=-1
                if problem=='after':g['states'][1]['held_control_ids']=['C']
                if problem=='window':g['transitions'][0]['alternatives'][0]['repeat_windows_ms']=[[2,1]]
                with self.assertRaises(m.Invalid):m.analyze(g)

    def test_16_known_witness_and_other_unknown(self):
        g=graph();g['scenario']['targets'][0]['graph_complete']=False
        g['transitions'][0]['alternatives']=[alt('known',['A']),alt('unknown',None)]
        r=report(g);self.assertEqual(r['status'],'REACHABLE')
        self.assertEqual(r['unknown_alternative_count'],1)
        self.assertFalse(r['graph_complete_declared'])

    def test_17_possible_path_and_false_guard(self):
        g=graph();g['states'].append(state('a'));g['transitions']=[
            edge('go','s','a',alt('a',['A'])),edge('guard','a','g',alt('b',['B'],guard=None))]
        r=report(g);self.assertEqual(r['status'],'UNKNOWN')
        self.assertEqual([e['transition_id'] for e in r['possible_path']],['go','guard'])
        g['transitions'][1]['alternatives'][0]['guard']=False
        self.assertEqual(report(g)['status'],'BLOCKED')

    def test_18_budget_and_oversize(self):
        g=graph();g['states'].append(state('a'));g['transitions']=[
            edge('go','s','a',alt('a',['A'])),edge('finish','a','g',alt('b',['B']))]
        self.assertEqual(report(g,search_budget=1)['reason'],'SEARCH_BUDGET')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'large.json';p.write_bytes(b' '* (m.MAX_BYTES+1))
            with self.assertRaises(m.Invalid):m.load(p)

    def test_19_focus_cancel_unknown_and_runtime_boundary(self):
        g=graph();g['states'][0]['complete']=False;g['transitions'][0]['alternatives']=[alt('a',['A'])]
        r=m.analyze(g)
        self.assertEqual(r['reports'][0]['status'],'UNKNOWN')
        self.assertFalse(r['runtime_verified'])

    def test_20_same_goal_before_after_and_original_normal_path(self):
        g=graph();self.assertEqual(report(g)['status'],'BLOCKED')
        normal=copy.deepcopy(g['profiles'][0]);normal.update(id='ordinary',max_simultaneous_controls=2)
        g['profiles'].append(normal)
        self.assertEqual(report(g,profile_id='ordinary')['status'],'REACHABLE')
        g['states'].append(state('selected'))
        g['transitions'].extend([edge('select','s','selected',alt('a',['A'])),
                                edge('confirm','selected','g',alt('b',['B']))])
        self.assertEqual(report(g,profile_id='limited')['status'],'REACHABLE')
        self.assertEqual(report(g,profile_id='ordinary')['witness'][0]['alternative_id'],'ab')

    def test_unknown_missing_evidence_and_stale_coverage(self):
        g=graph();g['transitions'][0]['alternatives'][0]['evidence_ref']=None
        self.assertEqual(report(g)['status'],'UNKNOWN')
        g=graph();g['evidence'][0]['build_ref']='stale'
        self.assertEqual(report(g)['status'],'UNKNOWN')

    def test_non_deterministic_and_no_targets(self):
        g=graph();g['transitions'][0]['alternatives']=[alt('chance',['A'],deterministic=False)]
        self.assertEqual(report(g)['status'],'UNKNOWN')
        g['scenario']['targets']=[];g['transitions']=[]
        self.assertEqual(m.analyze(g)['status'],'NOT_EVALUATED')

    def test_held_key_not_double_counted(self):
        g=graph();g['states'][0]['held_control_ids']=['A']
        g['transitions'][0]['alternatives']=[alt('same',['A'],hold_ms=100)]
        self.assertEqual(report(g)['status'],'REACHABLE')

    def test_zero_hold_with_retained_control_is_not_known(self):
        g=graph();g['states'][0]['held_control_ids']=['A']
        g['transitions'][0]['alternatives']=[alt('same',['A'])]
        self.assertEqual(report(g)['status'],'UNKNOWN')

    def test_unknown_cap_and_impossible_after_state(self):
        g=graph();g['profiles'][0]['max_simultaneous_controls']=None
        self.assertEqual(report(g)['status'],'UNKNOWN')

    def test_cli_and_real_example(self):
        example=CHECKER.parent.parent/'references/reachability-example.json'
        before=example.read_bytes()
        result=subprocess.run([sys.executable,str(CHECKER),str(example)],capture_output=True,check=True)
        out=json.loads(result.stdout)
        self.assertEqual(out['evidence_level'],'STATIC_DECLARED_GRAPH')
        self.assertEqual({(r['profile_id'],r['target_id']):r['status'] for r in out['reports']},
                         {('single-control','door-before'):'BLOCKED',('single-control','door-after'):'REACHABLE'})
        self.assertEqual(before,example.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json';p.write_text('{"schema_version":1,"schema_version":1}')
            result=subprocess.run([sys.executable,str(CHECKER),str(p)],capture_output=True)
            self.assertEqual(result.returncode,2)
            self.assertEqual(json.loads(result.stdout)['status'],'INVALID_INPUT')

    def test_json_overflow_not_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json';p.write_text('{"n":1e999}')
            with self.assertRaises(m.Invalid):m.load(p)


if __name__ == '__main__': unittest.main()
