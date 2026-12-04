// Run the trusted offline store against one request blob fetched by the ARM workflow.
import {createHash} from 'node:crypto';
import {readFile, writeFile, mkdir, appendFile} from 'node:fs/promises';
import path from 'node:path';
import {requestAssetOptions} from './store.mjs';
import {readReusable} from './catalogue.mjs';

const briefFields = ['id','kind','query','queries','action','mustShow','dataClass','directions','minWidth','minHeight'];
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

function requireObject(value, keys, name) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw Error('Expected a JSON object for ' + name);
  for (const key of Object.keys(value)) if (!keys.includes(key)) throw Error('Unknown ' + name + ' field: ' + key);
}

async function run() {
  const [input, out] = process.argv.slice(2);
  if (process.argv.length !== 4) throw Error('Usage: node worker.mjs REQUEST.json OUTPUT_DIRECTORY');
  const bytes = await readFile(input);
  if (!bytes.length || bytes.length > 65536) throw Error('Expected 1 to 65,536 bytes of request JSON');
  const request = JSON.parse(new TextDecoder('utf-8', {fatal:true}).decode(bytes));
  requireObject(request, ['brief','rejectReason'], 'request');
  requireObject(request.brief, briefFields, 'brief');
  if ('rejectReason' in request && (typeof request.rejectReason !== 'string' || !request.rejectReason.trim() ||
      request.rejectReason.length > 700)) throw Error('Expected a nonempty rejection reason of at most 700 characters');
  for (const key of ['ASSET_CODE_SHA','ASSET_REQUEST_SHA']) {
    if (!/^[a-f0-9]{40}$/.test(process.env[key] || '')) throw Error('Missing verified Git revision: ' + key);
  }
  // The caller supplies a new output directory. No producer episode is altered.
  const state = await requestAssetOptions(out, request.brief, {rejectReason:request.rejectReason});
  const prefix = 'asset-choices/' + state.id + '/';
  const outputs = [];
  for (const candidate of state.candidates) {
    let filename;
    if (candidate.file) {
      filename = prefix + candidate.file;
    } else {
      const entry = await readReusable(candidate.id);
      if (entry.sha256 !== candidate.sha256) throw Error('Bank artwork changed: ' + candidate.id);
      filename = 'bank-options/' + entry.sha256 + '.' + entry.ext;
      await mkdir(path.join(out,'bank-options'), {recursive:true});
      await writeFile(path.join(out,filename), entry.bytes, {flag:'wx'});
    }
    const art = await readFile(path.join(out,filename));
    if (sha256(art) !== candidate.sha256) throw Error('Candidate digest mismatch: ' + candidate.id);
    outputs.push({id:candidate.id, label:candidate.label, view:candidate.view, file:filename,
      sha256:candidate.sha256, source:candidate.source, license:candidate.license,
      sourceUrl:candidate.source_url, credit:candidate.credit});
  }
  const sheet = state.sheet ? {file:prefix+state.sheet, sha256:sha256(await readFile(path.join(out,prefix,state.sheet)))} : null;
  const stateFile = prefix + 'request.json';
  const receipt = {
    version:1,
    source:{repository:process.env.GITHUB_REPOSITORY, branch:process.env.ASSET_REQUEST_BRANCH,
      requestCommit:process.env.ASSET_REQUEST_SHA, requestPath:'automation/popup_books/asset-request.json',
      requestSha256:sha256(bytes), codeCommit:process.env.ASSET_CODE_SHA,
      runId:process.env.GITHUB_RUN_ID, runAttempt:process.env.GITHUB_RUN_ATTEMPT},
    requestId:state.id, status:state.status, revision:state.revision,
    decision:{file:stateFile, sha256:sha256(await readFile(path.join(out,stateFile)))}, sheet, candidates:outputs,
  };
  await writeFile(path.join(out,'receipt.json'), JSON.stringify(receipt,null,2)+'\n', {flag:'wx'});
  console.log(JSON.stringify({requestId:state.id,status:state.status,candidates:outputs.length,revision:state.revision}));
  if (process.env.GITHUB_STEP_SUMMARY) {
    const summary = state.status === 'needs-artwork' ? 'The request is waiting for an artist.' :
      `The director has ${outputs.length} ${state.status === 'review-bank' ? 'bank' : 'new'} pictures to review.`;
    await appendFile(process.env.GITHUB_STEP_SUMMARY, `**${state.id}** — ${summary}\n\n`);
  }
}

run().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
