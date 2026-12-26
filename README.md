<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/vaultia-brand-kit/logos/vaultia-horizontal-dark.svg">
    <img src="assets/vaultia-brand-kit/logos/vaultia-horizontal-light.svg" alt="Vaultia" width="260">
  </picture>
</p>

<p align="center">
  <strong>🇺🇸 English</strong> | <a href="docs/locales/vi-VN/README.md">🇻🇳 Tiếng Việt</a>
</p>

<p align="center">
  <a href="https://github.com/vaultia-app/vaultia-skills/releases/latest"><img src="https://img.shields.io/badge/release-v1.1.5-FFC533?style=for-the-badge&labelColor=3a3a3a" alt="Release v1.1.5"></a>
  <a href="https://www.npmjs.com/package/@vaultia/skills"><img src="https://img.shields.io/npm/v/@vaultia/skills?style=for-the-badge&labelColor=3a3a3a&color=CB3837&logo=npm" alt="npm @vaultia/skills"></a>
  <a href="skills"><img src="https://img.shields.io/badge/skills-4-2EA043?style=for-the-badge&labelColor=3a3a3a" alt="Skills: 4"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/works_with-Claude_Code_%C2%B7_Codex_%C2%B7_ChatGPT_%C2%B7_Cursor-6E40C9?style=for-the-badge&labelColor=3a3a3a" alt="Works with Claude Code, Codex, ChatGPT, Cursor"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-D9A400?style=for-the-badge&labelColor=3a3a3a&logo=python&logoColor=white" alt="Python 3.10+">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8A8A8A?style=for-the-badge&labelColor=3a3a3a" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="https://github.com/vaultia-app/vaultia-skills/actions/workflows/validate.yml"><img src="https://github.com/vaultia-app/vaultia-skills/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="https://github.com/vaultia-app/vaultia-skills/stargazers"><img src="https://img.shields.io/github/stars/vaultia-app/vaultia-skills?style=flat&logo=github&label=stars" alt="GitHub stars"></a>
  <a href="https://github.com/vaultia-app/vaultia-skills/commits/main"><img src="https://img.shields.io/github/last-commit/vaultia-app/vaultia-skills?style=flat" alt="Last commit"></a>
</p>

<p align="center">
  AI Agent Skills that turn a product idea into build-ready specs: a PRD first, then the screens and the system design.<br>They work <strong>with</strong> you, proposing options and guiding you one decision at a time instead of guessing.
</p>

## Skills

| Skill | What it does | Answers |
|---|---|---|
| [`product-spec`](skills/product-spec/SKILL.md) | Product requirements documents (PRDs): goals, users, journeys, functional requirements, acceptance criteria, success metrics, scope, rollout | **WHAT / WHY** |
| [`ui-ux-design`](skills/ui-ux-design/SKILL.md) | Screen maps, user flows, layouts, UI states, accessibility, brand themes, and UI screens using [vaultia-templates](https://github.com/vaultia-app/vaultia-templates) | **LOOK / FEEL** |
| [`system-design`](skills/system-design/SKILL.md) | Architecture and system design: drivers, components, APIs, data models, NFRs, security, deployment, ADRs | **HOW / CONSTRAINTS** |
| [`agent-tools`](skills/agent-tools/SKILL.md) | Writes and audits the rules a repository gives AI coding agents (AGENTS.md, CLAUDE.md, Cursor and Copilot rules): creates a first AGENTS.md, adds rules in the right place, fixes stale or duplicated ones, and recommends agent tools such as CodeGraph and Context7 | **KEEP RULES TRUE** |

```text
Product idea
  → product-spec   (WHAT / WHY)
  → ui-ux-design   (LOOK / FEEL)
  → system-design  (HOW / CONSTRAINTS)
  → implementation
```

Each skill also works standalone if you already have enough context. `agent-tools` sits outside the pipeline: use it whenever you write or check the rules your agents follow.

## Installation

Install Vaultia Skills as a plugin on your platform—see the [plugin installation guide](docs/locales/en-US/installs-plugin.md):

* [Claude (Web, Desktop, Claude Code)](docs/locales/en-US/install-claude.md)
* [Codex CLI & ChatGPT](docs/locales/en-US/install-codex-chatgpt.md)
* [Cursor](docs/locales/en-US/install-cursor.md)

Or copy the skills straight into Claude Code, Codex, or Cursor with npm—see [Install with npm](docs/locales/en-US/install-npm.md):

```bash
npx @vaultia/skills install
```

The [skills CLI](docs/locales/en-US/install-npm.md#install-with-the-skills-cli) works too: `npx skills add vaultia-app/vaultia-skills`.

## Usage

Ask your agent in plain language:

- *"Write a PRD for a personal expense tracking app."*
- *"Turn these meeting notes into requirements with acceptance criteria."*
- *"Design the admin portal screens from this PRD."*
- *"Turn this PRD into a technical design."*
- *"Review this architecture for gaps and risks."*
- *"Write an AGENTS.md for this repository."*

In Claude Code you can also call a skill directly, for example `/product-spec`. To skip the questions and get a draft right away, say *"just write it"*.

## What the skills run and download

- `agent-tools` runs Python scripts on your machine ([`skills/agent-tools/scripts/`](skills/agent-tools/scripts/), standard library only). They read files inside your repository to check its agent rules, and never open files that usually hold credentials. `settings_permissions.py` changes one file, a Claude Code settings file, and only to add the deny rules you approve. The scripts make no network requests.
- `ui-ux-design` downloads its UI kit from GitHub only after you agree to install it. Your package manager then installs the kit's dependencies.
- `product-spec` and `system-design` run nothing and download nothing. Their templates are bundled.

Nothing is sent to Vaultia. The [privacy policy](PRIVACY.md#network-requests) lists every network request.

## Contributing

Issues and pull requests are welcome. See the [skill authoring guide](docs/locales/en-US/skill-authoring.md).

## License

[MIT](LICENSE). See also the [privacy policy](PRIVACY.md) and [terms of service](TERMS.md).
