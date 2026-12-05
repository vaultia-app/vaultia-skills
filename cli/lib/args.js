'use strict';

const VALUE_OPTIONS = new Set(['--agent', '--dir']);
const FLAG_OPTIONS = new Set(['--global', '--force', '--dry-run', '--help', '--version']);
const SHORT = { '-a': '--agent', '-g': '--global', '-f': '--force', '-h': '--help', '-v': '--version' };

/**
 * Parse argv (without node and script) into
 * { command, skills, agents, dir, global, force, dryRun, help, version }.
 * `--agent` repeats or takes a comma-separated list.
 */
function parseArgs(argv) {
  const result = {
    command: null, skills: [], agents: [], dir: null,
    global: false, force: false, dryRun: false, help: false, version: false,
  };
  for (let i = 0; i < argv.length; i += 1) {
    let arg = SHORT[argv[i]] || argv[i];
    let value = null;
    if (arg.startsWith('--') && arg.includes('=')) {
      [arg, value] = [arg.slice(0, arg.indexOf('=')), arg.slice(arg.indexOf('=') + 1)];
    }
    if (VALUE_OPTIONS.has(arg)) {
      if (value === null) {
        value = argv[i + 1];
        i += 1;
      }
      if (!value || value.startsWith('-')) throw new Error(`${arg} needs a value`);
      if (arg === '--agent') result.agents.push(...value.split(',').map((s) => s.trim()).filter(Boolean));
      else result.dir = value;
    } else if (FLAG_OPTIONS.has(arg) && value === null) {
      const key = arg.slice(2).replace(/-([a-z])/g, (_, c) => c.toUpperCase());
      result[key] = true;
    } else if (arg.startsWith('-')) {
      throw new Error(`unknown option: ${argv[i]}`);
    } else if (result.command === null) {
      result.command = arg;
    } else {
      result.skills.push(arg);
    }
  }
  if (result.global && result.dir) throw new Error('use --global or --dir, not both');
  return result;
}

module.exports = { parseArgs };
