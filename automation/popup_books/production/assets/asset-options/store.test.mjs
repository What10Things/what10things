import assert from 'node:assert/strict';
import test from 'node:test';
import {copyFile, mkdir, mkdtemp, readFile, readdir, rm, symlink, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {dirname, join} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {createCanvas} from '@napi-rs/canvas';

const here = dirname(fileURLToPath(import.meta.url));
async function isolated(t) {
  const root = await mkdtemp(join(tmpdir(),'w10-choice-test-'));
  t.after(()=>rm(root,{force:true,recursive:true}));
  const bank=join(root,'bank'), opts=join(root,'asset-options');
  await Promise.all([mkdir(bank),mkdir(opts)]);
  await symlink(join(here,'../../../node_modules'),join(root,'node_modules'),'dir');
  await copyFile(join(here,'../bank/bank.mjs'),join(bank,'bank.mjs'));
  await writeFile(join(bank,'index.json'),JSON.stringify({version:1,assets:[]}));
  for (const name of ['artist','store','proof','catalogue','free-artist']) await copyFile(join(here,name+'.mjs'),join(opts,name+'.mjs'));
  const store=await import(pathToFileURL(join(opts,'store.mjs')).href);
  const {generateArtwork}=await import(pathToFileURL(join(opts,'artist.mjs')).href);
  return {root,bank,store,generateArtwork};
}

const brief={id:'prisms',query:'lighthouse fresnel lens',kind:'scene',action:'Show how the lighthouse lens projects a beam.'};

test('a miss creates original options once, choosing adds only the winner to the next episode and protects the decision',async t=>{
  const {root,bank,store,generateArtwork}=await isolated(t);
  const first=join(root,'first'),next=join(root,'next');
  await Promise.all([mkdir(first),mkdir(next)]);
  const outputs=await generateArtwork(brief,[]);
  let calls=0;
  const artist=async()=>{calls++; return outputs;};
  const [a,b]=await Promise.all([store.requestAssetOptions(first,brief,{artist}),store.requestAssetOptions(first,brief,{artist})]);
  assert.equal(calls,1);assert.deepEqual(a,b);
  assert.equal(a.status,'review-generated');assert.equal(a.candidates.length,3);
  assert.equal((await readFile(join(first,'asset-choices','prisms',a.sheet))).subarray(1,4).toString(),'PNG');
  await assert.rejects(store.loadAssetChoice(first,'prisms'),/not selected/);
  await assert.rejects(store.chooseAssetOption(first,'prisms',{revision:a.revision,reason:'Show the rays.',candidateId:'not-on-sheet'}),/outside/);
  const selection={revision:a.revision,reason:'The detail shows the individual prism faces.',candidateId:a.candidates[1].id};
  const winner=await store.chooseAssetOption(first,'prisms',selection);
  assert.equal(winner.status,'selected');assert.equal(winner.selection.sha256,a.candidates[1].sha256);
  assert.deepEqual(await store.chooseAssetOption(first,'prisms',selection),winner);
  assert.deepEqual(await readdir(join(bank,'commissioned')),[winner.selection.assetId]);
  const frame=await store.loadAssetChoice(first,'prisms');
  const canvas=createCanvas(144,256);
  frame.draw(canvas.getContext('2d'),0,0,144,256,'cover');
  assert.ok(canvas.toBuffer('image/png').length>1500);
  const reused=await store.requestAssetOptions(next,brief,{artist});
  assert.equal(reused.status,'review-bank');assert.equal(reused.candidates[0].id,winner.selection.assetId);assert.equal(calls,1);
  const alt=await store.requestAssetOptions(next,brief,{artist,rejectReason:'Need a wide view of the lantern room.'});
  assert.equal(alt.status,'review-generated');assert.ok(alt.bankReview.ids.includes(winner.selection.assetId));assert.equal(calls,2);
  await assert.rejects(store.chooseAssetOption(next,'prisms',{...selection,revision:reused.revision}),/Stale/);
  const pending=await store.requestAssetOptions(next,brief,{retryToken:alt.revision,rejectReason:'Show a different view of the housing.'});
  assert.equal(pending.status,'needs-artwork');assert.equal(pending.awaitingArtist,true);
  await assert.rejects(store.requestAssetOptions(next,brief,{artist}),/rejected artwork/);
  await writeFile(join(bank,'commissioned',winner.selection.assetId,'art.svg'),'<svg/>');
  await assert.rejects(store.loadAssetChoice(first,'prisms'),/integrity|hash|changed|digest|match/i);
});

test('an unsupported local brief remains available to its producer for original designs',async t=>{
  const {root,store}=await isolated(t);
  const unknown={...brief,id:'glass-door',query:'folding glasshouse doorway',action:'Show the sash lifting over the top hinge.'};
  const p=await store.requestAssetOptions(root,unknown);
  assert.equal(p.status,'needs-artwork');assert.deepEqual(p.candidates,[]);assert.equal(p.directions.length,3);
  assert.deepEqual(await store.requestAssetOptions(root,unknown),p);
  await assert.rejects(store.requestAssetOptions(root,{...unknown,action:'A different shot must use its own ID'}),/different brief/);
  await assert.rejects(store.getAssetRequest(root,'../bad'),/Invalid/);
});
