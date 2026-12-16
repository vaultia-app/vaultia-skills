"""Repository boundaries for the audit scripts: what may be opened, and what never is.

Files that usually hold credentials are never opened: only their paths are
reported, so the audit can check that a deny rule protects them. Nothing outside
the repository is read, even through a symlink.
"""

from __future__ import annotations

import re
from fnmatch import fnmatchcase
from pathlib import Path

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
# `Read(./.env)` -> `./.env`; a bare pattern is used as is.
PERMISSION_RULE = re.compile(r"^\s*[\w-]+\((.*)\)\s*$")


def is_sensitive_dir(name: str) -> bool:
    return name.lower() in SENSITIVE_DIRS


def is_sensitive_file(name: str) -> bool:
    return bool(SENSITIVE_FILE.match(name)) and not name.lower().endswith(EXAMPLE_SUFFIXES)


def inside_repository(root: Path, path: Path) -> bool:
    """True when the path, after following symlinks, stays inside the repository root."""
    try:
        resolved = path.resolve()
    except (OSError, RuntimeError):
        return False
    return resolved == root or root in resolved.parents


def deny_patterns(rules: list[str]) -> list[str]:
    """Repository-relative glob patterns from permission deny rules."""
    patterns = []
    for rule in rules:
        match = PERMISSION_RULE.match(rule)
        pattern = (match.group(1) if match else rule).strip()
        pattern = pattern.removeprefix("./").lstrip("/")
        if pattern:
            patterns.append(pattern)
    return patterns


def is_denied(rel: str, patterns: list[str]) -> bool:
    """True when a deny pattern covers the path, its contents, or its name anywhere."""
    target = rel.rstrip("/")
    name = target.rsplit("/", 1)[-1]
    candidates = (target, f"{target}/x", name, f"{name}/x")
    return any(fnmatchcase(c, p) for p in patterns for c in candidates)
