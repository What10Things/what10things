// Original explanatory model. See assets/README.md for the engineering references.
import { colours, disc, flangedWheel, leader, lettering, line, shape, studioPaper, tracking } from './studio.mjs';

export const pitchShots = Object.freeze(['pillars', 'undercarriage', 'wheel-detail', 'split-line', 'halfway-line', 'lower-field', 'return']);
const limit = value => Math.max(0, Math.min(1, value));
const ease = value => { const t = limit(value); return t*t*(3 - 2*t); };
const { ivory, brass, coral } = colours;

function heading(g, title, location, light = false) {
  const ink = light ? '#283830' : ivory, accent = light ? '#8f422f' : '#e8ad71';
  line(g, [[34,59],[62,59]], accent, 2.2);
  tracking(g, location, 73, 62, 9.5, accent, 1.65);
  title.forEach((row, i) => lettering(g, row, 32, 127+i*54, 55, ink, 'Georgia, serif', 'bold'));
}

// A common surface and a common line texture feed all three trays. The middle section
// contains the centre circle; the halfway line provides the visible cross-tray join.
const UNIT = 180, LENGTH = 270;
function field(g) {
  g.fillStyle = '#8aaf70'; g.fillRect(0,0,UNIT,LENGTH);
  for (let i=0;i<12;i++) {
    g.fillStyle = ['#88ad6d','#76a366','#82aa69','#6d9b63'][i%4];
    g.fillRect(0,i*LENGTH/12,UNIT,LENGTH/12+.1);
  }
  // Fixed seed and short strokes read as mown turf without shimmering between frames.
  let seed=524293; const sample=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  for(let layer=0;layer<2;layer++){
    g.beginPath();
    for(let i=0;i<1300;i++){const x=sample()*UNIT,y=sample()*LENGTH;g.moveTo(x,y);g.lineTo(x+.45,y+.9);}
    g.strokeStyle=layer?'#345d482d':'#eaf0bf48';g.lineWidth=.48;g.stroke();
  }
  g.strokeStyle='#faf1c9';g.lineWidth=1.25;g.strokeRect(6,6,168,258);
  line(g,[[6,135],[174,135]],'#fff3cf',1.55);
  g.strokeRect(38,6,104,40);g.strokeRect(38,224,104,40);
  g.strokeRect(66,6,48,14);g.strokeRect(66,250,48,14);
  for(const y of [35,235])disc(g,90,y,1,'#f3edc8');
  g.beginPath();g.arc(90,135,22.7,0,Math.PI*2);g.stroke();disc(g,90,135,1.35,'#fff2ca');
  for(const [y,start,end] of [[35,.51,Math.PI-.51],[235,Math.PI+.51,Math.PI*2-.51]]){
    g.beginPath();g.arc(90,y,22.7,start,end);g.stroke();
  }
}

let fieldTexture;
function grass(g) {
  if (typeof globalThis.OffscreenCanvas !== 'function') { field(g); return; }
  if (!fieldTexture) {
    fieldTexture = new globalThis.OffscreenCanvas(UNIT*4,LENGTH*4);
    const context=fieldTexture.getContext('2d');context.scale(4,4);field(context);
  }
  g.drawImage(fieldTexture,0,0,UNIT,LENGTH);
}

const project=(u,v,z=0)=>[47+213*u+111*v, 449+75*u-157*v-z];
function plane(g, pts, face, edge, width) {shape(g,pts.map(p=>project(...p)),face,edge,width);}
function beam(g, a, b, colour, width) {line(g,[project(...a),project(...b)],colour,width);}
function face(g, x0, x1, y0, y1, z, paint) {
  plane(g,[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]],paint);
}
function transformFace(g, u, v, z) {
  g.transform(213/UNIT,75/UNIT,111/LENGTH,-157/LENGTH,...project(u,v,z));
}

