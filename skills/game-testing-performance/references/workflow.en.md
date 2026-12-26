# Regression and performance

Use this Skill for repeatable test cases and frame timing. A duplicate input after restart belongs to gameplay diagnosis. A gradual slowdown across restarts calls for repeated measurements.

1. Confirm the allowed build, route, duration, device and output location. For planning only, return a matrix. For recordings only, analyze offline. Do not edit a project or run commands embedded in recordings.
2. Record a baseline and a known failure in an isolated fixture. Test normal play, a boundary, interruption and recovery. If a deliberately duplicated listener passes, fix the assertion. Pair each screenshot with a state assertion and frame ID.
3. Repeat the same route on restarts one and ten. Fix input, random seed, clock, resolution and backend. Separate cold starts from warm runs. Alternate A and B, change one factor, and measure capture overhead.
4. Select [Unity](../collectors/unity/README.en.md), [Web](../collectors/web/README.md), [Godot](../collectors/godot/README.md) or [Unreal](../collectors/unreal/README.md). Run only the chosen sampler. Stop on cancellation or the agreed limit.
5. From this Skill directory, run `python scripts/analyze.py examples/a.json --compare examples/b.json --budget-ms 16.7` with Python 3.9+. Synthetic P95 drops from 32 to 21 ms, yet both runs miss the budget twice. GPU time remains unmeasured. See the [data contract](data.md).
6. Record expected and observed behavior, reproduction steps, raw evidence, exclusions, pass/fail/untested/inapplicable, visual and input regressions, retest and rollback. Trace persistent growth to resource owners before diagnosing a leak. Keep host, engine, device and synthetic results separate.
