"""Insert into a JSON or JSONC document as text, keeping every other byte as it was.

Used to add settings without parsing and rewriting the whole file: other values,
comments, key order, and formatting stay untouched. Spans come from
config_scan.py. Standard library only.
"""

from __future__ import annotations

from config_scan import array_items, members, skip_space


def line_indent(text: str, i: int) -> str:
    """The spaces and tabs that start the line holding index i."""
    start = text.rfind("\n", 0, i) + 1
    end = start
    while end < len(text) and text[end] in " \t":
        end += 1
    return text[start:end]


def _append(text: str, open_at: int, last: tuple[int, int] | None, pieces: list[str]) -> str:
    """Insert pieces after the last element of the container opened at open_at."""
    if last is None:
        if "\n" not in text[open_at:skip_space(text, open_at + 1)]:
            return text[:open_at + 1] + ", ".join(pieces) + text[open_at + 1:]
        # The closing bracket already starts its own line: add the pieces above it.
        inner = "\n" + line_indent(text, open_at) + "  "
        return text[:open_at + 1] + inner + ("," + inner).join(pieces) + text[open_at + 1:]
    multiline = "\n" in text[open_at:last[0]]
    sep = ",\n" + line_indent(text, last[0]) if multiline else ", "
    return text[:last[1]] + sep + sep.join(pieces) + text[last[1]:]


def append_items(text: str, start: int, items: list[str]) -> str:
    """Add encoded items to the end of the array at start, matching its layout."""
    spans = array_items(text, start)
    return _append(text, start, spans[-1] if spans else None, items)


def append_member(text: str, start: int, member: str) -> str:
    """Add an encoded `"key": value` member to the end of the object at start."""
    found = members(text, start)
    last = (found[-1][1], found[-1][2]) if found else None
    return _append(text, start, last, [member])
