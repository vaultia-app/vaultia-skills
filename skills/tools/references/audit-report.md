# Audit Report

Write the report in the language chosen in the workflow, keeping file paths, commands, and quoted rule text unchanged. Number findings once across all groups, so the user can answer "1, 3, 4b". Create and Add a rule proposals use the formats in `create-rules.md` and `add-rule.md`.

## Audit report

```markdown
Scope: <files read, with line counts> · <total lines> lines · Proposed language: <language>

## Proposed structure
<target tree: AGENTS.md, topic files with their globs, repository skills, working-notes folders>

## Structure
1. <file:line> — <short quote>
   Evidence: <file:line, or the command you ran and its result>
   Why: <one sentence>
   Options: (a) <option> [recommended] · (b) <option>
   Planned change: <the exact wording to write, or the target file for a move>

## Stale
...

## Missing
...

## Conflict
...

## Redundant
...

## Writing
...

## Protection
...

## Agent tools
<optional recommendations from `tool-recommendations.md`, each with its repository signal as evidence>

Choose items to apply (for example "1, 3, 4b", "all recommended"), or "none".
```

Rules for the report:

- Every group appears. An empty group says "None."
- **Evidence:** cite something you checked: a file and line, a search, or a command and its output. "Seems outdated" is not evidence.
- **Options:** give two only when there is a real choice. Mark exactly one as recommended.
- **Planned change:** the exact text you will write, so the user approves words, not intentions.
- Group several instances of one problem into one item when they share a fix (for example "4 stale paths in `AGENTS.md`").
- The proposed structure shows only files that exist or will be created. Mark new ones with `(new)`.

Example item:

```markdown
5. AGENTS.md:14 — "Run `npm run lint` before committing."
   Evidence: package.json has no `lint` script; `pnpm-lock.yaml` exists and `npm` is not used elsewhere.
   Why: an agent following this rule runs a command that fails.
   Options: (a) "Run `pnpm check` before reporting done." [recommended] · (b) Delete the line and add a `lint` script.
   Planned change: replace line 14 with option (a).
```

## Summary after applying (every mode)

```markdown
## Applied
- 1 → CLAUDE.md: now only `@AGENTS.md`
- 4b → moved "Release steps" from AGENTS.md:30-48 to .claude/skills/release/SKILL.md

## Skipped
- 6 → <reason, for example "symlinks unavailable; asked the user">

## Checks
- AGENTS.md: <before> → <after> lines
- Longest rule file: <file>, <n> lines
- Broken links or paths: <count>, from a rerun of the audit script
- <repository check command>: <result>

Nothing is committed.
```
