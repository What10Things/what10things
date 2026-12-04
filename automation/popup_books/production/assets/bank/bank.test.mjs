import assert from 'node:assert/strict';
import { test } from 'node:test';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { copyFile, mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
const { createCanvas } = require('@napi-rs/canvas');
const here = fileURLToPath(new URL('.', import.meta.url));

test('rank, preload and draw a vector cutout and native portrait plate', async t => {
  const dir = await mkdtemp(join(here, '.test-bank-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const art = join(dir, 'art', 'test');
  await mkdir(art, { recursive: true });
  await copyFile(join(here, 'bank.mjs'), join(dir, 'bank.mjs'));
  const row = {
    id: 'roadster', title: 'Roadster', category: 'transport', kind: 'cutout',
    tags: ['automobile'], path: 'art/test/roadster.svg', width: 32, height: 32,
    source: 'original', license: 'original',
  };
  const rows = [row,
    { ...row, id: 'roadster-study', title: 'A roadster study', sequence: 'departure', sequence_order: 2 },
    { ...row, id: 'basket-bike', title: 'Basket bicycle', tags: ['bicycle'], sequence: 'departure', sequence_order: 1 },
    { ...row, id: 'house', title: 'House', tags: ['home'] },
    { ...row, id: 'hills', title: 'Hills behind houses', tags: ['landscape'] },
    { ...row, id: 'close-view', title: 'Close-up of a tree', tags: ['detail'] },
    { ...row, id: 'glass-cup', title: 'Glass', tags: ['material'], artist: 'Jo Grey', accession: '1972.17' },
    { ...row, id: 'eyewear', title: 'Glasses', tags: ['spectacles'] },
    { ...row, id: 'dock', title: 'Harbour', kind: 'scene', category: 'places',
      tags: ['dock'], path: 'art/test/harbour.webp', width: 18, height: 32 },
    { ...row, id: 'unbuilt', title: 'Unbuilt plate', path: 'art/test/missing.svg' },
  ];
  await writeFile(join(dir, 'index.json'), JSON.stringify({ version: 1, assets: rows }));
  const { searchAssets, sequenceAssets, preloadAssets, draw } = await import(pathToFileURL(join(dir, 'bank.mjs')).href);

  assert.deepEqual(sequenceAssets('departure').map(a => a.id), ['basket-bike', 'roadster-study']);
  assert.deepEqual(sequenceAssets('unknown'), []);
  assert.equal(searchAssets('Jo Grey 1972.17')[0].id, 'glass-cup');
  assert.deepEqual(sequenceAssets(), []);

  // These searches succeed before artwork exists.
  assert.deepEqual(searchAssets('roadster').map(r => r.id), ['roadster', 'roadster-study']);
  assert.ok(searchAssets('cars', { category: 'transport' }).some(r => r.id === 'roadster'));
  assert.equal(searchAssets('push bike', { kind: 'cutout', limit: 1 })[0].id, 'basket-bike');
  assert.equal(searchAssets('motorcycle', { kind: 'cutout' }).length, 0);
  assert.deepEqual(searchAssets('houses').map(r => r.id), ['house', 'hills']);
  assert.equal(searchAssets('trees close-ups')[0].id, 'close-view');
  assert.deepEqual(searchAssets('glasses').map(r => r.id), ['eyewear']);
  assert.deepEqual(searchAssets('dock', { category: 'places', kind: 'scene' }).map(r => r.id), ['dock']);

  // Thin bars in sub-unit viewBox coordinates distinguish native SVG rendering from
  // simply scaling a 32-pixel decode. A non-zero origin must survive the resize.
  await writeFile(join(art, 'roadster.svg'),
    '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="10 20 32 32">'+
    '<rect x="18" y="26" width="16" height="20" fill="#df5838"/>'+
    '<rect x="22" y="28" width=".25" height="15" fill="white"/></svg>');
  const plate = createCanvas(18, 32);
  const pg = plate.getContext('2d');
  pg.fillStyle = '#267779'; pg.fillRect(0, 0, 18, 32);
  pg.fillStyle = '#f6dd72'; pg.fillRect(0, 0, 18, 6);
  await writeFile(join(art, 'harbour.webp'), plate.toBuffer('image/webp'));

  const info = await preloadAssets(['roadster', 'dock', 'roadster'], { maxEdge: 256 });
  assert.deepEqual(info.assets, [
    { id: 'roadster', width: 256, height: 256 }, { id: 'dock', width: 18, height: 32 }]);
  assert.equal(info.decodedBytes, 4 * (256 * 256 + 18 * 32));
  const portrait = createCanvas(300, 400);
  const g = portrait.getContext('2d');
  const pixel = (x, y) => [...g.getImageData(x, y, 1, 1).data];
  draw(g, 'roadster', 0, 0, 256, 400);
  assert.deepEqual(pixel(0, 0), [0, 0, 0, 0]);
  assert.deepEqual(pixel(20, 160), [0, 0, 0, 0]);
  assert.deepEqual(pixel(80, 160), [223, 88, 56, 255]);
  assert.deepEqual(pixel(97, 160), [255, 255, 255, 255]);
  g.clearRect(0, 0, 300, 400);
  draw(g, 'dock', 20, 40, 220, 165, { fit: 'cover' });
  assert.equal(pixel(19, 100)[3], 0);
  assert.equal(pixel(100, 39)[3], 0);
  assert.ok(pixel(21, 42)[1] > pixel(21, 42)[0]); // top yellow band cropped away
  assert.ok(pixel(100, 180)[3] === 255);
  assert.throws(() => draw(g, 'absent', 0, 0, 1, 1), /Preload/);
  await assert.rejects(preloadAssets(['absent']), /Unknown asset/);
  await assert.rejects(preloadAssets(['unbuilt']), /ENOENT/);
  await assert.rejects(preloadAssets(['roadster','basket-bike','roadster-study'], { maxEdge: 4096 }), /160 MiB/);
  draw(g, 'roadster', 0, 0, 64, 64); // failed replacements leave the active set intact
  await preloadAssets(['dock'], { maxEdge: 8 });
  assert.throws(() => draw(g, 'roadster', 0, 0, 32, 32), /Preload/);
});

test('credits follow the final asset list, preserve individual works and group shared sources', async t => {
  const dir = await mkdtemp(join(here, '.test-credit-bank-'));
  t.after(() => rm(dir, {recursive: true, force: true}));
  for (const file of ['bank.mjs', 'credits.mjs']) await copyFile(join(here, file), join(dir, file));
  const base = {title: 'Locator', kind: 'scene', category: 'maps', tags: ['atlas'], width: 720,
    height: 1280, path: 'art/maps/locator.svg', source: 'Natural Earth contributors',
    origin: 'cartographic-plate', credit_line: 'Made with Natural Earth.', license: 'Public domain',
    source_url: 'https://example.test/maps'};
  const museum = {...base, source: 'Cleveland Museum of Art', title: 'Railway',
    origin: 'museum-mount', artist: 'F. Haden', date: '1864', license: 'CC0-1.0',
    credit_line: 'Gift of the Print Club'};
  const entries = [
    {...base, id: 'atlas-a'}, {...base, id: 'atlas-b'},
    {...museum, id: 'print-a', accession: 'A1', source_url: 'https://example.test/art/A1'},
    {...museum, id: 'print-b', accession: 'A2', source_url: 'https://example.test/art/A2'},
    {...base, id: 'eagle', title: 'Golden eagle', origin: 'historical natural-history illustration',
      credit: 'A. Thorburn · Plate I · Public domain', changes: 'Isolated from the plate.',
      license_url: 'https://creativecommons.org/publicdomain/mark/1.0/'},
    {...base, id: 'studio', source: 'What10Things studio', origin: 'studio-vector', license: 'Project artwork'},
    {...base, id: 'model', pack: 'train-kit', source: 'Kenney', origin: 'model-render', license: 'CC0-1.0'},
  ];
  await writeFile(join(dir, 'index.json'), JSON.stringify({version: 1, assets: entries}));
  const {creditsForAssets} = await import(pathToFileURL(join(dir, 'bank.mjs')).href);
  const selected = ['atlas-b', 'print-a', 'atlas-a', 'atlas-b', 'print-b', 'eagle', 'studio', 'model'];
  const credits = creditsForAssets(selected);
  assert.deepEqual(credits.map(c => c.assetIds), [
    ['atlas-b', 'atlas-a'], ['print-a'], ['print-b'], ['eagle'], ['studio'], ['model'],
  ]);
  assert.match(credits[0].credit, /Made with Natural Earth/);
  assert.match(credits[1].credit, /Railway · F\. Haden · 1864 · Cleveland Museum of Art · A1 · Gift of the Print Club/);
  assert.equal(credits[1].sourceUrl, 'https://example.test/art/A1');
  assert.equal(credits[1].licenseUrl, 'https://creativecommons.org/publicdomain/zero/1.0/');
  assert.equal(credits[3].credit, 'Golden eagle · A. Thorburn · Plate I · Public domain · Isolated from the plate.');
  assert.match(credits[4].credit, /What10Things studio/);
  assert.match(credits[5].credit, /Kenney · train kit · Rendered by What10Things studio/);
  assert.deepEqual(creditsForAssets([]), []);
  assert.throws(() => creditsForAssets(['missing']), /Unknown asset ID/);
  assert.throws(() => creditsForAssets('atlas-a'), TypeError);
  const cli = (...args) => spawnSync(process.execPath, [join(dir, 'credits.mjs'), ...args], {encoding: 'utf8'});
  const json = cli('--json', ...selected);
  assert.equal(json.status, 0, json.stderr);
  assert.deepEqual(JSON.parse(json.stdout), credits);
  assert.match(cli('print-b').stdout, /A2.*https:\/\/example\.test\/art\/A2.*creativecommons\.org/);
  assert.equal(cli('--end', 'atlas-a').stdout.trim(), credits[0].credit);
  const bad = cli('print-a', 'unknown');
  assert.equal(bad.status, 1);
  assert.equal(bad.stdout, '');
});

test('an unpublished or interrupted directory never enters bank search or credits', async t => {
  const dir = await mkdtemp(join(here,'.test-unpublished-'));
  t.after(() => rm(dir,{recursive:true,force:true}));
  await copyFile(join(here,'bank.mjs'),join(dir,'bank.mjs'));
  const doc={version:1,assets:[{id:'base',title:'Crown',kind:'cutout',category:'objects',
    width:24,height:24,path:'art/objects/crown.svg',tags:['crown'],source:'Studio',
    license:'Project artwork',source_url:'https://example.org/'}]};
  await writeFile(join(dir,'index.json'),JSON.stringify(doc));
  const bank=await import(pathToFileURL(join(dir,'bank.mjs')).href);
  assert.equal(bank.searchAssets('crown').length,1);
  const hidden=join(dir,'commissioned','.pending-interrupted');
  await mkdir(hidden,{recursive:true});
  await writeFile(join(hidden,'entry.json'),'incomplete');
  await mkdir(join(dir,'commissioned','commissioned-'+'a'.repeat(64)));
  assert.equal(bank.searchAssets('crown').length,1);
  assert.equal(bank.creditsForAssets(['base'])[0].sourceUrl,'https://example.org/');
  await assert.rejects(bank.readBankAsset('../entry.json'),/Unknown asset/);
});
