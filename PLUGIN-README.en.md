# Game Development Plugins: installation and use

[中文](PLUGIN-README.md) · 0.3.0 candidate · Eight standalone Skills for Codex and Claude Code. Use this directory or the matching ZIP. Version 0.2.0 has seven Skills.

## Before installation
Use a host version with plugin support. Accounts, policies and model fees belong to the host. No MCP, hooks, background services, remote telemetry or secrets are included. Inventory existing manually installed skills before installing; do not overwrite or delete them. Test in an isolated project first.

Extract the candidate ZIP into its own directory, called `./game-development-plugins` below. Keep both manifests and the entire skills tree. Never copy just a manifest.

## Codex
Check `codex --version` and `codex plugin --help`, then run from the directory above the extracted package:

```sh
codex plugin marketplace add ./game-development-plugins
codex plugin add game-development-plugins@game-development-plugins
codex plugin list
```

The catalog is `.agents/plugins/marketplace.json`. Start a new session, ask for `game-prototype-planning`, and check that its actual SKILL.md is loaded. A successful install is not an authenticated model invocation.

## Claude Code
For development: `claude --plugin-dir ./game-development-plugins`. For catalog installation:

```sh
claude plugin validate ./game-development-plugins
claude plugin marketplace add ./game-development-plugins
claude plugin install game-development-plugins@game-development-plugins
claude plugin list
```

Start a session and invoke `/game-development-plugins:game-prototype-planning`. Verify all eight components without duplicates. The manifest intentionally does not redeclare the automatically discovered `skills/` directory.

## Choose a skill

| Task | Skill |
| --- | --- |
| New prototype | [game-prototype-planning](skills/game-prototype-planning/SKILL.md) |
| Architecture and engineering | [game-engineering](skills/game-engineering/SKILL.md) |
| Engines, tools and assets | [game-resource-selection](skills/game-resource-selection/SKILL.md) |
| Visual evidence and iteration | [game-visual-iteration](skills/game-visual-iteration/SKILL.md) |
| Input, saves and restart | [game-playloop-validation](skills/game-playloop-validation/SKILL.md) |
| UI information and interaction | [game-ui-design](skills/game-ui-design/SKILL.md) |
| Build and local delivery | [game-build-delivery](skills/game-build-delivery/SKILL.md) |
| Regression and frame timings | [game-testing-performance](skills/game-testing-performance/SKILL.md) |

Run the optional Python 3.9+ analyzer from the extracted root with `python skills/game-testing-performance/scripts/analyze.py skills/game-testing-performance/examples/a.json`. Follow the [platform guides](skills/game-testing-performance/references/workflow.en.md) to start a bounded capture. Keep local recordings separate from the plugin. Stop the sampler and remove only the component you added before reverting.

New-project example: “Plan only an authorized new prototype: inputs, end state, restart and evidence. Do not implement.”

Existing-project example: “Read only an isolated visual example; propose a baseline, reference-transfer table and same-view comparison. Do not edit.”

Debugging example: “Investigate duplicate events after restart and propose a scoped lifecycle fix.” These examples do not authorize tools, uploads or publication.

## Update, disable, uninstall and rollback
Preserve the previous archive, version and local changes/configuration. Extract an update into a new directory; repeat checks and isolated invocations. Refresh the catalog AND verify the installed plugin version with the host's current update workflow. Codex exposes `codex plugin marketplace upgrade`; inspect help to determine whether reinstallation is required. Claude exposes plugin and marketplace update workflows; inspect their current help. Restart the session and verify actual loading.

Uninstall only this plugin with `codex plugin remove game-development-plugins@game-development-plugins` or `claude plugin uninstall game-development-plugins@game-development-plugins`. Remove a catalog separately only when no longer needed. Never delete the host's entire cache/configuration or user projects. Roll back by installing the retained older package and revalidating.

For duplicate names, inspect manual installations; for missing references, check the full package; for unknown commands, check the host version. Respect organization restrictions. Structure, discovery and actual invocation are separate checks.
