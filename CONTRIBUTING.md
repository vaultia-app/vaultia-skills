# Contributing

Thanks for improving Vaultia Skills. Bug reports and ideas are welcome in [Issues](https://github.com/vaultia-app/vaultia-skills/issues). For larger changes, such as a new skill, open an issue first so we can agree on the scope.

## Set up

Fork the repository, regularly sync your fork with upstream `main` to stay up to date, and create a branch from `main` before making changes. Every change goes through a pull request with passing CI.

Requires Python 3.10+ and Node.js 22+ (no third-party dependencies). Node.js runs the tests of the npm CLI in `cli/`.

## Make the change

1. Edit or add a skill under `skills/<skill-name>/` (see [the skill authoring guide](docs/locales/en-US/skill-authoring.md)). Document templates like the `docs/` starter kit live in [vaultia-templates](https://github.com/vaultia-app/vaultia-templates), not here.
2. Run `python3 scripts/build_plugins.py`, then `python3 scripts/check.py`; commit the regenerated files.
3. Try the skill in at least one agent (Claude Code, Codex, or Cursor) using the prompts in its `tests/trigger-cases.json` and `tests/behavior-cases.json`.
4. If you added or renamed a skill, follow the checklist in the [skill authoring guide](docs/locales/en-US/skill-authoring.md#checklist-before-opening-a-pull-request).
5. Add a line under `## [Unreleased]` in `CHANGELOG.md`.

## Open the pull request

Push your branch and open a pull request against `vaultia-app/vaultia-skills:main`, describing what changed and how you tested it. CI must pass before merge.

Don't change `version` in `pyproject.toml`.

## Rules

- The rules in [`AGENTS.md`](AGENTS.md) apply to every change.
- Write skills and docs in plain, natural language—don't submit raw AI-generated content.
- Review any executable script and its dependencies before adding it.
