# Install with npm (Claude Code, Codex, Cursor)

**English** · [Tiếng Việt](../vi-VN/install-npm.md)

The [`@vaultia/skills`](https://www.npmjs.com/package/@vaultia/skills) package copies the skills straight into your agent's skill folder, with no plugin or marketplace. It needs Node.js 20 or later.

```bash
npx @vaultia/skills install
```

This installs every skill for Claude Code in the current project. Start a new agent session to load them. Skills installed this way have no plugin prefix: call them as `/product-spec`, not `/vaultia-skills:product-spec`.

## Choose skills, agents, and scope

```bash
npx @vaultia/skills list                                    # skills in the package
npx @vaultia/skills install product-spec system-design      # only these skills
npx @vaultia/skills install --agent claude,codex,cursor     # or --agent all
npx @vaultia/skills install --global                        # for every project
npx @vaultia/skills install --dry-run                       # show changes, write nothing
```

| `--agent` | Project folder | With `--global` |
|---|---|---|
| `claude` (default) | `.claude/skills/` | `~/.claude/skills/` |
| `codex` | `.agents/skills/` | `~/.agents/skills/` |
| `cursor` | `.cursor/skills/` | `~/.cursor/skills/` |

Commit the project folder to share the skills with your team.

## Update

```bash
npx @vaultia/skills@latest install --force
```

An installed skill is skipped unless you pass `--force`. `--force` replaces the whole skill folder, so any local edits to it are lost.

Run `npx @vaultia/skills --help` for every option.
