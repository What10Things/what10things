import {createHash, randomUUID} from 'node:crypto';
import {mkdir, readFile, writeFile, rename, open, realpath, stat, unlink} from 'node:fs/promises';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {spawn} from 'node:child_process';
import {createCanvas} from '@napi-rs/canvas';
import {findReusable, approveArtwork, readReusable} from './catalogue.mjs';
import {generateArtwork} from './artist.mjs';
import {makeBankSheet, reviewCandidates, decodeAtDimensions} from './proof.mjs';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const formats = new Set(['svg','webp','png']);
const defaultDirections = [
  'Establish the subject and show what is happening in its surroundings.',
  'Use a close view of the exact feature, contact point or detail that proves the line.',
  'Use another physically informative angle or a clearly illustrative section to reveal the cause or result.',
];

function string(value, name, limit = 700) {
  if (typeof value !== 'string' || !value.trim() || value.length > limit) throw new Error('Invalid ' + name);
  return value.trim();
}

function stringList(values, name, limit) {
  if (!Array.isArray(values) || values.length > limit) throw new Error('Invalid ' + name);
  return values.map(item => string(item, name));
}

function safeId(id) {
  if (typeof id !== 'string' || id.length > 96 || !slug.test(id)) throw new Error('Invalid asset request ID');
  return id;
}

function normalize(input) {
  if (!input || !['scene','cutout'].includes(input.kind)) throw new Error('Specify scene or cutout');
  const brief = {
    id: safeId(input.id), query: string(input.query,'query',180), action: string(input.action,'action'),
    kind: input.kind, queries: stringList(input.queries ?? [],'queries',5),
    mustShow: stringList(input.mustShow ?? [],'mustShow',10), dataClass: input.dataClass ?? 'local',
    directions: stringList(input.directions ?? defaultDirections,'directions',3),
  };
  if (!['public','local'].includes(brief.dataClass)) throw new Error('Invalid dataClass');
  if (brief.directions.length !== 3 || new Set(brief.directions).size !== 3) throw new Error('Specify three distinct editorial directions');
  for (const key of ['minWidth','minHeight']) {
    if (input[key] === undefined) continue;
    if (!Number.isSafeInteger(input[key]) || input[key] < 1 || input[key] > 4096) throw new Error('Invalid '+key);
    brief[key] = input[key];
  }
  return brief;
}

async function directory(episodeDir, id) {
  safeId(id);
  const episode = await realpath(episodeDir);
  if (!(await stat(episode)).isDirectory()) throw new Error('Episode must be a directory');
  return join(episode,'asset-choices',id);
}

// Linux releases the advisory file lock when its last open descriptor closes, also after a worker crash.
async function locked(root, fn) {
  await mkdir(root,{recursive:true});
  const handle = await open(join(tmpdir(),'w10-asset-options-'+hash(root)+'.lock'),'a',0o600);
  try {
    // flock inherits our descriptor and locks its shared open-file description.
    const child = spawn('flock',['-x','-w','240','3'], {stdio:['ignore','ignore','ignore',handle.fd]});
    await new Promise((resolve,reject) => {
      child.once('error', reject);
      child.once('exit', code => code === 0 ? resolve() : reject(new Error('Asset request is busy. Retry the same request.')));
    });
    return await fn();
  } finally { await handle.close(); }
}

async function atomicWrite(file, bytes) {
  const tmp = file+'.'+randomUUID()+'.tmp';
  try { await writeFile(tmp,bytes,{flag:'wx'}); await rename(tmp,file); }
  finally { await unlink(tmp).catch(e => { if (e.code !== 'ENOENT') throw e; }); }
}

async function artifact(root, bytes, ext) {
  const sub = join(root,'files');
  await mkdir(sub,{recursive:true});
  const name = hash(bytes)+'.'+ext;
  await atomicWrite(join(sub,name),bytes);
  return 'files/'+name;
}

async function current(root) {
  let bytes;
  try { bytes = await readFile(join(root,'request.json'),'utf8'); }
  catch (e) { if (e.code === 'ENOENT') return null; throw e; }
  const {revision,...body} = JSON.parse(bytes);
  if (hash(JSON.stringify(body)) !== revision) throw new Error('Changed or invalid asset decision');
  return {...body,revision};
}

