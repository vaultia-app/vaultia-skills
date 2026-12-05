'use strict';

const path = require('node:path');

// Skill folder of each agent, relative to the project root (default) or the
// home directory (--global). Each skill is copied to <folder>/<skill>/.
const AGENTS = {
  claude: { label: 'Claude Code', folder: path.join('.claude', 'skills') },
  codex: { label: 'Codex', folder: path.join('.agents', 'skills') },
  cursor: { label: 'Cursor', folder: path.join('.cursor', 'skills') },
};

const AGENT_NAMES = Object.keys(AGENTS);
const DEFAULT_AGENTS = ['claude'];

/** Expand "all" and reject unknown names. Returns names in AGENTS order. */
function resolveAgents(names) {
  const wanted = names.length ? names : DEFAULT_AGENTS;
  if (wanted.includes('all')) return [...AGENT_NAMES];
  const unknown = wanted.filter((name) => !AGENTS[name]);
  if (unknown.length) {
    throw new Error(`unknown agent: ${unknown.join(', ')} (choose ${AGENT_NAMES.join(', ')}, or all)`);
  }
  return AGENT_NAMES.filter((name) => wanted.includes(name));
}

/** Absolute skill folder for one agent under a root directory. */
function skillsFolder(agent, root) {
  return path.join(root, AGENTS[agent].folder);
}

module.exports = { AGENTS, AGENT_NAMES, DEFAULT_AGENTS, resolveAgents, skillsFolder };
