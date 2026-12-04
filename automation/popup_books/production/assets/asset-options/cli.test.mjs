import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtemp, readFile, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {test} from 'node:test';
import {fileURLToPath} from 'node:url';

const cli = fileURLToPath(new URL('cli.mjs', import.meta.url));
function run(...args) {
  return spawnSync(process.execPath, [cli, ...args], {encoding: 'utf8'});
}

function result(...args) {
  const reply = run(...args);
  assert.equal(reply.status, 0, reply.stderr);
  assert.equal(reply.stderr, '');
  return JSON.parse(reply.stdout);
}

test('help, argument errors and invalid input retain separate output channels', async t => {
  const help = run('--help');
  assert.equal(help.status, 0);
  assert.match(help.stdout, /request EPISODE BRIEF/);
  assert.equal(help.stderr, '');
  for (const args of [[], ['show', 'episode'], ['show', 'episode', 'request', '--unknown'],
    ['choose', 'episode', 'request', 'option', '--reason', 'I reviewed the sheet'],
    ['request', 'episode', 'brief', '--reject', 'first', '--reject', 'second']]) {
    const usage = run(...args);
    assert.equal(usage.status, 2);
    assert.equal(usage.stdout, '');
    assert.ok(JSON.parse(usage.stderr).usage);
  }
  const ep = await mkdtemp(join(tmpdir(), 'w10-cli-error-'));
  t.after(() => rm(ep, {recursive: true, force: true}));
  const file = join(ep, 'bad.json');
  await writeFile(file, 'this is prose');
  const bad = run('request', ep, file);
  assert.equal(bad.status, 1);
  assert.equal(bad.stdout, '');
  assert.match(JSON.parse(bad.stderr).error, /Invalid JSON/);
});

test('request, inspect, reject a stale choice, choose and recover an actual bank illustration', async t => {
  const ep = await mkdtemp(join(tmpdir(), 'w10-cli-review-'));
  t.after(() => rm(ep, {recursive: true, force: true}));
  const file = join(ep, 'upwelling.json');
  const id = 'water-rises';
  await writeFile(file, JSON.stringify({
    id, kind: 'scene', query: 'coastal upwelling',
    action: 'Show deeper water rising near the coast to replace surface water carried offshore.',
    mustShow: ['coast', 'rising water'],
  }));
  const review = result('request', ep, file);
  assert.equal(review.status, 'review-bank');
  const sheet = await readFile(join(ep, 'asset-choices', id, review.sheet));
  assert.equal(sheet.subarray(1, 4).toString(), 'PNG');
  assert.deepEqual(result('show', ep, id), review);
  const candidate = review.candidates.find(c => /deeper water rises/i.test(c.label));
  assert.ok(candidate, 'The documented upwelling choice must exist in the live bank');
  const reason = 'The rising flow is visible beside the slope above the caption area.';
  const stale = run('choose', ep, id, candidate.id, '--revision', 'older-revision', '--reason', reason);
  assert.equal(stale.status, 1);
  assert.equal(stale.stdout, '');
  assert.match(JSON.parse(stale.stderr).error, /stale/i);
  const selected = result('choose', ep, id, candidate.id, '--revision', review.revision, '--reason', reason);
  assert.equal(selected.status, 'selected');
  assert.equal(selected.selection.candidateId, candidate.id);
  assert.equal(selected.selection.reason, reason);
  assert.deepEqual(result('request', ep, file), selected);
  assert.deepEqual(result('show', ep, id), selected);
});
