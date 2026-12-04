import assert from 'node:assert/strict';
import { mkdtemp, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { createHash } from 'node:crypto';
import { createCanvas, loadImage } from '@napi-rs/canvas';

import { generateArtwork } from './artist.mjs';

const scenarios=[
  {query:'Lighthouse Fresnel lens',action:'Glass prisms concentrate light into a beam',mustShow:['Fresnel lens and outgoing rays']},
  {query:'Sea lock rising boat',action:'Water enters and raises a narrowboat inside the lock chamber',mustShow:['Upper and lower water levels']},
  {query:'Harbour tide gauge',action:'Read the changing waterline against the marked staff',mustShow:['Measured level against the scale']},
];

for(const scenario of scenarios) for(const kind of ['cutout','scene']){
  test(`${scenario.query} creates three materially different ${kind} drawings`,async()=>{
    const rows=await generateArtwork({...scenario,kind});
    assert.deepEqual(rows.map(r=>r.view),['wide','detail','cross-section']);
    const hashes=new Set();
    for(const row of rows){
      assert.equal(row.ext,'svg');
      assert.ok(Buffer.isBuffer(row.bytes));assert.ok(row.source);assert.ok(row.license);
      const image=await loadImage(row.bytes);
      assert.equal(image.width,720);assert.equal(image.height,kind==='scene'?1280:720);
      const ctx=createCanvas(108,192).getContext('2d');
      ctx.drawImage(image,0,0,108,192);
      const data=ctx.getImageData(0,0,108,192).data;
      let visible=0;const colours=new Set();
      for(let i=0;i<data.length;i+=4){
        if(data[i+3]>128){visible++;colours.add([data[i]>>3,data[i+1]>>3,data[i+2]>>3].join(','));}
      }
      assert.ok(colours.size>35);
      assert.ok(visible>1500);
      assert.equal(data[3],kind==='scene'?255:0);
      hashes.add(createHash('sha256').update(data).digest('hex'));
    }
    assert.equal(hashes.size,3);
  });
}

test('unrecognised subjects, opposite actions and unsupported required evidence need an artist',async()=>{
  for(const brief of [
    {query:'Baker setting a loaf in the oven',action:'The baker scores the dough'},
    {query:'Canal lock',action:'The boat descends when the chamber drains'},
    {query:'Lighthouse',action:'The keeper sounds the foghorn'},
    {query:'Tide gauge',action:'Graph the water level using a radar sensor'},
    {query:'Lighthouse Fresnel lens',action:'The lens focuses rays',mustShow:['A whale surfacing beside rocks and lighthouse keeper']},
    {query:'Lighthouse',action:'The beam catches the fog',mustShow:['A spinning helicopter']},
  ])await assert.rejects(generateArtwork(brief),{code:'ARTIST_REQUIRED'});
});

test('a director can reorder supported camera positions or request unavailable ones',async()=>{
  const brief={query:'Lighthouse Fresnel lens',action:'Direct light towards the sea',kind:'scene'};
  const result=await generateArtwork(brief,['Optical cross section','Wide headland view','Macro of concentric glass']);
  assert.deepEqual(result.map(row=>row.view),['cross-section','wide','detail']);
  await assert.rejects(generateArtwork(brief,['Aerial shot from a drone','Lens macro','Optical cross section']),{code:'ARTIST_REQUIRED'});
});

const colours=['#9eb599','#698895','#a0786b'];
const originals=()=>['wide','corner','close-up'].map((view,i)=>({
  label:'Pantry '+view,view,source:'Local production artist',license:'Project artwork',
  svg:`<svg xmlns="http://www.w3.org/2000/svg" width="720" height="1280"><path fill="${colours[i]}" d="M0 0h720v1280H0z"/></svg>`,
}));

test('arbitrary subjects and director instructions reach the asynchronous local artist',async()=>{
  const brief={query:'Closed pantry door',kind:'scene',action:'Daylight shows beneath it'};
  const directions=['Wide tile corridor','Threshold close-up','Reflection on boards'];
  const designs=originals();
  const rights={
    source:'A. Example, Field Studio',license:'CC BY 4.0',
    source_url:'https://example.org/field/study-12',license_url:'https://creativecommons.org/licenses/by/4.0/',
    credit:'Study 12 by A. Example (Field Studio), CC BY 4.0. Cropped by the producer.',
  };
  Object.assign(designs[0],rights);
  const rows=await generateArtwork(brief,directions,{artist:async received=>{
    assert.deepEqual(received,{brief,directions});return {designs};
  }});
  for(const [field,value] of Object.entries(rights))assert.equal(rows[0][field],value);
  assert.equal(rows[1].bytes.toString(),designs[1].svg);
  assert.equal(rows[2].source,'Local production artist');
  assert.equal(rows[2].license,'Project artwork');
  const png=createCanvas(12,12).toBuffer('image/png');
  const webp=createCanvas(12,12).toBuffer('image/webp');
  const withMedia=[designs[0],{label:'Raster detail',view:'detail',bytes:png,ext:'png'},
    {label:'Raster reverse',view:'reverse',bytes:new Uint8Array(webp),ext:'webp'}];
  assert.deepEqual((await generateArtwork(brief,directions,{designs:withMedia})).map(r=>r.ext),['svg','png','webp']);
});

test('design bundle combines literal and relative files and prevents leaving the authored folder',async()=>{
  const dir=await mkdtemp(join(tmpdir(),'what10things-artist-'));
  const outside=await mkdtemp(join(tmpdir(),'what10things-other-'));
  try{
    const designs=originals();
    const file=join(dir,'designs.json');
    const svg=designs[2].svg;
    await writeFile(join(dir,'reverse.svg'),svg);
    delete designs[2].svg;designs[2].file='reverse.svg';
    await writeFile(file,JSON.stringify({designs}));
    const rows=await generateArtwork({query:'Original pantry door'},[],{designsPath:file});
    assert.equal(rows[2].bytes.toString(),svg);
    await writeFile(join(outside,'other.svg'),svg);
    await symlink(join(outside,'other.svg'),join(dir,'outside.svg'));
    designs[2].file='outside.svg';
    await writeFile(file,JSON.stringify(designs));
    await assert.rejects(generateArtwork({},[],{designsPath:file}),/inside its design directory/);
  }finally{
    await Promise.all([rm(dir,{recursive:true,force:true}),rm(outside,{recursive:true,force:true})]);
  }
});

test('invalid artist output and missing licences never quietly become generated alternatives',async()=>{
  await assert.rejects(generateArtwork({},[],{designs:[]}),/three editorial/);
  const designs=originals();
  delete designs[0].license;
  await assert.rejects(generateArtwork({},[],{designs}),/licence/);
  await assert.rejects(generateArtwork({},[],{artist:async()=>{throw new Error('artist could not draw this subject');}}),/artist could not/);
});
