import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {execFile} from 'node:child_process';
import {createRequire} from 'node:module';
import {copyFile, mkdir, mkdtemp, readFile, readdir, rm, writeFile} from 'node:fs/promises';
import {dirname, join} from 'node:path';
import {test} from 'node:test';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {promisify} from 'node:util';

const {createCanvas} = createRequire(import.meta.url)('@napi-rs/canvas');
const exec = promisify(execFile);
const here = dirname(fileURLToPath(import.meta.url));
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const source = 'What10Things studio';
const sourceUrl = 'https://github.com/What10Things/what10things';
const svg = color => Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'+
  `<rect x="6" y="6" width="52" height="52" fill="${color}"/></svg>`);
const brief = {query:'gauge on a brass datum',queries:['tide staff'],kind:'cutout',mustShow:['gauge markings']};
const candidate = {id:'option-1',label:'Tide staff on a fixed datum',view:'Close view of the gauge markings',
  ext:'svg',kind:'cutout',width:64,height:64,source,license:'Project artwork'};

async function fixture(t) {
  const root = await mkdtemp(join(here,'.catalogue-test-'));
  t.after(() => rm(root,{force:true,recursive:true}));
  const bank = join(root,'bank'), options = join(root,'asset-options');
  await mkdir(join(bank,'art','test'),{recursive:true});
  await mkdir(options);
  for (const name of ['catalogue.mjs','proof.mjs']) await copyFile(join(here,name),join(options,name));
  await copyFile(join(here,'../bank/bank.mjs'),join(bank,'bank.mjs'));
  const module = pathToFileURL(join(options,'catalogue.mjs')).href;
  return {root,bank,options,module,bankApi:await import(pathToFileURL(join(bank,'bank.mjs')).href),api:await import(module)};
}

test('queries use complete phrases, alternate spellings, raster minima and verified source credits', async t => {
  const {bank,api} = await fixture(t);
  const art = join(bank,'art','test');
  const base = {id:'chart',title:'Gauge on a brass datum',kind:'cutout',width:64,height:64,
    family:'scale model',category:'research',tags:['gauge','tide staff'],source:'Chart Collection',
    source_url:'https://example.org/plate/1',license:'CC0-1.0',origin:'museum-mount',artist:'A. Brown',
    accession:'1934.1',date:'1934',credit_line:'Gift of C. Green',path:'art/test/chart.svg'};
  const bytes = svg('#2478aa');
  await writeFile(join(art,'chart.svg'), bytes);
  const rows=[{...base,sha256:digest(bytes)}];
  // Only the SVG meets both minima. The exact-title PNG is ranked ahead of its alternatives.
  const canvas=createCanvas(20,20); canvas.getContext('2d').fillRect(0,0,20,20);
  const small=canvas.toBuffer('image/png');
  await writeFile(join(art,'small.png'),small);
  rows.push({...base,id:'small',width:20,height:20,path:'art/test/small.png',sha256:digest(small)});
  rows.push({...base,id:'damaged',title:'Tide staff',path:'art/test/wrong.svg',sha256:'a'.repeat(64)});
  await writeFile(join(art,'wrong.svg'), Buffer.from('changed after review'));
  rows.push({...base,id:'absent',title:'Tide staff',path:'art/test/gone.svg',sha256:'b'.repeat(64)});
  for(let n=0;n<8;n++){
    const pixels=svg('#23456'+n);
    await writeFile(join(art,`test-${n}.svg`),pixels);
    rows.push({...base,id:'alt-'+n,title:'Tide staff '+n,tags:['tide staff'],path:`art/test/test-${n}.svg`,sha256:digest(pixels)});
  }
  await writeFile(join(bank,'index.json'),JSON.stringify({version:1,assets:rows}));
  const hits=await api.findReusable({...brief,minWidth:1000,minHeight:500});
  assert.equal(hits.length,6);
  assert.equal(hits[0].id,'chart');
  assert.equal(hits[0].source_url,base.source_url);
  assert.equal(hits[0].artist,base.artist);
  assert.equal(hits[0].accession,base.accession);
  assert.equal(hits[0].credit_line,base.credit_line);
  assert.match(hits[0].credit,/A\. Brown · 1934 · Chart Collection · 1934\.1 · Gift of C\. Green/);
  assert.equal(hits[0].license_url,'https://creativecommons.org/publicdomain/zero/1.0/');
  assert.deepEqual(hits[0].bytes, bytes);
  assert.ok(hits.every(hit=>hit.ext==='svg' && digest(hit.bytes)===hit.sha256));
  assert.deepEqual(await api.findReusable({...brief,queries:[],query:'tide hypothetical'}),[]);
  assert.deepEqual(await api.findReusable({...brief,kind:'scene'}),[]);
  assert.ok((await api.findReusable({...brief,queries:[],query:'gauge on a brass datum'})).some(r=>r.id==='small'));
  await assert.rejects(api.readReusable('damaged'), /digest mismatch/);
  await assert.rejects(api.readReusable('absent'), /ENOENT/);
  await assert.rejects(readdir(join(bank,'commissioned')), {code:'ENOENT'});
});

