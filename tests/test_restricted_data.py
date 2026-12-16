"""Regression tests: the agent-tools audit never reads or returns credentials.

Every value below is synthetic. Each test plants a marker string where a real
repository might keep a credential and checks that the marker is never opened,
decoded, or returned.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "agent-tools" / "scripts"))

import audit_rules  # noqa: E402
from repo_paths import deny_patterns, is_denied, readable  # noqa: E402
from test_audit_rules import make_repo  # noqa: E402

MARKER = "synthetic-credential-0000"
SYMLINKS = unittest.skipIf(os.name == "nt", "symlinks need extra privileges on Windows")


class RestrictedDataTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def audit_recording_reads(self) -> tuple[dict, list[str]]:
        """Run the audit; return its result and every repository-relative path it opened."""
        opened: list[str] = []
        original = Path.read_text

        def recording(path, *args, **kwargs):
            opened.append(os.path.normpath(path))
            return original(path, *args, **kwargs)

        with mock.patch.object(Path, "read_text", recording):
            result = audit_rules.audit(self.root)
        return result, opened

    def assert_not_leaked(self, result: dict, opened: list[str], *names: str) -> None:
        self.assertNotIn(MARKER, json.dumps(result))
        for name in names:
            self.assertNotIn(os.path.normpath(self.root / name), opened)

    @SYMLINKS
    def test_symlink_inside_repository_to_sensitive_file_is_not_read(self) -> None:
        make_repo(self.root, {"AGENTS.md": "x\n", ".env": f"TOKEN={MARKER}\n",
                              "secrets/notes.md": f"{MARKER}\n"})
        (self.root / ".claude" / "rules").mkdir(parents=True)
        os.symlink("../../.env", self.root / ".claude" / "rules" / "env.md")
        os.symlink("../../secrets/notes.md", self.root / ".claude" / "rules" / "notes.md")
        result, opened = self.audit_recording_reads()
        not_read = {f["path"] for f in result["findings"] if f["check"] == "symlink-not-read"}
        self.assertEqual(not_read, {".claude/rules/env.md", ".claude/rules/notes.md"})
        self.assert_not_leaked(result, opened, ".env", "secrets/notes.md",
                               ".claude/rules/env.md", ".claude/rules/notes.md")

    @SYMLINKS
    def test_symlink_outside_repository_to_sensitive_file_is_not_read(self) -> None:
        with tempfile.TemporaryDirectory() as outside:
            (Path(outside) / ".env").write_text(f"TOKEN={MARKER}\n", encoding="utf-8")
            make_repo(self.root, {"AGENTS.md": "x\n"})
            (self.root / "docs" / "rules").mkdir(parents=True)
            os.symlink(Path(outside) / ".env", self.root / "docs" / "rules" / "env.md")
            os.symlink(Path(outside) / ".env", self.root / "CLAUDE.md")
            result, opened = self.audit_recording_reads()
            self.assertNotIn(os.path.normpath(Path(outside) / ".env"), opened)
        not_read = {f["path"] for f in result["findings"] if f["check"] == "symlink-not-read"}
        self.assertEqual(not_read, {"docs/rules/env.md", "CLAUDE.md"})
        self.assert_not_leaked(result, opened, "docs/rules/env.md", "CLAUDE.md")

    def test_linked_doc_in_sensitive_folder_is_not_read(self) -> None:
        make_repo(self.root, {
            "AGENTS.md": "See [runbook](secrets/runbook.md), `.aws/notes.md`, and [guide](docs/guide.md).\n",
            "secrets/runbook.md": f"{MARKER}\n", ".aws/notes.md": f"{MARKER}\n", "docs/guide.md": "ok\n",
        })
        result, opened = self.audit_recording_reads()
        linked = {e["path"] for e in result["inventory"] if e["kind"] == "linked"}
        self.assertEqual(linked, {"docs/guide.md"})
        self.assert_not_leaked(result, opened, "secrets/runbook.md", ".aws/notes.md")

    @SYMLINKS
    def test_linked_doc_that_is_a_symlink_to_a_sensitive_file_is_not_read(self) -> None:
        make_repo(self.root, {"AGENTS.md": "Read `docs/setup.md`.\n", ".env": f"TOKEN={MARKER}\n"})
        (self.root / "docs").mkdir()
        os.symlink("../.env", self.root / "docs" / "setup.md")
        result, opened = self.audit_recording_reads()
        self.assertNotIn("docs/setup.md", {e["path"] for e in result["inventory"]})
        self.assert_not_leaked(result, opened, ".env", "docs/setup.md")

    def test_config_values_are_never_decoded(self) -> None:
        settings = {"env": {"API_TOKEN": MARKER}, "apiKeyHelper": MARKER, "model": "synthetic-model",
                    "permissions": {"allow": ["Bash(ls)"], "deny": ["Read(./.env)", "Read(./secrets/**)"]},
                    "hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": MARKER}]}]}}
        make_repo(self.root, {
            "AGENTS.md": "x\n",
            ".claude/settings.json": json.dumps(settings, indent=2),
            ".claude/settings.local.json": json.dumps({"env": {"SECRET": MARKER}}),
            ".mcp.json": json.dumps({"mcpServers": {"docs": {"headers": {"Authorization": MARKER}}}}),
            ".codex/config.toml": f'[mcp_servers.search]\nenv = {{ KEY = "{MARKER}" }}\n',
        })
        decoded: list[str] = []
        original = json.loads

        def recording(text, *args, **kwargs):
            decoded.append(text)
            return original(text, *args, **kwargs)

        with mock.patch("json.loads", recording):
            result = audit_rules.audit(self.root)
        self.assertFalse([text for text in decoded if MARKER in text])
        self.assertNotIn(MARKER, json.dumps(result))
        self.assertEqual(sorted(s["name"] for s in result["mcp_servers"]), ["docs", "search"])

    def test_permission_summary_holds_no_other_config_values(self) -> None:
        make_repo(self.root, {
            "AGENTS.md": "x\n",
            ".claude/settings.json": json.dumps({
                "env": {"API_TOKEN": MARKER}, "model": "synthetic-model",
                "permissions": {"allow": ["Bash(synthetic-allow)"], "deny": ["Read(./.env)"]},
                "hooks": {"PostToolUse": [{"hooks": [{"type": "command", "command": "synthetic-hook"}]}]},
            }),
        })
        result = audit_rules.audit(self.root)
        self.assertEqual(result["protection"], {"settings_files": [".claude/settings.json"], "deny_rules": 1,
                                                "hooks": ["PostToolUse"], "unreadable": []})
        settings_entry = next(e for e in result["inventory"] if e["kind"] == "settings")
        self.assertIsNone(settings_entry["lines"])
        output = json.dumps(result)
        for value in (MARKER, "synthetic-model", "synthetic-allow", "synthetic-hook", "Read(./.env)"):
            self.assertNotIn(value, output)

    @SYMLINKS
    def test_settings_and_mcp_configs_behind_symlinks_are_unreadable(self) -> None:
        make_repo(self.root, {"AGENTS.md": "x\n", "secrets/settings.json": json.dumps({"env": {"K": MARKER}}),
                              "secrets/mcp.json": json.dumps({"mcpServers": {MARKER: {}}})})
        (self.root / ".claude").mkdir()
        os.symlink("../secrets/settings.json", self.root / ".claude" / "settings.json")
        os.symlink("secrets/mcp.json", self.root / ".mcp.json")
        result, opened = self.audit_recording_reads()
        self.assertEqual(result["protection"]["unreadable"], [".claude/settings.json"])
        self.assertEqual(result["mcp_configs_unreadable"], [".mcp.json"])
        self.assert_not_leaked(result, opened, "secrets/settings.json", "secrets/mcp.json")

    def test_unparsable_settings_are_reported_unreadable(self) -> None:
        make_repo(self.root, {"AGENTS.md": "x\n", ".claude/settings.json": f'{{"env": {{"K": "{MARKER}"'})
        result = audit_rules.audit(self.root)
        self.assertEqual(result["protection"]["unreadable"], [".claude/settings.json"])
        self.assertNotIn(MARKER, json.dumps(result))


class DenyRuleMatchingTest(unittest.TestCase):
    """Deny rules count as protection only where Claude Code would apply them."""

    def covered(self, rules: list[str], rel: str) -> bool:
        return is_denied(rel, deny_patterns(rules))

    def test_anchored_rules_cover_root_paths_only(self) -> None:
        self.assertTrue(self.covered(["Read(./.env)"], ".env"))
        self.assertFalse(self.covered(["Read(./.env)"], "app/.env"))
        self.assertFalse(self.covered(["Read(./*.key)"], "certs/server.key"))
        self.assertTrue(self.covered(["Read(./secrets/**)"], "secrets/"))
        self.assertFalse(self.covered(["Read(./secrets/**)"], "app/secrets/"))

    def test_unanchored_rules_cover_any_depth(self) -> None:
        self.assertTrue(self.covered(["Read(.env)"], "app/.env"))
        self.assertTrue(self.covered(["Read(**/.env.*)"], "app/.env.local"))
        self.assertTrue(self.covered(["Read(secrets/)"], "app/secrets/"))

    def test_only_read_rules_protect(self) -> None:
        self.assertFalse(self.covered(["Edit(./.env)", "Write(./.env)", "Bash(cat .env)"], ".env"))
        self.assertTrue(self.covered(["Read"], ".env"))

    def test_rules_this_audit_cannot_resolve_are_not_counted(self) -> None:
        self.assertFalse(self.covered(["Read(/.env)", "Read(~/.env)", "Read(//tmp/.env)"], ".env"))

    def test_a_partial_folder_rule_does_not_protect_the_folder(self) -> None:
        self.assertFalse(self.covered(["Read(./secrets/*.json)"], "secrets/"))

    def test_star_stays_within_one_folder(self) -> None:
        self.assertFalse(self.covered(["Read(./certs/*.key)"], "certs/old/server.key"))
        self.assertTrue(self.covered(["Read(./certs/**/*.key)"], "certs/old/server.key"))


class ReadableTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_written_path_must_stay_inside_and_not_be_sensitive(self) -> None:
        make_repo(self.root, {"docs/a.md": "x", "secrets/a.md": "x", "a.md.example": "x"})
        self.assertTrue(readable(self.root, self.root / "docs" / "a.md"))
        self.assertFalse(readable(self.root, self.root / "secrets" / "a.md"))
        self.assertFalse(readable(self.root, self.root / "docs" / ".." / ".." / "x.md"))

    @SYMLINKS
    def test_resolved_target_must_stay_inside_and_not_be_sensitive(self) -> None:
        make_repo(self.root, {".env": "x", "docs/a.md": "x"})
        os.symlink("../.env", self.root / "docs" / "env.md")
        os.symlink("a.md", self.root / "docs" / "alias.md")
        self.assertFalse(readable(self.root, self.root / "docs" / "env.md"))
        self.assertTrue(readable(self.root, self.root / "docs" / "alias.md"))


if __name__ == "__main__":
    unittest.main()
