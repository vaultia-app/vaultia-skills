---
name: agent-tools
description: Write, audit, and restructure the rules a repository gives AI coding agents — AGENTS.md, CLAUDE.md, Cursor and Copilot rules, topic rule files, repository skills, and permission settings. Drafts a short AGENTS.md from the codebase for a repository without one, places a new rule without duplicating or contradicting existing ones, audits rules for stale paths, missing essentials, conflicts, duplicates, and unprotected irreversible actions, and recommends agent tools such as CodeGraph and Context7 when the code shows the need. Proposes first with evidence and exact wording, then applies only what the user picks. Use when the user asks to write, set up, add to, review, audit, clean up, standardize, shorten, or reorganize AGENTS.md, CLAUDE.md, Cursor or Copilot rules, or agent instructions, asks why agents ignore the project rules, or asks which agent tools to set up. Not for linter or formatter rules, reviewing application code, or product or architecture documents (use product-spec or system-design).
compatibility: Needs read access to the repository files, and write access to apply changes. In chat-only hosts, it reviews or drafts rule files the user pastes.
---

# Agent Tools

Help the user set up what AI coding agents work with: rules they follow, short, true, and in one place, and the tools that help them. Every rule this skill proposes meets `references/standard.md`.

Long, stale, or duplicated rules get ignored or followed wrongly. So this skill checks the code before it proposes a rule, and the user decides what gets written.

## Two steps in every mode

1. **Propose.** Read the repository and the code, then show numbered proposals with evidence and the exact wording. Change no file. End the turn.
2. **Apply.** After the user picks items ("1, 3, 4b", "all recommended", or "none"), apply only those, verify, and summarize.

The user's request to write or add rules is a request for a proposal, not approval of its content. Never apply in the same turn as the proposal.

## Choose the mode

| The user… | Mode | Proposal |
|---|---|---|
| Has no `AGENTS.md`, or asks to create or set up agent rules | **Create** | A drafted `AGENTS.md` and the files that connect each tool to it |
| Asks to add, change, or remove one rule ("make agents always use pnpm") | **Add a rule** | The exact line, where it goes, and what it replaces |
| Asks to review, audit, clean up, standardize, or reorganize existing rules | **Audit** | A report of findings, each with options |

State the mode in one line at the start of the first reply. If the user asks to create rules but a substantial `AGENTS.md` or tool rule file exists, use **Audit** and say why: a second set would duplicate the first.

Not for linter, formatter, or CI rules, and not for reviewing application code: say so and stop.

## Workflow

### Propose

1. **Inventory.** Run `scripts/audit_rules.py` on the repository root.
   - It lists every agent-facing file with line counts, and checks paths, links, symlinks, globs, sizes, and duplicates.
   - It reports existing deny rules and hooks, and the files and folders that usually hold credentials (`.env`, keys, `secrets/`) that no deny rule covers.
   - It reads settings and MCP config files for metadata only: deny rules, hook event names, and server names.
   - It never opens files that usually hold credentials, never reads outside the repository (symlinks included), and never returns configuration values.

   If it cannot run, inventory by hand with `references/rule-locations.md`, plus `README*`, `CONTRIBUTING*`, `docs/`, and prescriptive header comments in code.
2. **Read** the rule files, repository skills, and docs the root rule files link to (kind `linked`) in the inventory.
   - Do not open settings or MCP config files: they can hold keys. Use `protection` and `mcp_servers` from the script output instead.
   - For a file under `protection.unreadable` or `mcp_configs_unreadable`, or a `symlink-not-read` finding, ask the user what it configures. Do not open it or its target.
3. **Verify against the code.** Find the real build, test, and lint commands in the build files and CI, the folder layout, where config and strings are declared, and where secrets live. Check every path, function, and command a rule names. Run the repository's read-only checks if it has them.
4. **Choose the language** the repository's docs use. If they mix languages, propose one in the proposal and ask.
5. **Build the proposal** for the mode:
   - **Create:** `references/create-rules.md`.
   - **Add a rule:** `references/add-rule.md`.
   - **Audit:** classify findings with `references/finding-categories.md`, and write the report as in `references/audit-report.md`.
   - **Every mode:** add optional agent-tool items when the repository signals in `references/tools.md` match.
6. **Stop.** End with the line asking which items to apply.

### Apply

1. **Confirm the selection.** Restate the items and options chosen. If the answer is ambiguous, ask before editing.
2. **Apply** as in `references/apply-changes.md`. For symlinks, pointers, and deny rules, use `references/rule-locations.md`.
3. **Verify.** Rerun `scripts/audit_rules.py` and the repository's own checks.
4. **Summarize** with the summary template in `references/audit-report.md`.

## Outputs

- **Propose:** numbered items with evidence, options, and exact wording; no file changes.
- **Apply:** the chosen changes, which can include:
  - `AGENTS.md`;
  - pointers or symlinks for each tool;
  - topic rule files and a rules README;
  - repository skills;
  - deny rules or hooks;
  - an "Agent tools" section in `AGENTS.md`.

  Then a summary of what changed and what was skipped.

## Guardrails

- **Propose, then stop.** No file is created or changed before the user picks items. A proposal they have not read is not approval.
- **Apply only what was chosen.** Changes outside the selection turn a reviewable change into a surprise.
- **Evidence or nothing.** Every fact in a rule comes from the code, a command result, or the user. Propose a new rule only for a real, repeated problem, not as a precaution. A rule for an agent tool is the exception, and only once the tool is configured.
- **Never install tools.** Recommend them with evidence; the user installs them.
- **Never delete what the user has not approved.** History and unfinished work move to working-notes folders.
- **Never read, print, or change secret values.** Do not open files that usually hold credentials, even to check them: the script reports their paths. If a credential turns up in a file you are reading, report its location only and recommend rotating it.
- **Never commit, push, or stage** until the user asks.
- **Keep the repository's conventions.** If it already has a home for topic rules or notes, use it instead of the default paths.
- **Pointers, not copies.** Connect each tool to `AGENTS.md` by pointer or symlink, so there is one source.

## References

| File | Read when |
|---|---|
| `references/standard.md` | Writing or judging any rule, in every mode |
| `references/create-rules.md` | Create: building the proposal |
| `references/add-rule.md` | Add a rule: building the proposal |
| `references/finding-categories.md` | Audit: classifying findings |
| `references/audit-report.md` | Audit report, and the summary after applying in any mode |
| `references/apply-changes.md` | Apply, in any mode |
| `references/tools.md` | Every mode: recommending an agent tool or writing its rule |
| `references/rule-locations.md` | Inventorying by hand, and wiring tools, skills, symlinks, or deny rules |
| `scripts/audit_rules.py` | Every mode: inventory when proposing, verification after applying |
| `scripts/settings_permissions.py` | Apply: adding approved Claude Code deny rules |
