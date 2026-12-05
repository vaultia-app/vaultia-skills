'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const { BUNDLED_SKILLS_DIR, listSkills } = require('../lib/catalog');
const { main } = require('../lib/main');

/** A source folder with two skills and a temporary project and home. */
function fixture(t) {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), 'vaultia-cli-'));
  t.after(() => fs.rmSync(base, { recursive: true, force: true }));
  const source = path.join(base, 'source');
  for (const skill of ['alpha', 'beta']) {
    fs.mkdirSync(path.join(source, skill, 'references'), { recursive: true });
    fs.writeFileSync(path.join(source, skill, 'SKILL.md'), `---\nname: ${skill}\n---\n`);
    fs.writeFileSync(path.join(source, skill, 'references', 'guide.md'), 'guide\n');
  }
  fs.mkdirSync(path.join(source, 'not-a-skill'));
  const project = path.join(base, 'project');
  const home = path.join(base, 'home');
  fs.mkdirSync(project);
  fs.mkdirSync(home);
  const lines = { out: [], err: [] };
  const io = { cwd: project, home, out: (l) => lines.out.push(l), err: (l) => lines.err.push(l) };
  const run = (...argv) => main(argv, io, source);
  return { source, project, home, lines, run };
}

test('install copies every skill into the default agent folder', (t) => {
  const { project, run } = fixture(t);
  assert.equal(run('install'), 0);
  for (const skill of ['alpha', 'beta']) {
    assert.ok(fs.existsSync(path.join(project, '.claude', 'skills', skill, 'references', 'guide.md')));
  }
  assert.ok(!fs.existsSync(path.join(project, '.claude', 'skills', 'not-a-skill')));
});

test('install picks skills and agents, or --global for the home folder', (t) => {
  const { project, home, run } = fixture(t);
  assert.equal(run('install', 'beta', '--agent', 'codex,cursor', '--global'), 0);
  assert.ok(fs.existsSync(path.join(home, '.agents', 'skills', 'beta', 'SKILL.md')));
  assert.ok(fs.existsSync(path.join(home, '.cursor', 'skills', 'beta', 'SKILL.md')));
  assert.ok(!fs.existsSync(path.join(home, '.agents', 'skills', 'alpha')));
  assert.deepEqual(fs.readdirSync(project), []);
});

test('an installed skill is kept unless --force, which replaces it whole', (t) => {
  const { project, lines, run } = fixture(t);
  const skill = path.join(project, '.claude', 'skills', 'alpha');
  run('install', 'alpha');
  fs.writeFileSync(path.join(skill, 'SKILL.md'), 'edited\n');
  fs.writeFileSync(path.join(skill, 'stale.md'), 'old\n');

  assert.equal(run('install', 'alpha'), 0);
  assert.equal(fs.readFileSync(path.join(skill, 'SKILL.md'), 'utf8'), 'edited\n');
  assert.match(lines.out.join('\n'), /skipped/);

  assert.equal(run('install', 'alpha', '--force'), 0);
  assert.match(fs.readFileSync(path.join(skill, 'SKILL.md'), 'utf8'), /name: alpha/);
  assert.ok(!fs.existsSync(path.join(skill, 'stale.md')));
});

test('--dry-run writes nothing', (t) => {
  const { project, lines, run } = fixture(t);
  assert.equal(run('install', '--agent', 'all', '--dry-run'), 0);
  assert.deepEqual(fs.readdirSync(project), []);
  assert.equal(lines.out.length, 6);
});

test('--dir installs into another project folder', (t) => {
  const { project, run } = fixture(t);
  assert.equal(run('install', '--dir', 'app'), 0);
  assert.ok(fs.existsSync(path.join(project, 'app', '.claude', 'skills', 'alpha', 'SKILL.md')));
});

test('unknown skill, agent, or command fails with exit code 1', (t) => {
  const { project, lines, run } = fixture(t);
  assert.equal(run('install', 'gamma'), 1);
  assert.equal(run('install', '--agent', 'vim'), 1);
  assert.equal(run('remove'), 1);
  assert.match(lines.err.join('\n'), /unknown skill: gamma[\s\S]*unknown agent: vim[\s\S]*unknown command: remove/);
  assert.deepEqual(fs.readdirSync(project), []);
});

test('list, help, and version', (t) => {
  const { lines, run } = fixture(t);
  assert.equal(run('list'), 0);
  assert.deepEqual(lines.out, ['alpha', 'beta']);
  assert.equal(run('--help'), 0);
  assert.match(lines.out.at(-1), /Usage:/);
  assert.equal(run('--version'), 0);
  assert.match(lines.out.at(-1), /^\d+\.\d+\.\d+/);
});

test('the package ships the generated bundle skills', () => {
  assert.ok(listSkills(BUNDLED_SKILLS_DIR).length > 0);
});
