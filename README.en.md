# Game Development Plugins

[中文](README.md) · [Installation and removal](PLUGIN-README.en.md)

Use Codex or Claude Code to plan a playable prototype, change a game project, reproduce bugs and measure the effects of a fix. Start with an idea or bring an existing project, screenshots or frame recordings.

## Quick start

1. Extract the plugin into a separate `game-development-plugins` directory or use the source tree with its full `skills/` directory.
2. Follow the [host instructions](PLUGIN-README.en.md) from the parent directory. For a single Skill, copy its entire folder into the location supported by your host. Avoid duplicate installations.
3. Start a new session in your project and describe the goal, allowed changes and success criteria. Try this prompt.

> Use game-prototype-planning to design a one-button jumping game. Each round lasts 30 seconds. Falling into water should allow an instant restart. Give me the rules, loss conditions and three playtests. Leave files unchanged.

## Choose a Skill

| Task | Skill | Expected output |
|---|---|---|
| Turn an idea into a playable experiment | [game-prototype-planning](skills/game-prototype-planning/SKILL.md) | Core loop, scope and playtest criteria |
| Start or inherit a project | [game-engineering](skills/game-engineering/SKILL.md) | Ownership, state flow, changes and rollback |
| Improve art and asset integration | [game-visual-iteration](skills/game-visual-iteration/SKILL.md) | Material, lighting and animation checks with matched views |
| Diagnose input, saves or restarts | [game-playloop-validation](skills/game-playloop-validation/SKILL.md) | Reproduction steps and input reachability |
| Build a HUD or menu | [game-ui-design](skills/game-ui-design/SKILL.md) | Layout, focus order and device-specific interactions |
| Choose an engine, tool or asset | [game-resource-selection](skills/game-resource-selection/SKILL.md) | Options compared by platform, cost and rights |
| Fix a build or export | [game-build-delivery](skills/game-build-delivery/SKILL.md) | Version, cache, launch and handoff checks |
| Investigate stutter or regressions | [game-testing-performance](skills/game-testing-performance/SKILL.md) | Test cases, frame timing distributions and comparisons |

## Examples for existing games

**One press triggers twice after restart**

> Use game-playloop-validation to trace subscriptions and cleanup across restart. Find the first duplicate and propose a minimal fix that preserves saves and settings.

**A model looks darker in the game**

> Use game-visual-iteration to compare import settings, materials, lighting and final output. Lock the camera, change one variable at a time and explain how to restore the original settings.

**The tenth round runs slowly**

> Use game-testing-performance to compare the same route in rounds one and ten. Show frame intervals, valid samples, missed budgets and missing metrics. Suggest the next measurement.

## Capture and analyze frame times

Follow the relevant guide to connect a sampler to a test scene. Start capture explicitly and keep recordings locally. Offline analysis does not require a running engine.

| Guide | Data and requirements |
|---|---|
| [Unity](skills/game-testing-performance/collectors/unity/README.en.md) | Update intervals in a Windows development Player |
| [Web / WebGL](skills/game-testing-performance/collectors/web/README.md) | Frame intervals, CPU submission and GPU sections when the timer extension is available |
| [Godot 4](skills/game-testing-performance/collectors/godot/README.md) | Frame intervals and available monitors. Verify on the target runtime. |
| [Unreal Engine 5](skills/game-testing-performance/collectors/unreal/README.md) | Development build with CSV Profiler. Verify engine version and columns on the target runtime. |

From the plugin root, run the synthetic example with Python 3.9+ or substitute two matched recordings.

```sh
cd skills/game-testing-performance
python scripts/analyze.py examples/a.json --compare examples/b.json --budget-ms 16.7
```

The example reduces P95 from 32 ms to 21 ms. Both runs still exceed 16.7 ms twice. Add `--json` for structured output. See the [metric and data contract](skills/game-testing-performance/references/data.md).