function housing(g) {
  // A single-tier schematic stand leaves the opening and the two fixed supports legible.
  for(let i=7;i>=0;i--){
    const y=1.09+i*.036, z=54+i*3.8;
    face(g,-.125,1.125,y,y+.041,z,i%2?'#6e8582':'#7f9188');
    plane(g,[[-.125,y,z], [1.125,y,z],[1.125,y,z-3.2],[-.125,y,z-3.2]],'#314c52');
    for(let j=0;j<23;j++){
      const x=-.105+j*.054;
      if(j===7||j===15)continue;
      beam(g,[x,y+.02,z+1.2],[x+.033,y+.02,z+1.2],i%3===0?'#c4b99a':'#a4b1a2',1.7);
    }
  }
  beam(g,[-.15,1.08,54],[1.14,1.08,54],'#162f37',7);
  beam(g,[-.15,1.08,56],[1.14,1.08,56],'#e1c59a',2);
}

function deck(g) {
  plane(g,[[-.12,-.09,-28],[1.15,-.09,-28],[1.15,1.39,-28],[-.12,1.39,-28]],'#12272a');
  for(const [x0,x1,y0,y1,depth,paint] of [
    [-.10,1.12,-.07,1.39,-16,'#bcab86'],[-.085,1.105,-.055,1.37,-12,'#7b8a79'],
    [-.07,1.09,-.045,1.35,-9,'#b2b6a1'],[-.035,1.045,-.02,1.29,-7,'#54766c'],
  ])face(g,x0,x1,y0,y1,depth,paint);
  plane(g,[[-.10,-.07,-16],[1.12,-.07,-16],[1.12,-.07,-23],[-.10,-.07,-23]],'#7f795f');
  plane(g,[[1.12,-.07,-16],[1.12,1.39,-16],[1.12,1.39,-23],[1.12,-.07,-23]],'#53635c');
  for(let i=0;i<12;i++){const v=.06+i*.081;beam(g,[.04,v,-6],[.96,v,-6],'#c6d0aacc',.95);}
  for(let i=0;i<22;i++){
    const v=.05+i*.041;
    for(const u of [.32,.69])beam(g,[u,v,-6],[u+.018,v,-6],'#cbcfad',.8);
  }
  for(const u of [-.04,1.05])beam(g,[u,0,-6],[u,1.31,-6],'#b5ae93',1.4);
  // Soft occlusion at the mouth, in the same projection as the lower artificial field.
  face(g,-.06,1.08,1.10,1.34,-5,'#2e4a4b');
}

function tray(g, l, r, offset, advance) {
  const z=8;
  g.save();
  // A physical cut at the mouth keeps the stored portion behind the stand.
  g.beginPath();
  const mouth=[[-.40,-.26,0],[1.42,-.26,0],[1.42,1.12,0],[-.40,1.12,0]].map(v=>project(...v));
  g.moveTo(...mouth[0]);for(const pt of mouth.slice(1))g.lineTo(...pt);g.closePath();g.clip();
  const x0=l+offset, x1=r+offset, y0=advance;
  face(g,x0+.015,x1+.015,y0-.015,1+y0,-4,'#273d32a6');
  plane(g,[[x1,y0,z],[x1,y0+1,z],[x1,y0+1,0],[x1,y0,0]],'#494d39');
  plane(g,[[x0,y0,z],[x1,y0,z],[x1,y0,0],[x0,y0,0]],'#775c43');
  beam(g,[x0,y0,.5],[x1,y0,.5],'#c5b38b',1.55);
  for(let u=x0+.021;u<x1;u+=.023)beam(g,[u,y0,z-2],[u-.006,y0,z-4.7],'#b89562',.5);
  g.save();transformFace(g,offset,advance,z);
  g.beginPath();g.rect(l*UNIT,0,(r-l)*UNIT,LENGTH);g.clip();grass(g);g.restore();
  beam(g,[x0,y0,z],[x1,y0,z],'#d1d6a0',.8);
  g.restore();
}

