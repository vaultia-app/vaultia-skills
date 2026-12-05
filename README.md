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
  <a href="https://github.com/vaultia-app/vaultia-skills/releases/latest"><img src="https://img.shields.io/badge/release-v0.4.3-FFC533?style=for-the-badge&labelColor=3a3a3a" alt="Release v0.4.3"></a>
  <a href="skills"><img src="https://img.shields.io/badge/skills-4-2EA043?style=for-the-badge&labelColor=3a3a3a" alt="Skills: 4"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/works_with-Claude_Code_%C2%B7_Codex_%C2%B7_ChatGPT_%C2%B7_Cursor-6E40C9?style=for-the-badge&labelColor=3a3a3a" alt="Works with Claude Code, Codex, ChatGPT, Cursor"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-D9A400?style=for-the-badge&labelColor=3a3a3a&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-TBD-8A8A8A?style=for-the-badge&labelColor=3a3a3a" alt="License: TBD">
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
| [`product-requirements`](skills/product-requirements/SKILL.md) | Product requirements documents (PRDs): goals, users, journeys, functional requirements, acceptance criteria, success metrics, scope, rollout | **WHAT / WHY** |
| [`ui-ux-design`](skills/ui-ux-design/SKILL.md) | Screen maps, user flows, layouts, UI states, accessibility, brand themes, and UI screens using [vaultia-templates](https://github.com/vaultia-app/vaultia-templates) | **LOOK / FEEL** |
| [`architecture-requirements`](skills/architecture-requirements/SKILL.md) | Architecture and system design: drivers, components, APIs, data models, NFRs, security, deployment, ADRs | **HOW / CONSTRAINTS** |
| [`agent-rules-audit`](skills/agent-rules-audit/SKILL.md) | Audits the rules a repository gives AI coding agents (AGENTS.md, CLAUDE.md, Cursor and Copilot rules), reports problems with evidence, and applies the fixes you choose | **KEEP RULES TRUE** |

```text
Product idea
  → product-requirements       (WHAT / WHY)
  → ui-ux-design               (LOOK / FEEL)
  → architecture-requirements  (HOW / CONSTRAINTS)
  → implementation
```

Each skill also works standalone if you already have enough context. `agent-rules-audit` sits outside the pipeline: run it whenever the rules your agents follow need a check.

## Installation

Install Vaultia Skills as a plugin on your platform—see the [plugin installation guide](docs/locales/en-US/installs-plugin.md):

* [Claude (Web, Desktop, Claude Code)](docs/locales/en-US/install-claude.md)
* [Codex CLI & ChatGPT](docs/locales/en-US/install-codex-chatgpt.md)

## Usage

Ask your agent in plain language:

- *"Write a PRD for a personal expense tracking app."*
- *"Turn these meeting notes into requirements with acceptance criteria."*
- *"Design the admin portal screens from this PRD."*
- *"Turn this PRD into a technical design."*
- *"Review this architecture for gaps and risks."*
- *"Audit the agent rules in this repository."*

In Claude Code you can also call a skill directly, for example `/product-requirements`. To skip the questions and get a draft right away, say *"just write it"*.

## Contributing

Issues and pull requests are welcome. See the [skill authoring guide](docs/locales/en-US/skill-authoring.md).

## License

Not yet chosen. A license will be added before the first public release.
