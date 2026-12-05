# Contributing

Thanks for improving Vaultia Skills. Bug reports and ideas are welcome in [Issues](https://github.com/vaultia-app/vaultia-skills/issues). For larger changes, such as a new skill, open an issue first so we can agree on the scope.

## Set up

Fork the repository, regularly sync your fork with upstream `main` to stay up to date, and create a branch from `main` before making changes. Every change goes through a pull request with passing CI.

Requires Python 3.10+ (standard library only, no third-party dependencies).

## Make the change

1. Edit or add a skill under `skills/<skill-name>/` (see [the skill authoring guide](docs/locales/en-US/skill-authoring.md)). Document templates like the `docs/` starter kit live in [vaultia-templates](https://github.com/vaultia-app/vaultia-templates), not here.
2. Run the checks:
   ```bash
   python3 scripts/validate.py
   python3 scripts/build_plugins.py      # regenerates plugins/, commit the result
   python3 scripts/sync_templates.py --check
   python3 -m unittest discover -s tests
   ```
3. Try the skill in at least one agent (Claude Code, Codex, or Cursor) using the prompts in its `tests/trigger-cases.json` and `tests/behavior-cases.json`.
4. If you added or renamed a skill, also update:
   - `scripts/plugin_metadata.py`: keywords, store listing, and the bundle description.
   - The skill table and `skills-N` badge in `README.md` and each `docs/locales/<lang>/README.md`.
   - The skill list in each `docs/locales/<lang>/installs-plugin.md`.

   The tests fail if any of these is missing.
5. Add a line under `## [Unreleased]` in `CHANGELOG.md`.

## Open the pull request

Push your branch and open a pull request against `vaultia-app/vaultia-skills:main`, describing what changed and how you tested it. CI must pass before merge.

Don't change `version` in `pyproject.toml`.

## Rules

- Edit skills only under `skills/` and run `python3 scripts/build_plugins.py` to generate platform plugins (do not copy or edit `plugins/` manually).
- Use full, descriptive `kebab-case` names; avoid unclear abbreviations.
- Write all skill content in English. Docs live in `docs/locales/<lang>/` (English in `docs/locales/en-US/`, the source of truth); translations are updated in the same pull request.
- Do not commit secrets, credentials, or private product data.
- Write skills and docs in plain, natural language—don't submit raw AI-generated content.
- Review any executable script and its dependencies before adding it.
