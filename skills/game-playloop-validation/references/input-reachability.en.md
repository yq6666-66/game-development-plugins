# PlayReach: operability across a declared task graph

[中文](input-reachability.md) · [Original paired fixture](reachability-example.json) · [Optional local checker](../scripts/check_reachability.py)

Use when auditing an explicitly chosen input constraint: one hand, one control at a time, digital-only, no sustained hold or no fast repeated presses. A constraint is not a disability diagnosis and a one-control profile is not proof of one-handed usability. Read the real build, bindings, rules and scene first. Diagnosis does not authorize edits or an engine launch. Existing [input semantics](input-text-evidence.en.md), [rebinding recovery](rebinding-recovery.md) and [input isolation](ui-input-isolation.en.md) retain their separate roles; this method extends across tasks. The worksheet can be used without Python.

1. Declare build, scene/mode, start and success states, required/optional targets. A specified start is an assumed test state, not evidence of reaching it from launch. Include relevant settings entry, navigation, gameplay, cancellation and exit.
2. Pick a profile: allowed devices, physical simultaneous-control cap, maximum hold duration, minimum repeat interval and precision constraints. Record unknowns rather than guessing user abilities.
3. Map observed effective bindings and rules to transitions; AND within a combo and OR between alternatives. Normalize aliases to one physical control ID, but still respect rule conflicts. State must encode retained held controls, focus/context, relevant facts and time phase. If remaining deadline, release, RNG outcome or condition is not known, retain unknown.
4. Examine known and possible paths for each profile and target. REACHABLE needs a known witness in the declared graph; BLOCKED needs confirmed target-related graph coverage and exhaustive possible-path search. UNKNOWN means a possible but unconfirmed path, missing evidence/coverage or exhausted budget. No target/profile means NOT_EVALUATED. A local witness cannot prove complete accessibility.
5. Suggest equivalent alternatives such as selection/confirmation, digital remapping, toggle or timing affordances. Test the settings entry, original controls, cancellation, focus restoration, rewards/resources, timing and fairness before approving any gameplay changes. Suggestions do not authorize implementation.

| Worksheet | Record |
| --- | --- |
| Scope | build/scene/mode, start, explicit success state, required/optional |
| Profile | allowed devices, physical cap, hold, repeat, precision, unknowns |
| Transition | source/destination, action, OR candidates, active controls, guard, determinism, target equivalence, evidence |
| Coverage | target-specific alternative coverage and supporting evidence |
| Report | witness or possible path, blocked/unknown frontier, reason, unexamined scope |
| Retest | normal input, authoritative state/feedback, same goal before/after, original path and actual device/user scope |

## Optional finite graph checker
Python 3.9+ standard library only, from **game-playloop-validation skill folder**:

```sh
python3 scripts/check_reachability.py references/reachability-example.json
python3 scripts/check_reachability.py references/reachability-example.json --profile single-control
```

Inputs are read-only declared JSON, stdout JSON, no source link is opened or executed. The synthetic paired example expects door-before=BLOCKED and door-after=REACHABLE with at most one physical control, not a playable game. No automatic graph/engine import.

Schema v1: scenario id/build_ref/scene/mode/start_state_id/targets; target success_state_ids, required, graph_complete and coverage_basis. Evidence rows include id/build_ref/source_ref (project-relative path or public HTTPS), evidence_type. The reviewer checks evidence; the tool checks references and matching builds only. Controls define physical id/device_id; profiles use allowed_device_ids (list or explicit unlimited), max_simultaneous_controls, max_hold_ms, min_repeat_interval_ms, allow_precise_pointer. Null/missing is unknown (repeat minimum is numeric or null). Actions reference evidence. States hold id/context/focus/time_phase/held_control_ids/abstract_facts/complete/evidence_ref. Complete states have explicit context, focus, time phase, occupancy and matching evidence. Transitions specify from/to/action_id and alternatives; candidates specify controls_during, hold_ms (maximum continuous hold duration across the transition, including already-held time; 0 only if no relevant hold), repeat_windows_ms ([] means none; each pair is an allowed interval [min,max] in milliseconds for consecutive inputs), precise_pointer_required, guard, deterministic, equivalent_target_ids (target→true/false/null), evidence_ref. Simultaneous controls are the union of source-state holds and controls_during; a destination hold must already have been occupied. Represent sequential release and persistent selection as separate states/edges; ensure the complete state identity captures all facts that affect transitions. A nondeterministic candidate is unknown, not a guaranteed path. Missing facts and stale evidence may result in UNKNOWN; invalid structure is rejected.

Exit 0 means report generated, not success of any goal. Exit 2 invalid input, exit 3 tool failure. Analysis budget exhaustion produces UNKNOWN; excessive input is rejected. JSON includes explicit witnesses, possible paths, reason codes and unknown-alternative counts. Frontier lists are capped at 100 and marked when truncated. Limits (2MB input, at most 10,000 entries per list, 50,000 alternatives, 100 profile×target combinations, combined alternative budget 250,000, search up to 250,000 edge inspections) are resource limits, NOT game performance or accessibility thresholds. No actual timing, key reach, focus or gameplay validation is performed.

## Evidence and provenance
Separate declared graph logic/fixtures, virtual input, Editor, actual builds, equipment, and real participant testing. Do not certify accessibility or claim all one-handed players can play. Do not upload private inputs or alter any game without authorization.

Xbox [Accessibility Guideline 107: Input](https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-107-input) (updated 2026-12-07, text read 2026-12-26) motivates remapping, single inputs, alternatives for combinations, repetitive and held inputs; the old Microsoft Learn location is archived. [XAG 112 UI navigation](https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-112-ui-navigation) is a related navigation source. Original synthesis and fixture/checker, not copied upstream text/code/assets or tested upstream demonstrations.