async function save(root, body) {
  const {revision:prevRevision,...rest} = body;
  const state = {...rest, revision:hash(JSON.stringify(rest))};
  await atomicWrite(join(root,'request.json'), JSON.stringify(state,null,2)+'\n');
  return state;
}

function rowOf(candidate) {
  const {bytes,...rest} = candidate;
  return {...rest, sha256:hash(bytes)};
}

function assertRevision(request, token) {
  if (!request || request.revision !== token) throw new Error('Stale asset decision. Inspect the latest contact sheet.');
}

export async function getAssetRequest(episodeDir, requestId) {
  const state = await current(await directory(episodeDir,requestId));
  if (!state) throw new Error('Unknown asset request: '+requestId);
  return state;
}

async function newSet(brief, state, options) {
  const directions = state.directions;
  try {
    if (state.previousSets.length && !options.artist && !options.designs && !options.designsPath) {
      const fresh = new Error('The previous drawings were rejected. Supply three fresh views for this revision.');
      fresh.code = 'ARTIST_REQUIRED';
      throw fresh;
    }
    return await generateArtwork(brief,directions,options);
  } catch (error) {
    if (error.code !== 'ARTIST_REQUIRED' || options.artist || options.designs || options.designsPath || brief.dataClass !== 'public') throw error;
    const {generateWithFreeRouter} = await import('./free-artist.mjs');
    const designs = await generateWithFreeRouter(brief,directions);
    return generateArtwork(brief,directions,{designs});
  }
}

export async function requestAssetOptions(episodeDir, input, options = {}) {
  const brief = normalize(input);
  const root = await directory(episodeDir,brief.id);
  const rejects = options.rejectReason ? string(options.rejectReason,'rejection reason') : '';
  const supplied = Boolean(options.artist || options.designs || options.designsPath);
  return locked(root, async () => {
    let state = await current(root);
    if (state && JSON.stringify(state.brief) !== JSON.stringify(brief)) throw new Error('This ID belongs to a different brief. Use a new request ID.');
    if (options.retryToken) {
      assertRevision(state, options.retryToken);
      if (!rejects) throw new Error('Explain what the next alternatives should correct');
    } else if (state) {
      if (['selected','review-generated'].includes(state.status)) return state;
      if (state.status === 'review-bank' && !rejects) return state;
      if (state.status === 'needs-artwork' && state.awaitingArtist && !supplied) return state;
    }
    if (!state) {
      const matches = await findReusable(brief);
      state = {version:1,id:brief.id,brief,directions:brief.directions,status:'review-bank',
        candidates:matches.map(rowOf),sheet:null,rejection:null,selection:null,batch:0,previousSets:[]};
      if (matches.length) {
        state.sheet = await artifact(root,await makeBankSheet(brief,matches),'png');
        state = await save(root,state);
        if (!rejects) return state;
      }
    }
    const previousSets = [...state.previousSets];
    if (state.status === 'review-generated' || (state.status === 'selected' && state.selection?.from === 'generated')) {
      previousSets.push(state.candidates.map(r=>r.sha256));
    }
    const rejection = rejects || state.rejection || (state.candidates.length ? '' : 'No bank match for the requested subject and asset type.');
    const bankReview = state.status === 'review-bank' && state.candidates.length
      ? {sheet:state.sheet, ids:state.candidates.map(r=>r.id), reason:rejection} : (state.bankReview ?? null);
    const awaiting = {...state,status:'needs-artwork',candidates:[],sheet:null,selection:null,
      previousSets,rejection,bankReview,awaitingArtist:false,artistMessage:null};
    // Save the production brief before any creative work, so a restarted producer can fulfil it.
    state = await save(root,awaiting);
    let generated;
    try {
      generated = await newSet({...brief, rejection: state.rejection, batch: state.batch + 1},state,options);
    } catch (error) {
      if (error.code !== 'ARTIST_REQUIRED') throw error;
      return save(root,{...state,awaitingArtist:true,artistMessage:error.message.slice(0,400)});
    }
    if (!Array.isArray(generated) || generated.length !== 3) throw new Error('The artist must supply three alternatives.');
    let proof;
    try {
      proof = await reviewCandidates(brief,generated);
    } catch (error) {
      // The producer can fulfil a failed automatic proof with new original designs.
      if (supplied) throw error;
      return save(root,{...state,awaitingArtist:true,artistMessage:'Automatic proof failed: '+error.message.slice(0,300)});
    }
    const {sheet,dimensions} = proof;
    const candidates = [];
    for (const [i, option] of generated.entries()) {
      if (!formats.has(option.ext)) throw new Error('Unsupported candidate format');
      const {width,height} = dimensions[i];
      if (option.ext !== 'svg' && (width < (brief.minWidth ?? 1) || height < (brief.minHeight ?? 1))) throw new Error('Generated option is below the specified resolution');
      const digest = hash(option.bytes);
      if (state.previousSets.some(set => set.includes(digest))) throw new Error('A rejected artwork file was resubmitted. Supply fresh alternatives.');
      candidates.push({...rowOf(option),id:'option-'+(i+1),width,height,kind:brief.kind,file:await artifact(root,option.bytes,option.ext)});
    }
    return save(root,{...state,status:'review-generated',batch:state.batch+1,candidates,sheet:await artifact(root,sheet,'png')});
  });
}

