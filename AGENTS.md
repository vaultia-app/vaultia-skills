# Agent Instructions

Reusable Agent Skills for software teams, packaged as plugins for Claude, Codex, and ChatGPT. Answer the user in their language; write files in English, except translations in `docs/locales/<lang>/`.

## Commands
- `python3 scripts/build_plugins.py` regenerates `plugins/`, both marketplace files, and `package.json` after any change under `skills/` or to `scripts/plugin_metadata.py`.
- `python3 scripts/check.py` validates skills, checks generated plugins and bundled templates, and runs the tests. Done means it exits 0.

## Hard rules
- Edit skills only in `skills/<skill-name>/`. Never hand-edit `plugins/`, `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, `.cursor-plugin/marketplace.json`, `package.json`, or `dist/`: they are generated.
- Never hand-edit the bundled template copies listed in `BUNDLES` in `scripts/sync_templates.py`: change the template in `vaultia-templates`, then run `python3 scripts/sync_templates.py`.
- Declare plugin display names, keywords, store text, and npm package details only in `scripts/plugin_metadata.py`.
- Scripts use the Python standard library only, and the npm CLI in `cli/` uses Node.js built-in modules only, unless the user agrees to a dependency.
- Keep multilingual test prompts and language labels as they are: they are data.
- Never read, print, or commit secrets, credentials, `.env` files, or private product data.
- Ask before committing, pushing, creating a tag, or changing `version` in `pyproject.toml`: a `v*` tag publishes a release.

## Read before working
- `docs/locales/en-US/skill-authoring.md`: before adding or changing a skill.
- `CONTRIBUTING.md`: before opening a pull request.
- `docs/locales/en-US/project-context.md`: when picking up work in a new session; it says where issues, CI, and release evidence live.

## Keeping docs correct
- One fact, one place: link instead of repeating.
- Change the English doc (`README.md`, `docs/locales/en-US/`) first, then every translation in `docs/locales/<lang>/` in the same change.
- A code change updates the rule it affects in the same change. How to write rules: "One rule, one place" in `docs/locales/en-US/skill-authoring.md`.
