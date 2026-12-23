"""Generated Cursor plugins stay within Cursor's published schemas.

Allowed keys mirror https://github.com/cursor/plugins/tree/main/schemas, which
sets additionalProperties to false for the manifest, marketplace, author, owner,
and plugin entries. Update these sets when those schemas change.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_plugins  # noqa: E402
import cursor_plugin  # noqa: E402
import plugin_metadata  # noqa: E402
import validate  # noqa: E402

SKILLS = [p.name for p in validate.discover_skills()]
PLUGINS = SKILLS + [build_plugins.BUNDLE_NAME]

NAME_PATTERN = re.compile(r"^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
PLUGIN_KEYS = {
    "name", "displayName", "description", "version", "minClientVersions", "author", "publisher",
    "homepage", "repository", "license", "logo", "keywords", "category", "tags", "commands",
    "agents", "skills", "rules", "hooks", "variables", "mcpServers",
}
MARKETPLACE_KEYS = {"name", "owner", "metadata", "plugins"}
ENTRY_KEYS = {"name", "source", "description", "minClientVersions"}
PERSON_KEYS = {"name", "email"}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class CursorPluginTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name)
        build_plugins.build(cls.out, version="9.9.9")
        cls.market = load(cls.out / cursor_plugin.MANIFEST_DIR / "marketplace.json")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def manifest(self, name: str) -> dict:
        return load(self.out / cursor_plugin.PLUGINS_DIR / name / cursor_plugin.MANIFEST_DIR / "plugin.json")

    def test_manifests_follow_schema(self) -> None:
        for name in PLUGINS:
            with self.subTest(plugin=name):
                manifest = self.manifest(name)
                self.assertLessEqual(set(manifest), PLUGIN_KEYS)
                self.assertLessEqual(set(manifest["author"]), PERSON_KEYS)
                self.assertEqual(manifest["name"], name)
                self.assertRegex(manifest["name"], NAME_PATTERN)
                self.assertRegex(manifest["version"], SEMVER)
                self.assertEqual(manifest["license"], plugin_metadata.LICENSE)

    def test_manifest_paths_resolve(self) -> None:
        for name in PLUGINS:
            with self.subTest(plugin=name):
                root = self.out / cursor_plugin.PLUGINS_DIR / name
                manifest = self.manifest(name)
                self.assertEqual(manifest["skills"], "./skills/")
                self.assertTrue((root / manifest["logo"]).is_file(), manifest["logo"])
                self.assertTrue((root / "LICENSE").is_file())
                skills = sorted(p.name for p in (root / "skills").iterdir())
                self.assertEqual(skills, sorted(SKILLS) if name == build_plugins.BUNDLE_NAME else [name])

    def test_marketplace_follows_schema(self) -> None:
        self.assertLessEqual(set(self.market), MARKETPLACE_KEYS)
        self.assertLessEqual(set(self.market["owner"]), PERSON_KEYS)
        self.assertEqual(self.market["name"], plugin_metadata.MARKETPLACE_NAME)
        self.assertEqual([p["name"] for p in self.market["plugins"]], PLUGINS)
        for entry in self.market["plugins"]:
            with self.subTest(plugin=entry["name"]):
                self.assertLessEqual(set(entry), ENTRY_KEYS)
                self.assertRegex(entry["name"], NAME_PATTERN)

    def test_marketplace_entries_match_manifests(self) -> None:
        for entry in self.market["plugins"]:
            with self.subTest(plugin=entry["name"]):
                manifest_path = self.out / entry["source"] / cursor_plugin.MANIFEST_DIR / "plugin.json"
                manifest = load(manifest_path)
                self.assertEqual(entry["name"], manifest["name"])
                self.assertEqual(entry["description"], manifest["description"])

    def test_matches_claude_listing(self) -> None:
        for name in PLUGINS:
            with self.subTest(plugin=name):
                cursor = self.manifest(name)
                claude = load(self.out / "plugins" / "claude" / name / ".claude-plugin" / "plugin.json")
                for key in ("displayName", "description", "version", "keywords"):
                    self.assertEqual(cursor[key], claude[key], key)


if __name__ == "__main__":
    unittest.main()
