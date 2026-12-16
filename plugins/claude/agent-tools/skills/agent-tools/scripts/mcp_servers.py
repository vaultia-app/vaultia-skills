"""List the MCP servers a repository configures for its agent hosts.

Reports server names only. Server settings can hold keys, so their values are
never returned, and a config file that resolves outside the repository is not
read. Keep the files below in sync with references/rule-locations.md.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from repo_paths import inside_repository

# Repository-relative JSON file -> key that holds the servers.
JSON_CONFIGS = {
    ".mcp.json": "mcpServers",
    ".cursor/mcp.json": "mcpServers",
    ".vscode/mcp.json": "servers",
}
TOML_CONFIGS = (".codex/config.toml",)
# `[mcp_servers.<name>]` or `[mcp_servers."<name>"]`; subtables such as `.env` do not match.
TOML_SERVER_TABLE = re.compile(r'^\s*\[mcp_servers\.(?:"([^"]+)"|([\w\-]+))\]\s*$')


def _json_servers(path: Path, key: str) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        return []
    servers = data.get(key) if isinstance(data, dict) else None
    return sorted(servers) if isinstance(servers, dict) else []


def _toml_servers(path: Path) -> list[str]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    return sorted({m.group(1) or m.group(2) for line in lines if (m := TOML_SERVER_TABLE.match(line))})


def mcp_servers(root: Path) -> list[dict]:
    """One entry per configured server: {"name": ..., "file": ...}."""
    found: list[dict] = []
    for rel, key in JSON_CONFIGS.items():
        path = root / rel
        if path.is_file() and inside_repository(root, path):
            found += [{"name": name, "file": rel} for name in _json_servers(path, key)]
    for rel in TOML_CONFIGS:
        path = root / rel
        if path.is_file() and inside_repository(root, path):
            found += [{"name": name, "file": rel} for name in _toml_servers(path)]
    return found
