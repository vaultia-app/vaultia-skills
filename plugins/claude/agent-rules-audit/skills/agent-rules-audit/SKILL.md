---
name: agent-rules-audit
description: Audit and restructure the rules and instructions a repository gives AI coding agents — AGENTS.md, CLAUDE.md, .cursor/rules, .github/copilot-instructions.md, topic rule files, repository skills, and permission settings — against a standard for loading tiers, AGENTS.md structure, placement, and writing. Finds stale paths and commands, missing essentials, conflicts, duplicates across tools, redundant or historical content, and unprotected irreversible actions; reports with evidence and options, then applies only the items the user picks. Use when the user asks to review, audit, clean up, standardize, shorten, or reorganize AGENTS.md, CLAUDE.md, Cursor or Copilot rules, or agent instructions, or asks why agents ignore the project rules. Not for reviewing application code (use a code review tool) or for writing product or architecture documents (use product-requirements or architecture-requirements).
compatibility: Needs read access to the repository files to audit them, and write access to apply fixes. In chat-only hosts, it reviews rule files the user pastes.
---

# Agent Rules Audit

Review every rule and instruction a repository gives AI agents, measure it against `references/standard.md`, and bring it to that standard, in two phases.
- Phase 1 reads and reports.
- Phase 2 changes only what the user picks.

Rules that are short, true, and in one place get followed. Long, stale, or duplicated rules get ignored or followed wrongly.

## First reply

- A request to audit or clean up agent rules starts **Phase 1**. Say so in one line, then begin the inventory.
- Phase 1 is read-only. Do not edit, move, create, or delete any file, and do not commit. The user has not chosen anything yet.
- Phase 1 ends with the report and stops. Do not ask "shall I apply these?" and then apply them in the same turn.

## When to use

- Auditing or standardizing `AGENTS.md`, `CLAUDE.md`, and other tools' rule files.
- Rules that agents keep ignoring, files that grew too long, or tools that each got their own copy of the rules.
- Setting up topic rule files, repository skills, or deny rules for a repository that has only one big rules file.

If the user asks to review application code, this is the wrong skill: say so.

## Workflow

### Phase 1: audit and propose

1. **Inventory.** Run `scripts/audit_rules.py` on the repository root.
   - It lists every agent-facing file with line counts.
   - It checks paths, links, symlinks, globs, sizes, duplicates, and secret-like values.
   - It reports existing deny rules and hooks.

   If it cannot run, inventory by hand: use the locations in `references/rule-locations.md`, plus `README*`, `CONTRIBUTING*`, `docs/`, and prescriptive header comments in code.
2. **Read everything in the inventory**, including `.claude/settings*.json`, any repository skills, and the docs the root rule files link to (kind `linked`).
3. **Verify against the code.** Find the real build, test, and lint commands in the build files (`package.json`, `Makefile`, `pyproject.toml`, CI workflows). Also find:
   - the folder and layer layout;
   - where config, strings, colors, and IDs are declared;
   - where secrets live.

   Check every path, function, and command a rule names. Run the repository's read-only check, lint, or test command if it has one.
4. **Choose the language.** Use the language the repository's docs are written in. If the docs mix languages, propose one and ask, as part of the report.
5. **Classify findings.** Read `references/standard.md` and `references/finding-categories.md`, and sort each finding into one category with evidence.
6. **Report and stop.** Write the report exactly as in `references/audit-report.md`, then end the turn.

### Phase 2: apply the chosen items

7. **Confirm the selection.** Restate the item numbers and options the user chose. If an answer is ambiguous, ask before editing.
8. **Apply.** Follow `references/apply-changes.md`. For tool-specific wiring (symlinks, pointers, deny rules), use `references/rule-locations.md`.
9. **Verify.** Rerun `scripts/audit_rules.py` and the repository's own checks.
10. **Summarize** with the Phase 2 template in `references/audit-report.md`. Leave everything uncommitted.

## Outputs

- Phase 1: an audit report with evidence, options, and the exact planned wording for each finding.
- Phase 2, depending on the chosen items:
  - an edited `AGENTS.md`;
  - topic rule files and their tool wiring;
  - repository skills;
  - a rules README (`docs/rules/README.md` by default);
  - deny rules or hooks;
  - a summary of what changed.

## Guardrails

- **Phase 1 changes nothing.** The user decides what to change. A report they have not read yet is not approval.
- **Apply only the chosen items and options.** Changes outside the selection turn a reviewable change into a surprise.
- **Never delete what the report did not list.** History and unfinished work move to working-notes folders; they are not deleted.
- **Never read, print, or change secret values.** Report the location only. A secret that appears in a rule file should be rotated, not just removed.
- **Never commit, push, or stage** until the user asks.
- **Evidence or nothing.** Every finding cites a file and line or a command result. Propose a new rule only when the code or the user shows a real, repeated problem.
- **Keep the repository's conventions.** If it already has a home for topic rules or notes, map it to the standard instead of moving files to the default paths.
- **Pointers, not copies.** Connect each tool to `AGENTS.md` by pointer or symlink, so there is one source.

## References

| File | Read when |
|---|---|
| `references/standard.md` | Classifying findings (Phase 1) and writing any rule (Phase 2) |
| `references/finding-categories.md` | Classifying findings |
| `references/rule-locations.md` | Inventorying by hand, and wiring tools, skills, symlinks, or deny rules |
| `references/audit-report.md` | Writing the Phase 1 report or the Phase 2 summary |
| `references/apply-changes.md` | Phase 2 only |
| `scripts/audit_rules.py` | Phase 1 step 1 and Phase 2 verification |
