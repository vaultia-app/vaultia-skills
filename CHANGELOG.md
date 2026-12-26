# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.1.5] - 2026-12-26

### Added
- README section "What the skills run and download": which skills run local scripts, what those scripts read and change, and which skills download files.
- Cursor plugins: `scripts/build_plugins.py` generates `plugins/cursor/<plugin>/.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json` from `scripts/plugin_metadata.py`, following Cursor's published schemas. `vaultia-plugin.zip` now includes the Cursor manifest. Install steps are in `docs/locales/<lang>/install-cursor.md`.

## [1.1.4] - 2026-12-18

### Added
- Install docs cover the open-source skills CLI (`npx skills add vaultia-app/vaultia-skills`), which installs from `main` and records the commit in `skills-lock.json`.
- `docs/locales/<lang>/project-context.md` says where issues, CI, and release evidence live, and how to track work; `AGENTS.md` links to it.
- Issue and pull request templates in `.github/`.

### Changed
- The skill authoring guide records pitfalls seen in real runs as guardrails backed by a behavior case, and suggests "need → use" tables for steps with several paths.

## [1.1.3] - 2026-12-16

### Changed
- `agent-tools`: `scripts/audit_rules.py` no longer scans file contents for credential values; the `secret-like-value` check is removed. It never opens files or folders that usually hold credentials (`.env*`, private keys, `.npmrc`, `.netrc`, `.ssh/`, `.aws/`, `secrets/`, and similar), lists them by path in `sensitive_paths`, and reports each one that no permission deny rule covers as `sensitive-path-no-deny-rule`. Committed examples such as `.env.example` are not treated as sensitive.
- `agent-tools` scripts read a file only when both its path and its symlink target are inside the repository and not a file or folder that usually holds credentials. This covers rule files, linked docs, settings files, and MCP configs. A symlink whose target fails this check is not read and is reported as `symlink-not-read`. Frontmatter globs are matched only against repository files.
- `agent-tools` no longer asks the agent to read settings or MCP config files. The audit scans them for metadata only, without decoding any other value: deny rules, hook event names, and server names. Settings files are listed without a line count. Files it cannot scan safely are listed under `protection.unreadable` and `mcp_configs_unreadable`, and the agent asks the user what they configure.
- `agent-tools` adds approved Claude Code deny rules with the new `scripts/settings_permissions.py`. The script inserts only the missing rules, keeps every other setting, comment, and line as it was, and refuses symlinked or unparsable settings files. The summary names only the file and the rules added, instead of showing the final settings JSON. Hooks are proposed for the user to add.
- `sensitive-path-no-deny-rule` follows Claude Code's gitignore-style rule matching: `./` anchors a pattern at the repository root, `*` stays within one folder, and only `Read` rules count. A rule such as `Read(./.env)` no longer counts as protecting `app/.env`.
- `product-spec` uses its bundled starter kit (`assets/docs-starter/`) as the only source and no longer downloads templates from `vaultia-templates@main` at run time, so each release ships the templates it was reviewed with. `scripts/sync_templates.py` refreshes the bundled copy during development and before a release; export to the `docs/` template is unchanged.
- `PRIVACY.md` now lists `ui-ux-design`'s pinned UI kit download as the only run-time download.

## [1.1.2] - 2026-12-16

### Changed
- The skill authoring guide adds what goes in a skill (only what the agent does not know, freedom matched to fragility, no human-facing docs), keeps trigger conditions in the description only, asks for realistic trigger prompts and checkable behavior expectations, and adds a loop for improving a skill from real runs against a baseline.
- `product-spec`, `system-design`, and `ui-ux-design` replace their "When to use" section with "Scope and handoffs", since the body loads only after the skill triggers. `ui-ux-design` names dark mode, density, and typography in its description.
- `product-spec` moves the scope checklist into `references/scope-checklist.md`, read only before v1.0, and long reference files start with a `## Contents` list.
- `system-design` gains behavior cases and more realistic and near-miss trigger cases.
- `scripts/validate.py` rejects human-facing docs at a skill root and warns on a "When to use" body section, reference files not linked from `SKILL.md`, references over 100 lines without `## Contents`, and references over 2,000 words.
- Every generated plugin folder, plugin zip, and skill zip now includes the MIT `LICENSE`, which the license requires in every copy.
- `ui-ux-design` pins the UI kit to vaultia-templates v0.3.1 (`09b7320`), which adds the kit's MIT `LICENSE` and `THIRD_PARTY_NOTICES.md` (shadcn/ui notice), and keeps both files when it copies the kit. The kit code is unchanged.
- `PRIVACY.md` lists the requests the skills make: template files from `raw.githubusercontent.com`, the pinned UI kit archive from `codeload.github.com` (only after the user agrees to install it), and the kit's dependencies from the project's package registry. `TERMS.md` states the license of the templates and UI kit the skills copy into a project.

