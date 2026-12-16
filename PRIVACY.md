# Privacy Policy

Last updated: 2026-12-16

This policy covers the Vaultia Skills plugin for ChatGPT, Codex, and Claude, and the `@vaultia/skills` npm package ("Vaultia Skills"), published by Vaultia.

## What Vaultia collects

Nothing. Vaultia Skills is a set of instructions and template files that run inside the AI assistant you already use. Vaultia operates no server for it, and it sends no analytics, telemetry, or usage data to Vaultia. Because Vaultia collects no personal data, it shares none, retains none, and has none to delete.

## What happens to your content

Your prompts, files, and the documents the skills help you write are handled by your AI assistant (for example ChatGPT, Codex, Claude, or Cursor) under that provider's own privacy policy. Vaultia never receives them.

## Network requests

Some skills ask your assistant to download public files from the GitHub repository `vaultia-app/vaultia-templates`:

- `product-spec` reads document templates from `raw.githubusercontent.com` when it creates a first draft or exports one. If they cannot be downloaded, it uses the copy bundled in the skill.
- `ui-ux-design` downloads its UI kit from `codeload.github.com`, only after you agree to install the kit. The archive is pinned to one commit, and its SHA-256 is checked before use.

These requests send no content of yours; GitHub handles them under the [GitHub Privacy Statement](https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement).

When you agree to install the UI kit, your project's package manager downloads the kit's open-source dependencies from the package registry your project uses (by default the npm registry). The npm package `@vaultia/skills` is also downloaded from the npm registry. Both happen under [npm's privacy policy](https://docs.npmjs.com/policies/privacy) or your registry's own policy.

No skill installs other software. When `agent-tools` recommends an agent tool, you decide whether to install it.

## Data the skills ask for

The skills never ask for passwords, API keys, payment card data, health data, or government ID numbers. If you paste any of these into a conversation, they go to your assistant provider, not to Vaultia.

## Children

Vaultia Skills is a tool for software teams and is not directed at children under 13.

## Changes

Changes to this policy are published in this file, and its history is public in this repository.

## Contact

Open an issue at <https://github.com/vaultia-app/vaultia-skills/issues>.
