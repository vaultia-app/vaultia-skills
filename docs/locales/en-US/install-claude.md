# Install on Claude

**English** · [Tiếng Việt](../vi-VN/install-claude.md)

## Claude Web (`claude.ai`) & Claude Desktop

1. Download `vaultia-plugin.zip` from the [latest release](https://github.com/vaultia-app/vaultia-skills/releases/latest).
2. Open **claude.ai** (or Claude Desktop), go to **Plugins → Upload**, and select `vaultia-plugin.zip`.

To update later, remove the old plugin and upload the new zip.

## Claude Code

```bash
claude plugin marketplace add vaultia-app/vaultia-skills
claude plugin install vaultia-skills@vaultia-skills
```

Inside an active session, `/plugin marketplace add …` and `/plugin install …` work the same way. Skills are namespaced by plugin (for example, `/vaultia-skills:product-requirements`).

* **Update:** Run `claude plugin marketplace update vaultia-skills`, then start a new session.
* **Team setup:** Preconfigure the marketplace in your project's `.claude/settings.json`:
  ```json
  {
    "extraKnownMarketplaces": {
      "vaultia-skills": { "source": { "source": "github", "repo": "vaultia-app/vaultia-skills" } }
    },
    "enabledPlugins": { "vaultia-skills@vaultia-skills": true }
  }
  ```
