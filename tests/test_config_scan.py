"""Tests for config_scan.py: metadata is read, every other value is skipped undecoded."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "agent-tools" / "scripts"))

from config_scan import SCAN_ERRORS, object_keys, string_items  # noqa: E402

JSONC = """{
  // comment with "quotes" and { braces
  "env": {"TOKEN": "synthetic-\\"escaped\\"-value", "list": [1, {"a": "]"}]},
  /* block comment */
  "permissions": {"deny": ["Read(./.env)", 42, "Read(./secrets/**)",], "allow": []},
  "hooks": {"PreToolUse": [], "Stop": null},
}
"""


class ConfigScanTest(unittest.TestCase):
    def test_reads_requested_metadata_from_jsonc(self) -> None:
        self.assertEqual(string_items(JSONC, ("permissions", "deny")), ["Read(./.env)", "Read(./secrets/**)"])
        self.assertEqual(object_keys(JSONC, ("hooks",)), ["PreToolUse", "Stop"])

    def test_missing_or_wrongly_typed_paths_give_nothing(self) -> None:
        self.assertEqual(string_items(JSONC, ("permissions", "ask")), [])
        self.assertEqual(string_items(JSONC, ("env", "TOKEN")), [])
        self.assertEqual(object_keys(JSONC, ("permissions", "deny")), [])

    def test_a_repeated_key_keeps_its_last_value(self) -> None:
        text = '{"permissions": {"deny": ["Read(a)"]}, "permissions": {"deny": ["Read(b)"]}}'
        self.assertEqual(string_items(text, ("permissions", "deny")), ["Read(b)"])

    def test_malformed_input_raises(self) -> None:
        for text in ("", "[]", '{"a": 1', '{"a": 1} x', '{"a" 1}', '{"a": [1}', "{/* open", '{"a": "open}'):
            with self.subTest(text=text), self.assertRaises(SCAN_ERRORS):
                object_keys(text, ("a",))


if __name__ == "__main__":
    unittest.main()
