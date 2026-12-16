#!/usr/bin/env python3
"""Inventory and mechanically check the agent rule files of a repository.

Read-only: never writes, moves, or deletes anything. A file is read only when
both its path and its symlink target are inside the repository and not a file
or folder that usually holds credentials (`.env`, keys, `secrets/`; see
repo_paths.py). Settings and MCP config files are scanned for metadata only
(see config_scan.py): no configuration value is decoded or returned.

What it reports (JSON on stdout):
  inventory   every agent rule or instruction file found, with line counts, plus
              the Markdown files the root rule files link to (kind "linked");
              settings files are listed without a line count
  findings    mechanical problems, each with a category, file, line, and detail
  protection  settings files, their deny rule count, hook event names, and the
              settings files that could not be scanned ("unreadable")
  sensitive_paths files and folders that usually hold credentials, by path only
  mcp_servers the MCP servers the repository configures, by name only
  mcp_configs_unreadable MCP config files present but not scanned

Findings are evidence for the audit, not the whole audit: the agent still
judges missing rules, conflicts, and writing quality. Path checks are
heuristic: a `missing-path` finding means "verify", not "wrong".

Usage:
  python3 audit_rules.py [repo-root]          # default: current directory
  python3 audit_rules.py [repo-root] --pretty

Standard library only. Keep the limits below in sync with references/standard.md.
"""

from __future__ import annotations

import argparse
from fnmatch import fnmatchcase
import json
import os
import re
import sys
from pathlib import Path

from config_scan import SCAN_ERRORS, object_keys, string_items
from mcp_servers import mcp_servers
from repo_paths import (SETTINGS_FILES, deny_patterns, inside_repository, is_denied, is_sensitive_dir,
                        is_sensitive_file, readable)

AGENTS_MD_MAX_LINES = 60
RULE_FILE_MAX_LINES = 100
DUPLICATE_MIN_CHARS = 40

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", ".next", "target", "vendor"}

# Files that load into an agent's context, by repository-relative pattern.
# A pattern ending in "/" means "every .md/.mdc file under that folder".
RULE_FILE_NAMES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".windsurfrules"}
RULE_FOLDERS = (".claude/rules/", ".claude/skills/", ".cursor/rules/", ".windsurf/rules/",
                ".github/instructions/", "docs/rules/")
RULE_FILES = (".github/copilot-instructions.md",)
# Human docs that often carry agent rules too: inventoried, not size-checked.
CONTEXT_FILE_PATTERN = re.compile(r"^(README|CONTRIBUTING)[^/]*\.md$", re.I)

FENCE = re.compile(r"^\s*(```|~~~)")
MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
BACKTICK = re.compile(r"`([^`\n]+)`")
PATH_TOKEN = re.compile(r"^@?[\w.\-/]+$")
FILE_EXTENSIONS = {"md", "mdc", "py", "js", "ts", "tsx", "jsx", "json", "toml", "yml", "yaml", "sh", "txt",
                   "css", "html", "go", "rs", "java", "kt", "swift", "rb", "php", "cs", "sql", "env", "lock"}
HINT_PATTERNS = (
    ("date", re.compile(r"\b20\d\d-\d\d-\d\d\b")),
    ("version-number", re.compile(r"\bv?\d+\.\d+\.\d+\b")),
    ("status-marker", re.compile(r"\b(TODO|WIP|FIXME)\b|(?i:\b(not yet|in progress)\b)|^\s*[-*] \[[ xX]\]")),
)


# ---------------------------------------------------------------- discovery

def scan(root: Path) -> tuple[list[str], list[str]]:
    """Repository-relative POSIX paths: (files to inspect, sensitive paths never opened).

    Skips vendored and build folders, and does not follow symlinked folders.
    """
    files: list[str] = []
    sensitive: list[str] = []
    for current, dirs, names in os.walk(root):
        base = Path(current)
        sensitive += [(base / d).relative_to(root).as_posix() + "/" for d in sorted(dirs) if is_sensitive_dir(d)]
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not is_sensitive_dir(d))
        for name in sorted(names):
            rel = (base / name).relative_to(root).as_posix()
            (sensitive if is_sensitive_file(name) else files).append(rel)
    return files, sensitive


