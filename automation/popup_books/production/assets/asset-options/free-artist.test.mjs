import test from 'node:test';
import assert from 'node:assert/strict';
import {createCanvas,loadImage} from '@napi-rs/canvas';
import {createFreeArtist} from './free-artist.mjs';

const directions = ['Side elevation of the peeler','Close view of the crank','End-on view of the spindle'];
const brief = {dataClass:'public',query:'hand-cranked apple peeler',kind:'cutout',action:'The crank turns the apple on its spindle.',
  rejection:'Show the fork touching the apple.',mustShow:['clamped base','turned crank'],localPath:'/do/not/forward'};
const envelope = {ok:true,free_route:true,paid_fallback:false,data_class:'public',task_class:'structured_json',provider:'freellmapi',model:'example/model:free'};
function example(view) {
  return {title:directions[view],shapes:[
    ['path','#416e5f','#203034',3,'M 44 288 L 108 190 L 250 185 Q 263 186 255 213 L 143 220 L 118 290 Z'],
    ['rect','#c49047','#203034',3,42,282,230,22],
    ['ellipse','#bc5545','#203034',3,260,180,36,54],
    ['ellipse','#d9bb85','none',0,248,166,9,22],
    ['rect','#8a8e80','none',0,80,176,158,6],
    ['ellipse','none','#585265',8,100 + view * 24,210,30,58],
    ['rect','#574a43','none',0,45,300,12,49],
    ['path','none','#203034',8,'M 43 343 h 38 v -16'],
    ['ellipse','#dfcd93','none',0,285,154+view*46,12+view*21,19],
  ]};
}
async function bytesFromSvg(svg) {
  const img = await loadImage(Buffer.from(svg));
  const c = createCanvas(img.width,img.height), ctx = c.getContext('2d');
  ctx.drawImage(img,0,0);
  return ctx.getImageData(0,0,c.width,c.height).data;
}

test('three public options use isolated clear briefs, rejection feedback, and safe rasterizable shapes',async () => {
  const requests = [];
  const artist = createFreeArtist(async p => {
    requests.push(p);
    return {...envelope,content:JSON.stringify(example(requests.length-1))};
  });
  const out = await artist(brief,directions);
  assert.equal(out.length,3);
  assert.deepEqual(out.map(r => r.view), directions);
  for (const [i,option] of out.entries()) {
    assert.match(option.source,/freellmapi \/ example\/model:free/);
    assert.equal(option.license,'Project artwork');
    const p = requests[i], value = JSON.parse(p.user);
    assert.equal(p.data_class,'public');
    assert.equal(value.directorFeedback,brief.rejection);
    assert.equal(value.view,directions[i]);
    assert.deepEqual(value.previousViews,directions.slice(0,i));
    assert.ok(!p.user.includes(brief.localPath));
    const data = await bytesFromSvg(option.svg);
    assert.equal(data[3],0);
    assert.ok(data.some((v,k) => k % 4 === 3 && v > 240));
  }
});

test('missing and private classifications never call transport', async () => {
  let calls = 0;
  for (const dataClass of [null,'local','sensitive','PUBLIC']) {
    await assert.rejects(createFreeArtist(() => {calls++;})({...brief,dataClass},directions),{code:'ARTIST_REQUIRED'});
  }
  assert.equal(calls,0);
});

test('cost and classification are checked independently for every response and never retried on mismatch',async () => {
  for (const override of [{paid_fallback:true},{paid_fallback:null},{free_route:false},{data_class:'internal'},{task_class:'chat'},{provider:''}]) {
    let calls = 0;
    const artist = createFreeArtist(async () => ({...envelope,...(calls ? override : {}),content:JSON.stringify(example(calls++))}));
    await assert.rejects(artist(brief,directions),{code:'ARTIST_REQUIRED'});
    assert.equal(calls,2);
  }
});

test('rejects raw markup, invalid path groups, unsafe paint and repeated geometry, even after a repair',async () => {
  for (const bad of ['markup','path','paint','repaint']) {
    let calls = 0;
    const artist = createFreeArtist(async () => {
      const n = calls++;
      const v = example(bad === 'repaint' ? 0 : n % 3);
      v.title = 'Public view ' + n;
      if (bad === 'path') v.shapes[0][4] = 'M 27 18 C 82 6';
      if (bad === 'paint') v.shapes[0][1] = 'url(https://example.invalid/a)';
      if (bad === 'repaint') v.shapes[0][1] = n ? '#efefef' : '#141414';
      return {...envelope, content: bad === 'markup' ? '<svg><image href="file:///dev/null"/></svg>' : JSON.stringify(v)};
    });
    await assert.rejects(artist(brief,directions),{code:'ARTIST_REQUIRED'});
    assert.equal(calls,bad === 'repaint' ? 3 : 2);
  }
});

