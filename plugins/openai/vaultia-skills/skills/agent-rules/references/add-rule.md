# Proposing a Rule

For a request to add, change, or remove one rule, such as "agents keep using npm, make them use pnpm". One request, one small proposal. If the request reveals wider problems, mention them and offer an audit instead of fixing them here.

This file builds the proposal only. Nothing is written until the user picks an option; then `apply-changes.md` takes over.

## 1. Should it be a rule?

Go through "Where new information goes" in `standard.md` and stop at the first match.

- **A tool can enforce it:** make the tool change the recommended option, and say why. A lint rule or a check script never gets ignored.
  - Example: "always format with Prettier" becomes a format check in CI.
- **The code already shows it:** recommend writing nothing, and say what in the code shows it.
- **It prevents an irreversible mistake:** propose the rule and, as a second item, a deny rule or hook.

Always offer the written rule as an option too, so the user can choose it after hearing the alternative.

## 2. Find its place

| The rule applies to | Place |
|---|---|
| Most work in the repository | One line in the matching `AGENTS.md` section |
| One code area or one kind of task | The topic file that owns it; propose a new one only if none exists, plus its line in "Read before working" |
| A multi-step procedure | A repository skill, not a rule |
| Using an agent tool, such as CodeGraph or Context7 | The "Agent tools" section of `AGENTS.md`, as `tool-recommendations.md` describes |

## 3. Check it against existing rules

Search every rule file in the inventory, including the files listed as `linked`, for the same subject.

- **Same rule exists:** propose no new line. Strengthen the existing line if it is vague.
- **A rule says the opposite:** the proposal replaces it. Show both lines.
- **A related rule exists:** propose merging them into one line if they are one idea.

Check every path, command, and name the new rule mentions.

## 4. Proposal format

```markdown
Mode: Add a rule

1. Use pnpm for every package command.
   Evidence: pnpm-lock.yaml exists; AGENTS.md:14 says "Install dependencies with npm install."
   Options: (a) Add `"preinstall": "npx only-allow pnpm"` to package.json scripts so installs with npm or yarn fail, and delete line 14. [recommended]
            (b) Rule in AGENTS.md "Hard rules": "- Use `pnpm`; never `npm` or `yarn`: the lockfile is `pnpm-lock.yaml`." It replaces line 14.
2. `.cursorrules` line 3 repeats the old npm rule.
   Options: (a) Replace the file with a pointer to AGENTS.md [recommended] · (b) Leave it.

Choose items to apply (for example "1a, 2a"), or "none".
```

End the turn after the proposal.