def classify(rel: str) -> str | None:
    """Return the kind of an agent-facing file, or None if it is not one."""
    name = rel.rsplit("/", 1)[-1]
    if rel in SETTINGS_FILES:
        return "settings"
    if name in RULE_FILE_NAMES or rel in RULE_FILES:
        return "rule"
    if rel.endswith((".md", ".mdc")) and any(rel.startswith(f) for f in RULE_FOLDERS):
        return "rule"
    if "/" not in rel and CONTEXT_FILE_PATTERN.match(name):
        return "context"
    return None


def read_lines(path: Path, root: Path) -> list[str]:
    """Lines of a readable file (see repo_paths.readable); nothing for any other file."""
    if not readable(root, path):
        return []
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        return []


def make_entry(root: Path, rel: str, kind: str) -> dict:
    """Settings files are not read here: deny_rules scans them for metadata only."""
    path = root / rel
    entry = {"path": rel, "kind": kind, "lines": None if kind == "settings" else len(read_lines(path, root))}
    if path.is_symlink():
        if not path.exists() or readable(root, path):
            entry["symlink_to"] = os.readlink(path)
        elif not inside_repository(root, path):
            entry["not_read"] = "symlink target outside the repository"
        else:
            entry["not_read"] = "symlink target is a file or folder that usually holds credentials"
    return entry


def linked_docs(root: Path, sources: list[str]) -> list[str]:
    """Readable Markdown files that the given files link to or @-import (see repo_paths.readable)."""
    found: list[str] = []
    for rel in sources:
        source = root / rel
        for _, text in unfenced(read_lines(source, root)):
            targets = MARKDOWN_LINK.findall(text) + BACKTICK.findall(text)
            if text.strip().startswith("@"):
                targets.append(text.strip()[1:])
            for target in targets:
                target = target.strip().split("#", 1)[0]
                if "://" in target or not target.endswith(".md"):
                    continue
                path = source.parent / target
                if not path.is_file() or not readable(root, path):
                    continue
                linked = Path(os.path.normpath(path)).relative_to(root).as_posix()
                if linked not in found:
                    found.append(linked)
    return found


def inventory(root: Path, all_files: list[str]) -> list[dict]:
    """Agent-facing files, then the docs the root rule files point agents to."""
    entries = [make_entry(root, rel, kind) for rel in all_files if (kind := classify(rel))]
    known = {e["path"] for e in entries}
    roots = [rel for rel in ("AGENTS.md", "CLAUDE.md", "GEMINI.md") if rel in known]
    for rel in linked_docs(root, roots):
        if rel not in known:
            entries.append(make_entry(root, rel, "linked"))
            known.add(rel)
    return entries


# ---------------------------------------------------------------- checks

def finding(category: str, check: str, path: str, line: int | None, detail: str) -> dict:
    return {"category": category, "check": check, "path": path, "line": line, "detail": detail}


def unfenced(lines: list[str]):
    """Yield (line number, text) for lines outside fenced code blocks."""
    fenced = False
    for number, text in enumerate(lines, 1):
        if FENCE.match(text):
            fenced = not fenced
            continue
        if not fenced:
            yield number, text


def looks_like_path(token: str) -> bool:
    if not PATH_TOKEN.match(token) or token.startswith(("-", "/", "~")) or "://" in token:
        return False
    if token.startswith(".") and "/" not in token:
        return False  # bare dotfile names (`.env`) are usually gitignored, so absence proves nothing
    stem = token.rstrip("/").rsplit("/", 1)[-1]
    has_extension = "." in stem and stem.rsplit(".", 1)[-1].lower() in FILE_EXTENSIONS
    return has_extension or ("/" in token and token.endswith("/"))


class PathIndex:
    """Every file name and every path suffix in the repository, for fast lookup."""

    def __init__(self, all_files: list[str]) -> None:
        self.suffixes: set[str] = set()
        for rel in all_files:
            parts = rel.split("/")
            for start in range(len(parts)):
                for end in range(start + 1, len(parts) + 1):
                    self.suffixes.add("/".join(parts[start:end]))

    def contains(self, token: str) -> bool:
        return token in self.suffixes


