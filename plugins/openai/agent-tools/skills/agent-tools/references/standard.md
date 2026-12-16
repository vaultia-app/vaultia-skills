# The Standard

The target every audit measures against and every fix moves toward. Thresholds are defined here and nowhere else; `scripts/audit_rules.py` uses the same numbers.

## Contents

- Limits
- Three loading tiers
- AGENTS.md skeleton
- Commands
- Hard rules
- Read before working
- Keeping docs correct
- Where new information goes
- Writing rules
- Repository skills
- The rules README
- Link check

## Limits

| Limit | Value |
|---|---|
| Root `AGENTS.md` | about 60 lines |
| Any other rule file | about 100 lines; split above that |
| Link depth | one level from `AGENTS.md` (no rule file that only links to another rule file) |

## Three loading tiers

1. **Always loaded:** the root `AGENTS.md`.
   - Every tool's own entry file points to it instead of copying it (see `rule-locations.md`). For Claude Code, `CLAUDE.md` holds only the line `@AGENTS.md`.
2. **Loaded by topic:** one file per topic, by default `docs/rules/<topic>.md`.
   - Its frontmatter holds only the globs of the code it governs (`paths:` for Claude Code).
   - Each tool reaches it through its own scoped-rule mechanism, by symlink or pointer, never by copy.
3. **Run on request:** multi-step procedures (build, release, deploy, migrate) are repository skills, for example `.claude/skills/<name>/SKILL.md`.

Not rules at all: history, experiment results, and unfinished work. They move to `docs/research/`, `docs/tasks/`, or `docs/handoff/`.

If the repository already has a convention for topic files or working notes, keep it and map it to these tiers instead of moving files to the default paths. Ask the user when the two conflict.

## AGENTS.md skeleton

Five sections, plus one optional section, in this order:

1. **What this is:** one to three sentences on the project, and the language to answer the user in.
2. **Commands:** the single build or test entry point, and a definition of done that can be checked from command output.
3. **Hard rules:**
   - folder and layer boundaries;
   - the single place where colors, strings, IDs, and config are declared;
   - secrets: never read, print, or commit them;
   - actions that need the user's approval first: commit, push, installing packages, deleting data.
4. **Agent tools** (only when tools are configured): one line per tool, as in `tools.md`.
5. **Read before working:** one line per topic file, saying when to read it.
6. **Keeping docs correct:**
   - one fact in one place;
   - a code change updates the rule it affects in the same change;
   - a link to `docs/rules/README.md` on how to write rules.

Example:

```markdown
# Agent instructions

Billing service for the Acme storefront (Go, PostgreSQL). Answer the user in English.

## Commands
- `make check` runs format, lint, and tests. Done means it exits 0.

## Hard rules
- Handlers in `internal/http/` call services, never the database: keeps transactions in one layer.
- Config keys are declared only in `internal/config/config.go`.
- Never read, print, or commit `.env` files or values from `secrets/`.
- Ask before committing, pushing, adding a dependency, or running a migration.

## Read before working
- `docs/rules/database.md`: before changing `migrations/` or `internal/store/`.
- `docs/rules/api.md`: before adding or changing an HTTP endpoint.

## Keeping docs correct
- One fact, one place. Update the rule in the same change as the code. How to write rules: `docs/rules/README.md`.
```

## Where new information goes

Check in this order and stop at the first match:

1. **A tool can enforce it** (formatter, linter, `-Werror`, a test, a check script)? Let the tool enforce it; write no rule.
2. **An agent sees it by reading the code?** Write nothing.
3. **True for most work?** One line in `AGENTS.md`.
4. **True only for one code area or one kind of task?** That topic file. Create a new file only when no file owns the topic.
5. **A multi-step procedure?** A repository skill.
6. **A mistake cannot be undone** (leaked secret, lost data)? Write the rule and also block it with a permission deny rule or a hook (see `rule-locations.md`).

Add a rule only when there is evidence that agents repeat a mistake, not as a precaution. The one exception is a rule for a configured agent tool: `tools.md`.

## Writing rules

- One rule per line, as an imperative that can be checked: name the real file, function, or command.
- Add a short reason after a colon when it is not obvious.
- Point to the code; never copy code, constant lists, or file lists into a rule. Copies drift.
- No version numbers, dates, or "done / not done" status. Write values that change as placeholders (`<version>`, `<id>`).
- One word per concept, used the same way in every file.
- No meta sentences ("This file explains…"), no emoji, little bold.
- Bullets by default; a table only when the reader looks things up along two dimensions.

| Weak | Strong |
|---|---|
| Write clean, maintainable code. | (delete: not checkable) |
| Colors are defined in our theme, which currently has primary #0055FF, secondary… | Declare colors only in `src/theme/tokens.ts`. |
| As of 2025-03 we migrated to pnpm 9.1. | Use `pnpm`; never `npm` or `yarn`: the lockfile is `pnpm-lock.yaml`. |
| This section describes how testing works. | Run `make test` before reporting a change as done. |

## Repository skills

For procedures written as skills inside the audited repository:

- The description lists the phrases users say to start it.
- A skill only the user should start sets the host's "user-invoked only" flag (see `rule-locations.md`).
- The body opens with "Commands and rules are in `<file>`; this skill only adds the procedure."
- Steps are numbered and end with a report template.
- The skill never commits on its own.

## The rules README

`docs/rules/README.md` records this standard for the repository: a short version, with examples taken from that repository. Rules point to it instead of restating it.

## Link check

If the repository has a check or build script, it should verify that every linked `.md` file exists. Propose adding that step when it is missing.
