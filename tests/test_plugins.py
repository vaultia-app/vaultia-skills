"""Tests for scripts/build_plugins.py. Run with: python3 -m unittest discover -s tests"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_plugins  # noqa: E402
import plugin_metadata  # noqa: E402
import validate  # noqa: E402

SKILLS = [p.name for p in validate.discover_skills()]
PLUGINS = SKILLS + [build_plugins.BUNDLE_NAME]


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class BuildPluginsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name)
        build_plugins.build(cls.out, version="9.9.9")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_claude_plugins(self) -> None:
        for name in PLUGINS:
            with self.subTest(plugin=name):
                root = self.out / "plugins" / "claude" / name
                manifest = load(root / ".claude-plugin" / "plugin.json")
                self.assertEqual(manifest["name"], name)
                self.assertEqual(manifest["version"], "9.9.9")
                self.assertTrue(manifest["description"])
                self.assertTrue(manifest["displayName"].strip())
                self.assertTrue((root / manifest["icon"]).is_file())
                self.assertTrue((root / "skills").is_dir())

    def test_openai_plugins(self) -> None:
        for name in PLUGINS:
            with self.subTest(plugin=name):
                root = self.out / "plugins" / "openai" / name
                manifest = load(root / "plugin.json")
                self.assertEqual(manifest["name"], name)
                self.assertEqual(manifest["version"], "9.9.9")
                self.assertIn("com.openai", manifest["extensions"])
                self.assertFalse((root / ".codex-plugin").exists())

    def test_openai_plugins_are_branded(self) -> None:
        for name in PLUGINS:
            with self.subTest(plugin=name):
                root = self.out / "plugins" / "openai" / name
                interface = load(root / "plugin.json")["extensions"]["com.openai"]["interface"]
                for key in ("logo", "composerIcon", "composerIconDark"):
                    self.assertTrue(interface[key].startswith("./assets/brand/"))
                    self.assertTrue((root / interface[key]).is_file(), interface[key])
                self.assertRegex(interface["brandColor"], r"^#[0-9A-Fa-f]{6}$")

    def test_skill_copies_match_canonical_and_exclude_tests(self) -> None:
        for platform in build_plugins.PLATFORMS:
            for skill in SKILLS:
                with self.subTest(platform=platform, skill=skill):
                    copy = self.out / "plugins" / platform / skill / "skills" / skill
                    self.assertEqual(
                        (copy / "SKILL.md").read_text(),
                        (validate.SKILLS_DIR / skill / "SKILL.md").read_text(),
                    )
                    self.assertFalse((copy / "tests").exists())
                    self.assertEqual(validate.validate_skill(copy).errors, [])

    def test_bundle_contains_every_skill(self) -> None:
        for platform in build_plugins.PLATFORMS:
            skills_dir = self.out / "plugins" / platform / build_plugins.BUNDLE_NAME / "skills"
            self.assertEqual(sorted(p.name for p in skills_dir.iterdir()), sorted(SKILLS))

    def test_claude_marketplace(self) -> None:
        market = load(self.out / ".claude-plugin" / "marketplace.json")
        self.assertEqual(market["name"], build_plugins.MARKETPLACE_NAME)
        self.assertTrue(market["owner"]["name"])
        self.assertEqual([p["name"] for p in market["plugins"]], PLUGINS)
        for entry in market["plugins"]:
            self.assertTrue(entry["source"].startswith("./"))
            self.assertTrue((self.out / entry["source"] / ".claude-plugin" / "plugin.json").is_file())

    def test_openai_marketplace(self) -> None:
        market = load(self.out / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(market["name"], build_plugins.MARKETPLACE_NAME)
        self.assertEqual([p["name"] for p in market["plugins"]], PLUGINS)
        for entry in market["plugins"]:
            self.assertEqual(entry["source"]["source"], "local")
            self.assertTrue((self.out / entry["source"]["path"] / "plugin.json").is_file())
            self.assertIn("installation", entry["policy"])
            self.assertTrue(entry["category"])

    def test_rebuild_removes_stale_plugins(self) -> None:
        stale = self.out / "plugins" / "claude" / "removed-skill"
        stale.mkdir(parents=True)
        build_plugins.build(self.out, version="9.9.9")
        self.assertFalse(stale.exists())


    def test_keywords_are_per_skill(self) -> None:
        bundle = load(self.out / "plugins" / "claude" / build_plugins.BUNDLE_NAME / ".claude-plugin" / "plugin.json")
        for skill in SKILLS:
            with self.subTest(skill=skill):
                manifest = load(self.out / "plugins" / "claude" / skill / ".claude-plugin" / "plugin.json")
                self.assertEqual(manifest["keywords"], plugin_metadata.skill_keywords(skill))
                self.assertTrue(set(manifest["keywords"]) <= set(bundle["keywords"]))

    def test_marketplace_entries_match_plugin_manifests(self) -> None:
        market = load(self.out / ".claude-plugin" / "marketplace.json")
        for entry in market["plugins"]:
            with self.subTest(plugin=entry["name"]):
                manifest = load(self.out / entry["source"] / ".claude-plugin" / "plugin.json")
                for key in ("displayName", "description", "keywords"):
                    self.assertEqual(entry[key], manifest[key], key)


class MetadataTest(unittest.TestCase):
    """Every skill has listing metadata, and no metadata points at a removed skill."""

    def test_every_skill_has_metadata(self) -> None:
        for skill in SKILLS:
            with self.subTest(skill=skill):
                self.assertIn(skill, plugin_metadata.SKILL_KEYWORDS, "add keywords in scripts/plugin_metadata.py")
                self.assertIn(skill, plugin_metadata.OPENAI_LISTING, "add a listing in scripts/plugin_metadata.py")

    def test_no_metadata_for_unknown_skills(self) -> None:
        known = set(PLUGINS)
        for table in ("SKILL_KEYWORDS", "OPENAI_LISTING", "DISPLAY_NAMES"):
            for name in getattr(plugin_metadata, table):
                with self.subTest(table=table, name=name):
                    self.assertIn(name, known, f"{table} lists a skill that does not exist")

    def test_display_name(self) -> None:
        self.assertEqual(plugin_metadata.display_name("ui-ux-design"), "UI/UX Design")
        self.assertEqual(plugin_metadata.display_name("product-spec"), "Product Spec")
        self.assertEqual(plugin_metadata.display_name("api-design"), "API Design")

    def test_unknown_skill_falls_back(self) -> None:
        self.assertEqual(plugin_metadata.skill_keywords("new-skill"), ["new-skill"])
        self.assertEqual(plugin_metadata.bundle_keywords(["a", "a"]), ["a"])


class BundleIdentityTest(unittest.TestCase):
    """The bundle is listed as "Vaultia Skills" but keeps the ids that installs and releases depend on."""

    def test_metadata_identity(self) -> None:
        self.assertEqual(plugin_metadata.BUNDLE_DISPLAY_NAME, "Vaultia Skills")
        self.assertEqual(plugin_metadata.BUNDLE_NAME, "vaultia-skills")
        self.assertEqual(plugin_metadata.AUTHOR["name"], "Vaultia")
        self.assertEqual(plugin_metadata.NPM_PACKAGE_NAME, "@vaultia/skills")

    def test_generated_bundle_identity(self) -> None:
        name = plugin_metadata.BUNDLE_NAME
        claude = load(REPO_ROOT / "plugins" / "claude" / name / ".claude-plugin" / "plugin.json")
        openai = load(REPO_ROOT / "plugins" / "openai" / name / "plugin.json")
        interface = openai["extensions"]["com.openai"]["interface"]
        self.assertEqual((claude["name"], openai["name"]), (name, name))
        self.assertEqual(claude["displayName"], "Vaultia Skills")
        self.assertEqual(interface["displayName"], "Vaultia Skills")
        self.assertEqual(interface["developerName"], "Vaultia")
        package = load(REPO_ROOT / "package.json")
        self.assertEqual(package["name"], "@vaultia/skills")
        self.assertEqual(package["version"], build_plugins.project_version())
        self.assertEqual(claude["version"], build_plugins.project_version())

    def test_release_workflow_copies_the_bundle_zip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build_plugins.build(out, version="9.9.9")
            archives = {a.name for a in build_plugins.build_plugin_zips(out)}
        self.assertIn("vaultia-skills.zip", archives)
        workflow = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        self.assertIn("cp dist/plugins/vaultia-skills.zip release-assets/vaultia-plugin.zip", workflow)


class OpenAIListingLimitsTest(unittest.TestCase):
    """Generated OpenAI manifests stay within the ChatGPT directory limits."""

    LIMITS = plugin_metadata.OPENAI_LIMITS
    URL_FIELDS = ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL")

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        out = Path(cls._tmp.name)
        build_plugins.build(out, version="9.9.9")
        cls.manifests = {name: load(out / "plugins" / "openai" / name / "plugin.json") for name in PLUGINS}

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_text_lengths(self) -> None:
        for name, manifest in self.manifests.items():
            interface = manifest["extensions"]["com.openai"]["interface"]
            for field in ("displayName", "shortDescription", "longDescription", "developerName"):
                with self.subTest(plugin=name, field=field):
                    self.assertLessEqual(len(interface[field]), self.LIMITS[field])
            with self.subTest(plugin=name, field="defaultPrompt"):
                prompts = interface["defaultPrompt"]
                self.assertLessEqual(len(prompts), self.LIMITS["defaultPrompts"])
                self.assertEqual(len(prompts), len(set(prompts)), "prompts must be unique")
                for prompt in prompts:
                    self.assertLessEqual(len(prompt), self.LIMITS["defaultPrompt"])
            with self.subTest(plugin=name, field="keywords"):
                self.assertLessEqual(len(manifest["keywords"]), self.LIMITS["keywords"])

    def test_public_urls_and_license(self) -> None:
        for name, manifest in self.manifests.items():
            interface = manifest["extensions"]["com.openai"]["interface"]
            self.assertEqual(manifest["license"], plugin_metadata.LICENSE)
            for field in self.URL_FIELDS:
                with self.subTest(plugin=name, field=field):
                    self.assertTrue(interface[field].startswith("https://"))
                    self.assertLessEqual(len(interface[field]), 1024)

    def test_policy_pages_exist(self) -> None:
        prefix = f"{plugin_metadata.REPOSITORY_URL}/blob/main/"
        for url in (plugin_metadata.PRIVACY_POLICY_URL, plugin_metadata.TERMS_OF_SERVICE_URL):
            with self.subTest(url=url):
                self.assertTrue(url.startswith(prefix))
                self.assertTrue((REPO_ROOT / url.removeprefix(prefix)).is_file(), f"missing {url}")


class ZipTest(unittest.TestCase):
    def test_zip_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            archives = build_plugins.build_zips(Path(tmp))
            self.assertEqual(sorted(a.stem for a in archives), sorted(SKILLS))
            for archive in archives:
                with zipfile.ZipFile(archive) as zf:
                    names = zf.namelist()
                self.assertIn(f"{archive.stem}/SKILL.md", names)
                self.assertIn(f"{archive.stem}/LICENSE", names)
                self.assertTrue(all(n.startswith(f"{archive.stem}/") for n in names))
                self.assertFalse(any("/tests/" in n for n in names))


class PluginZipTest(unittest.TestCase):
    def test_plugin_zip_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build_plugins.build(out, version="9.9.9")
            archives = build_plugins.build_plugin_zips(out)
            expected = set(PLUGINS)
            self.assertEqual({a.stem for a in archives}, expected)
            for archive in archives:
                with zipfile.ZipFile(archive) as zf:
                    names = zf.namelist()
                    manifest = json.loads(zf.read(".codex-plugin/plugin.json"))
                    claude = json.loads(zf.read(".claude-plugin/plugin.json"))
                    cursor = json.loads(zf.read(".cursor-plugin/plugin.json"))
                self.assertIn(manifest["name"], PLUGINS)
                self.assertEqual(manifest["skills"], "./skills/")
                interface = manifest["interface"]
                for key in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
                    self.assertTrue(interface[key].strip(), key)
                self.assertTrue(interface["defaultPrompt"])
                self.assertNotIn("plugin.json", names)
                self.assertIn("LICENSE", names)
                self.assertTrue(any(n.startswith("skills/") and n.endswith("/SKILL.md") for n in names))
                logo = manifest["interface"]["logo"].removeprefix("./")
                self.assertIn(logo, names)
                self.assertEqual(claude["name"], manifest["name"])
                self.assertEqual(claude["displayName"], interface["displayName"])
                self.assertIn(claude["icon"].removeprefix("./"), names)
                self.assertEqual(cursor["name"], manifest["name"])
                self.assertIn(cursor["logo"].removeprefix("./"), names)


class HelpersTest(unittest.TestCase):
    def test_short_description(self) -> None:
        self.assertEqual(build_plugins.short_description("Do X — and more. Use when Y."), "Do X.")
        self.assertEqual(build_plugins.short_description("Do X. Use when Y."), "Do X.")

    def test_repository_generated_files_are_current(self) -> None:
        self.assertEqual(build_plugins.check(), [], "run: python3 scripts/build_plugins.py")


if __name__ == "__main__":
    unittest.main()
