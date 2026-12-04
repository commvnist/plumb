// Runs each subject through commitlint (preset and keyed configs), semantic-release's commit analyzer
// (preset and keyed parser options) and release-please's parser. Run from this folder after `npm install`.
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { analyzeCommits } from '@semantic-release/commit-analyzer';

const require = createRequire(import.meta.url);
const { parseConventionalCommits } = require('release-please/build/src/commit');
const quiet = { log() {}, debug() {}, info() {}, warn() {}, error() {}, trace() {} };
const key = /^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?/.source;
const keyed = { preset: 'conventionalcommits', parserOpts: {
  headerPattern: new RegExp(key + /(\w*)(?:\((.*)\))?!?: (.*)$/.source),
  breakingHeaderPattern: new RegExp(key + /(\w*)(?:\((.*)\))?!: (.*)$/.source) } };

const subjects = [
  '[DAWN-123] fix(parser): handle empty input (#45)',
  '[DAWN-123] feat(api): add search (#46)',
  '[DAWN-123] feat(api)!: drop the v1 endpoints (#47)',
  'fix(parser): handle empty input (#48)',
];
for (const subject of subjects) {
  console.log(`\n${subject}`);
  for (const config of ['preset', 'keyed']) {
    let out;
    try {
      execFileSync('npx', ['commitlint', '--cwd', config], { input: subject, stdio: 'pipe' });
      out = 'exit 0';
    } catch (e) {
      out = `exit ${e.status}: ` + e.stdout.toString().split('\n').filter(l => l.startsWith('✖   ')).join('; ');
    }
    console.log(`  commitlint ${config}: ${out}`);
  }
  for (const [name, config] of [['preset', { preset: 'conventionalcommits' }], ['keyed', keyed]]) {
    const type = await analyzeCommits(config, { cwd: process.cwd(), commits: [{ hash: 'a', message: subject }], logger: quiet });
    console.log(`  semantic-release ${name}: ${type}`);
  }
  const parsed = parseConventionalCommits([{ sha: 'a', message: subject, files: [] }], quiet);
  console.log(`  release-please: ${parsed.length ? `${parsed[0].type}(${parsed[0].scope})` : 'not parsed, commit dropped'}`);
}