## [1.1.1] - 2026-12-16

### Changed
- The bundle plugin is listed as "Vaultia Skills" instead of "Vaultia", to tell it apart from other Vaultia products such as Vaultia MCP. Its plugin name stays `vaultia-skills` and the developer stays Vaultia, so install commands and the npm package `@vaultia/skills` are unchanged.
- The bundle zip built by `scripts/build_plugins.py --zip` is now `dist/plugins/vaultia-skills.zip`. The GitHub release still publishes it as `vaultia-plugin.zip`.

## [1.1.0] - 2026-12-10

### Changed
- Refresh the verified Base UI archive pin to vaultia-templates v0.3.0.
- Release workflows publish only tags on `main`. The Validate workflow checks bundled templates against `vaultia-templates@main`, so drift fails before a release is tagged. Once a tag exists, the release only warns about drift, so the GitHub release cannot fail after npm has published. Re-releasing an older tag no longer marks it as the latest release, and npm publishing also runs `validate.py`.

## [1.0.3] - 2026-12-07

### Changed
- **Breaking:** the `agent-rules` skill is renamed to `agent-tools`, because it now sets up both the rules agents follow and the tools that help them. Update calls such as `/vaultia-skills:agent-rules` to `/vaultia-skills:agent-tools`, and reinstall the standalone plugin as `agent-tools`.

### Added
- `agent-tools` recommends agent tools by capability (code graph index, library docs by version, structural search and replace, browser verification) when a repository signal shows the need, with the benefit stated as fewer tokens or fewer mistakes. It never installs a tool, and it writes a tool's rule only once the tool is configured. The catalog is `references/tools.md`; `AGENTS.md` gains an optional "Agent tools" section.
- `scripts/audit_rules.py` lists the MCP servers a repository configures (`.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`, `.codex/config.toml`), by name only, never their settings.
- Audits flag test or check commands that print full logs on success, and propose a quiet reporter with the full log written to a file.

## [1.0.2] - 2026-12-06

### Changed
- The Claude marketplace uses the `developer-tools` category instead of `productivity`, matching the Developer Tools category of the OpenAI listings.

## [1.0.1] - 2026-12-06

### Fixed
- OpenAI plugin listings use the Developer Tools category to match their software planning, UI implementation, architecture, and coding-agent workflows.
- UI kit setup uses a commit-pinned archive with SHA-256 verification for both code and rules, replacing mutable downloads and the unpinned `degit` runner. Setup stops on verification failure and reviews package scripts before execution.
- npm publishing works again: `setup-node` sets `registry-url`, without which npm cannot exchange the GitHub OIDC token and fails with `ENEEDAUTH`.

### Changed
- Clarified the Vaultia listing subtitle and description to identify its software-team audience and development workflows within the Developer Tools category.
- npm publishing moved out of `release.yml` into its own workflow, `.github/workflows/publish-npm.yml`, so a failed publish can be retried alone. A `vX.Y.Z` tag runs it; to retry or backfill a tag, run it by hand from `main` with that tag. It checks out the tag, rechecks the version, generated files, and tests, and skips a version already on npm. The npm trusted publisher must now name `publish-npm.yml`.

## [1.0.0] - 2026-12-06

First stable release, ready for the ChatGPT plugin directory.

### Added
- `PRIVACY.md` and `TERMS.md`. Vaultia Skills collects no data; the skills run inside the user's own assistant.
- OpenAI plugin manifests list the website, support, privacy policy, and terms of service URLs that the ChatGPT directory requires. Claude and OpenAI manifests now carry `license`, `homepage`, and `repository`; `author` has a URL.
- Tests check the ChatGPT listing limits (`OPENAI_LIMITS` in `scripts/plugin_metadata.py`): 30 characters for the display name and short description, 3 unique default prompts of at most 128 characters, and at most 25 keywords.

