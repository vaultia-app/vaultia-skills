# Install on Cursor

**English** · [Tiếng Việt](../vi-VN/install-cursor.md)

Vaultia Skills is not listed in the Cursor Marketplace yet. Install it as a local plugin, or have a team admin add this repository as a team marketplace.

## Local plugin (any plan)

Copy the plugin folder into `~/.cursor/plugins/local/`:

```bash
git clone --depth 1 https://github.com/vaultia-app/vaultia-skills.git
mkdir -p ~/.cursor/plugins/local
cp -R vaultia-skills/plugins/cursor/vaultia-skills ~/.cursor/plugins/local/
```

Then run **Developer: Reload Window** or restart Cursor.

* **One skill only:** Copy `plugins/cursor/<skill>` instead, for example `plugins/cursor/product-spec`.
* **From a release:** Download `vaultia-plugin.zip` from the [latest release](https://github.com/vaultia-app/vaultia-skills/releases/latest) (1.1.5 or later) and unzip it into `~/.cursor/plugins/local/vaultia-skills/`.
* **Update:** Pull the repository, copy the folder again, and reload the window.

## Team marketplace (Teams and Enterprise)

A team admin can add `https://github.com/vaultia-app/vaultia-skills` as a team marketplace in the Cursor dashboard. Cursor reads the plugin list from `.cursor-plugin/marketplace.json`. Members then install `vaultia-skills`, or a single skill, from that marketplace.

## Skills without a plugin

To copy only the skills into `.cursor/skills/`, see [Install with npm](install-npm.md).