def path_exists(token: str, source: Path, root: Path, index: PathIndex) -> bool:
    """True if the token names a file or folder, relative to the source, the root, or any folder.

    The last case accepts paths written relative to a subproject (`tests/cases.json`
    inside a per-package rule), at the cost of missing some stale paths.
    """
    token = token.lstrip("@").rstrip("/")
    if (source.parent / token).exists() or (root / token).exists():
        return True
    return index.contains(token)


def check_sizes(entries: list[dict]) -> list[dict]:
    found = []
    for entry in entries:
        if entry["kind"] != "rule":
            continue
        rel, lines = entry["path"], entry["lines"]
        if rel == "AGENTS.md" and lines > AGENTS_MD_MAX_LINES:
            found.append(finding("structure", "agents-md-too-long", rel, None,
                                 f"{lines} lines (limit ~{AGENTS_MD_MAX_LINES})"))
        elif lines > RULE_FILE_MAX_LINES:
            found.append(finding("writing", "file-too-long", rel, None,
                                 f"{lines} lines (limit ~{RULE_FILE_MAX_LINES})"))
    return found


def check_root_files(root: Path, entries: list[dict]) -> list[dict]:
    found = []
    paths = {e["path"] for e in entries}
    if "AGENTS.md" not in paths:
        found.append(finding("structure", "agents-md-missing", "AGENTS.md", None, "no AGENTS.md at the root"))
    for rel in sorted(p for p in paths if p.rsplit("/", 1)[-1] == "CLAUDE.md"):
        extra = [n for n, t in enumerate(read_lines(root / rel, root), 1)
                 if t.strip() and not t.strip().startswith("@")]
        if extra:
            found.append(finding("structure", "claude-md-not-pointer", rel, extra[0],
                                 f"{len(extra)} line(s) besides @-imports; expected only @AGENTS.md"))
    return found


def check_references(root: Path, entries: list[dict], index: PathIndex) -> list[dict]:
    found = []
    for entry in entries:
        if entry["kind"] == "settings":
            continue
        source = root / entry["path"]
        for number, text in unfenced(read_lines(source, root)):
            for target in MARKDOWN_LINK.findall(text):
                if "://" in target or target.startswith(("#", "mailto:")):
                    continue
                clean = target.split("#", 1)[0]
                if clean and not (source.parent / clean).exists():
                    found.append(finding("stale", "broken-link", entry["path"], number, target))
            for token in BACKTICK.findall(text):
                token = token.strip()
                if looks_like_path(token) and not path_exists(token, source, root, index):
                    found.append(finding("stale", "missing-path", entry["path"], number, token))
    return found


def check_symlinks(root: Path, entries: list[dict]) -> list[dict]:
    broken = [finding("structure", "broken-symlink", e["path"], None, e["symlink_to"])
              for e in entries if "symlink_to" in e and not (root / e["path"]).exists()]
    not_read = [finding("structure", "symlink-not-read", e["path"], None, e["not_read"])
                for e in entries if "not_read" in e]
    return broken + not_read


def frontmatter_paths(lines: list[str]) -> list[str]:
    """Globs from a `paths:` (Claude), `globs:` (Cursor), or `applyTo:` (Copilot) frontmatter key."""
    if not lines or lines[0].strip() != "---":
        return []
    globs: list[str] = []
    collecting = False
    for text in lines[1:]:
        if text.strip() == "---":
            break
        key, _, value = text.partition(":")
        if not text.startswith((" ", "\t", "-")):
            collecting = key.strip() in {"paths", "globs", "applyTo"}
            if collecting and value.strip():
                globs += [g.strip(" '\"") for g in value.strip(" []").split(",") if g.strip(" '\"")]
        elif collecting and text.strip().startswith("-"):
            globs.append(text.strip()[1:].strip(" '\""))
    return globs


def glob_matches(pattern: str, all_files: list[str]) -> bool:
    """True if a frontmatter glob matches a repository file. Patterns that leave the repository are not checked."""
    clean = pattern.removeprefix("./")
    if clean.startswith(("/", "~")) or ".." in clean.split("/"):
        return True
    variants = {clean, clean.replace("**/", ""), clean.rstrip("/") + "/**"}
    return any(fnmatchcase(rel, p) for rel in all_files for p in variants)


