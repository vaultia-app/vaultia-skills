'use strict';

const fs = require('node:fs');
const path = require('node:path');

const { skillsFolder } = require('./agents');
const { copyDir } = require('./copy');

/**
 * Plan one step per (agent, skill). An existing skill folder is replaced only
 * with `force`, so local edits are never overwritten by accident.
 * Returns [{ agent, skill, target, action }] with action "install", "replace", or "skip".
 */
function planInstall({ agents, skills, root, force }) {
  const steps = [];
  for (const agent of agents) {
    for (const skill of skills) {
      const target = path.join(skillsFolder(agent, root), skill);
      const exists = fs.existsSync(target);
      const action = !exists ? 'install' : force ? 'replace' : 'skip';
      steps.push({ agent, skill, target, action });
    }
  }
  return steps;
}

/** Carry out the planned steps, copying from the bundled skills folder. */
function applyInstall(steps, sourceDir) {
  for (const step of steps) {
    if (step.action === 'skip') continue;
    if (step.action === 'replace') fs.rmSync(step.target, { recursive: true, force: true });
    copyDir(path.join(sourceDir, step.skill), step.target);
  }
}

module.exports = { planInstall, applyInstall };
