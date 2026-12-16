#!/usr/bin/env python3
"""Add the deny rules the user approved to a Claude Code settings file.

Only `permissions.deny` changes. The rules are inserted as text (see json_edit.py),
so every other setting, comment, and line of the file stays as it was. Only
`permissions.deny` strings are decoded (see config_scan.py), and the output
names only the file, the rules added, and the rules already present: never any
other content of the file. A missing settings file is created.

Refuses, writing nothing and printing no file content, when the file is not a
Claude Code settings file, is a symlink, lies outside the repository (see
repo_paths.readable), cannot be scanned, or a rule is not of the form `Tool` or
`Tool(pattern)`.

Usage:
  python3 settings_permissions.py <repo-root> --file .claude/settings.json \\
      --deny 'Read(./.env)' --deny 'Read(./secrets/**)'

Exit status: 0 done (or nothing to add), 2 refused. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from config_scan import SCAN_ERRORS, find, root_span, string_items
from json_edit import append_items, append_member
from repo_paths import PERMISSION_RULE, SETTINGS_FILES, readable


class Refused(Exception):
    """The change was not made; the message names the reason, never file content."""


def target(root: Path, rel: str) -> Path:
    if rel not in SETTINGS_FILES:
        raise Refused(f"not a Claude Code settings file: {rel} (expected one of {', '.join(SETTINGS_FILES)})")
    path = root / rel
    if path.is_symlink():
        raise Refused(f"{rel} is a symlink; edit the file it points to by hand")
    if not readable(root, path if path.exists() else path.parent):
        raise Refused(f"{rel} is outside the repository")
    return path


def add_rules(text: str, rules: list[str]) -> str:
    """The text with rules appended to `permissions.deny`, creating the key or object if missing."""
    encoded = [json.dumps(rule, ensure_ascii=False) for rule in rules]
    deny = find(text, ("permissions", "deny"))
    if deny is not None:
        if text[deny[0]] != "[":
            raise Refused("permissions.deny is not a list")
        return append_items(text, deny[0], encoded)
    deny_member = '"deny": [' + ", ".join(encoded) + "]"
    permissions = find(text, ("permissions",))
    if permissions is not None:
        if text[permissions[0]] != "{":
            raise Refused("permissions is not an object")
        return append_member(text, permissions[0], deny_member)
    return append_member(text, root_span(text)[0], '"permissions": {' + deny_member + "}")


def apply(root: Path, rel: str, rules: list[str]) -> dict:
    """Add the rules not yet present. Returns the summary to print."""
    bad = [r for r in rules if "\n" in r or not PERMISSION_RULE.match(r)]
    if bad:
        raise Refused(f"not a permission rule: {bad[0]!r}")
    path = target(root, rel)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        new = list(dict.fromkeys(rules))
        path.write_text(json.dumps({"permissions": {"deny": new}}, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
        return {"file": rel, "added": new, "already_present": []}
    try:
        text = path.read_bytes().decode("utf-8")
        present = string_items(text, ("permissions", "deny"))
        new = [r for r in dict.fromkeys(rules) if r not in present]
        if not new:
            return {"file": rel, "added": [], "already_present": [r for r in dict.fromkeys(rules)]}
        updated = add_rules(text, new)
        if string_items(updated, ("permissions", "deny")) != present + new:
            raise Refused("the edit could not be verified")
    except (OSError, UnicodeDecodeError, *SCAN_ERRORS) as error:
        raise Refused(f"{rel} could not be scanned as a JSON object ({type(error).__name__})") from None
    path.write_bytes(updated.encode("utf-8"))
    return {"file": rel, "added": new, "already_present": [r for r in dict.fromkeys(rules) if r in present]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Add approved deny rules to a Claude Code settings file.")
    parser.add_argument("root", type=Path, help="repository root")
    parser.add_argument("--file", required=True, help="settings file, relative to the root")
    parser.add_argument("--deny", action="append", required=True, help="a rule such as 'Read(./.env)'; repeatable")
    args = parser.parse_args(argv)
    if not args.root.is_dir():
        print(f"not a directory: {args.root}", file=sys.stderr)
        return 2
    try:
        summary = apply(args.root.resolve(), args.file, args.deny)
    except Refused as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