test('independent approvers publish one intact directory and shared bank readers see it immediately', async t => {
  const {bank,module,api,bankApi}=await fixture(t);
  const baseIndex='{"version":1,"assets":[]}';
  await writeFile(join(bank,'index.json'),baseIndex);
  const bytes=svg('#dd6633');
  const id='commissioned-'+digest(bytes);
  assert.deepEqual(bankApi.searchAssets('tide staff'),[]);
  const worker=`import {approveArtwork} from ${JSON.stringify(module)};const o=${JSON.stringify(candidate)};
    o.bytes=Buffer.from('${bytes.toString('base64')}','base64');console.log(await approveArtwork(${JSON.stringify(brief)},o));`;
  const children=await Promise.all(Array.from({length:4},()=>exec(process.execPath,['--input-type=module','-e',worker])));
  assert.ok(children.every(result=>result.stdout.trim()===id));
  assert.deepEqual(await readdir(join(bank,'commissioned')),[id]);
  assert.deepEqual((await readdir(join(bank,'commissioned',id))).sort(),['art.svg','entry.json']);
  assert.equal(await readFile(join(bank,'index.json'),'utf8'),baseIndex);
  assert.deepEqual(await readdir(join(bank,'art','test')),[]);
  assert.equal(bankApi.searchAssets('brass datum')[0].id,id);
  assert.equal((await api.findReusable(brief))[0].id,id);
  const approved=await api.readReusable(id);
  assert.equal(approved.source_url,sourceUrl);
  assert.deepEqual(approved.bytes,bytes);
  const fresh=await exec(process.execPath,['--input-type=module','-e',
    `import {readReusable} from ${JSON.stringify(module)}; console.log((await readReusable('${id}')).sha256);`]);
  assert.equal(fresh.stdout.trim(),digest(bytes));
  assert.equal(await api.approveArtwork(brief,{...candidate,bytes,label:'Different caption for the same illustration'}),id);
  assert.deepEqual(bankApi.creditsForAssets([id,id])[0].assetIds,[id]);
  const loaded=await bankApi.preloadAssets([id],{maxEdge:128});
  assert.equal(loaded.assets[0].width,128);
  const ctx=createCanvas(64,64).getContext('2d');bankApi.draw(ctx,id,0,0,64,64);
  assert.deepEqual([...ctx.getImageData(30,30,1,1).data],[221,102,51,255]);
  await assert.rejects(api.approveArtwork(brief,{...candidate,bytes,source:'A different rights holder'}),/conflicting/);
  await assert.rejects(api.approveArtwork(brief,{...candidate,bytes,width:128}),/Encoded dimensions/);
  await assert.rejects(api.approveArtwork(brief,{...candidate,bytes:Buffer.from('<html>not art</html>')}),/SVG|markup|element|root|image/i);
  assert.deepEqual(await readdir(join(bank,'commissioned')),[id]);
  await writeFile(join(bank,'commissioned',id,'art.svg'),svg('#000000'));
  await assert.rejects(api.readReusable(id),/digest mismatch/);
  await assert.rejects(api.approveArtwork(brief,{...candidate,bytes}),/digest mismatch/);
});

test('rights, format and resolution are preserved for non-project commissioned rasters', async t => {
  const {bank,api,bankApi}=await fixture(t);
  await writeFile(join(bank,'index.json'),'{"version":1,"assets":[]}');
  const c=createCanvas(48,96);c.getContext('2d').fillRect(3,4,32,44);
  const raster={...candidate,ext:'png',width:48,height:96,bytes:c.toBuffer('image/png'),source:'Artist A',
    license:'CC BY 4.0',license_url:'https://creativecommons.org/licenses/by/4.0/',
    credit:'Illustration by Artist A (CC BY 4.0)',source_url:'https://example.org/artwork'};
  await assert.rejects(api.approveArtwork({...brief,minWidth:49},raster),/dimensions/);
  await assert.rejects(api.approveArtwork(brief,{...raster,source_url:undefined}),/source URL/);
  const id=await api.approveArtwork(brief,raster);
  const reused=await api.readReusable(id);
  assert.equal(reused.credit,raster.credit);
  assert.equal(reused.source_credit,raster.credit);
  assert.equal(reused.license_url,raster.license_url);
  assert.deepEqual(await api.findReusable({...brief,minHeight:97}),[]);
  assert.equal((await api.findReusable({...brief,minWidth:48,minHeight:96}))[0].id,id);
  const next=createCanvas(48,96);next.getContext('2d').fillRect(11,4,31,55);
  const id2=await api.approveArtwork(brief,{...raster,bytes:next.toBuffer('image/png'),label:'Another angle'});
  const groups=bankApi.creditsForAssets([id,id2,id]);
  assert.equal(groups.length,1);assert.deepEqual(groups[0].assetIds,[id,id2]);
});
