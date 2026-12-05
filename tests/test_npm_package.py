"""Tests for the generated npm package manifest (scripts/npm_package.py)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import npm_package  # noqa: E402
import plugin_metadata  # noqa: E402
from build_plugins import project_version  # noqa: E402

PACKAGE = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))


class NpmPackageTest(unittest.TestCase):
    def test_version_matches_pyproject(self) -> None:
        self.assertEqual(PACKAGE["version"], project_version())

    def test_bin_and_shipped_paths_exist(self) -> None:
        for rel in [*PACKAGE["bin"].values(), *PACKAGE["files"]]:
            with self.subTest(path=rel):
                self.assertTrue((REPO_ROOT / rel).exists(), f"package.json names a missing path: {rel}")

    def test_cli_reads_the_shipped_skills_folder(self) -> None:
        catalog = (REPO_ROOT / "cli" / "lib" / "catalog.js").read_text(encoding="utf-8")
        parts = ", ".join(f"'{part}'" for part in npm_package.BUNDLED_SKILLS.split("/"))
        self.assertIn(parts, catalog, "cli/lib/catalog.js must read npm_package.BUNDLED_SKILLS")

    def test_license_file_matches_declared_license(self) -> None:
        self.assertEqual(PACKAGE["license"], plugin_metadata.LICENSE)
        self.assertIn(f"{plugin_metadata.LICENSE} License", (REPO_ROOT / "LICENSE").read_text(encoding="utf-8"))

    def test_tests_are_not_shipped(self) -> None:
        self.assertFalse(any(path.startswith("cli/test") for path in PACKAGE["files"]))
        skills = REPO_ROOT / npm_package.BUNDLED_SKILLS
        self.assertEqual(sorted(p.name for p in skills.glob("*/tests")), [])


if __name__ == "__main__":
    unittest.main()
