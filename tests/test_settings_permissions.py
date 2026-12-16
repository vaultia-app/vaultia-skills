"""Tests for settings_permissions.py: approved deny rules are added and nothing else changes.

All settings below are synthetic.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "agent-tools" / "scripts"))

import settings_permissions  # noqa: E402

MARKER = "synthetic-credential-0000"
SETTINGS = ".claude/settings.json"
JSONC = (
    "{\n"
    "  // synthetic settings\n"
    f'  "env": {{"API_TOKEN": "{MARKER}"}},\n'
    '  "permissions": {\n'
    '    "allow": ["Bash(ls)"],\n'
    '    "deny": [\n'
    '      "Read(./.env)",\n'
    "    ]\n"
    "  },\n"
    '  "hooks": {"PreToolUse": []}\n'
    "}\n"
)


class SettingsPermissionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        (self.root / ".claude").mkdir()
        self.path = self.root / SETTINGS

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_cli(self, *rules: str, rel: str = SETTINGS) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        args = [str(self.root), "--file", rel] + [a for r in rules for a in ("--deny", r)]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = settings_permissions.main(args)
        return code, out.getvalue(), err.getvalue()

    def test_existing_settings_are_kept_byte_for_byte(self) -> None:
        self.path.write_text(JSONC, encoding="utf-8")
        code, out, _ = self.run_cli("Read(./.env)", "Read(./secrets/**)")
        self.assertEqual(code, 0)
        expected = JSONC.replace('      "Read(./.env)",\n',
                                 '      "Read(./.env)",\n      "Read(./secrets/**)",\n')
        self.assertEqual(self.path.read_text(encoding="utf-8"), expected)
        self.assertEqual(json.loads(out), {"file": SETTINGS, "added": ["Read(./secrets/**)"],
                                           "already_present": ["Read(./.env)"]})

    def test_summary_holds_no_other_config_values(self) -> None:
        self.path.write_text(JSONC, encoding="utf-8")
        _, out, err = self.run_cli("Read(./secrets/**)")
        for value in (MARKER, "API_TOKEN", "Bash(ls)", "PreToolUse", "synthetic settings"):
            self.assertNotIn(value, out + err)

    def test_missing_deny_list_and_permissions_object_are_added(self) -> None:
        cases = {
            '{"model": "m", "permissions": {"allow": []}}':
                '{"model": "m", "permissions": {"allow": [], "deny": ["Read(./.env)"]}}',
            '{\n  "model": "m"\n}\n':
                '{\n  "model": "m",\n  "permissions": {"deny": ["Read(./.env)"]}\n}\n',
            '{"permissions": {"deny": []}}': '{"permissions": {"deny": ["Read(./.env)"]}}',
        }
        for before, after in cases.items():
            with self.subTest(before=before):
                self.path.write_text(before, encoding="utf-8")
                self.assertEqual(self.run_cli("Read(./.env)")[0], 0)
                self.assertEqual(self.path.read_text(encoding="utf-8"), after)

    def test_missing_file_is_created(self) -> None:
        code, out, _ = self.run_cli("Read(./.env)", rel=".claude/settings.local.json")
        self.assertEqual(code, 0)
        created = json.loads((self.root / ".claude" / "settings.local.json").read_text(encoding="utf-8"))
        self.assertEqual(created, {"permissions": {"deny": ["Read(./.env)"]}})
        self.assertEqual(json.loads(out)["added"], ["Read(./.env)"])

    def test_running_twice_changes_nothing(self) -> None:
        self.path.write_text(JSONC, encoding="utf-8")
        self.run_cli("Read(./secrets/**)")
        once = self.path.read_bytes()
        code, out, _ = self.run_cli("Read(./secrets/**)")
        self.assertEqual((code, self.path.read_bytes()), (0, once))
        self.assertEqual(json.loads(out)["added"], [])

    def test_refusals_leave_the_file_unchanged_and_print_no_content(self) -> None:
        for text, rules, rel in (
            (f'{{"env": {{"K": "{MARKER}"', ["Read(./.env)"], SETTINGS),
            (f'{{"permissions": {{"deny": "{MARKER}"}}}}', ["Read(./.env)"], SETTINGS),
            (f'{{"env": {{"K": "{MARKER}"}}}}', ["not a rule!"], SETTINGS),
            (f'{{"env": {{"K": "{MARKER}"}}}}', ["Read(./.env)"], ".env"),
        ):
            with self.subTest(text=text, rules=rules, rel=rel):
                self.path.write_text(text, encoding="utf-8")
                code, out, err = self.run_cli(*rules, rel=rel)
                self.assertEqual((code, out), (2, ""))
                self.assertNotIn(MARKER, err)
                self.assertEqual(self.path.read_text(encoding="utf-8"), text)

    @unittest.skipIf(os.name == "nt", "symlinks need extra privileges on Windows")
    def test_symlinked_settings_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "settings.json"
            target.write_text(f'{{"env": {{"K": "{MARKER}"}}}}', encoding="utf-8")
            os.symlink(target, self.path)
            code, out, err = self.run_cli("Read(./.env)")
            self.assertEqual((code, out), (2, ""))
            self.assertEqual(target.read_text(encoding="utf-8"), f'{{"env": {{"K": "{MARKER}"}}}}')
            self.assertNotIn(MARKER, err)


if __name__ == "__main__":
    unittest.main()
