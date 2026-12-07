# Proposing New Rules

For a repository with no `AGENTS.md`, or with only a few lines of rules. The goal is a first `AGENTS.md` that is short and fully true, not complete. Rules get added later, when agents show a real need.

This file builds the proposal only. Nothing is written until the user picks items; then `apply-changes.md` takes over.

## 1. Gather facts from the code

Collect each fact with its source, so the proposal can cite it.

| Fact | Where to look |
|---|---|
| What the project is | `README*`, package metadata (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`) |
| Build, test, lint commands | Scripts in package files, `Makefile`, `justfile`, CI workflows |
| One check entry point | A script or target that runs everything; if none exists, propose one as a separate item |
| Folder and layer boundaries | Top-level folders, workspace config, import patterns between layers |
| Single places of declaration | Theme or token files, i18n folders, config modules, ID or enum files |
| Secrets | `.env*` files, `.gitignore` entries, secret managers named in config. Record locations, never values. |
| Actions that need approval | Release workflows, deploy scripts, migrations, anything triggered by a tag or push |
| Tools in use | `.cursor/`, `.github/`, `.claude/`, editor configs; this decides which pointers to propose |
| Agent tools | `mcp_servers` in the audit script output; the repository signals in `tool-recommendations.md` |

Skip anything a formatter, linter, or test already enforces. Skip anything obvious from reading the code (see "Where new information goes" in `standard.md`).

Facts the code cannot show go into the proposal as questions, not guesses:
- the language to answer the user in;
- actions that need approval beyond those the repository makes visible.

## 2. Draft

- Use the five-section skeleton in `standard.md`.
- Stay well under the `AGENTS.md` limit. A first version of 20 to 40 lines is normal.
- List under "Read before working" only topic files that exist. Do not propose empty topic files.
- Give each line its source, so the user can check it. Mark the lines you inferred rather than read:

```markdown
- `pnpm check` runs lint and tests. Done means it exits 0.   ← package.json "check" script
- Ask before running `pnpm db:migrate`.                       ← inferred: migrations run against the shared dev database
```

## 3. Proposal format

```markdown
Mode: Create · Scope: <files read, line counts> · Language: <language>

1. AGENTS.md (new, <n> lines)
   <the draft, with a source note on each line>

2. Pointers (new): <one line per tool file, for example "CLAUDE.md: @AGENTS.md">

3. <optional item, such as a check script, deny rules, or an agent tool from `tool-recommendations.md`>
   Evidence: <file:line or command>
   Options: (a) … [recommended] · (b) skip

Questions: <facts the code cannot show>

Choose items to apply (for example "1, 2", "all recommended"), or "none".
```

Number the optional items separately, so the user can take the draft without them. End the turn after the proposal.
