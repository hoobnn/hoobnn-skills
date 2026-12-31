// Run from the target repository. Use its commitlint, not the skill's dependencies.
import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const [style, flag] = process.argv.slice(2);
if (!['emoji', 'plain'].includes(style) || (flag && flag !== '--hook') || process.argv.length > 4) {
  console.error('Usage: node verify.mjs <emoji|plain> [--hook]');
  process.exit(2);
}
const cli = createRequire(resolve('package.json')).resolve('@commitlint/cli/cli.js');
const prefix = style === 'emoji' ? '🐛 ' : '';
const cases = [
  [prefix + 'fix(core): handle empty input'],
  [prefix + 'fix(Core): handle empty input', 'scope-case'],
  [prefix + 'fix(core)!: remove legacy input'],
  [prefix + 'unknown: handle empty input', 'type-enum'],
  [prefix + 'fix: ' + 'x'.repeat(73), 'header-max-length'],
  [(prefix ? '' : '🐛 ') + 'fix: handle empty input', 'type-empty'],
];
if (prefix) cases.push(['🐛 feat: add support', 'emoji-type-match']);

function check(command, args, message, rule) {
  const input = command === 'git' ? '' : message + '\n';
  const run = spawnSync(command, args, { input, encoding: 'utf8', timeout: 15000 });
  const output = run.stdout + run.stderr;
  const ok = rule ? run.status === 1 && output.includes(rule) : run.status === 0;
  if (!ok) throw new Error(`${command} expected ${rule || 'success'} for "${message}"\n${run.error || output}`);
}

for (const test of cases) check(process.execPath, [cli], ...test);
console.log(`PASS commitlint (${style}, ${cases.length} cases)`);
if (flag === '--hook') {
  const dir = mkdtempSync(join(tmpdir(), 'commit-msg-'));
  const file = join(dir, 'COMMIT_EDITMSG');
  try {
    for (const test of cases.slice(0, 2)) {
      writeFileSync(file, test[0] + '\n');
      check('git', ['hook', 'run', 'commit-msg', '--', file], ...test);
    }
    console.log('PASS git hook run commit-msg');
  } finally {
    rmSync(dir, { recursive: true });
  }
}
