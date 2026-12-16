#!/usr/bin/env python3
"""Build platform plugins and marketplaces from the canonical skills/.

Generated output (never edit by hand):

  plugins/claude/<plugin>/.claude-plugin/plugin.json   Claude Code plugin
  plugins/claude/<plugin>/skills/<skill>/...
  plugins/openai/<plugin>/plugin.json                  Codex / ChatGPT plugin
  plugins/openai/<plugin>/skills/<skill>/...
  plugins/openai/<plugin>/assets/brand/...             icons from the brand kit
  .claude-plugin/marketplace.json                      Claude Code marketplace
  .agents/plugins/marketplace.json                     Codex / ChatGPT marketplace
  package.json                                         npm package for the CLI (see npm_package.py)
  dist/skills/<skill>.zip                              (--zip) skill upload (claude.ai)
  dist/plugins/<display-name>.zip                      (--zip) plugin upload for both ChatGPT / Codex
                                                       and Claude Desktop / claude.ai

One plugin is built per skill, plus a bundle plugin containing every skill.
Display names, keywords, and store listing text live in plugin_metadata.py.

Usage:
  python3 scripts/build_plugins.py           # regenerate plugins and marketplaces
  python3 scripts/build_plugins.py --zip     # also build dist/skills/*.zip and dist/plugins/*.zip
  python3 scripts/build_plugins.py --check   # fail if generated files are stale

Standard library only.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate  # noqa: E402
from npm_package import npm_manifest  # noqa: E402

from plugin_metadata import (  # noqa: E402
    AUTHOR,
    BUNDLE_DESCRIPTION,
    BUNDLE_DISPLAY_NAME,
    BUNDLE_NAME,
    CLAUDE_CATEGORY,
    LICENSE,
    MARKETPLACE_DESCRIPTION,
    MARKETPLACE_NAME,
    OPENAI_CAPABILITIES,
    OPENAI_CATEGORY,
    OPENAI_LISTING,
    OPENAI_PLUGIN_SCHEMA,
    PRIVACY_POLICY_URL,
    REPOSITORY_URL,
    SUPPORT_URL,
    TERMS_OF_SERVICE_URL,
    WEBSITE_URL,
    bundle_keywords,
    display_name,
    skill_keywords,
)

# OpenAI plugin branding: `interface-snippet.json` lists the interface fields
# (logo, composer icons, brand colors); each "./assets/brand/<file>" it names is
# copied from this folder into every OpenAI plugin.
OPENAI_BRAND_DIR = Path("assets") / "vaultia-brand-kit" / "openai"
OPENAI_BRAND_SNIPPET = "interface-snippet.json"
PLUGIN_BRAND_PREFIX = "./assets/brand/"

# Skill content that is not shipped inside plugins or zips.
EXCLUDED_FROM_DISTRIBUTION = ("tests", "__pycache__", ".DS_Store")
# The MIT notice must travel with every distributed copy: each plugin and skill zip gets it.
LICENSE_FILE = REPO_ROOT / "LICENSE"

GENERATED_PATHS = (
    Path("plugins"),
    Path(".claude-plugin") / "marketplace.json",
    Path(".agents") / "plugins" / "marketplace.json",
    Path("package.json"),
)


# ---------------------------------------------------------------- metadata

def project_version(root: Path = REPO_ROOT) -> str:
    match = re.search(r'^version\s*=\s*"([^"]+)"', (root / "pyproject.toml").read_text(), re.M)
    if not match:
        raise SystemExit("version not found in pyproject.toml")
    return match.group(1)


def read_skill(skill_dir: Path) -> dict[str, str]:
    block, _ = validate.split_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    return validate.parse_frontmatter(block or "")


def short_description(description: str) -> str:
    """First clause of a skill description, suitable for a plugin listing."""
    text = re.split(r" — |(?<=\.)\s", description, maxsplit=1)[0].strip().rstrip(".")
    return text + "."


# ---------------------------------------------------------------- writers

def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def copy_skill(skill_dir: Path, destination: Path) -> None:
    shutil.copytree(skill_dir, destination, ignore=shutil.ignore_patterns(*EXCLUDED_FROM_DISTRIBUTION))


def claude_manifest(spec: dict, version: str, icon: str | None = None) -> dict:
    manifest = {
        "name": spec["name"],
        "displayName": spec["display_name"],
        "version": version,
        "description": spec["description"],
        "author": AUTHOR,
        "homepage": WEBSITE_URL,
        "repository": REPOSITORY_URL,
        "license": LICENSE,
        "keywords": spec["keywords"],
    }
    if icon:
        # Read by Anthropic's plugin directory only; Claude Code ignores it.
        manifest["icon"] = icon
    return manifest


def openai_branding(root: Path = REPO_ROOT) -> tuple[dict, list[Path]]:
    """Return the interface fields and source image files for OpenAI plugins."""
    brand_dir = root / OPENAI_BRAND_DIR
    snippet = brand_dir / OPENAI_BRAND_SNIPPET
    if not snippet.is_file():
        return {}, []
    interface = json.loads(snippet.read_text(encoding="utf-8"))["interface"]
    files = []
    for key, value in interface.items():
        if isinstance(value, str) and value.startswith(PLUGIN_BRAND_PREFIX):
            source = brand_dir / value[len(PLUGIN_BRAND_PREFIX):]
            if not source.is_file():
                raise SystemExit(f"brand file for interface.{key} not found: {source}")
            files.append(source)
    return interface, files


def openai_manifest(spec: dict, version: str, branding: dict | None = None) -> dict:
    description = spec["description"]
    listing = OPENAI_LISTING.get(spec["name"], {})
    return {
        "$schema": OPENAI_PLUGIN_SCHEMA,
        "name": spec["name"],
        "version": version,
        "description": description,
        "author": AUTHOR,
        "homepage": WEBSITE_URL,
        "repository": REPOSITORY_URL,
        "license": LICENSE,
        "keywords": spec["keywords"],
        "extensions": {
            "com.openai": {
                "interface": {
                    "displayName": spec["display_name"],
                    "shortDescription": listing.get("shortDescription", description),
                    "longDescription": listing.get("longDescription", description),
                    "developerName": AUTHOR["name"],
                    "category": OPENAI_CATEGORY,
                    "capabilities": OPENAI_CAPABILITIES,
                    "defaultPrompt": listing.get("defaultPrompt", []),
                    "websiteURL": WEBSITE_URL,
                    "supportURL": SUPPORT_URL,
                    "privacyPolicyURL": PRIVACY_POLICY_URL,
                    "termsOfServiceURL": TERMS_OF_SERVICE_URL,
                    **(branding or {}),
                }
            }
        },
    }


def plan_plugins(skill_dirs: list[Path]) -> list[dict]:
    """Return plugin specs: one per skill plus the bundle."""
    plugins = []
    for skill_dir in skill_dirs:
        meta = read_skill(skill_dir)
        plugins.append({
            "name": meta["name"],
            "display_name": display_name(meta["name"]),
            "description": short_description(meta["description"]),
            "keywords": skill_keywords(meta["name"]),
            "skills": [skill_dir],
        })
    plugins.append({
        "name": BUNDLE_NAME,
        "display_name": BUNDLE_DISPLAY_NAME,
        "description": BUNDLE_DESCRIPTION,
        "keywords": bundle_keywords([p["name"] for p in plugins]),
        "skills": skill_dirs,
    })
    return plugins


def build(out: Path, skills_root: Path = validate.SKILLS_DIR, version: str | None = None,
          brand_root: Path = REPO_ROOT) -> list[dict]:
    """Generate plugins and marketplaces into `out`. Returns the plugin specs."""
    version = version or project_version()
    branding, brand_files = openai_branding(brand_root)
    skill_dirs = validate.discover_skills(skills_root)
    if not skill_dirs:
        raise SystemExit("no skills found")

    failures = [r for r in map(validate.validate_skill, skill_dirs) if not r.ok]
    if failures:
        names = ", ".join(r.skill for r in failures)
        raise SystemExit(f"invalid skills, run scripts/validate.py: {names}")

    plugins_root = out / "plugins"
    for platform in ("claude", "openai"):
        shutil.rmtree(plugins_root / platform, ignore_errors=True)

    plugins = plan_plugins(skill_dirs)
    for spec in plugins:
        name = spec["name"]

        claude_dir = plugins_root / "claude" / name
        claude_icon = branding.get("logo")
        write_json(claude_dir / ".claude-plugin" / "plugin.json",
                   claude_manifest(spec, version, claude_icon))
        if claude_icon:
            source = next(f for f in brand_files if f.name == Path(claude_icon).name)
            target = claude_dir / claude_icon
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)

        openai_dir = plugins_root / "openai" / name
        write_json(openai_dir / "plugin.json",
                   openai_manifest(spec, version, branding))
        for source in brand_files:
            target = openai_dir / "assets" / "brand" / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)

        for skill_dir in spec["skills"]:
            copy_skill(skill_dir, claude_dir / "skills" / skill_dir.name)
            copy_skill(skill_dir, openai_dir / "skills" / skill_dir.name)
        for plugin_dir in (claude_dir, openai_dir):
            shutil.copyfile(LICENSE_FILE, plugin_dir / "LICENSE")

    write_json(out / ".claude-plugin" / "marketplace.json", {
        "name": MARKETPLACE_NAME,
        "description": MARKETPLACE_DESCRIPTION,
        "owner": AUTHOR,
        "metadata": {"version": version},
        "plugins": [
            {
                "name": spec["name"],
                "displayName": spec["display_name"],
                "source": f"./plugins/claude/{spec['name']}",
                "description": spec["description"],
                "version": version,
                "category": CLAUDE_CATEGORY,
                "keywords": spec["keywords"],
            }
            for spec in plugins
        ],
    })

    write_json(out / ".agents" / "plugins" / "marketplace.json", {
        "name": MARKETPLACE_NAME,
        "interface": {"displayName": BUNDLE_DISPLAY_NAME},
        "plugins": [
            {
                "name": spec["name"],
                "source": {"source": "local", "path": f"./plugins/openai/{spec['name']}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": OPENAI_CATEGORY,
            }
            for spec in plugins
        ],
    })

    write_json(out / "package.json", npm_manifest(version, plugins[-1]["keywords"]))
    return plugins


def codex_manifest(portable: dict) -> dict:
    """Convert a portable OpenAI manifest to the native `.codex-plugin/plugin.json` shape."""
    manifest = {k: v for k, v in portable.items() if k not in ("$schema", "extensions")}
    manifest["skills"] = "./skills/"
    manifest["interface"] = portable["extensions"]["com.openai"]["interface"]
    return manifest


def plugin_zip_name(portable: dict) -> str:
    """Upload file name from the display name: "Vaultia Skills" -> vaultia-skills, "Product Spec" -> product-spec."""
    display = portable["extensions"]["com.openai"]["interface"]["displayName"]
    return re.sub(r"[^a-z0-9]+", "-", display.lower()).strip("-")


def build_plugin_zips(out: Path) -> list[Path]:
    """Zip each plugin once for upload in ChatGPT / Codex and Claude.

    Archive root = plugin root: `.codex-plugin/plugin.json` (ChatGPT / Codex),
    `.claude-plugin/plugin.json` (Claude), and the shared `skills/` and `assets/`.
    Each platform reads only its own manifest folder. Run after build().
    """
    dist = out / "dist" / "plugins"
    shutil.rmtree(dist, ignore_errors=True)
    dist.mkdir(parents=True)
    archives = []
    for plugin_dir in sorted(p for p in (out / "plugins" / "openai").iterdir() if p.is_dir()):
        portable = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
        archive = dist / f"{plugin_zip_name(portable)}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(".codex-plugin/plugin.json",
                        json.dumps(codex_manifest(portable), indent=2, ensure_ascii=False) + "\n")
            zf.write(out / "plugins" / "claude" / plugin_dir.name / ".claude-plugin" / "plugin.json",
                     ".claude-plugin/plugin.json")
            for path in sorted(plugin_dir.rglob("*")):
                rel = path.relative_to(plugin_dir)
                if path.is_dir() or rel == Path("plugin.json") or any(
                        part in EXCLUDED_FROM_DISTRIBUTION for part in rel.parts):
                    continue
                zf.write(path, rel)
        archives.append(archive)
    return archives


def build_zips(out: Path, skills_root: Path = validate.SKILLS_DIR) -> list[Path]:
    """Zip each skill as <skill>/SKILL.md ... for upload to claude.ai or ChatGPT."""
    dist = out / "dist" / "skills"
    shutil.rmtree(dist, ignore_errors=True)
    dist.mkdir(parents=True)
    archives = []
    for skill_dir in validate.discover_skills(skills_root):
        archive = dist / f"{skill_dir.name}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(skill_dir.rglob("*")):
                rel = path.relative_to(skill_dir)
                if path.is_dir() or any(part in EXCLUDED_FROM_DISTRIBUTION for part in rel.parts):
                    continue
                zf.write(path, Path(skill_dir.name) / rel)
            zf.write(LICENSE_FILE, Path(skill_dir.name) / "LICENSE")
        archives.append(archive)
    return archives


# ---------------------------------------------------------------- check

def diff_trees(expected: Path, actual: Path) -> list[str]:
    """List relative paths that differ between two files or directory trees."""
    if expected.is_file() or actual.is_file():
        if not (expected.is_file() and actual.is_file()):
            return [str(actual)]
        return [] if filecmp.cmp(expected, actual, shallow=False) else [str(actual)]
    if not actual.is_dir():
        return [str(actual)]
    comparison = filecmp.dircmp(expected, actual, ignore=["__pycache__", ".DS_Store"])
    problems = [str(actual / n) for n in comparison.left_only + comparison.right_only + comparison.funny_files]
    for name in comparison.common_files:
        if not filecmp.cmp(expected / name, actual / name, shallow=False):
            problems.append(str(actual / name))
    for name in comparison.common_dirs:
        problems.extend(diff_trees(expected / name, actual / name))
    return problems


def check(root: Path = REPO_ROOT) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        expected = Path(tmp)
        build(expected, root / "skills", project_version(root), brand_root=root)
        problems: list[str] = []
        for rel in GENERATED_PATHS:
            for platform_dir in ([rel / "claude", rel / "openai"] if rel == Path("plugins") else [rel]):
                problems.extend(
                    str(Path(p).relative_to(expected) if p.startswith(str(expected)) else Path(p).relative_to(root))
                    for p in diff_trees(expected / platform_dir, root / platform_dir)
                )
        return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build plugins and marketplaces from skills/.")
    parser.add_argument("--check", action="store_true", help="fail if generated files are out of date")
    parser.add_argument("--zip", action="store_true", help="also build skill zips and plugin zips under dist/")
    args = parser.parse_args(argv)

    if args.check:
        problems = check()
        if problems:
            print("Generated plugins are out of date. Run: python3 scripts/build_plugins.py")
            for path in problems:
                print(f"  stale: {path}")
            return 1
        print("Generated plugins are up to date.")
        return 0

    plugins = build(REPO_ROOT)
    for spec in plugins:
        skills = ", ".join(p.name for p in spec["skills"])
        print(f"built {spec['name']}  [{skills}]")
    print("wrote .claude-plugin/marketplace.json, .agents/plugins/marketplace.json, and package.json")
    if args.zip:
        for archive in build_zips(REPO_ROOT) + build_plugin_zips(REPO_ROOT):
            print(f"zipped {archive.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
