"""Cursor plugin manifests: `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json`.

The shapes follow Cursor's published JSON schemas
(https://github.com/cursor/plugins/tree/main/schemas). Both schemas reject
unknown keys, and `author` / `owner` accept only `name` and `email`, so the
shared AUTHOR (which carries a `url`) is reduced to its name here.

Standard library only.
"""

from __future__ import annotations

from plugin_metadata import (
    AUTHOR,
    CURSOR_CATEGORY,
    LICENSE,
    MARKETPLACE_DESCRIPTION,
    MARKETPLACE_NAME,
    REPOSITORY_URL,
    WEBSITE_URL,
)

MANIFEST_DIR = ".cursor-plugin"
PLUGINS_DIR = "plugins/cursor"


def cursor_author() -> dict:
    return {"name": AUTHOR["name"]}


def cursor_manifest(spec: dict, version: str, logo: str | None = None) -> dict:
    manifest = {
        "name": spec["name"],
        "displayName": spec["display_name"],
        "version": version,
        "description": spec["description"],
        "author": cursor_author(),
        "homepage": WEBSITE_URL,
        "repository": REPOSITORY_URL,
        "license": LICENSE,
        "keywords": spec["keywords"],
        "category": CURSOR_CATEGORY,
        "skills": "./skills/",
    }
    if logo:
        manifest["logo"] = logo
    return manifest


def cursor_marketplace(plugins: list[dict], version: str) -> dict:
    """Marketplace manifest; each `source` is relative to the repository root."""
    return {
        "name": MARKETPLACE_NAME,
        "owner": cursor_author(),
        "metadata": {"description": MARKETPLACE_DESCRIPTION, "version": version},
        "plugins": [
            {
                "name": spec["name"],
                "source": f"{PLUGINS_DIR}/{spec['name']}",
                "description": spec["description"],
            }
            for spec in plugins
        ],
    }