test('bounded transport retry, bounded malformed-output retry, and non-disclosing handoff on outage',async () => {
  let calls = 0;
  const artist = createFreeArtist(async () => {
    const n = calls++;
    if (!n) throw Error('sensitive transport detail');
    if (n===2) return {...envelope, content:'oops'};
    return {...envelope, content:JSON.stringify(example(n===1 ? 0 : n-2))};
  });
  assert.equal((await artist(brief,directions)).length,3);
  assert.equal(calls,5);
  calls = 0;
  const offline = createFreeArtist(async () => {calls++;throw Error('sensitive transport detail');});
  await assert.rejects(offline(brief,directions), error=>error.code==='ARTIST_REQUIRED'&&!error.message.includes('sensitive'));
  assert.equal(calls,2);
});

test('scene artist uses the portrait canvas in both instructions and raster dimensions',async()=>{
  let n = 0;
  const artist = createFreeArtist(async p => {
    assert.match(JSON.parse(p.user).canvas,/405 by 720/);
    return {...envelope,content:JSON.stringify(example(n++))};
  });
  const [scene] = await artist({...brief,kind:'scene'},directions);
  const image = await loadImage(Buffer.from(scene.svg));
  assert.deepEqual([image.width,image.height],[405,720]);
});

test('repair accepts bounded static SVG after the native proof parser; links and scripts still fail',async () => {
  function svg(n) {
    const marks = Array.from({length:9},(_,i)=>`<rect x='${15+i*35}' y='${20+i*(7+n)}' width='30' height='${40+n*10}' fill='${['#112244','#665544','#aabbcc'][i%3]}'/>`).join('');
    return `<svg xmlns='http://www.w3.org/2000/svg' width='512' height='512' viewBox='0 0 512 512'>${marks}</svg>`;
  }
  let index = 0;
  const artist = createFreeArtist(async (payload, wait) => {
    assert.ok(wait>=120000 && wait<=245000);
    const i=index++;
    if (!i) return {...envelope,content:JSON.stringify({title:'unsuitable',shapes:[['unknown']]})};
    if (i===1) assert.match(payload.system,/complete original, static SVG/);
    return {...envelope,content:JSON.stringify({title:'Bellows camera',svg:svg(i)})};
  });
  const out = await artist(brief,directions);
  assert.equal(new Set(out.map(v=>v.label)).size,3);
  assert.ok((await bytesFromSvg(out[0].svg)).length);
  for(const extra of ["<script>ignored</script>","<image href='https://example.invalid/a'/>"]) {
    const unsafe = createFreeArtist(async()=>({...envelope,content:JSON.stringify({title:'Unsafe',svg:svg(1).replace('</svg>',extra+'</svg>')})}));
    await assert.rejects(unsafe(brief,directions),e=>e.code==='ARTIST_REQUIRED'&&e.message.includes('static SVG'));
  }
});

test('drops only a bottom full-canvas rectangle for a transparent cutout, retaining every foreground and scene layer',async () => {
  const ground = ['rect','#432100','#321000',4,-1,-1,514,514];
  const panel = ['rect','#a63414','none',0,212,310,75,45];
  function transport(first, second) {
    let n=0;
    return async () => {
      const sketch=example(n++);
      sketch.shapes.unshift(first,second);
      return {...envelope,content:JSON.stringify(sketch)};
    };
  }
  const [cutout]=await createFreeArtist(transport(ground,panel))(brief,directions);
  assert.ok(!cutout.svg.includes('#432100')); assert.ok(cutout.svg.includes('#a63414'));
  assert.equal((await bytesFromSvg(cutout.svg))[3],0);
  const [scene]=await createFreeArtist(transport(['rect','#432100','none',0,0,0,405,720],panel))({...brief,kind:'scene'},directions);
  assert.ok(scene.svg.includes('#432100')); assert.equal((await bytesFromSvg(scene.svg))[3],255);
  const [other]=await createFreeArtist(transport(panel,ground))(brief,directions);
  assert.ok(other.svg.includes('#432100')); assert.ok(other.svg.includes('#a63414'));
  const [partial]=await createFreeArtist(transport(['rect','#432100','none',0,0,0,510,512],panel))(brief,directions);
  assert.ok(partial.svg.includes('#432100'));
});
