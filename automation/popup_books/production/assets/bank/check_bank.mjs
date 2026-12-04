// Run against the packed output on the actual video worker.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createCanvas} from '@napi-rs/canvas';
import {searchAssets,sequenceAssets,preloadAssets,draw} from './bank.mjs';

const root=path.dirname(fileURLToPath(import.meta.url));
const db=JSON.parse(fs.readFileSync(path.join(root,'index.json')));
assert.ok(db.assets.length >= 1000 && db.count === db.assets.length);
const all = searchAssets('', {limit: Number.MAX_SAFE_INTEGER});
const additions = db.assets.filter(row => row.collection === 'expansion-02');
assert.ok(additions.length >= 1000, 'Incomplete second collection');
for (const row of additions) {
  assert.ok(row.source_url && row.origin);
}
const sequences = new Set(additions.map(row => row.sequence).filter(Boolean));
for (const name of sequences) {
  const shots = sequenceAssets(name);
  assert.ok(shots.length > 1, 'Incomplete sequence: '+name);
  assert.equal(new Set(shots.map(row => row.state)).size, shots.length, 'Repeated state: '+name);
  shots.forEach((row, i) => assert.equal(row.sequence_order, i+1, 'Unexpected shot order: '+name));
}
const digests=new Set();
const canvas=createCanvas(96,96);
const ctx=canvas.getContext('2d');
for (let i=0;i<all.length;i+=20) {
  const group=all.slice(i,i+20);
  for (const row of group) {
    assert.ok(row.tags.length && row.source && row.license && row.title);
    const file=fs.readFileSync(path.join(root,row.path));
    const sha=createHash('sha256').update(file).digest('hex');
    assert.equal(sha,row.sha256);
    assert.ok(!digests.has(sha),'Duplicate asset file: '+row.id);
    digests.add(sha);
  }
  await preloadAssets(group.map(a=>a.id),{maxEdge:96});
  for (const row of group) {
    ctx.clearRect(0,0,96,96);
    draw(ctx,row.id,0,0,96,96);
    const data=ctx.getImageData(0,0,96,96).data;
    let ink=0;
    for (let j=3;j<data.length;j+=4) if(data[j]>32) ink++;
    assert.ok(ink>15,'Unexpected blank image: '+row.id);
    if (row.kind==='cutout') assert.ok(ink<96*96,'Missing transparent area: '+row.id);
  }
}
for (const word of ['crowd','phone','hospital','airport','football','sun','cloud','ruler','star','lorry','ambulance','desert','woodland','concrete','bike']) {
  assert.ok(searchAssets(word).length,'No result for '+word);
}
console.log('Verified all '+digests.size+' art files and required production searches on '+process.platform+'/'+process.arch);