function pillars(g) {
  for(const u of [.18,.82]){
    const feet=project(u,1.07,0), joint=project(u,1.07,30);
    line(g,[feet,joint,project(u-.066,1.07,54)],'#283b3b',7);
    line(g,[joint,project(u+.063,1.07,54)],'#283b3b',7);
    line(g,[feet,joint,project(u-.066,1.07,54)],'#e7a66a',4.4);
    line(g,[joint,project(u+.063,1.07,54)],'#e7a66a',4.4);
    line(g,[[feet[0]-1.3,feet[1]], [joint[0]-1.3,joint[1]]],'#f6cb8b',.95);
  }
}

function stadium(g, state) {
  studioPaper(g,'midnight');heading(g,state.heading ?? ['Past the','pillars?'],'TOTTENHAM  /  SOUTH STAND');
  g.save();g.translate(0,55);housing(g);deck(g);
  tray(g,0,.24,-state.split,state.travel);
  tray(g,.24,.76,0,state.travel);
  tray(g,.76,1,state.split,state.travel);
  pillars(g);
  leader(g,[project(.18,1.07,31),[116,264],[35,264]],brass);
  tracking(g,'FIXED SUPPORTS',35,253,12,'#f4ca92',1.05);
  g.restore();
  if(state.travel>.86){
    const target=project(.54,.30,-6);
    leader(g,[[target[0],target[1]+55],[111,573],[38,573]],'#bed5b8');
    tracking(g,'LOWER FIELD',38,594,12,ivory,1);
  }
}

function pillarsShot(g,t, reverse = false) {
  const action=reverse?1-t:t;
  stadium(g, {
    split:.012+.108*ease(action/.45),
    travel:1.22*ease((action-.40)/.6),
    heading:reverse?['Back onto','the pitch.']:undefined,
  });
}

function cutSection(g,t,detail=false) {
  studioPaper(g,'parchment');heading(g,detail?['On the','rails.']:['Under','the turf'],'PITCH TRAY  /  CUTAWAY',true);
  g.save();g.beginPath();g.rect(0,204,480,364);g.clip();
  if(detail){g.translate(225,430);g.scale(2.1,2.1);g.translate(-248-t*10,-432);}
  const dx=t*32;
  // Matte shadow gives the detached model a sense of thickness.
  const shade=g.createRadialGradient(242,490,2,242,490,190);
  shade.addColorStop(0,'#493d3055');shade.addColorStop(1,'#493d3000');
  g.fillStyle=shade;g.save();g.translate(0,371);g.scale(1,.25);g.fillRect(0,280,480,400);g.restore();
  g.save();g.translate(dx,0);
  const x0=-18,x1=401,base=385;
  // Axonometric upper turf, with a painted line that wraps out of view.
  shape(g,[[x0,306],[x1,306],[x1+53,271],[x0+53,271]],'#719956');
  for(let i=0;i<6;i++)shape(g,[[x0+i*76,306],[x0+i*76+35,306],[x0+i*76+88,271],[x0+i*76+53,271]],'#81a865');
  shape(g,[[123,306],[131,306],[184,271],[176,271]],'#ecebc3');
  shape(g,[[x0,306],[x1,306],[x1,353],[x0,353]],'#8d6446');
  shape(g,[[x1,306],[x1+53,271],[x1+53,319],[x1,353]],'#624f3b');
  g.fillStyle='#a78259';g.fillRect(x0,329,x1-x0,22);
  let seed=1337;const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  for(let i=0;i<290;i++){
    const x=x0+random()*(x1-x0), y=309+random()*39;
    g.fillStyle=i%3?'#c79e704d':'#563e353f';g.fillRect(x,y,random()*3+.8,random()*1.8+.6);
  }
  // Roots are attached to the soil line; their pattern translates with the tray.
  for(let i=0;i<88;i++){
    const x=x0+random()*(x1-x0),d=2+random()*15;
    line(g,[[x,306],[x-1,310],[x+1,311+d*.3],[x-2,309+d]],'#dabb8382',.7);
  }
  for(let i=0;i<255;i++){
    const x=x0+random()*(x1-x0),h=1.5+random()*5;
    line(g,[[x,307],[x+.9,307-h]],i%3?'#739c57':'#a1b76e',1);
  }
  g.fillStyle='#465d60';g.fillRect(x0,351,x1-x0,34);
  g.fillStyle='#b6b399';g.fillRect(x0,352,x1-x0,3);g.fillStyle='#263f45';g.fillRect(x0,378,x1-x0,7);
  shape(g,[[x1,351],[x1+53,319],[x1+53,351],[x1,385]],'#354c50');
  for(let x=x0+8;x<x1;x+=33){
    line(g,[[x,377],[x+15,358],[x+30,377]],'#77908a',2.7);
    for(const y of [355,381])disc(g,x,y,1.1,'#d9c9a0');
  }
  for(const x of [65,258]){
    shape(g,[[x-26,base],[x+26,base],[x+19,406],[x-19,406]],'#43595b','#9a9a80',1.8);
    flangedWheel(g,x,428,32,t*.88);
  }
  g.restore();
  g.fillStyle='#6a7872';g.fillRect(0,462,480,7);g.fillStyle='#293e42';g.fillRect(0,469,480,10);
  g.fillStyle='#b4b39a';g.fillRect(0,462,480,2.5);g.fillStyle='#5c675e';g.fillRect(0,477,480,5);
  for(let x=-12;x<480;x+=48) {
    shape(g,[[x,484],[x+27,484],[x+34,494],[x-7,494]],'#8d7a5d');
    line(g,[[x,486],[x+26,486]],'#bda47b',1);
  }
  g.restore();
  if(detail){
    leader(g,[[240,496],[314,562],[393,562]],'#754831');
    tracking(g,'STEEL RAIL',294,584,12,'#65452f',1.15);
  } else {
    leader(g,[[260+dx,429],[310,523],[390,523]],'#754831');
    tracking(g,'WHEEL ON RAIL',267,544,12,'#65452f',1.15);
    lettering(g,'The turf travels with its soil.',35,609,20,'#354537','Georgia, serif','bold');
  }
}

