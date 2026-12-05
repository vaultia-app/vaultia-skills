'use strict';

const { AGENTS, DEFAULT_AGENTS } = require('./agents');

function helpText() {
  const agents = Object.entries(AGENTS)
    .map(([name, { label, folder }]) => `  ${name.padEnd(8)}${label.padEnd(13)}${folder}/`)
    .join('\n');
  return `Install Vaultia Agent Skills into your AI coding agents.

Usage:
  npx @vaultia/skills install [skill...] [options]
  npx @vaultia/skills list

Commands:
  install   Copy skills into each agent's skill folder (all skills when none are named)
  list      Show the skills in this package

Options:
  -a, --agent <name>   claude, codex, cursor, or all; repeat or comma-separate (default: ${DEFAULT_AGENTS.join(', ')})
  -g, --global         Install under your home folder, for every project
      --dir <path>     Project folder to install into (default: current folder)
  -f, --force          Replace skills that are already installed (local edits are lost)
      --dry-run        Show what would change without writing anything
  -h, --help           Show this help
  -v, --version        Show the package version

Skill folders (under the project folder, or your home folder with --global):
${agents}

Examples:
  npx @vaultia/skills install
  npx @vaultia/skills install product-spec --agent claude,cursor
  npx @vaultia/skills install --agent all --global --force
`;
}

module.exports = { helpText };
