import assert from 'node:assert/strict';
import {test} from 'node:test';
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
