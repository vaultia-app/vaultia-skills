# Rule Locations by Tool

The one place in this skill that names tool-specific files, fields, and mechanisms. Everything else says "the tool's entry file", "the tool's scoped-rule mechanism", or "a deny rule or hook".

Tools change these conventions often. When a tool's current documentation disagrees with this table, follow the documentation and tell the user.

## Where each tool reads rules

| Tool | Entry file | How it reaches `AGENTS.md` | Scoped rules (tier 2) | Protection |
|---|---|---|---|---|
| Any `AGENTS.md`-aware tool (Codex, Cursor, GitHub Copilot coding agent, and others) | `AGENTS.md` at the root; nested `AGENTS.md` apply to their folder | Native | Nested `AGENTS.md` in the folder it governs | — |
| Claude Code | `CLAUDE.md` (root and nested), `CLAUDE.local.md` | `CLAUDE.md` contains only `@AGENTS.md` | `.claude/rules/<topic>.md` with `paths:` frontmatter; symlink to `docs/rules/<topic>.md` | `.claude/settings.json`: `permissions.deny`, `hooks` |
| Cursor | `.cursor/rules/*.mdc`; legacy `.cursorrules` | Reads `AGENTS.md` natively; remove `.cursorrules` copies | `.cursor/rules/<topic>.mdc` with `globs:` | — |
| GitHub Copilot | `.github/copilot-instructions.md` | One line pointing to `AGENTS.md` | `.github/instructions/<topic>.instructions.md` with `applyTo:` | — |
| Gemini CLI | `GEMINI.md` | Set `contextFileName` to `AGENTS.md` in its settings, or a one-line pointer | Nested context files | — |
| Windsurf | `.windsurfrules`, `.windsurf/rules/` | One line pointing to `AGENTS.md` | Rule files with glob activation | — |

## Repository skills

| Tool | Location | User-invoked only |
|---|---|---|
| Claude Code | `.claude/skills/<name>/SKILL.md` | `disable-model-invocation: true` |
| Codex | `.agents/skills/<name>/SKILL.md` | — |

## Where agent tools are configured

Repository-level MCP server configuration. `scripts/audit_rules.py` lists the server names it finds, never their settings, and lists under `mcp_configs_unreadable` the files it could not scan safely: ask the user which servers those configure. Do not open these files yourself: server settings can hold keys. Servers configured per user live outside the repository.

| Host | File | Servers under |
|---|---|---|
| Claude Code | `.mcp.json` | `mcpServers` |
| Cursor | `.cursor/mcp.json` | `mcpServers` |
| VS Code (GitHub Copilot) | `.vscode/mcp.json` | `servers` |
| Codex | `.codex/config.toml` | `[mcp_servers.<name>]` tables |

## Pointers, not copies

When a tool cannot read `AGENTS.md` directly, its entry file holds a pointer, never a copy:

```markdown
Follow the instructions in AGENTS.md at the repository root.
```

For scoped rules, prefer a relative symlink to the topic file, so there is one source:

```bash
ln -s ../../docs/rules/database.md .claude/rules/database.md
```

If symlinks are unavailable (some Windows setups, some sync tools), ask the user. The fallbacks are a pointer file per topic, or enabling symlinks (`git config core.symlinks true`). Never fall back to copying the content.

## Protection for irreversible actions

Claude Code example, in `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)", "Bash(git push --force:*)"]
  }
}
```

`./` anchors a pattern at the repository root; a pattern without a slash, such as `.env`, matches at any depth. Add the rules with `scripts/settings_permissions.py` (see `apply-changes.md`).

Use a hook when the check needs logic, for example blocking a command that drops a database. For tools without deny rules or hooks, rely on the rule and say in the report that the action is not blocked.
