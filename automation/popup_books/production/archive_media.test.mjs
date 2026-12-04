import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {test} from 'node:test';
import {createCanvas} from '@napi-rs/canvas';
import {loadArchiveShots} from './archive_media.mjs';

test('long archive bylines, licence and date stay above the captions', async t => {
  const folder = await fs.mkdtemp(path.join(os.tmpdir(), 'archive-credit-'));
  t.after(() => fs.rm(folder, {recursive: true, force: true}));
  const dir = 'a'.repeat(64);
  await fs.mkdir(path.join(folder, dir));
  const canvas = createCanvas(480, 854);
  await fs.writeFile(path.join(folder, dir, '001.jpg'), canvas.toBuffer('image/jpeg'));
  const shot = {turn: 0, cue: 'Watch the wheel.', seconds: 4, role: 'illustration',
    context: 'A wheel inside the workshop', asset: {kind: 'still', creator: 'A photographer with a long credit',
      collection: 'Wikimedia Commons', date: '2024-04-03T17:01:53Z',
      license_url: 'https://creativecommons.org/licenses/by/4.0/'}};
  await fs.writeFile(path.join(folder, 'receipt.json'), JSON.stringify({shots: [{shot, dir, count: 1, fps: 12}]}));
  const draw = await loadArchiveShots({archive_shots: [shot]}, 'test-graphic', {
    turns: [[0, 6]], cues: [[0, 4, 0, shot.cue]]}, folder);
  const context = canvas.getContext('2d');
  const labels = [];
  let mountBottom;
  const paintImage = context.drawImage.bind(context);
  context.drawImage = (image, x, y, width, height) => {
    mountBottom = y + height + 4;
    paintImage(image, x, y, width, height);
  };
  const paint = context.fillText.bind(context);
  context.fillText = (text, x, y) => {
    const {width, actualBoundingBoxAscent} = context.measureText(text);
    labels.push({text, x, y, width, top: y - actualBoundingBoxAscent});
    paint(text, x, y);
  };
  assert.equal(draw(context, 1), true);
  const credits = labels.filter(line => line.y > 575);
  const description = labels.find(line => line.text === shot.context);
  assert.ok(description.top >= mountBottom + 4);
  assert.equal(credits.length, 3);
  assert.equal(credits.slice(0, 2).map(line => line.text).join(' '), shot.asset.creator + ' · ' + shot.asset.collection);
  assert.equal(credits[2].text, '2024-04-03 · CC BY 4.0');
  assert.ok(credits.every(line => line.y < 636 && line.x + line.width <= 400));
  assert.equal(draw(context, 5), false);
});
