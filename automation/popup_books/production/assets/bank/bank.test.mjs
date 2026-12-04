import assert from 'node:assert/strict';
import { test } from 'node:test';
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
    { ...row, id: 'roadster-study', title: 'A roadster study' },
    { ...row, id: 'basket-bike', title: 'Basket bicycle', tags: ['bicycle'] },
    { ...row, id: 'house', title: 'House', tags: ['home'] },
    { ...row, id: 'hills', title: 'Hills behind houses', tags: ['landscape'] },
    { ...row, id: 'close-view', title: 'Close-up of a tree', tags: ['detail'] },
    { ...row, id: 'glass-cup', title: 'Glass', tags: ['material'] },
    { ...row, id: 'eyewear', title: 'Glasses', tags: ['spectacles'] },
    { ...row, id: 'dock', title: 'Harbour', kind: 'scene', category: 'places',
      tags: ['dock'], path: 'art/test/harbour.webp', width: 18, height: 32 },
    { ...row, id: 'unbuilt', title: 'Unbuilt plate', path: 'art/test/missing.svg' },
  ];
  await writeFile(join(dir, 'index.json'), JSON.stringify({ version: 1, assets: rows }));
  const { searchAssets, preloadAssets, draw } = await import(pathToFileURL(join(dir, 'bank.mjs')).href);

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