async function candidateBytes(root, candidate) {
  let bytes;
  if (candidate.file) {
    if (!formats.has(candidate.ext) || candidate.file !== 'files/'+candidate.sha256+'.'+candidate.ext) throw new Error('Invalid candidate path');
    bytes = await readFile(join(root,candidate.file));
  } else {
    bytes = (await readReusable(candidate.id)).bytes;
  }
  if (hash(bytes) !== candidate.sha256) throw new Error('Selected artwork changed: '+candidate.id);
  return bytes;
}

export async function chooseAssetOption(episodeDir, requestId, {candidateId,reason,revision}) {
  reason = string(reason,'reason for choosing this picture');
  const root = await directory(episodeDir,requestId);
  return locked(root, async () => {
    const state = await current(root);
    if (state?.status === 'selected' && state.selection.candidateId === candidateId &&
        state.selection.reason === reason && [state.revision,state.selection.reviewRevision].includes(revision)) return state;
    assertRevision(state,revision);
    if (!['review-bank','review-generated'].includes(state.status)) throw new Error('There is no open set of candidates');
    const candidate = state.candidates.find(r=>r.id===candidateId);
    if (!candidate) throw new Error('Selection is outside this contact sheet');
    const bytes = await candidateBytes(root,candidate);
    const isNew = state.status === 'review-generated';
    const assetId = isNew ? await approveArtwork(state.brief,{...candidate,bytes}) : candidate.id;
    const selection = {candidateId,assetId,reason,from:isNew?'generated':'bank',reviewRevision:revision,sha256:candidate.sha256};
    return save(root,{...state,status:'selected',selection});
  });
}

export async function loadAssetChoice(episodeDir, requestId) {
  const state = await getAssetRequest(episodeDir,requestId);
  if (state.status !== 'selected' || !state.selection) throw new Error('Director has not selected artwork for '+requestId);
  const asset = await readReusable(state.selection.assetId);
  if (asset.kind !== state.brief.kind || hash(asset.bytes) !== state.selection.sha256) throw new Error('The selected pixels no longer match the approved decision');
  const image = await decodeAtDimensions(asset.bytes,asset.ext,asset.width,asset.height);
  // Render vectors once, outside the frame loop.
  const canvas = createCanvas(asset.width,asset.height);
  canvas.getContext('2d').drawImage(image,0,0,asset.width,asset.height);
  return {id:state.selection.assetId, requestId:state.id, kind:asset.kind, brief:state.brief,
    selectionReason:state.selection.reason, credit:asset.credit ?? asset.source, sha256:state.selection.sha256,
    draw(ctx,x,y,w,h,fit='contain') {
      if (![x,y,w,h].every(Number.isFinite) || w<=0 || h<=0 || !['contain','cover'].includes(fit)) throw new Error('Invalid asset choice draw layout');
      const scale = (fit==='cover'?Math.max:Math.min)(w/canvas.width,h/canvas.height);
      const dw=canvas.width*scale, dh=canvas.height*scale;
      ctx.save();
      try {
        ctx.beginPath(); ctx.rect(x,y,w,h); ctx.clip();
        ctx.drawImage(canvas,x+(w-dw)/2,y+(h-dh)/2,dw,dh);
      } finally { ctx.restore(); }
    }};
}