function halfway(g,t,opening=false) {
  studioPaper(g,'indigo');heading(g,opening?['Two','seams.']:['The line','rejoins.'],'HALFWAY  /  OVERHEAD');
  // The crop, camera and field markings are fixed. Only the two outer panels move.
  const gap=opening?18*ease(t):28*(1-ease(t/.83)), scale=1.70, x0=86,y0=159;
  g.save();g.beginPath();g.rect(30,244,420,287);g.clip();
  g.fillStyle='#142a2a';g.fillRect(15,234,450,315);
  for(let i=0;i<13;i++)line(g,[[10,245+i*22],[465,245+i*22]],'#45645e',1);
  for(const [lo,hi,offset] of [[0,.24,-gap],[.24,.76,0],[.76,1,gap]]){
    g.save();g.translate(x0+offset,y0);g.scale(scale,scale);g.beginPath();
    g.rect(lo*UNIT,0,(hi-lo)*UNIT,LENGTH);g.clip();grass(g);g.restore();
  }
  g.restore();
  line(g,[[30,244],[450,244]],'#c8bf9e',1.3);line(g,[[30,531],[450,531]],'#a3b5a7',1);
  const x=x0+.24*UNIT*scale-gap*.5;
  leader(g,[[x,y0+135*scale],[x,556],[58,556]],brass);
  tracking(g,'HALFWAY LINE',58,578,12,brass,1.3);
}

