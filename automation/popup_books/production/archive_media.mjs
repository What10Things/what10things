import fs from 'node:fs';
import path from 'node:path';
import {isDeepStrictEqual} from 'node:util';
import {loadImage} from '@napi-rs/canvas';

function wrapped(ctx, value, width, maxLines) {
  const lines = [];
  for (const word of value.split(/\s+/)) {
    if (ctx.measureText(word).width > width) throw Error('Archive credit exceeds the frame width');
    const index = lines.length - 1;
    if (index >= 0 && ctx.measureText(lines[index] + ' ' + word).width <= width) lines[index] += ' ' + word;
    else lines.push(word);
  }
  if (lines.length > maxLines) throw Error('Archive credit exceeds available screen space');
  return lines;
}

export async function loadArchiveShots(episode, slug, timing, directory = '.archive-' + slug) {
  const authored = episode.archive_shots || [];
  if (!authored.length) return () => false;
  const receipt = JSON.parse(fs.readFileSync(path.join(directory, 'receipt.json')));
  if (!isDeepStrictEqual(authored, receipt.shots.map(row => row.shot))) throw Error('Archive receipt does not match the current cut');
  const shots = [];
  let totalPixels = 0;
  for (const row of receipt.shots) {
    const shot = row.shot;
    const [turnStart, turnEnd] = timing.turns[shot.turn];
    const matches = timing.cues.filter(([t,, ,line]) => t >= turnStart && t < turnEnd && line === shot.cue);
    if (matches.length !== 1) throw Error('Ambiguous archive cue ' + shot.cue);
    const start = matches[0][0], end = start + shot.seconds;
    if (end > turnEnd) throw Error('Archive shot exceeds the turn containing its cue');
    if (shots.some(s => s.start < end && s.end > start)) throw Error('Overlapping archive shots');
    if (!/^[a-f0-9]{64}$/.test(row.dir) || !Number.isInteger(row.count) || row.count < 1 || row.count > 96) throw Error('Invalid prepared archive folder');
    const frames = [];
    for (let i = 1; i <= row.count; i++) {
      const image = await loadImage(path.join(directory, row.dir, String(i).padStart(3, '0') + '.jpg'));
      totalPixels += image.width * image.height;
      if (totalPixels > 140_000_000) throw Error('Archive frames exceed the CPU render memory budget');
      frames.push(image);
    }
    shots.push({start, end, frames, shot, fps:row.fps});
  }
  return (g,t) => {
    const active = shots.find(s => t >= s.start && t < s.end);
    if (!active) return false;
    const {shot, frames, start, fps} = active, asset = shot.asset;
    const image = frames[Math.min(frames.length - 1, Math.floor((t - start) * fps))];
    const scale = Math.min(418 / image.width, 411 / image.height);
    const w = image.width * scale, h = image.height * scale;
    const left = (480 - w) / 2, top = 315 - h / 2;
    g.save(); g.fillStyle = '#1b292c'; g.fillRect(0,0,480,854);
    g.fillStyle = '#ebdfc5'; g.fillRect(left-4,top-4,w+8,h+8);
    g.drawImage(image,left,top,w,h);
    g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    g.fillStyle = '#e0b76e'; g.font = 'bold 14px sans-serif';
    const kind = asset.kind === 'film' ? 'FILM EXTRACT' : 'COLLECTION IMAGE';
    g.fillText(shot.role === 'illustration' ? kind + '  /  ILLUSTRATION' : kind, 31, 76);
    g.font = 'bold 22px sans-serif'; g.fillStyle = '#fff0d2';
    wrapped(g,shot.context,368,2).forEach((line,i) => g.fillText(line,31,548 + 24*i));
    g.fillStyle = '#d4ded5'; g.font = '15px sans-serif';
    const license = asset.license_url.includes('/licenses/by/') ? 'CC BY 4.0' : 'CC0';
    const date = /^\d{4}-\d{2}-\d{2}[T ]/.test(asset.date) ? asset.date.slice(0,10) : asset.date;
    // Each byline fits above the two-line subtitle panel, clear of the control rail.
    const byline = wrapped(g,[asset.creator,asset.collection].filter(Boolean).join(' · '),368,2);
    const terms = wrapped(g,[date,license].filter(Boolean).join(' · '),368,3-byline.length);
    [...byline,...terms].forEach((line,i) => g.fillText(line,31,597 + 16*i));
    g.restore();
    return true;
  };
}
