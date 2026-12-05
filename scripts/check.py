#!/usr/bin/env python3
"""Run every repository check in CI order; exit 0 only when all pass.

Steps:
  1. validate.py                   skill structure and frontmatter
  2. build_plugins.py --check      generated plugins and marketplaces are current
  3. sync_templates.py --check     bundled templates match vaultia-templates@main (needs network)
  4. unittest discover -s tests    the test suite
  5. node --test cli/test/*.test.js  the npm CLI tests (needs Node.js 22+)

Stops at the first failing step. Run `python3 scripts/build_plugins.py` first
after changing skills/ or scripts/plugin_metadata.py.

Usage:
  python3 scripts/check.py

Standard library only.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

PYTHON = sys.executable

STEPS = (
    ("validate skills", [PYTHON, "scripts/validate.py"]),
    ("generated plugins", [PYTHON, "scripts/build_plugins.py", "--check"]),
    ("bundled templates", [PYTHON, "scripts/sync_templates.py", "--check"]),
    ("tests", [PYTHON, "-m", "unittest", "discover", "-s", "tests"]),
    ("cli tests", ["node", "--test", "cli/test/*.test.js"]),
)


def main() -> int:
    for label, command in STEPS:
        print(f"==> {label}", flush=True)
        try:
            returncode = subprocess.run(command, cwd=REPO_ROOT).returncode
        except FileNotFoundError:
            print(f"{command[0]} not found; install it to run this step", file=sys.stderr)
            returncode = 1
        if returncode != 0:
            print(f"FAILED: {label}", file=sys.stderr)
            return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