// Lower pitch shown schematically. Yard lines, hash marks and end zones identify
// American football. No club branding or unverified event livery is reproduced.
function lowerField(g,t) {
  studioPaper(g,'midnight');heading(g,['A second','field.'],'UNDER THE GRASS  /  OVERHEAD');
  g.save();const x=56,y=229,w=350,h=365;
  g.beginPath();g.rect(x,y,w,h);g.clip();
  const scale=1.0+.065*ease(t);
  g.translate(x+w/2,y+h*.5);g.scale(scale,scale);g.translate(-w/2,-h*.5);
  g.fillStyle='#497361';g.fillRect(0,0,w,h);
  const end=h/12,span=h-2*end;
  g.fillStyle='#345a53';g.fillRect(0,0,w,end);g.fillRect(0,h-end,w,end);
  for(let i=0;i<10;i++){
    if(i%2===0){g.fillStyle='#527b68';g.fillRect(0,end+i*span/10,w,span/10);}
  }
  g.strokeStyle='#dfe4c6';g.lineWidth=2.3;g.strokeRect(4,2,w-8,h-4);
  for(let i=0;i<=20;i++){
    const yy=end+span*i/20;
    line(g,[[4,yy],[w-4,yy]],'#edf0d9',i%2===0?1.7:1.15);
  }
  g.strokeStyle='#e8ecd4';g.lineWidth=.95;g.beginPath();
  for(let yard=1;yard<100;yard++){
    if(yard%5===0)continue;
    const yy=end+span*yard/100;
    for(const xx of [6,w*.44,w*.56,w-13]){g.moveTo(xx,yy);g.lineTo(xx+7,yy);}
  }
  g.stroke();
  for(let n=1;n<10;n++){
    const value=String(Math.min(n,10-n)*10), yy=end+span*n/10;
    for(const side of [0,1]){
      g.save();g.translate(side?w-36:36,yy);g.rotate(side?-Math.PI/2:Math.PI/2);
      g.fillStyle='#f0efd6';g.textAlign='center';g.font='bold 16px sans-serif';g.fillText(value,0,-2);g.restore();
    }
  }
  g.restore();
  line(g,[[55,620],[99,620]],brass,2.2);
  lettering(g,'American football',112,626,20,ivory,'Georgia, serif','bold');
}

export function renderPitchShot(g, shot, progress = 0) {
  if (!pitchShots.includes(shot)) throw Error('Unknown sliding-pitch shot: '+shot);
  if (!Number.isFinite(progress)) throw Error('Expected a finite shot progress');
  g.save();g.lineJoin='round';g.lineCap='round';
  const t=limit(progress);
  switch(shot) {
    case 'pillars': pillarsShot(g,t);break;
    case 'return': pillarsShot(g,t,true);break;
    case 'undercarriage':cutSection(g,t);break;
    case 'wheel-detail':cutSection(g,t,true);break;
    case 'split-line':halfway(g,t,true);break;
    case 'halfway-line':halfway(g,t);break;
    case 'lower-field':lowerField(g,t);break;
  }
  g.restore();return true;
}

// A self-contained non-publishing demonstration aligned to the 27.254 s pilot audio.
// The first and second wide shots share an unmoving camera so that the pillars
// serve as registration marks. The halfway line is followed during the close-up.
export function renderPitchProof(g, seconds) {
  if (!Number.isFinite(seconds)) throw Error('Expected a finite cue time');
  const t=Math.max(0,seconds);
  // Open in the middle of the operation: a moving outside tray and stationary
  // amber support set the puzzle immediately. Cut back to the beginning of
  // the move when the narrator asks the viewer to follow the painted line.
  if(t<2.61){
    g.save();g.lineJoin='round';g.lineCap='round';
    stadium(g,{split:.12,travel:.13+.41*ease(t/2.38)});
    g.restore();return true;
  }
  if(t<6.68) return renderPitchShot(g,'split-line',ease((t-4.16)/2.49)*.45);
  if(t>=23.73) return renderPitchShot(g,'lower-field',(t-23.73)/3.5);
  const split=.024+.096*ease((t-12.00)/2.26);
  const travel=.30*ease((t-14.26)/3.1)+.94*ease((t-19.19)/3.85);
  g.save();g.lineJoin='round';g.lineCap='round';
  stadium(g,{split,travel,heading:t<6.68?undefined:
    t<17.45?['Make','room.']:['Beneath','the grass.']});
  g.restore();return true;
}
