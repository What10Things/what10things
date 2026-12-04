// Frame-accurate editorial choices use the actual synthesis cue timings.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const shotKinds = new Set(['illustration', 'book']);
const beats = new Set(['hook', 'clue', 'development', 'payoff', 'outro']);

export function compileDirection(plan, episode, timing) {
  if (plan.version !== 1 || !Array.isArray(plan.shots) || !plan.shots.length) {
    throw new Error('direction.json must contain a version 1 shot list');
  }
  const cues = timing.cues;
  const lines = episode.dialogue.flat();
  if (lines.length !== cues.length || cues.some((cue, i) => cue[3] !== lines[i])) {
    throw new Error('Direction must be timed to this exact narration');
  }
  const staged = [];
  const used = new Set();
  for (const [index, shot] of plan.shots.entries()) {
    // Indexing each turn and phrase lets two narrators naturally repeat a word.
    const [turn, phrase] = Array.isArray(shot.at) ? shot.at : [];
    if (!Number.isInteger(turn) || !Number.isInteger(phrase) || typeof shot.line !== 'string' ||
        !shot.line.trim() || episode.dialogue[turn]?.[phrase] !== shot.line) {
      throw new Error(`Shot ${index + 1}: cue address and literal spoken line must agree`);
    }
    const cueIndex = episode.dialogue.slice(0, turn).flat().length + phrase;
    const start = index === 0 ? 0 : cues[cueIndex][0];
    if ((index === 0 && cueIndex !== 0) || (index && start <= staged.at(-1).start)) {
      throw new Error(`Shot ${index + 1}: start on the first line, then move forward`);
    }
    if (!shotKinds.has(shot.kind) || !beats.has(shot.beat) || !/^[a-z][a-z0-9-]*$/.test(shot.id ?? '') ||
        typeof shot.action !== 'string' || !shot.action.trim()) {
      throw new Error(`Shot ${index + 1}: specify the shot ID, kind, editorial beat and visible action`);
    }
    if (used.has(shot.id) && !shot.callback?.trim()) {
      throw new Error(`Explain what the viewer now learns when reusing shot ${shot.id}`);
    }
    if (!Array.isArray(shot.sources) || !shot.sources.length || !shot.sources.every(source => episode.sources.includes(source))) {
      throw new Error(`Shot ${shot.id} must reference its verified episode evidence`);
    }
    used.add(shot.id);
    staged.push({...shot, start, turn});
  }
  const clue = staged.find(shot => shot.beat === 'clue');
  const payoff = staged.filter(shot => shot.beat === 'payoff');
  if (staged[0].beat !== 'hook' || staged[0].kind === 'book' || !clue || !payoff.length || payoff[0].start <= clue.start) {
    throw new Error('Open on the puzzle, give an early visual clue, then show what resolves it');
  }
  const selected = episode.youtube_short?.pair_indices;
  if (selected && [staged[0], clue, payoff.at(-1)].some(shot => !selected.includes(Math.floor(shot.turn / 2)))) {
    throw new Error('The Shorts selection must retain the opening, clue and final payoff');
  }
  return staged.map((shot, i) => ({...shot, end: staged[i + 1]?.start ?? timing.duration}));
}

export async function loadDirector(episodeDir, episode, timing) {
  const filename = path.join(episodeDir, 'direction.json');
  if (!fs.existsSync(filename)) return null;
  const shots = compileDirection(JSON.parse(fs.readFileSync(filename)), episode, timing);
  let renderShot;
  if (shots.some(s => s.kind === 'illustration')) {
    ({renderShot} = await import(pathToFileURL(path.resolve(episodeDir, 'shots.mjs')).href));
    if (typeof renderShot !== 'function') throw new Error('shots.mjs must export renderShot');
  }
  return {
    shots,
    draw(g, t) {
      const shot = shots.findLast(s => s.start <= t);
      const progress = Math.min(1, Math.max(0, (t - shot.start) / (shot.end - shot.start)));
      if (shot.kind === 'book') return false;
      if (renderShot(g, shot.id, progress, {t, shot}) !== true) {
        throw new Error(`Missing illustration for shot ${shot.id}`);
      }
      return true;
    },
  };
}
