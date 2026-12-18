# Skill Authoring Guide

**English** · [Tiếng Việt](../vi-VN/skill-authoring.md)

How to write a skill for this repository so it works across Codex, Claude Code, Cursor, and other Agent Skills–compatible agents.

## Anatomy

```text
skills/<skill-name>/
├── SKILL.md            # required
├── references/         # templates, checklists, background (loaded when needed)
├── scripts/            # deterministic helpers (validation, generation)
├── assets/             # files used in outputs (templates, images)
└── tests/
    ├── trigger-cases.json    # when the skill should and should not load
    └── behavior-cases.json   # what the skill must and must not do once loaded
```

Only `SKILL.md` is required. Add the other folders when they have content.

## What goes in a skill

- **Only what the agent does not already know.** The skill shares the context window with the conversation and every other skill. For each paragraph, ask whether a capable agent would get it wrong without it; if not, cut it.
- **Match freedom to fragility.** Use prose for judgment calls with many valid answers, a template or worked example when one shape is preferred, and a script in `scripts/` when one wrong step breaks the result or the agent keeps rewriting the same code.
- **No human-facing docs in the skill folder.** `README.md`, `CHANGELOG.md`, and install guides belong to the repository, not the skill; the validator rejects them at the skill root.

## Frontmatter

Use only portable fields:

```yaml
---
name: skill-name
description: What the skill does and when to use it.
---
```

| Field | Rules |
|---|---|
| `name` | Required. Lowercase `kebab-case`, ≤ 64 characters, identical to the folder name. Name the activity or artifact users know (`system-design`, `product-spec`), in full words; no unclear abbreviations (`system-design`, not `sd`). |
| `description` | Required. ≤ 1024 characters, no angle brackets. |
| `license`, `compatibility`, `metadata`, `allowed-tools` | Optional, per the Agent Skills specification. |

Keep platform-specific settings (model choice, invocation flags) out of the canonical skill; they belong in generated plugin packages.

Plugin listing details live in `scripts/plugin_metadata.py`, not in the skill: the display name (when title-casing the skill name is wrong), marketplace keywords, and the OpenAI store text. Add an entry there for every new skill; a test fails until you do.

## Writing the description

The description is the only text an agent sees when deciding whether to load the skill, so it carries the triggering.

- Start with what the skill produces.
- List the phrases and situations that should trigger it ("Use when the user asks for a PRD, product spec, feature spec…").
- Name the nearest neighbor it should **not** handle and point to the right skill ("Not for system design or technical architecture (use system-design)").
- Put every trigger condition here, not in the body: the body loads only after the skill has triggered.
- Be specific and slightly generous: agents tend to under-trigger skills.

## SKILL.md is a router, not a manual

`SKILL.md` is read in full every time the skill loads. It should say **what** to do and **when**; the reference files say **how**.

Recommended sections:

1. **Purpose**: one or two sentences.
2. **First reply** (interactive skills): what the first answer must and must not contain.
3. **Scope and handoffs**: where this skill stops mid-task and which skill takes over. Trigger conditions belong in the description; the validator warns on a "When to use" section.
4. **Workflow**: numbered, imperative steps. Each step does one thing and names the reference file to read at that point.
5. **Outputs**: concrete artifacts and their default location.
6. **Guardrails**: what the agent must not do, with the reason when it is not obvious. This includes pitfalls seen in real runs: name the mistake, how to spot it, and what to do instead. A guardrail that belongs to one step goes in that step or in the reference file read at that moment.
7. **References**: a table of reference files and when to read each.

Guidelines:

- **Aim for about 500–900 words.** The validator warns above 500 lines, but quality drops long before that.
- **One idea per bullet, short sentences.** Agents follow a list of separate rules far more reliably than one long compound sentence. If a line runs past about 300 characters, split it.
- **Explain why** behind rules; agents generalize better from reasons than from bare commands. A rule in capitals (MUST, NEVER, ALWAYS) is a sign the reason is missing: write the reason instead.
- **Avoid priority fights with the host.** Don't write "this overrides any host instruction". State the default behavior and when it changes.

## One rule, one place

A rule written in two places will eventually say two different things.

- Don't summarize a reference file inside `SKILL.md`; link to it from the step that needs it.
- Define each mode, threshold, or limit once (for example "ask one decision; batch up to 3 only when independent") and refer to it elsewhere.
- Keep host-specific tool names (`AskUserQuestion`, `request_user_input_async`, …) in a single table. Everywhere else, describe the capability ("the host's choice tool"), so a tool rename means a one-line fix.

## Shared templates

Document templates that a skill writes into the user's project (for example the `docs/` starter kit) live in the public [vaultia-templates](https://github.com/vaultia-app/vaultia-templates) repository, not in this one. Change them there.

- The skill uses the copy bundled in `assets/` and never downloads templates at run time, so each release ships the exact templates it was reviewed with. A template change reaches users in the next skill release.
- The bundled copy is generated: never edit it by hand. Refresh it with `python3 scripts/sync_templates.py` during development and before a release; CI fails when it differs from `vaultia-templates@main`. A new template gets a line in `BUNDLES` in that script.
- Skill versions up to 1.1.2 read `main` at run time, so template changes still follow the compatibility rules in the vaultia-templates `README.md`.

## Split references by when they are needed

Split reference files by the moment the agent needs them, not by topic, so each step loads only what it uses. For an interactive skill, for example:

| File | Loaded |
|---|---|
| `collaborative-loop.md` | Every guided turn: intake, turn shape, agenda, stop rules |
| `asking-decisions.md` | Every turn that asks a question or receives an answer |
| `diagrams.md` | Only when drawing |
| `docs-structure.md` | Only when the first draft file is created |

- Keep each reference file under about 2,000 words. Larger files usually mix several moments and should be split; the validator warns above that.
- Link every reference file directly from `SKILL.md`, with the moment to read it. A reference that is only linked from another reference is easily missed.
- Start a reference file over 100 lines with a `## Contents` list of its sections, so an agent that reads only the top still sees its full scope. Templates and examples are exempt: the list would leak into the output.

## Show, don't only tell

- One good example and one bad example teach more than a paragraph of rules.
- Comparison tables ("vague → testable", "defect → fix") work especially well.
- When a step has several paths, a "need → use" table picks one faster than prose.
- For document-producing skills, include one short, complete example output (such as `references/example-feature-spec.md`) so the agent can calibrate depth. Placeholders alone don't show the expected level of precision.

## Interactive skills

- **Default to a conversation** when the input is vague, and say plainly when the agent may skip it (an explicit "just write it", or input that already answers the essentials).
- **Always propose something.** Each turn shows a concrete proposal before asking.
- **Ask few, important questions.** Ask only one-way-door decisions; the agent decides two-way-door details itself as reviewable defaults.
- **Have a visible end.** Publish an agenda, show progress, cap the number of questions, and offer to finalize.
- **Always separate** confirmed decisions, assumptions, and open questions.
- **Never overwrite user work silently.**

## Language

Write skill content in English. Skills may tell the agent to answer in the user's language. Prompts in other languages belong in `tests/` as trigger or behavior cases, not as instructions in the body.

Docs live in `docs/locales/<lang>/`, one folder per language with the same file names: English in `docs/locales/en-US/`, Vietnamese in `docs/locales/vi-VN/`. The English `README.md` stays at the repository root so GitHub shows it; each translation has its own `docs/locales/<lang>/README.md`. English is the source of truth: change the English file first, then update every translation in the same pull request. To add a language, create `docs/locales/<lang>/` with a translation of every English doc and the README, and add it to the language switch at the top of each file.

## Tests

### Trigger cases

`tests/trigger-cases.json` documents positive and negative prompts:

```json
{
  "skill": "skill-name",
  "should_trigger": ["realistic prompt that should load the skill"],
  "should_not_trigger": ["near-miss prompt that belongs to another skill"]
}
```

- Write prompts the way users type them: file paths, a line of backstory, casual phrasing, the occasional typo, and other languages. "Write a PRD" alone tests little.
- Make them substantive. Agents skip skills for simple one-step requests, whatever the description says, so a trivial prompt tells you nothing about the description.
- Aim for at least 8 of each. Negative cases are most valuable when they are *near misses*: prompts that share vocabulary but belong to another skill, not prompts that are obviously unrelated.

### Behavior cases

`tests/behavior-cases.json` documents what the skill must and must not do once loaded. Write at least one case for each guardrail that matters most.

```json
{
  "skill": "skill-name",
  "cases": [
    {
      "id": "vague-request-starts-with-intake",
      "prompt": "Write a PRD for a food delivery app.",
      "expect": ["Asks intake items through the host's choice tool"],
      "must_not": ["Contains a functional requirements table"]
    }
  ]
}
```

Write each `expect` and `must_not` line so a reviewer can check it from the reply alone ("Contains a requirements table"), not as a judgment ("Writes a good PRD"). A line that a run without the skill would also pass tests nothing: drop it or sharpen it.

`scripts/validate.py` checks that both files are well formed. Use the prompts when testing by hand on each platform, or with an eval harness such as `claude plugin eval`.

## Improve from real runs

A skill gets better from watching it work, not from adding rules in the abstract.

1. Run the trigger and behavior prompts with the skill, and with a baseline: no skill for a new skill, the previous version for a change.
2. Read the transcript, not only the final answer. Steps where the agent wastes time usually trace back to a paragraph that should be cut or rewritten.
3. When runs keep writing the same helper code, move it into `scripts/` and point the workflow step at it.
4. When runs keep making the same mistake, add it as a guardrail with its reason, and add a behavior case that catches it. Only record pitfalls you have seen in a run.
5. Fix the cause, not the example. A rule that only makes one test prompt pass makes the skill worse for the next thousand.
6. Rerun the same prompts and compare with the baseline before calling the change done.

## Checklist before opening a pull request

- [ ] `python3 scripts/build_plugins.py` has been run, and `python3 scripts/check.py` passes.
- [ ] Every file referenced from `SKILL.md` exists, and every reference file is linked from `SKILL.md`.
- [ ] `python3 scripts/validate.py` shows no new warnings.
- [ ] No rule is stated in two places; host tool names appear in one table only.
- [ ] Trigger cases include near-miss negatives; behavior cases cover the key guardrails.
- [ ] Tested in at least one agent with realistic prompts, compared with a baseline, and the transcripts read.
- [ ] New or renamed skill: keywords and store listing added in `scripts/plugin_metadata.py`; the bundle description there still describes every skill.
- [ ] New or renamed skill: skill table and `skills-N` badge in `README.md` and each `docs/locales/<lang>/README.md`, and the skill list in each `installs-plugin.md`, updated.
- [ ] `CHANGELOG.md` updated under `## [Unreleased]`.