### Changed
- **Behavior:** `ui-ux-design` now proposes installing the Base UI React kit and waits for the user to agree before it copies the kit or adds dependencies. Before, it installed the kit in a React project without a UI kit and told the user afterwards.
- The bundle's short description is now "PRD, UI/UX & system design". The old text was 31 characters, over the limit of 30.
- OpenAI manifests no longer include the empty `screenshots` field, which the plugin schema does not document.
- The README shows an npm version badge linking to `@vaultia/skills`.

## [0.5.1] - 2026-12-06

### Added
- npm package `@vaultia/skills`: `npx @vaultia/skills install` copies the skills into the skill folder of Claude Code (`.claude/skills/`), Codex (`.agents/skills/`), or Cursor (`.cursor/skills/`), in the project or with `--global` in the home folder. It skips skills that are already installed unless `--force`, and `--dry-run` shows the changes first. The CLI in `cli/` uses Node.js built-in modules only. `package.json` is generated by `scripts/build_plugins.py` from `pyproject.toml` and `scripts/plugin_metadata.py`.
- The release workflow publishes the npm package after the GitHub release, using npm trusted publishing (no stored token) with provenance.
- MIT license.

## [0.5.0] - 2026-12-06

### Added
- `agent-rules` skill: writes and audits the rules a repository gives AI coding agents (`AGENTS.md`, `CLAUDE.md`, Cursor and Copilot rules, topic rule files, repository skills, permission settings) against a standard for loading tiers, `AGENTS.md` structure, placement, and writing. Three modes, each proposing first and applying only the items the user picks: **Create** proposes a first `AGENTS.md` drafted from the codebase; **Add a rule** proposes where a rule belongs, a tool check that could enforce it instead, and which conflicting rules it replaces; **Audit** reports findings with evidence, options, and the exact planned wording. The propose step changes no file; nothing is ever committed. `scripts/audit_rules.py` (standard library, read-only) inventories rule files and checks stale paths and links, broken symlinks, globs that match nothing, file sizes, duplicates across tools, and secret-like values without printing them. It also inventories the Markdown files the root rule files link to.
- `scripts/check.py` runs every check in CI order (validate, generated plugins, bundled templates, tests). `AGENTS.md`, `CONTRIBUTING.md`, and the skill authoring checklist point to it instead of each listing commands.
- `.claude/settings.json` denies reading `.env` files and creating or pushing tags, because a `v*` tag publishes a release.

### Changed
- **Breaking:** skills are renamed to the activity users know: `product-requirements` is now `product-spec`, and `architecture-requirements` is now `system-design`. `ui-ux-design` keeps its name. Update calls such as `/vaultia-skills:product-requirements` to `/vaultia-skills:product-spec`.
- `AGENTS.md` follows the `agent-rules` standard: five sections (what this is, commands, hard rules, read before working, keeping docs correct), one rule per line, and new rules for the answer language and for actions that need approval (commit, push, tag, version). Rules that the validator already enforces moved out.
- `CONTRIBUTING.md` no longer repeats the rules in `AGENTS.md` or the new-skill checklist in the authoring guide.
- Plugin listing metadata (display names, keywords, OpenAI store text, bundle and marketplace descriptions) moved from `scripts/build_plugins.py` to `scripts/plugin_metadata.py`, the one file to edit when adding a skill.
- Each plugin now has its own marketplace keywords; the bundle gets the union. Previously every plugin shared one list, so `architecture-requirements` was tagged `ui-ux` and `design-system`.
- Store listings share one shape: a keyword-first summary (PRD, UI/UX, architecture) of about 30 characters, and a description with one outcome line, one bullet per capability, and one line on how the skill works.

### Fixed
- The Claude marketplace description now mentions UI/UX design.
- `ui-ux-design` is listed as "UI/UX Design" instead of "UI UX Design".
- `CONTRIBUTING.md` and the skill authoring guide list every file to update when adding a skill. New tests check that the README skill badge, skill lists, and plugin metadata match `skills/`.

## [0.4.3] - 2026-12-03

### Changed
- Simplified plugin installation documentation into `installs-plugin.md` with per-platform guides (`install-claude.md`, `install-codex-chatgpt.md`) in English and Vietnamese.
- Streamlined `README.md` and `CONTRIBUTING.md` for clearer onboarding and PR workflow.
- Bumped GitHub Actions dependencies (`actions/checkout`, `actions/setup-python`) and hardened CI workflow configuration.

