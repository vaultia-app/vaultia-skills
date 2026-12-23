"""Repository boundaries for the agent-tools scripts: what may be opened, and what never is.

Files and folders that usually hold credentials are never opened: only their
paths are reported, so the audit can check that a deny rule protects them.
A path is read only when both the path as written and the file it resolves to
(after symlinks) are inside the repository and not sensitive.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

# Claude Code settings files that may hold permission rules.
SETTINGS_FILES = (".claude/settings.json", ".claude/settings.local.json")
# Folders that usually hold credentials: never descended into.
SENSITIVE_DIRS = {".ssh", ".aws", ".azure", ".gnupg", ".kube", ".docker", "secrets", ".secrets"}
# File names that usually hold credentials: never opened.
SENSITIVE_FILE = re.compile(
    r"^(\.env(\..+)?|\.npmrc|\.pypirc|\.netrc|\.git-credentials|credentials(\.json)?"
    r"|secrets?\.(json|ya?ml|toml)|id_(rsa|dsa|ecdsa|ed25519)|.+\.(pem|key|p12|pfx|jks|keystore))$",
    re.IGNORECASE,
)
# Committed examples hold placeholders, not credentials.
EXAMPLE_SUFFIXES = (".example", ".sample", ".template", ".dist")
# `Read(./.env)` -> tool `Read`, pattern `./.env`; a bare `Read` denies every read.
PERMISSION_RULE = re.compile(r"^\s*([\w-]+)\s*(?:\((.*)\))?\s*$")


def is_sensitive_dir(name: str) -> bool:
    return name.lower() in SENSITIVE_DIRS


def is_sensitive_file(name: str) -> bool:
    return bool(SENSITIVE_FILE.match(name)) and not name.lower().endswith(EXAMPLE_SUFFIXES)


def is_sensitive_rel(rel: str) -> bool:
    """True when a repository-relative path is, or lies inside, a sensitive file or folder."""
    parts = [p for p in rel.split("/") if p]
    return any(is_sensitive_dir(p) for p in parts) or (bool(parts) and is_sensitive_file(parts[-1]))


def inside_repository(root: Path, path: Path) -> bool:
    """True when the path, after following symlinks, stays inside the repository root."""
    try:
        resolved = path.resolve()
    except (OSError, RuntimeError):
        return False
    return resolved == root or root in resolved.parents


def readable(root: Path, path: Path) -> bool:
    """True when both the written path and its symlink target are inside the repository and not sensitive."""
    written = Path(os.path.normpath(path))
    if written != root and root not in written.parents:
        return False
    if is_sensitive_rel(written.relative_to(root).as_posix()):
        return False
    if not inside_repository(root, path):
        return False
    return not is_sensitive_rel(path.resolve().relative_to(root).as_posix())


def read_denies(tool: str) -> bool:
    """Only a `Read` rule stops an agent from reading a file; `Edit` or `Write` rules do not."""
    return tool == "Read"


def glob_regex(pattern: str) -> re.Pattern[str]:
    """Gitignore-style glob: `*` and `?` stay within one folder, `**` crosses folders.

    The pattern also covers everything inside a folder it names.
    """
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out.rstrip("/") + "(?:/.*)?")


def deny_patterns(rules: list[str]) -> list[re.Pattern[str]]:
    """Patterns of `Read` deny rules, matched against repository-relative paths.

    `./p` and any pattern with a slash inside are anchored at the root; a pattern
    without one matches the name at any depth. Absolute (`//`), home (`~`), and
    settings-relative (`/p`) patterns are skipped: they cannot be checked here, so
    the paths they may cover are still reported.
    """
    patterns = []
    for rule in rules:
        match = PERMISSION_RULE.match(rule)
        if not match or not read_denies(match.group(1)):
            continue
        pattern = (match.group(2) or "").strip()
        if not pattern or pattern in {"*", "**", "./**"}:
            patterns.append(glob_regex("**"))
            continue
        if pattern.startswith(("//", "~", "/")):
            continue
        anchored = pattern.startswith("./") or "/" in pattern.rstrip("/")
        pattern = pattern.removeprefix("./")
        patterns.append(glob_regex(pattern if anchored else "**/" + pattern))
    return patterns


def is_denied(rel: str, patterns: list[re.Pattern[str]]) -> bool:
    """True when a deny pattern covers the file, or every file inside the folder (`rel` ends with /)."""
    target = rel.rstrip("/") + ("/any-file" if rel.endswith("/") else "")
    return any(p.fullmatch(target) for p in patterns)
