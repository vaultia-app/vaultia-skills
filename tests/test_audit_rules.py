"""Tests for skills/agent-tools/scripts/audit_rules.py, on small fixture repositories."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "agent-tools" / "scripts"))

import audit_rules  # noqa: E402


def make_repo(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class AuditRulesTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def checks(self, files: dict[str, str]) -> dict[str, list[dict]]:
        make_repo(self.root, files)
        result = audit_rules.audit(self.root)
        grouped: dict[str, list[dict]] = {}
        for item in result["findings"]:
            grouped.setdefault(item["check"], []).append(item)
        return grouped

    def test_clean_repository_has_no_findings(self) -> None:
        found = self.checks({
            "AGENTS.md": "# Agents\n- Run `make check`; see [db rules](docs/rules/db.md).\n",
            "CLAUDE.md": "@AGENTS.md\n",
            "Makefile": "check:\n",
            "docs/rules/db.md": "---\npaths:\n  - \"migrations/**\"\n---\n- Never edit applied migrations.\n",
            "migrations/001.sql": "",
        })
        self.assertEqual(found, {})

    def test_inventory_counts_lines_and_kinds(self) -> None:
        make_repo(self.root, {"AGENTS.md": "a\nb\n", "README.md": "x\n", "node_modules/x/AGENTS.md": "skip\n"})
        result = audit_rules.audit(self.root)
        self.assertEqual({e["path"]: (e["kind"], e["lines"]) for e in result["inventory"]},
                         {"AGENTS.md": ("rule", 2), "README.md": ("context", 1)})

    def test_docs_linked_from_agents_md_are_inventoried(self) -> None:
        make_repo(self.root, {
            "AGENTS.md": "Read `docs/guide.md` and [style](docs/style.md#tone). Ignore `docs/gone.md`.\n",
            "docs/guide.md": "a\n", "docs/style.md": "b\n", "docs/other.md": "c\n",
        })
        kinds = {e["path"]: e["kind"] for e in audit_rules.audit(self.root)["inventory"]}
        self.assertEqual(kinds, {"AGENTS.md": "rule", "docs/guide.md": "linked", "docs/style.md": "linked"})

    def test_missing_and_long_agents_md(self) -> None:
        self.assertIn("agents-md-missing", self.checks({"README.md": "hi\n"}))
        long_text = "\n".join(f"- rule {i}" for i in range(audit_rules.AGENTS_MD_MAX_LINES + 5))
        self.assertIn("agents-md-too-long", self.checks({"AGENTS.md": long_text}))

    def test_long_topic_file(self) -> None:
        text = "\n".join(f"- rule {i}" for i in range(audit_rules.RULE_FILE_MAX_LINES + 1))
        found = self.checks({"AGENTS.md": "x\n", "docs/rules/big.md": text})
        self.assertEqual(found["file-too-long"][0]["path"], "docs/rules/big.md")

    def test_claude_md_with_content(self) -> None:
        found = self.checks({"AGENTS.md": "x\n", "CLAUDE.md": "@AGENTS.md\n\nAlways use tabs.\n"})
        self.assertEqual(found["claude-md-not-pointer"][0]["line"], 3)

    def test_stale_links_and_paths(self) -> None:
        found = self.checks({
            "AGENTS.md": "See [old](docs/old.md). Edit `src/config.ts` and `lib/`.\n```\n`ignored/in-fence.md`\n```\n",
            "src/app.ts": "",
        })
        self.assertEqual([f["detail"] for f in found["broken-link"]], ["docs/old.md"])
        self.assertEqual(sorted(f["detail"] for f in found["missing-path"]), ["lib/", "src/config.ts"])

    def test_bare_dotfile_names_are_not_paths(self) -> None:
        found = self.checks({"AGENTS.md": "Never read `.env` or `.env.local` files.\n"})
        self.assertNotIn("missing-path", found)

    def test_paths_relative_to_a_subfolder_are_accepted(self) -> None:
        found = self.checks({"AGENTS.md": "Cases live in `tests/cases.json`.\n", "pkg/a/tests/cases.json": "{}"})
        self.assertNotIn("missing-path", found)

    def test_glob_matching_nothing(self) -> None:
        found = self.checks({"AGENTS.md": "x\n", ".claude/rules/api.md": "---\npaths: [\"api/**/*.go\"]\n---\n- x\n"})
        self.assertEqual(found["glob-matches-nothing"][0]["detail"], "api/**/*.go")

    def test_duplicate_line_across_files(self) -> None:
        line = "- Never commit generated files under the dist folder of any package.\n"
        found = self.checks({"AGENTS.md": line, ".github/copilot-instructions.md": "# Rules\n" + line})
        self.assertEqual(found["duplicate-line"][0]["path"], ".github/copilot-instructions.md")

    def test_secret_value_is_not_reported(self) -> None:
        secret = "sk-" + "a1B2c3D4e5F6g7H8i9J0k1L2"
        make_repo(self.root, {"AGENTS.md": "x\n", "CLAUDE.md": f"@AGENTS.md\napi_key = \"{secret}\"\n"})
        output = json.dumps(audit_rules.audit(self.root))
        self.assertIn("secret-like-value", output)
        self.assertNotIn(secret, output)

    def test_writing_hints(self) -> None:
        found = self.checks({"AGENTS.md": "- Migrated on 2025-03-01 to v1.2.3.\n- TODO: add lint rule.\n"})
        for check in ("hint-date", "hint-version-number", "hint-status-marker"):
            self.assertIn(check, found)

    @unittest.skipIf(os.name == "nt", "symlinks need extra privileges on Windows")
    def test_broken_symlink(self) -> None:
        make_repo(self.root, {"AGENTS.md": "x\n"})
        (self.root / ".claude" / "rules").mkdir(parents=True)
        os.symlink("../../docs/rules/gone.md", self.root / ".claude" / "rules" / "gone.md")
        found = {f["check"] for f in audit_rules.audit(self.root)["findings"]}
        self.assertIn("broken-symlink", found)

    def test_protection_summary(self) -> None:
        make_repo(self.root, {
            "AGENTS.md": "x\n",
            ".claude/settings.json": json.dumps({"permissions": {"deny": ["Read(./.env)"]},
                                                  "hooks": {"PreToolUse": []}}),
        })
        protection = audit_rules.audit(self.root)["protection"]
        self.assertEqual(protection["deny_rules"], 1)
        self.assertEqual(protection["hooks"], ["PreToolUse"])

    def test_mcp_servers_are_listed_by_name_only(self) -> None:
        make_repo(self.root, {
            "AGENTS.md": "x\n",
            ".mcp.json": json.dumps({"mcpServers": {"context7": {"env": {"API_KEY": "sk-hidden-value"}}}}),
            ".vscode/mcp.json": json.dumps({"servers": {"playwright": {}}}),
            ".cursor/mcp.json": "{not json",
            ".codex/config.toml": ('[mcp_servers.codegraph]\ncommand = "x"\n'
                                   '[mcp_servers.codegraph.env]\nTOKEN = "y"\n[mcp_servers."docs.v2"]\n'),
        })
        result = audit_rules.audit(self.root)
        self.assertEqual(result["mcp_servers"], [
            {"name": "context7", "file": ".mcp.json"},
            {"name": "playwright", "file": ".vscode/mcp.json"},
            {"name": "codegraph", "file": ".codex/config.toml"},
            {"name": "docs.v2", "file": ".codex/config.toml"},
        ])
        self.assertNotIn("sk-hidden-value", json.dumps(result))

    def test_cli_rejects_missing_directory(self) -> None:
        self.assertEqual(audit_rules.main([str(self.root / "nope")]), 2)


if __name__ == "__main__":
    unittest.main()
