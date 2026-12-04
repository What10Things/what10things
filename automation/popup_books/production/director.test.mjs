import assert from 'node:assert/strict';
import {test} from 'node:test';
import {mkdtemp, mkdir, writeFile, copyFile, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {compileDirection} from './director.mjs';

function fixture() {
  const dialogue = [['Which?'], ['See the gap.'], ['Why?'], ['It fits.']];
  const episode = {dialogue, sources: ['a'], youtube_short: {pair_indices: [0, 1]}};
  const cues = dialogue.map(([line], i) => [i + .04, .8, i % 2, line]);
  const shots = ['hook', 'clue', 'development', 'payoff'].map((beat, i) => ({at: [i, 0],
    line: dialogue[i][0], beat, kind: 'illustration', id: ['one', 'two', 'three', 'four'][i],
    action: 'The tray moves.', sources: ['a']}));
  return [{version: 1, shots}, episode, {cues, duration: 4}];
}

test('start immediately, follow real audio boundaries and finish at the measured end', () => {
  assert.deepEqual(compileDirection(...fixture()).map(s => [s.start, s.end]),
    [[0, 1.04], [1.04, 2.04], [2.04, 3.04], [3.04, 4]]);
});
test('changed words and missing payoff in the shorter sequence require redirection', () => {
  const changed = fixture(); changed[0].shots[1].line = 'Something else';
  assert.throws(() => compileDirection(...changed), /spoken line/);
  const lost = fixture(); lost[1].youtube_short.pair_indices = [0];
  assert.throws(() => compileDirection(...lost), /Shorts/);
});
test('require a purpose for a visual callback', () => {
  const args = fixture(); args[0].shots[3].id = 'one';
  assert.throws(() => compileDirection(...args), /reusing/);
  args[0].shots[3].callback = 'Same view now shows the clear gap.';
  assert.equal(compileDirection(...args).length, 4);
});

test('choice requests and standalone scenes must belong to illustration shots', () => {
  const args = fixture();
  args[0].shots[1].assetChoice = '   ';
  assert.throws(() => compileDirection(...args), /assetChoice/);
  args[0].shots[1].assetChoice = 'tray';
  args[0].shots[1].kind = 'book';
  assert.throws(() => compileDirection(...args), /assetChoice/);
  args[0].shots[1].kind = 'illustration';
  delete args[0].shots[1].assetChoice;
  args[0].shots[1].illustration = 'asset-only';
  assert.throws(() => compileDirection(...args), /asset-only/);
});

test('draw verified scene and cutout pixels, and fail on unresolved, mismatched or unused choices', async t => {
  const root = await mkdtemp(path.join(tmpdir(), 'directed-choices-'));
  t.after(() => rm(root, {recursive: true, force: true}));
  const episodeDir = path.join(root, 'episode');
  const storeDir = path.join(root, 'assets', 'asset-options');
  await Promise.all([mkdir(episodeDir), mkdir(storeDir, {recursive: true})]);
  await copyFile(new URL('./director.mjs', import.meta.url), path.join(root, 'director.mjs'));
  const require = createRequire(import.meta.url);
  const {createCanvas} = require('@napi-rs/canvas');
  const canvasModule = pathToFileURL(require.resolve('@napi-rs/canvas')).href;
  // Exercise the director against the store's public contract. The store owns
  // approval, receipt and source integrity tests; this fixture supplies actual PNGs.
  await writeFile(path.join(storeDir, 'store.mjs'), `
    import path from 'node:path';
    import {readFile} from 'node:fs/promises';
    import {loadImage} from ${JSON.stringify(canvasModule)};
    export async function loadAssetChoice(dir, id) {
      const row = JSON.parse(await readFile(path.join(dir, id + '.json')));
      const bitmap = await loadImage(await readFile(path.join(dir, row.id + '.png')));
      return {...row, draw(ctx,x,y,w,h,fit='contain') {
        if (fit !== row.fit) throw Error('unexpected draw fit: '+fit);
        ctx.drawImage(bitmap,x,y,w,h);
      }};
    }
  `);
  for (const [request, kind, colour, fit] of [
    ['harbour', 'scene', '#c74d36', 'cover'], ['cargo', 'cutout', '#047e79', 'contain'],
  ]) {
    const image = createCanvas(kind === 'scene' ? 9 : 16, 16);
    const pen = image.getContext('2d');
    pen.fillStyle = colour;
    if (kind === 'cutout') pen.fillRect(4, 4, 8, 8);
    else pen.fillRect(0, 0, 9, 16);
    const id = request + '-chosen';
    await writeFile(path.join(episodeDir, id + '.png'), image.toBuffer('image/png'));
    await writeFile(path.join(episodeDir, request + '.json'), JSON.stringify({id, kind, brief:{id: request}, fit}));
  }
  const shotsModule = path.join(episodeDir, 'shots.mjs');
  await writeFile(shotsModule, `
    export function renderShot(g,id,progress,{t,assetChoice}) {
      if (id !== 'two' || assetChoice.id !== 'cargo-chosen') return false;
      g.fillStyle = '#142a32'; g.fillRect(0,0,480,854);
      if (t < 1.6) assetChoice.draw(g,40,40,100,100);
      return true;
    }
  `);
  const [plan, episode, timing] = fixture();
  const [hook, clue, development, payoff] = plan.shots;
  Object.assign(hook, {assetChoice:'harbour', illustration:'asset-only'});
  Object.assign(payoff, {assetChoice:'harbour', illustration:'asset-only'});
  clue.assetChoice = 'cargo';
  development.kind = 'book';
  const {loadDirector} = await import(pathToFileURL(path.join(root, 'director.mjs')).href);
  async function load() {
    await writeFile(path.join(episodeDir, 'direction.json'), JSON.stringify(plan));
    return loadDirector(episodeDir, episode, timing);
  }
  const director = await load();
  const screen = createCanvas(480, 854).getContext('2d');
  const pixel = (x,y) => [...screen.getImageData(x, y, 1, 1).data];
  assert.equal(director.draw(screen, 0), true);
  assert.deepEqual(pixel(479, 852), [199,77,54,255]);
  assert.equal(director.draw(screen, 1.2), true);
  assert.deepEqual(pixel(42, 42), [20,42,50,255]);
  assert.deepEqual(pixel(85, 85), [4,126,121,255]);
  assert.throws(() => director.draw(screen, 1.8), /did not draw asset choice cargo/);
  assert.equal(director.draw(screen, 2.2), false);
  assert.equal(director.draw(screen, 3.2), true);
  hook.assetChoice = 'cargo';
  await assert.rejects(load, /requires a scene/);
  hook.assetChoice = 'missing-request';
  await assert.rejects(load, /missing-request/);
  hook.assetChoice = 'misbound';
  await copyFile(path.join(episodeDir,'harbour.json'), path.join(episodeDir,'misbound.json'));
  await assert.rejects(load, /Invalid selected artwork for request misbound/);
  hook.assetChoice = 'harbour';
  delete clue.assetChoice;
  clue.kind = 'book';
  await rm(shotsModule);
  assert.equal((await load()).draw(screen, 0), true);
});
