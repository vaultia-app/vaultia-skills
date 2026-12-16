# Finding Categories

Sort every finding into exactly one category. When a finding fits two, use the first that applies in this order.

The `check` names come from `scripts/audit_rules.py`. Script findings are evidence to verify, not verdicts:
- a `missing-path` may be a path relative to a subproject;
- a `hint-*` may be legitimate content, such as a version in a lockfile rule.

## 1. Structure

The tiers in `standard.md` are missing, misused, or duplicated across tools.

- `AGENTS.md` missing or over the limit (`agents-md-missing`, `agents-md-too-long`).
- A tool's entry file copies rules instead of pointing (`claude-md-not-pointer`, a `.cursorrules` with real content).
- Topic content sitting in `AGENTS.md`, or always-true content buried in a topic file.
- A multi-step procedure written as rules instead of a skill.
- Broken symlinks (`broken-symlink`), and symlinks whose target is outside the repository or usually holds credentials (`symlink-not-read`): their target is not read, so ask the user what it is.

Example: `CLAUDE.md:3` repeats the build commands from `AGENTS.md:12`. Fix: `CLAUDE.md` becomes `@AGENTS.md` only.

## 2. Stale

The rule says something false about the current code.

- Paths, functions, commands, or scripts that no longer exist (`missing-path`, `broken-link`).
- Globs that match nothing (`glob-matches-nothing`).
- Commands that fail when run, or that the build files do not define.
- Agent tools that are neither in `mcp_servers` nor confirmed by the user. Ask first: a server configured per user, or in a file under `mcp_configs_unreadable`, is invisible to the script.

Evidence: the file or command you checked, for example "`package.json` has no `lint` script".

## 3. Missing

Something every agent needs that no rule states. Check the essentials only:

- the build or test command and a checkable definition of done;
- a test or check command that prints full logs even when everything passes. Propose a quiet reporter that prints details only for failures, with the full log written to a file: long output fills the agent's context, and cutting it with a compression tool makes agents rerun tests.
- folder and layer boundaries visible in the code;
- the single place where config, strings, colors, or IDs are declared;
- secrets handling;
- actions that need approval.

Do not invent rules for problems you have no evidence of (see "Where new information goes" in `standard.md`).

## 4. Conflict

Two places disagree, or the same fact lives in two places (`duplicate-line`).

- `AGENTS.md` says `npm test`, `CONTRIBUTING.md` says `pnpm test`.
- The same paragraph appears in `AGENTS.md` and `.github/copilot-instructions.md`.

Fix: keep the fact in the place the standard assigns; replace the other with a link or delete it.

The script's `duplicate-line` only catches lines copied word for word. Most conflicts are paraphrases, so compare by meaning:
- every command list (build, test, check);
- every "when you add X, also update Y" list;
- every rule repeated in `README*`, `CONTRIBUTING*`, and the files with kind `linked` in the script output.

## 5. Redundant

Content that should not be a rule:

- already enforced by a formatter, linter, compiler flag, test, or check script;
- obvious from reading the code;
- history, dates, experiment results, or unfinished work. Move it to `docs/research/` or `docs/tasks/`; do not delete it.

## 6. Writing

Breaks the writing rules in `standard.md`:

- meta sentences;
- copied code, constant lists, or file lists;
- version numbers and dates (`hint-date`, `hint-version-number`);
- status markers (`hint-status-marker`);
- uncheckable wording ("clean", "good", "properly");
- one concept named two ways;
- emoji or heavy bold;
- tables where bullets would do;
- files over the limit (`file-too-long`).

## 7. Protection

An irreversible mistake that only a rule guards against:

- a file or folder that usually holds credentials with no deny rule (`sensitive-path-no-deny-rule`, from `sensitive_paths`; the script never opens them);
- destructive commands (force push, dropping a database, deleting data) with no deny rule or hook.

Read the `protection` block of the script output for existing deny rules and hooks. For a settings file under `protection.unreadable`, ask the user what it denies.
