# Project context

**English** · [Tiếng Việt](../vi-VN/project-context.md)

Vaultia Skills ships reusable agent skills for product specs, UI/UX, system design, and agent tooling. Start with the [README](../../../README.md) for the current skills and supported platforms. This page only says where each fact lives; it does not repeat them.

## Find the source of truth

- [AGENTS.md](../../../AGENTS.md): where to make changes and what must not be edited by hand.
- [CONTRIBUTING.md](../../../CONTRIBUTING.md): setup, checks, and the pull request workflow.
- [CHANGELOG.md](../../../CHANGELOG.md): changes on `main` and migration notes.
- [Issues](https://github.com/vaultia-app/vaultia-skills/issues): current work and its acceptance criteria.
- [Actions](https://github.com/vaultia-app/vaultia-skills/actions): build and test evidence.
- [GitHub releases](https://github.com/vaultia-app/vaultia-skills/releases/latest) and [npm](https://www.npmjs.com/package/@vaultia/skills): check both for what actually shipped.

## Track work without copying context

1. Open one issue per change that needs planning. Record the problem, the scope (and non-goals, if useful), acceptance criteria, and links to existing evidence. Add a milestone only when a release target is agreed.
2. Link the pull request to the issue. Explain why the change was made and how it was verified. Use `Closes #123` only when the pull request delivers the whole issue; otherwise use `Refs #123`.
3. Record durable decisions in the docs the change affects, or in a short ADR when a trade-off needs its own record. Link that decision from the issue or pull request. Keep time-sensitive progress on the issue, not in this document.
4. For a release, follow the contribution and release rules. Confirm the tagged version on both GitHub and npm: a green validation run alone is not release evidence.

## Pick up work in a new session

Read this page and AGENTS.md, then open the current issue, its linked pull request and CI run, and the latest release only if the version matters. If evidence is missing, record the open question in the issue instead of reconstructing it from chat.
