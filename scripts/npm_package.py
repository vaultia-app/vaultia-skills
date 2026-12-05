"""The npm package manifest (package.json), generated from plugin metadata.

The package ships the `vaultia-skills` CLI from cli/ and the generated bundle
skills from plugins/claude/<bundle>/skills/, which the CLI copies into agent
skill folders. Version comes from pyproject.toml; name, description, keywords,
and license come from plugin_metadata.py.

Standard library only.
"""

from __future__ import annotations

from plugin_metadata import (
    AUTHOR,
    BUNDLE_NAME,
    LICENSE,
    MARKETPLACE_DESCRIPTION,
    NPM_COMMAND,
    NPM_KEYWORDS,
    NPM_PACKAGE_NAME,
    REPOSITORY,
)

CLI_ENTRY = "cli/bin/vaultia-skills.js"
BUNDLED_SKILLS = f"plugins/claude/{BUNDLE_NAME}/skills"
NODE_ENGINE = ">=20"
NODE_TESTS = "cli/test/*.test.js"


def npm_manifest(version: str, keywords: list[str]) -> dict:
    """package.json contents. `keywords` are the bundle's marketplace keywords."""
    return {
        "name": NPM_PACKAGE_NAME,
        "version": version,
        "description": MARKETPLACE_DESCRIPTION,
        "keywords": list(dict.fromkeys(NPM_KEYWORDS + keywords)),
        "homepage": f"https://github.com/{REPOSITORY}#readme",
        "bugs": {"url": f"https://github.com/{REPOSITORY}/issues"},
        "repository": {"type": "git", "url": f"git+https://github.com/{REPOSITORY}.git"},
        "license": LICENSE,
        "author": AUTHOR["name"],
        "type": "commonjs",
        "bin": {NPM_COMMAND: CLI_ENTRY},
        "files": ["cli/bin/", "cli/lib/", f"{BUNDLED_SKILLS}/", "LICENSE"],
        "engines": {"node": NODE_ENGINE},
        "scripts": {"test": f"node --test {NODE_TESTS}"},
        "publishConfig": {"access": "public"},
    }
