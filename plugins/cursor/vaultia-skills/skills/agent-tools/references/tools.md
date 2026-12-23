# Recommending Agent Tools

Some tools let agents find code, check library APIs, or verify a UI with fewer tokens or fewer mistakes than reading files. This file says when to recommend one and how to write its rule. Where each host configures tools is in `rule-locations.md`.

## A recommendation is not a rule

- Recommend a tool only when a repository signal in the catalog shows the need. Cite the signal as evidence.
- Offer it as an optional item. The user installs the tool; this skill never installs it: installing needs approval, and a tool's configuration can hold keys.
- Write the tool's rule only when the tool is configured: listed under `mcp_servers` by `scripts/audit_rules.py`, or confirmed by the user. Servers configured per user are not in the repository, so ask before calling one missing.
- Point to the tool's official documentation. Never write an install command from memory: they change.
- Recommend only what the signals call for. Every MCP server adds its tool definitions to the agent's context, so an unused server costs tokens on every request.

## Catalog

Recommend a capability; the tools named are examples. Say which benefit the user gets: fewer tokens, or fewer mistakes.

| Capability | Example tools | Recommend when the repository has | Benefit |
|---|---|---|---|
| Code graph index | CodeGraph, codebase-memory-mcp | about 300 source files or more, or several packages in one repository | Fewer tokens: answers who calls what and what a change affects without reading many files |
| Library docs by version | Context7 | external dependencies in a package file (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`) | Fewer mistakes: APIs come from the installed version's docs, not from memory |
| Structural search and replace | ast-grep | repeated pattern-based refactors, or a code rule the existing linter cannot express | Fewer mistakes: changes match code shape, not text |
| Browser verification | Playwright | a web frontend (React, Vue, Svelte, Next.js, or similar) | Fewer mistakes: UI changes are seen before they are reported done |

Count source files outside vendored and build folders.

`rg` is the fallback in every tool rule. Do not recommend it: most agents already search with it, and for a known identifier it is as accurate as an index and cheaper.

A capability joins this catalog only when all three hold:
1. A repository signal shows the need.
2. Its rule is one checkable line with a fallback.
3. There is evidence it helps. Tools that only measure tokens, or only compress command output, stay out: the first is personal setup, and for the second independent benchmarks found no lower total cost.

## Writing the rule

One line per tool, in the "Agent tools" section of `AGENTS.md`: the tool and how it is reached, when to use it, what to do, and the fallback. The fallback keeps the rule true for teammates whose host lacks the tool.

```markdown
## Agent tools
- CodeGraph (MCP `<server>`): before editing, query symbols, callers, and change impact; then read only the lines it points to. Fall back to `rg`.
- Context7 (MCP `<server>`): before using an external library API, read its version in the package file, then look up that version's docs. Fall back to installed types.
- ast-grep: for a refactor that follows one code shape, match it with `ast-grep --pattern` instead of text search. Fall back to `rg`.
- Playwright (MCP `<server>` or CLI): after changing a screen, check it in a browser; capture only the steps under test.
```

Write the server name as configured. Name no tool that is not configured: an agent sent to a missing tool fails every time.

## Proposal item

```markdown
<n>. Recommend library docs by version (Context7)
   Evidence: package.json lists 42 dependencies; no library-docs server is configured.
   Benefit: fewer mistakes from outdated APIs.
   Options: (a) You install Context7 from its official docs; then I add the line below. [recommended] · (b) Skip.
   Planned change: under "Agent tools" in AGENTS.md: "- Context7 (MCP `context7`): …"
```