## [0.4.2] - 2026-11-29

### Changed
- Centralize GitHub ruleset management and remove redundant repository-local configurations.
- Require English source comments, docstrings, workflow comments, and developer-facing messages; preserve localized documentation and intentional multilingual test inputs.

### Fixed
- Remove stale contribution-guide links from English and Vietnamese READMEs.

## [0.4.1] - 2026-11-27

### Added
- `product-requirements` covers non-functional requirements and service commitments: it proposes product-wide NFRs as 🟡 defaults (performance, availability, security and privacy, accessibility, localization, compliance, data recovery), asks whether a product sold to customers promises an SLA, never drops the NFR section, and checks both before v1.0. The `docs/` starter kit's NFR file gains these categories and an SLA table (uptime, support response, maintenance window, data recovery).
- `architecture-requirements` maps each SLA commitment from the PRD to an SLO, SLI, design response, and verification (*From SLA to design*).

### Fixed
- `product-requirements` no longer switches itself to fast mode when the agenda is done, and no longer exports a zip without being asked: only the user switches modes, and every mode ends with v1.0 in one file followed by the delivery choice.

## [0.4.0] - 2026-11-27

### Added
- `product-requirements` scope checklist before v1.0: the user ticks the functional requirements that ship in this release (recommended set pre-ticked), the skill checks the selection for broken dependencies, an incomplete primary journey, orphan rules, and actors left without a capability, and asks how to fix each conflict. Unticked items move to a later release with their reason.

### Changed
- `product-requirements` drafts and delivers the PRD as one Markdown file, `docs/PRD.md`, using the starter kit's sections and conventions (one subsection per feature). At v1.0 the file is returned in the chat, followed by a choice: keep the single file, export to the `docs/` template (a zip in chat hosts), hand off to `architecture-requirements`, or add the next feature. The export runs only when the user chooses it. Projects that already use the `docs/` structure keep working in it.
- `architecture-requirements` splits `references/collaborative-loop.md` into the loop itself, `references/asking-decisions.md`, and `references/diagrams.md`, matching `product-requirements`, and tightens the wording: a guided turn now loads about 3,700 words instead of 5,000.
- Faster replies in chat hosts: `product-requirements` describes screens with tables instead of UI mockups; diagrams stay Mermaid in the file and appear in ChatGPT as a text version, rendered as an image only on request and only when they change; `ui-ux-design` plans in text (tables, outlines, ASCII wireframes) and renders mockups only on request.
- `ui-ux-design` uses the shadcn/ui Neutral palette as the default theme of the Base UI React kit (monochrome primary, neutral grays) and applies a brand only when the user has one.
- `product-requirements` delivers the PRD in the host's document surface (ChatGPT canvas or writing block, a Claude artifact, or the saved file) instead of plain message text, and keeps its own comments out of the document.
- Documentation cleanup across skills: decision IDs use one format (`D-001`, `Q-001`) in every skill, and `architecture-requirements` continues the project's decision numbering when it has one; host tool names appear only in each skill's *Host choice tools* table; consistent *First reply* headings and agenda numbering; `ui-ux-design` reads and records decisions in `docs/PRD.md`; the README and the plugin distribution guide list `ui-ux-design`; domain-neutral Mermaid example.

## [0.3.2] - 2026-11-26

