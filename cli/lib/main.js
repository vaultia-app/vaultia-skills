'use strict';

const os = require('node:os');
const path = require('node:path');

const { AGENTS, resolveAgents } = require('./agents');
const { parseArgs } = require('./args');
const { BUNDLED_SKILLS_DIR, listSkills, packageVersion, selectSkills } = require('./catalog');
const { helpText } = require('./help');
const { applyInstall, planInstall } = require('./install');

const VERBS = { install: 'installed', replace: 'replaced', skip: 'skipped (already installed; use --force to replace)' };

function runInstall(options, io, sourceDir) {
  const agents = resolveAgents(options.agents);
  const skills = selectSkills(options.skills, listSkills(sourceDir));
  const root = options.global ? io.home : path.resolve(io.cwd, options.dir || '.');
  const steps = planInstall({ agents, skills, root, force: options.force });
  if (!options.dryRun) applyInstall(steps, sourceDir);

  const prefix = options.dryRun ? '[dry run] ' : '';
  for (const step of steps) {
    io.out(`${prefix}${AGENTS[step.agent].label}: ${step.skill} ${VERBS[step.action]} -> ${step.target}`);
  }
  const changed = steps.filter((s) => s.action !== 'skip').length;
  if (!options.dryRun && changed) io.out('Done. Start a new agent session to load the skills.');
  return 0;
}

/**
 * Run the CLI. `io` = { cwd, home, out(line), err(line) }; returns the exit code.
 * `sourceDir` is overridable for tests.
 */
function main(argv, io = defaultIo(), sourceDir = BUNDLED_SKILLS_DIR) {
  try {
    const options = parseArgs(argv);
    if (options.version) {
      io.out(packageVersion());
      return 0;
    }
    if (options.help || options.command === null || options.command === 'help') {
      io.out(helpText());
      return 0;
    }
    if (options.command === 'list') {
      listSkills(sourceDir).forEach((skill) => io.out(skill));
      return 0;
    }
    if (options.command === 'install') return runInstall(options, io, sourceDir);
    throw new Error(`unknown command: ${options.command} (run with --help)`);
  } catch (error) {
    io.err(`vaultia-skills: ${error.message}`);
    return 1;
  }
}

function defaultIo() {
  return {
    cwd: process.cwd(),
    home: os.homedir(),
    out: (line) => process.stdout.write(`${line}\n`),
    err: (line) => process.stderr.write(`${line}\n`),
  };
}

module.exports = { main };
