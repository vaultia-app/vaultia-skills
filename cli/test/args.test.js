'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');

const { parseArgs } = require('../lib/args');

test('command, skills, and flags', () => {
  const options = parseArgs(['install', 'product-spec', 'agent-tools', '-g', '--force', '--dry-run']);
  assert.equal(options.command, 'install');
  assert.deepEqual(options.skills, ['product-spec', 'agent-tools']);
  assert.equal(options.global, true);
  assert.equal(options.force, true);
  assert.equal(options.dryRun, true);
});

test('--agent repeats, splits on commas, and accepts =', () => {
  const options = parseArgs(['install', '--agent', 'claude,codex', '-a', 'cursor', '--agent=all']);
  assert.deepEqual(options.agents, ['claude', 'codex', 'cursor', 'all']);
});

test('--dir takes a value', () => {
  assert.equal(parseArgs(['install', '--dir', 'app']).dir, 'app');
});

test('errors', () => {
  assert.throws(() => parseArgs(['install', '--agent']), /needs a value/);
  assert.throws(() => parseArgs(['install', '--agent', '--force']), /needs a value/);
  assert.throws(() => parseArgs(['install', '--nope']), /unknown option/);
  assert.throws(() => parseArgs(['install', '--force=yes']), /unknown option/);
  assert.throws(() => parseArgs(['install', '-g', '--dir', 'x']), /not both/);
});