### Added
- `ui-ux-design` skill: classifies pages into three surfaces by design intent (landing page: polished and animated; storefront: clear and specific; portal: business logic and interaction with just-enough visuals) that set the defaults for polish, motion, content, and interaction, plans screens, user flows, and every UI state from requirements, then builds them as React screens with the Base UI React kit from [vaultia-templates](https://github.com/vaultia-app/vaultia-templates) (`frontend/base-ui-react-kit`: about 60 Base UI + Tailwind CSS v4 + cva components, DTCG tokens, generated themes, English and Vietnamese locales). Sets the kit up in projects that have none, creates brand themes through tokens, and reviews existing UIs for usability and accessibility.

## [0.3.1] - 2026-11-26

### Changed
- `product-requirements` reads the `docs/` starter kit live from the public [vaultia-templates](https://github.com/vaultia-app/vaultia-templates) repository (`requirements/docs-starter`), so every installed version uses the latest templates. `assets/docs-starter/` stays as a bundled fallback, used only when the live copy cannot be fetched.

### Added
- `scripts/sync_templates.py` refreshes the bundled template copies from `vaultia-templates@main`; `--check` fails when they are out of date. The release workflow runs the check.

## [0.3.0] - 2026-11-26

### Added
- `product-requirements` writes into one standard `docs/` structure that can be used as-is. The first feature scaffolds it from the new starter kit (`assets/docs-starter/`: README, introduction, glossary, conventions, actors and permissions, domain model, business rules, workflows, feature list, non-functional requirements, feature spec template, open questions, decisions log).
- Each feature is one file, `docs/03-functional-specs/F<nn>-<slug>.md`; shared actors, objects, rules, terms, decisions, and questions are written once in the shared files and referenced by ID.
- `references/docs-structure.md`: when to scaffold, where each kind of content goes, which shared files to update, and how to number IDs.
- `tests/test_docs_starter.py` and behavior cases for scaffolding, adding a second feature, and keeping an existing docs layout.

### Changed
- `references/requirements-template.md` is replaced by the feature spec template in the starter kit; `references/example-prd.md` is now `references/example-feature-spec.md` and shows the rows a feature adds to the shared files.
- Decisions and open questions go to `09-working/decisions-log.md` (`D-001`) and `09-working/open-questions.md` (`Q-001`); feature specs list their IDs. IDs inside a spec (`FR-1`, `AC-1.1`) are local and referenced from outside as `F04/AC-1.1`.
- `architecture-requirements` saves to `docs/05-architecture/` and reads the domain model and business rules from `docs/01-business/` when the project uses the standard structure.

## [0.2.6] - 2026-11-26

### Changed
- Releases attach a single asset, `vaultia-plugin.zip`: the bundle plugin with every skill, which installs in claude.ai, Claude Desktop, and ChatGPT / Codex. Per-skill and per-plugin zips are still built locally with `build_plugins.py --zip`.

## [0.2.5] - 2026-11-26

### Added
- Rulesets in `.github/rulesets/` to protect `main` (pull request and passing CI required, no force push) and release tags (admins only).

### Changed
- README shows only what users need: the roadmap, hero image, and development section are removed; a short Contributing section links to `CONTRIBUTING.md`.
- `CONTRIBUTING.md` describes the fork-based workflow for outside contributors and leaves versioning to maintainers.
- CI uses `actions/checkout@v5` and `actions/setup-python@v6` (Node 24).
- Every language has its own docs folder named with a BCP 47 tag: English docs moved to `docs/locales/en-US/`, Vietnamese from `docs/locales/vi/` to `docs/locales/vi-VN/`. The English `README.md` stays at the repository root.

### Fixed
- Release workflow: create the release as a draft, upload the zips with retries, then publish. Uploading right after creating a release could fail with HTTP 404 and leave a draft without assets.
- Release assets get distinct names (`<skill>-skill.zip`, `<plugin>-plugin.zip`); skill and plugin zips with the same file name used to overwrite each other.

## [0.2.4] - 2026-11-26

### Added
- Release workflow (`.github/workflows/release.yml`): pushing a `vX.Y.Z` tag checks the tag against `pyproject.toml` and `CHANGELOG.md`, runs validation and tests, builds the zips, and publishes a GitHub release with them attached.
- `scripts/release_notes.py`: prints a version's CHANGELOG section as release notes, and checks a tag before release.
- Translated documentation under `docs/locales/<lang>/`, starting with Vietnamese (`docs/locales/vi/`: README, skill authoring, plugin distribution), with a language switch at the top of each file. English stays the source of truth.
- README header: language switch with flags, release / skills / platforms / Python / license badges, CI / stars / last-commit badges, and a hero image. A test keeps the release badge in sync with `pyproject.toml`.
- `docs/plugin-distribution.md` restored and updated (GitHub owner, plugin zips, release steps).
- `tests/test_docs.py`: every locale translates every English doc, and local links in docs resolve.
- `product-requirements/references/example-prd.md`: a complete small-feature PRD for calibrating depth.
- `tests/behavior-cases.json` for `product-requirements`, checked by `scripts/validate.py`.
- More trigger cases, including near-miss negatives (ADR, release notes, technical design).

### Changed
- `product-requirements` SKILL.md slimmed to a router: short First reply rules, one-line workflow steps that point to references, no duplicated loop content.
- `collaborative-loop.md` split: choice tools, multi-select, fallback and answer handling move to `references/asking-decisions.md`; Mermaid rules move to `references/diagrams.md`. Host tool names now appear in one table only.
- Conflicting rules unified: one blocking decision per turn, batch up to 3 only when independent; fast mode defined once.
- `docs/skill-authoring.md` restored and extended (router principle, one rule per place, split references by moment, examples, behavior cases).

## [0.2.3] and earlier

### Added
- `product-requirements` skill with requirements template, discovery questions, acceptance-criteria guide, and quality checklist.
- `architecture-requirements` skill with architecture template, patterns, non-functional requirements, API design, data model, and security checklist references.
- Trigger cases for both skills.
- `scripts/validate.py` skill validator and its unit tests.
- `scripts/build_plugins.py`: generates Claude Code plugins (`plugins/claude/`) with `.claude-plugin/marketplace.json`, Codex / ChatGPT plugins (`plugins/openai/`) with `.agents/plugins/marketplace.json`, and skill zips for claude.ai / ChatGPT upload. One plugin per skill plus the `vaultia-skills` bundle.
- `docs/plugin-distribution.md` with install instructions per platform.
- GitHub Actions workflow running validation and tests.
- README, agent instructions, contributing and skill-authoring guides.
- OpenAI plugin branding (logo, composer icons, brand colors) and store listing fields; the bundle is listed as "Vaultia".
- `build_plugins.py --zip` also builds `dist/plugins/<plugin>.zip`, one upload for both ChatGPT (`.codex-plugin/plugin.json`) and Claude (`.claude-plugin/plugin.json`).

### Changed
- Both skills start in guided mode for short requests and ask one decision at a time before drafting.
- Guided mode uses the host's choice form for every decision turn, not only the first.
- Guided mode keeps asking until v1.0: progress line, typed answers confirmed through the choice form, open questions asked in order, and a final "Finalize v1.0" choice.
- Claude Code plugins and marketplace entries carry `displayName` ("Vaultia" for the bundle) and an `icon` for Anthropic's plugin directory.
- Choice forms submit only the answer (`<topic>: <option>`), without extra instructions.
- Decisions follow each host's choice tool contract (`request_user_input_async` / `request_user_input` in ChatGPT and Codex, `AskUserQuestion` in Claude): recommended option first, no manual "Other" option, then wait for the answer.
- Multiple-choice decisions: `multiSelect` in Claude, ready-made sets plus typed combinations in ChatGPT / Codex, letters in plain text.
- Decisions carry stable IDs (`D-n`); an answer to an already-decided question is treated as a proposed change (impact shown, keep or change asked, old value kept in the change log) instead of overwriting the draft.
- New ideas raised in free chat are summarized and offered for capture into the draft (Must / Later / open question / discard) through the choice tool, together with any pending question.
- Guided mode publishes a decision agenda up front (PRD 6–10, architecture 8–12 one-way-door decisions), records implementation details as reviewable 🟡 defaults instead of asking, and offers to finalize when the agenda or budget is reached.
- Both skills: `references/existing-context.md` for handoffs, specs, ADRs and codebases — context ledger, decided items as constraints, reuse of existing names and IDs, agenda from the source's open items, deltas instead of new documents.
- Guided mode builds the document in stages with approval gates, and shows a document map before producing a whole documentation set.
- `product-requirements`: new *Domain model and business rules* section (conceptual ER diagram, lifecycles, `BR-n` rules with worked examples); ERD requests are split into conceptual (PRD) and logical/physical (`architecture-requirements`).
- `architecture-requirements`: the data model starts from the PRD domain model and extends existing tables instead of creating parallel ones.
- Vague or partial input starts with a short intake form (name, purpose, users, platform, must-haves, business model, constraints for PRDs; requirements source, scale, stack, team, integrations, constraints for architecture) with domain-based suggested answers; answers are then enriched with domain notes (workflows, regulations, pitfalls) marked 🟡 before the agenda starts.
- Self-built forms (inline widgets, visualizations, HTML cards) always include an "Other — type your own answer" option with a text input; only native question tools omit it.
- Diagrams: Mermaid stays the source in documents; where the surface shows Mermaid as text (ChatGPT chat, canvas, documents) the diagram is also rendered visually, or shown as a relationship table / text tree instead of raw code.