def check_globs(root: Path, entries: list[dict], all_files: list[str]) -> list[dict]:
    found = []
    for entry in entries:
        if entry["kind"] != "rule":
            continue
        for pattern in frontmatter_paths(read_lines(root / entry["path"], root)):
            if not glob_matches(pattern, all_files):
                found.append(finding("stale", "glob-matches-nothing", entry["path"], None, pattern))
    return found


def normalize(text: str) -> str:
    text = re.sub(r"^[\s>*\-+\d.)]+", "", text)
    text = re.sub(r"[*_`]", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def check_duplicates(root: Path, entries: list[dict]) -> list[dict]:
    seen: dict[str, tuple[str, int]] = {}
    found = []
    for entry in entries:
        if entry["kind"] == "settings":
            continue
        for number, text in unfenced(read_lines(root / entry["path"], root)):
            key = normalize(text)
            if len(key) < DUPLICATE_MIN_CHARS:
                continue
            first = seen.setdefault(key, (entry["path"], number))
            if first[0] != entry["path"]:
                found.append(finding("conflict", "duplicate-line", entry["path"], number,
                                     f"same as {first[0]}:{first[1]}"))
    return found


def check_content(root: Path, entries: list[dict]) -> list[dict]:
    found = []
    for entry in entries:
        if entry["kind"] != "rule":
            continue
        for number, text in enumerate(read_lines(root / entry["path"], root), 1):
            for label, pattern in HINT_PATTERNS:
                match = pattern.search(text)
                if match:
                    found.append(finding("writing", f"hint-{label}", entry["path"], number, match.group(0)))
    return found


def deny_rules(root: Path) -> tuple[dict, list[str]]:
    """(summary for the output, deny rule texts for matching).

    Only `permissions.deny` strings and `hooks` event names are decoded; every other
    settings value is skipped unread (see config_scan.py). A settings file that is
    not readable (see repo_paths.readable) or cannot be scanned is listed as unreadable.
    """
    result = {"settings_files": [], "deny_rules": 0, "hooks": [], "unreadable": []}
    rules: list[str] = []
    for rel in SETTINGS_FILES:
        path = root / rel
        if not (path.is_file() or path.is_symlink()):
            continue
        result["settings_files"].append(rel)
        try:
            if not path.is_file() or not readable(root, path):
                raise OSError("not readable")
            text = path.read_text(encoding="utf-8")
            deny, hooks = string_items(text, ("permissions", "deny")), object_keys(text, ("hooks",))
        except (OSError, UnicodeDecodeError, *SCAN_ERRORS):
            result["unreadable"].append(rel)
            continue
        rules += deny
        result["deny_rules"] += len(deny)
        result["hooks"] += sorted(hooks)
    return result, rules


def check_sensitive_paths(sensitive: list[str], rules: list[str]) -> list[dict]:
    """Sensitive paths that no deny rule covers. The paths are never opened."""
    patterns = deny_patterns(rules)
    return [finding("protection", "sensitive-path-no-deny-rule", rel, None, "no deny rule covers it (not opened)")
            for rel in sensitive if not is_denied(rel, patterns)]


# ---------------------------------------------------------------- main

def audit(root: Path) -> dict:
    root = root.resolve()
    all_files, sensitive = scan(root)
    index = PathIndex(all_files)
    entries = inventory(root, all_files)
    summary, rules = deny_rules(root)
    servers, unreadable_configs = mcp_servers(root)
    findings = (check_root_files(root, entries) + check_sizes(entries) + check_symlinks(root, entries)
                + check_references(root, entries, index) + check_globs(root, entries, all_files)
                + check_duplicates(root, entries) + check_content(root, entries)
                + check_sensitive_paths(sensitive, rules))
    return {
        "root": str(root),
        "inventory": entries,
        "total_lines": sum(e["lines"] or 0 for e in entries),
        "findings": findings,
        "protection": summary,
        "sensitive_paths": sensitive,
        "mcp_servers": servers,
        "mcp_configs_unreadable": unreadable_configs,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inventory and check agent rule files (read-only).")
    parser.add_argument("root", nargs="?", default=".", type=Path, help="repository root (default: .)")
    parser.add_argument("--pretty", action="store_true", help="indent the JSON output")
    args = parser.parse_args(argv)
    if not args.root.is_dir():
        print(f"not a directory: {args.root}", file=sys.stderr)
        return 2
    print(json.dumps(audit(args.root), indent=2 if args.pretty else None, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
