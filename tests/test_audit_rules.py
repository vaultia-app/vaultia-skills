"""Tests for skills/agent-tools/scripts/audit_rules.py, on small fixture repositories."""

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

    def test_secret_values_are_not_scanned_or_returned(self) -> None:
        secret = "sk-" + "a1B2c3D4e5F6g7H8i9J0k1L2"
        make_repo(self.root, {"AGENTS.md": "x\n", "CLAUDE.md": f"@AGENTS.md\napi_key = \"{secret}\"\n"})
        output = json.dumps(audit_rules.audit(self.root))
        self.assertNotIn("secret-like-value", output)
        self.assertNotIn(secret, output)

    def test_sensitive_files_are_listed_but_never_opened(self) -> None:
        make_repo(self.root, {
            "AGENTS.md": "x\n", ".env": "TOKEN=hidden-env-value\n", "app/.env.local": "A=hidden-local\n",
            ".env.example": "TOKEN=\n", "secrets/prod.json": "{\"k\": \"hidden-json\"}",
            "certs/server.key": "hidden-key", ".aws/credentials": "hidden-aws",
        })
        opened: list[str] = []
        original = Path.read_text

        def recording(path, *args, **kwargs):
            opened.append(Path(path).name)
            return original(path, *args, **kwargs)

        with mock.patch.object(Path, "read_text", recording):
            result = audit_rules.audit(self.root)
        self.assertEqual(sorted(result["sensitive_paths"]),
                         [".aws/", ".env", "app/.env.local", "certs/server.key", "secrets/"])
        self.assertFalse({".env", ".env.local", "prod.json", "server.key", "credentials"} & set(opened))
        output = json.dumps(result)
        for value in ("hidden-env-value", "hidden-local", "hidden-json", "hidden-key", "hidden-aws"):
            self.assertNotIn(value, output)
        unprotected = sorted(f["path"] for f in result["findings"] if f["check"] == "sensitive-path-no-deny-rule")
        self.assertEqual(unprotected, sorted(result["sensitive_paths"]))

    def test_deny_rules_protect_sensitive_paths(self) -> None:
        found = self.checks({
            "AGENTS.md": "x\n", ".env": "A=1\n", "app/.env.local": "A=1\n", "secrets/prod.json": "{}",
            ".claude/settings.json": json.dumps({"permissions": {"deny": [
                "Read(./.env)", "Read(**/.env.*)", "Read(./secrets/**)"]}}),
        })
        self.assertNotIn("sensitive-path-no-deny-rule", found)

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

    @unittest.skipIf(os.name == "nt", "symlinks need extra privileges on Windows")
    def test_symlink_outside_repository_is_not_read(self) -> None:
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "notes.md"
            target.write_text("outside-only-text `missing/file.md`\n", encoding="utf-8")
            (Path(outside) / "mcp.json").write_text(json.dumps({"mcpServers": {"outside-server": {}}}))
            make_repo(self.root, {"AGENTS.md": "x\n"})
            (self.root / "docs" / "rules").mkdir(parents=True)
            os.symlink(target, self.root / "docs" / "rules" / "notes.md")
            os.symlink(Path(outside) / "mcp.json", self.root / ".mcp.json")
            result = audit_rules.audit(self.root)
        entry = next(e for e in result["inventory"] if e["path"] == "docs/rules/notes.md")
        self.assertEqual((entry["lines"], entry.get("not_read")), (0, "symlink target outside the repository"))
        self.assertIn("symlink-not-read", {f["check"] for f in result["findings"]})
        output = json.dumps(result)
        self.assertNotIn("outside-only-text", output)
        self.assertNotIn(outside, output)
        self.assertEqual((result["mcp_servers"], result["mcp_configs_unreadable"]), ([], [".mcp.json"]))

    def test_globs_leaving_the_repository_are_not_checked(self) -> None:
        found = self.checks({"AGENTS.md": "x\n", ".claude/rules/a.md": "---\npaths:\n  - \"../other/**\"\n"
                             "  - \"src/**/*.ts\"\n---\n- x\n", "src/app.ts": ""})
        self.assertNotIn("glob-matches-nothing", found)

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
        self.assertEqual(result["mcp_configs_unreadable"], [".cursor/mcp.json"])
        self.assertNotIn("sk-hidden-value", json.dumps(result))

    def test_cli_rejects_missing_directory(self) -> None:
        self.assertEqual(audit_rules.main([str(self.root / "nope")]), 2)


if __name__ == "__main__":
    unittest.main()
