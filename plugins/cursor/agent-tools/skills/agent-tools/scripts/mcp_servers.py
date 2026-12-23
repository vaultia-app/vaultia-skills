"""List the MCP servers a repository configures for its agent hosts.

Server settings can hold keys, so only server names are decoded: the scan skips
every value without decoding it (see config_scan.py). A config file is read only
when it and its symlink target are inside the repository and not sensitive
(see repo_paths.py). A file that cannot be scanned this way is reported as
unreadable, so the agent asks the user which servers it configures.
Keep the files below in sync with references/rule-locations.md.
"""

from __future__ import annotations

import re
from pathlib import Path

from config_scan import SCAN_ERRORS, object_keys
from repo_paths import readable

# Repository-relative JSON file -> key that holds the servers.
JSON_CONFIGS = {
    ".mcp.json": "mcpServers",
    ".cursor/mcp.json": "mcpServers",
    ".vscode/mcp.json": "servers",
}
TOML_CONFIGS = (".codex/config.toml",)
# `[mcp_servers.<name>]` or `[mcp_servers."<name>"]`; subtables such as `.env` do not match.
TOML_SERVER_TABLE = re.compile(r'^\s*\[mcp_servers\.(?:"([^"]+)"|([\w\-]+))\]\s*$')


def _json_servers(path: Path, key: str) -> list[str] | None:
    try:
        return sorted(object_keys(path.read_text(encoding="utf-8"), (key,)))
    except (OSError, UnicodeDecodeError, *SCAN_ERRORS):
        return None


def _toml_servers(path: Path) -> list[str] | None:
    """Names from table headers only; every other line is tested against the header pattern and dropped."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    return sorted({m.group(1) or m.group(2) for line in lines if (m := TOML_SERVER_TABLE.match(line))})


def mcp_servers(root: Path) -> tuple[list[dict], list[str]]:
    """({"name", "file"} per configured server, config files present but not read)."""
    found: list[dict] = []
    unreadable: list[str] = []
    configs = [(rel, lambda p, k=key: _json_servers(p, k)) for rel, key in JSON_CONFIGS.items()]
    configs += [(rel, _toml_servers) for rel in TOML_CONFIGS]
    for rel, scan in configs:
        path = root / rel
        if not (path.is_file() or path.is_symlink()):
            continue
        names = scan(path) if path.is_file() and readable(root, path) else None
        if names is None:
            unreadable.append(rel)
        else:
            found += [{"name": name, "file": rel} for name in names]
    return found, unreadable
