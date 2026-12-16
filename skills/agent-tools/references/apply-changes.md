# Applying Changes

The Apply step of every mode, after the user has picked items from the proposal. Apply the chosen items and options, nothing else.

## Editing

- Write exactly the "Planned change" text the user approved. If a change turns out different from what was planned, stop and show the new wording before writing it.
- **Moving content keeps its meaning.** Copy the text to the target, then remove it from the source. Leave a one-line link in the old place only if readers still arrive there.
- **Never delete content the report did not list.** History and unfinished work move to `docs/research/` or `docs/tasks/`; they are not deleted.
- **Never touch secret values,** even to redact them in place. Report the location and recommend rotating the secret.
- Follow the writing rules in `standard.md` for every line you write.

## When adding a topic file

1. Create the file in the repository's topic folder (default `docs/rules/<topic>.md`), with only the glob frontmatter.
2. Connect it to each tool the repository uses, as `rule-locations.md` describes. Prefer a relative symlink, and check that the link resolves.
3. Add one line to "Read before working" in `AGENTS.md`, saying when to read the file.

## The rules README

Create or update `docs/rules/README.md` (or the repository's equivalent) with a short version of `standard.md`, illustrated with examples from this repository. If it exists, merge; do not replace.

## Protection changes

Add deny rules or hooks only for items the user chose. Never open a settings file to edit it: it can hold keys.

- **Claude Code deny rules:** run `scripts/settings_permissions.py <repo-root> --file .claude/settings.json --deny '<rule>'`, once per file, with a `--deny` per approved rule. It adds only the missing rules and keeps every other setting as it was. In the summary, name the file and the rules added; never show the file.
- **If the script refuses** (the file is a symlink, cannot be scanned, or is outside the repository), change nothing. Give the user the rules to add by hand.
- **Hooks, and tools without this script:** write the block you propose, with only the approved values, and ask the user to add it to their settings file.

## Verify

1. Rerun `scripts/audit_rules.py` on the repository.
   - No new `broken-link`, `missing-path`, or `broken-symlink` findings.
   - `AGENTS.md` within its limit.
   - No rule file over its limit.
2. Run the repository's own check, lint, or test command if it has one, and report the result.
3. Fix only problems your changes caused. Report other problems as new findings; do not fix them.

Then write the summary from `audit-report.md`. Do not commit, push, or stage files until the user asks.
