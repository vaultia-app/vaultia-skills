"""Layout checks for a skill folder: what belongs in it and how references read.

Rules come from "What goes in a skill" and "Split references by when they are
needed" in docs/locales/en-US/skill-authoring.md. Standard library only.
"""

from __future__ import annotations

import re
from pathlib import Path

# Human-facing docs that do not belong in a skill folder: the agent never needs them.
EXTRANEOUS_DOCS = {"readme.md", "changelog.md", "installation_guide.md", "quick_reference.md"}
TOC_LINE_THRESHOLD = 100
MAX_REFERENCE_WORDS = 2000
TOC_HEADING = re.compile(r"^#{2,3}\s+(contents|table of contents)\s*$", re.IGNORECASE | re.MULTILINE)
WHEN_TO_USE_HEADING = re.compile(r"^#{1,3}\s+when to use\b", re.IGNORECASE | re.MULTILINE)
# Templates and worked examples are copied into outputs; a table of contents would leak into them.
TOC_EXEMPT = ("template", "example")


def extraneous_docs(skill_dir: Path) -> list[str]:
    """Errors for human-facing docs at the skill root."""
    return [
        f"{path.name} does not belong in a skill folder; put human-facing docs outside skills/"
        for path in sorted(skill_dir.iterdir())
        if path.is_file() and path.name.lower() in EXTRANEOUS_DOCS
    ]


def body_warnings(body: str) -> list[str]:
    """Warnings for SKILL.md body sections that cannot help after triggering."""
    if WHEN_TO_USE_HEADING.search(body):
        return [
            "'When to use' section in the body: trigger conditions belong in the description "
            "(the body loads only after the skill triggers); keep handoffs under 'Scope and handoffs'"
        ]
    return []


def unlinked_references(skill_dir: Path, body: str) -> list[str]:
    """Warnings for reference files that SKILL.md never names: agents rarely find them."""
    return [
        f"references/{path.name} is not linked from SKILL.md; name it in the step that needs it"
        for path in sorted((skill_dir / "references").glob("*.md"))
        if f"references/{path.name}" not in body
    ]


def reference_warnings(skill_dir: Path) -> list[str]:
    """Warnings for long reference files: no table of contents, or too many words."""
    warnings: list[str] = []
    for path in sorted((skill_dir / "references").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        rel = f"references/{path.name}"
        exempt = any(word in path.stem for word in TOC_EXEMPT)
        if len(text.splitlines()) > TOC_LINE_THRESHOLD and not exempt and not TOC_HEADING.search(text):
            warnings.append(
                f"{rel} is over {TOC_LINE_THRESHOLD} lines without a '## Contents' list near the top"
            )
        words = len(text.split())
        if words > MAX_REFERENCE_WORDS:
            warnings.append(
                f"{rel} has {words} words (aim for under {MAX_REFERENCE_WORDS}); "
                "split it by the moment the agent needs each part"
            )
    return warnings
