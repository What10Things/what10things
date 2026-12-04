// All additional drawings are original editorial diagrams. Asset-bank shots retain their native resolution.
import {renderPitchShot} from '../../production/assets/sliding-pitch.mjs';
import {colours, disc, flangedWheel, leader, lettering, line, shape, studioPaper, tracking} from '../../production/assets/studio.mjs';

const {ink, ivory, brass, coral} = colours;
const clamp = u => Math.max(0, Math.min(1, u));
const ease = value => {const u = clamp(value); return u*u*(3-2*u);};
const lerp = (a,b,x) => a+(b-a)*x;

function page(g, title, subtitle, light=false) {
  studioPaper(g, light ? 'parchment' : 'indigo');
  const accent=light?'#824c31':brass, type=light?'#253b37':ivory;
  line(g,[[32,66],[58,66]],accent,2);
  tracking(g,subtitle,68,70,10,accent,1.5);
  lettering(g,title,32,145,43,type,'Georgia, serif','bold');
}

function arrow(g, a, b, colour, width=2) {
  line(g,[a,b],colour,width);
  const angle=Math.atan2(b[1]-a[1],b[0]-a[0]);
  g.save();g.translate(...b);g.rotate(angle);
  shape(g,[[0,0],[-10,-5],[-7,0],[-10,5]],colour);g.restore();
}

// Holding a single overhead reference through the two moves keeps the stand and the
// centre tray registered. The yellow supports sit in the two opened clearances.
function plan(g, stage, p) {
  const t=ease(p);
  const states={
    'first-clearance':[.08+.51*t,0], 'blocked-path':[0,0], 'trace-columns':[0,0], 'slices':[.025+.11*t,0],
    'cut-paper':[.025*ease(p),0], 'centre-track':[.018,0], 'outward':[.02+.98*t,0],
    'sightline':[1,0], 'through':[1,.79*t], 'last-clear':[1,.85*(1-t)],
  };
  const [gap,adv]=states[stage];
  const title={'first-clearance':'Two gaps open.', 'blocked-path':'A straight push?', 'trace-columns':'Trace the route.',slices:'Three long strips.',
    'cut-paper':'Just two cuts.', 'centre-track':'Track the middle.', outward:'Room on each side.',
    sightline:'Look up the gap.', through:'Past the supports.', 'last-clear':'Leave the gaps open.'}[stage];
  page(g,title,'PITCH PLAN  /  DIAGRAM');
  const x=78,y=300,w=310,h=287,split=18*gap,drive=adv*(h+12);
  // Stand cross-hatching gives the roof a recognisable texture without hiding the entry.
  g.fillStyle='#13292c';g.fillRect(42,198,387,98);
  for(let k=0;k<7;k++) {
    const yy=204+k*11;
    line(g,[[44,yy],[426,yy]],k%2?'#58746e':'#667e73',3);
    for(let ix=0;ix<29;ix++) if(ix!==10&&ix!==20) line(g,[[48+13*ix,yy-2],[54+13*ix,yy-2]],'#b7b289',1.2);
  }
  lettering(g,'South Stand',51,190,14,ivory,'sans-serif','bold');
  g.fillStyle='#41675d';g.fillRect(x,y,w,h);
  for(let k=1;k<13;k++)line(g,[[x+2,y+k*h/13],[x+w-2,y+k*h/13]],'#b5c8ab',1.2);
  g.save();g.beginPath();g.rect(44,277,382,315);g.clip();
  for(const [lo,hi,off] of [[0,.24,-split],[.24,.76,0],[.76,1,split]]) {
    g.save();g.translate(off,-drive);g.beginPath();g.rect(x+w*lo,y,(hi-lo)*w,h);g.clip();
    g.fillStyle='#83a86d';g.fillRect(x,y,w,h);
    for(let k=0;k<12;k+=2){g.fillStyle='#729a63';g.fillRect(x,y+k*h/12,w,h/12);}
    g.strokeStyle='#f2eccb';g.lineWidth=2.4;g.strokeRect(x+5,y+5,w-10,h-10);
    line(g,[[x+5,y+h/2],[x+w-5,y+h/2]],ivory,2.4);
    g.beginPath();g.arc(x+w*.5,y+h*.5,28,0,2*Math.PI);g.stroke();
    for(const yy of [y+5,y+h-41])g.strokeRect(x+92,yy,126,36);
    g.restore();
  }
  g.restore();
  const columns=[x+w*.24-9,x+w*.76+9];
  for(const cx of columns){
    shape(g,[[cx-8,286],[cx+8,286],[cx+8,307],[cx+3,311],[cx-8,307]],'#273d39');
    shape(g,[[cx-5,283],[cx+5,283],[cx+5,304],[cx-5,304]],brass);
    line(g,[[cx-4,285],[cx+4,285]],'#f4d5a0',1.3);
  }
  if(stage==='first-clearance'){
    const first=columns[0]+9-split/2, second=columns[1]-9+split/2;
    const cues=[[first, 'First gap',35],[second,'Second gap',287]];
    for(const [i,[xx,label,tx]] of cues.entries()){
      const opacity=i===0?1:ease((p-.43)/.18);
      g.save();g.globalAlpha=opacity;
      leader(g,[[xx,323],[xx,264],[tx,264]],brass);
      lettering(g,label,tx,251,13,ivory,'sans-serif','bold');g.restore();
    }
  } else if(stage==='blocked-path'||stage==='trace-columns') {
    const index=stage==='trace-columns'&&p>.48?1:0;
    const local=stage==='trace-columns'?(p<.48?p/.48:(p-.48)/.52):p;
    const xx=columns[index],stop=lerp(474,313,ease(local));
    g.save();g.setLineDash([4,5]);line(g,[[xx,478],[xx,stop]],'#fdf0cf',2);g.restore();
    line(g,[[xx,478],[xx,stop]],'#f6d695',6);
    disc(g,xx,stop,11,coral,'#4b3b2f',2);
  } else if(stage==='outward'){
    arrow(g,[x+50,610],[x+37-split,610],brass);
    arrow(g,[x+w-50,610],[x+w-37+split,610],brass);
    lettering(g,'≈ 1.2 m each',175,620,17,ivory,'sans-serif','bold');
  } else if(stage==='sightline'||stage==='centre-track'||stage==='last-clear'){
    const targets=stage==='centre-track'?[x+w/2]:columns;
    for(const xx of targets){
      const stop=lerp(546,308,t);
      g.save();g.setLineDash([5,7]);line(g,[[xx,575],[xx,stop]],brass,3.2);g.restore();
      disc(g,xx,stop,5.5,brass,ink,1);
    }
  }
}

function support(g,p) {
  page(g,'The stand stays put.','SOUTH STAND  /  SECTION');
  const x0=67,w=341,top=279;
  for(let k=0;k<8;k++) {
    const y=top-k*7;
    shape(g,[[x0+7*k,y],[x0+w+3*k,y],[x0+w+3*k+2,y+5],[x0+7*k+2,y+5]],k%2?'#8a9c8d':'#627d75');
    for(let s=0;s<18;s++){const bx=x0+12+k*7+s*17;if(bx<420)line(g,[[bx,y-2],[bx+9,y-2]],'#c1baa1',2);}
  }
  line(g,[[50,281],[426,281]],brass,4);
  for(const x of [157,317]) {
    const joint=353,foot=485;
    for(const dx of [-44,44]){
      line(g,[[x+dx,282],[x,joint],[x,foot]],'#11292e',15);
      line(g,[[x+dx,282],[x,joint],[x,foot]],'#ba8652',9);
      line(g,[[x+dx-1,282],[x-1,joint],[x-1,foot]],'#f0c487',2);
    }
    shape(g,[[x-18,484],[x+18,484],[x+25,492],[x-25,492]],'#afa181');
    for(const dx of [-12,12])disc(g,x+dx,485,2,ink);
  }
  line(g,[[43,495],[430,495]],'#9ba890',2);
  const cy=lerp(336,305,ease(p));
  leader(g,[[140,cy],[78,350],[45,350]],brass);
  lettering(g,'Fixed steel supports',48,550,21,ivory,'Georgia, serif','bold');
}

function paperTry(g,p) {
  page(g,'Cut the paper.','TABLETOP  /  SAME OUTLINE',true);
  const x=93,y=243,w=293,h=284,split=[x+w*.24,x+w*.76];
  g.fillStyle='#9c8965';g.fillRect(x+7,y+10,w,h);
  shape(g,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]],'#83a367','#4a6653',1.5);
  for(let k=0;k<12;k+=2){g.fillStyle='#759a60';g.fillRect(x+1,y+1+k*h/12,w-2,h/12);}
  g.strokeStyle=ivory;g.lineWidth=2;g.strokeRect(x+7,y+6,w-14,h-12);
  line(g,[[x+7,y+h/2],[x+w-7,y+h/2]],ivory,2.5);
  g.beginPath();g.arc(x+w/2,y+h/2,33,0,2*Math.PI);g.stroke();
  for(const [i,xx] of split.entries()){
    const u=ease(p*2-i),yy=y+u*h;
    if(u<=0)continue;
    line(g,[[xx,y],[xx,yy]],'#3a4430',3.6);
    line(g,[[xx+2,y],[xx+2,yy]],'#c9c89b',1.2);
    if(u<1){
      g.save();g.translate(xx,yy);g.rotate(-.52);
      shape(g,[[0,0],[-3,-18],[3,-18]],'#d8bc7a','#655e45',1);
      shape(g,[[-3,-18],[-3,-83],[3,-83],[3,-18]],'#ad6039','#5e4b34',1);
      shape(g,[[0,0],[-1,-5],[1,-5]],ink);g.restore();
    }
  }
  line(g,[[x,545],[x,557],[x+w,557],[x+w,545]],'#765338',1.4);
  lettering(g,'Same width before and after',80,603,20,'#354537','Georgia, serif','bold');
}

const stills=new Map();
function plate(key) {
  if(!stills.has(key)){
    const c=new globalThis.OffscreenCanvas(1080,1920), ctx=c.getContext('2d');
    ctx.scale(2.25,2.25);renderPitchShot(ctx,key,key==='halfway-line' ? .035 : 1);stills.set(key,c);
  }
  return stills.get(key);
}
function detail(g,p) {
  page(g,'Find the join.','HALFWAY LINE  /  DETAIL');
  const photograph=plate('halfway-line'), t=ease(p);
  const cropWidth=lerp(407,232,t),cropHeight=lerp(251,143,t);
  // Close in on the actual join and retain the same field landmarks as registration marks.
  const sourceX=lerp(35,105,t), sourceY=lerp(261,330,t);
  g.drawImage(photograph,sourceX*2.25,sourceY*2.25,cropWidth*2.25,cropHeight*2.25,31,251,418,258);
  g.strokeStyle='#c4b695';g.lineWidth=1.5;g.strokeRect(31,251,418,258);
  lettering(g,'The centre strip stays in its lane.',43,577,19,ivory,'Georgia, serif','bold');
}
function finalChoice(g,p) {
  page(g,'What gives it away?','FROM THE STAND  /  TWO CLUES');
  const panels=[
    {key:'halfway-line',source:[53,300,377,147],y:221,h:155,label:'The halfway line',u:ease(p/.50)},
    {key:'lower-field',source:[65,305,328,145],y:440,h:151,label:'The field underneath',u:ease((p-.42)/.50)}
  ];
  for(const row of panels){
    const src=row.source.map(n=>n*2.25),w=406;
    g.fillStyle='#172c2d';g.fillRect(37,row.y,w,row.h);
    // A wipe travels across the painted line, then over the yard lines as the voice names each clue.
    g.save();g.beginPath();g.rect(37,row.y,w*(.21+.79*row.u),row.h);g.clip();
    g.drawImage(plate(row.key),...src,37,row.y,w,row.h);g.restore();
    g.strokeStyle='#b6aa8b';g.lineWidth=1;g.strokeRect(37,row.y,w,row.h);
    lettering(g,row.label,38,row.y-12,20,ivory,'Georgia, serif','bold');
  }
}

function modules(g,p) {
  page(g,'One long section.','TRAY ASSEMBLY  /  DIAGRAM',true);
  const base=130,top=204,step=10.5;
  for(let i=0;i<33;i++){
    const yy=top+i*step;const highlight=i<=Math.floor(p*32);
    shape(g,[[base,yy],[base+97,yy],[base+111,yy-5],[base+14,yy-5]],highlight?'#7e9f67':'#9caa7b','#526b54',.8);
    shape(g,[[base,yy],[base+97,yy],[base+97,yy+5],[base,yy+5]],highlight?'#6c5943':'#86755a');
    line(g,[[base+1,yy+5],[base+96,yy+5]],'#344d4a',1.2);
  }
  line(g,[[262,203],[281,203],[281,547],[262,547]],'#82563c',1.5);
  lettering(g,'33',303,391,52,'#31483b','Georgia, serif','bold');
  lettering(g,'trays',306,419,17,'#31483b','sans-serif','bold');
  lettering(g,'Joined along the length',77,607,21,'#354537','Georgia, serif','bold');
}

function axes(g,mode,p) {
  page(g,mode==='jack'?'First, sideways.':mode==='motor'?'Then, lengthwise.':'Two different moves.','DRIVE SYSTEM  /  SCHEMATIC',true);
  const t=ease(p),left=72,right=405;
  // A piston diagram identifies the action. It is illustrative, not an as-built section through a specific actuator.
  const shift=mode==='jack'?42*t:42;
  shape(g,[[left,273],[left+133,273],[left+133,308],[left,308]],'#5e7877','#314d4c',2);
  line(g,[[left+8,279],[left+122,279]],'#a7b7aa',3);
  shape(g,[[left+133,283],[left+167+shift,283],[left+167+shift,298],[left+133,298]],'#a6b7af','#436361',1.5);
  if(mode==='jack'){
    const carriage=left+175+shift;
    shape(g,[[carriage-11,268],[carriage+66,268],[carriage+73,278],[carriage+73,312],[carriage-11,312]],'#809a6e','#4b6359',2);
    line(g,[[carriage-10,272],[carriage+65,272]],'#c6c3a2',2.5);
  }
  disc(g,left+175+shift,290,12,'#7c8475','#404f43',2);disc(g,left+175+shift,290,4,'#d9bd8a');
  lettering(g,'Hydraulic jack',left,253,17,'#304b40','sans-serif','bold');
  arrow(g,[left+3,335],[left+109+shift,335],'#a15438',2);
  g.fillStyle='#2c494b';g.fillRect(left,469,right-left,9);g.fillStyle='#98a798';g.fillRect(left,468,right-left,3);
  const wheelX=mode==='motor'?lerp(234,311,t):mode==='both'?lerp(248,291,t):265;
  flangedWheel(g,wheelX,428,38,mode==='jack'?0:t*1.6);
  const mx=wheelX-77;
  g.fillStyle='#536f70';g.fillRect(mx,402,48,41);g.fillStyle='#415a5c';g.fillRect(mx-5,410,6,24);
  for(let f=0;f<6;f++)line(g,[[mx+3+f*7,405],[mx+3+f*7,440]],'#91a29a',2);
  line(g,[[mx+47,425],[wheelX-18,425]],'#b69864',5);
  lettering(g,'Electric drive',left,525,17,'#304b40','sans-serif','bold');
  if(mode!=='jack')arrow(g,[left+3,552],[left+168,552],'#a15438',2);
}

function level(g,mode,p) {
  page(g,mode==='measure'?'Two levels.':mode==='ramp'?'A moving edge.':'From the tunnel.','TUNNEL MOUTH  /  SIDE VIEW');
  const a=mode==='measure'?.03:mode==='ramp'?ease(p):1;
  const yTop=337,yLow=428,x0=49,x1=114,x2=249,x3=415,yy=lerp(yTop,yLow,a);
  // Independent fixed level marks remain visible as the movable route meets each surface.
  g.save();g.setLineDash([5,5]);line(g,[[43,yTop],[429,yTop]],'#7e9c84',1);line(g,[[43,yLow],[429,yLow]],'#80a49b',1);g.restore();
  shape(g,[[42,240],[100,240],[100,251],[54,251],[54,yTop],[42,yTop]],'#9f987d');
  g.fillStyle='#6f6956';g.fillRect(x0,yTop,x1-x0,13);
  shape(g,[[x1,yTop],[x2,yy],[x2,yy+12],[x1,yTop+12]],'#c49868','#584d39',1.4);
  shape(g,[[x2,yy],[x2+51,yy],[x2+51,yy+12],[x2,yy+12]],'#cfad7e');
  g.fillStyle='#50746d';g.fillRect(x2+52,yLow,x3-x2-52,10);
  g.fillStyle='#799f62';g.fillRect(x2+52,yTop,x3-x2-52,7);
  disc(g,x1,yTop+7,3,brass);disc(g,x2,yy+7,3,brass);
  lettering(g,'Grass',306,yTop-12,15,ivory,'sans-serif','bold');
  lettering(g,'Synthetic',305,yLow+33,15,ivory,'sans-serif','bold');
  line(g,[[425,yTop],[435,yTop],[435,yLow],[425,yLow]],brass,1.5);
  if(mode==='measure'){
    const ruler=lerp(yTop,yLow,ease(p));
    line(g,[[262,yTop],[262,ruler]],brass,5);
    for(let j=0;j<12;j++){const yy=yTop+j*(yLow-yTop)/11;if(yy<=ruler)line(g,[[262,yy],[j%2?271:279,yy]],brass,1.5);}
    lettering(g,'1.65 m',177,540,37,brass,'Georgia, serif','bold');
  }
  else {
    const travel=(mode==='ramp'?.15:p)*2.8;
    const xx=lerp(x0,x3,clamp(travel/2.8));
    const routeY=xx<x1?yTop:xx<x2?lerp(yTop,yy,(xx-x1)/(x2-x1)):yy;
    const path=[[x0,yTop-3]];
    if(xx>=x1)path.push([x1,yTop-3]);
    if(xx>=x2)path.push([x2,yy-3]);
    path.push([xx,routeY-3]);line(g,path,'#e5bb79',5);
    disc(g,xx,routeY-8,7,coral,ink,1);
  }
}

function timeWindow(g,p) {
  page(g,'The moving pitch.','TRAY JOURNEY  /  APPROXIMATE TIME');
  const cx=238,cy=387,r=132;
  disc(g,cx,cy,r+8,'#152b2e','#71877b',1);
  disc(g,cx,cy,r,'#223a3b','#b2aa88',2);
  for(let i=0;i<60;i++){
    const rad=i*Math.PI/30,dx=Math.sin(rad),dy=-Math.cos(rad);
    line(g,[[cx+(r-6)*dx,cy+(r-6)*dy],[cx+(r-(i%5?11:19))*dx,cy+(r-(i%5?11:19))*dy]],i%5?'#9aa797':ivory,i%5?1:2);
  }
  const angle=-Math.PI/2+2*Math.PI*25/60*ease(p);
  g.beginPath();g.moveTo(cx,cy);g.arc(cx,cy,r-20,-Math.PI/2,angle);g.closePath();g.fillStyle='#b4a16d55';g.fill();
  g.beginPath();g.arc(cx,cy,r-25,-Math.PI/2,angle);g.strokeStyle=brass;g.lineWidth=5;g.stroke();
  line(g,[[cx,cy],[cx+(r-29)*Math.cos(angle),cy+(r-29)*Math.sin(angle)]],'#d2b17d',2);
  disc(g,cx,cy,4,brass);
  lettering(g,'≈25',cx-66,cy+16,70,ivory,'Georgia, serif','bold');
  tracking(g,'MINUTES',cx-33,cy+53,12,brass,1.7);
  lettering(g,'Slide in or out',155,593,21,ivory,'Georgia, serif','bold');
}

const bank={
  'pillar-opening':['pillars',.01,.115],'pillar-storage':['pillars',.20,.42],
  'tray-layers':['undercarriage',0,.72],
  'wheel-height':['wheel-detail',0,.36],'wheel-running':['wheel-detail',.32,1],
  'paint-on-tray':['undercarriage',.63,1],'storage-run':['pillars',.46,1],
  'lower-grass':['pillars',.61,.88],'yard-markings':['lower-field',0,1],
  'empty-bowl':['pillars',.86,1],'return-wide':['return',0,.34],
  'final-seam':['halfway-line',.05,1],
  'final-line':['halfway-line',.82,1],
};
const plans=new Set(['first-clearance','blocked-path','trace-columns','slices','centre-track','outward','sightline','through','last-clear']);

export function renderShot(g,id,progress) {
  if (bank[id]) {
    const [key,from,to]=bank[id];
    return renderPitchShot(g,key,lerp(from,to,progress));
  }
  g.save();g.lineJoin='round';g.lineCap='round';
  try {
    if(plans.has(id))plan(g,id,progress);
    else if(id==='cut-paper')paperTry(g,progress);
    else if(id==='seam-open')detail(g,progress);
    else if(id==='final-deck')finalChoice(g,progress);
    else if(id==='support-tree')support(g,progress);
    else if(id==='module-array')modules(g,progress);
    else if(id==='hydraulics'||id==='electric-drive'||id==='two-moves')axes(g,{'hydraulics':'jack','electric-drive':'motor','two-moves':'both'}[id],progress);
    else if(id==='height-difference'||id==='ramp-change'||id==='tunnel-route')level(g,{'height-difference':'measure','ramp-change':'ramp','tunnel-route':'route'}[id],progress);
    else if(id==='journey-time')timeWindow(g,progress);
    else throw Error('Missing documented rehearsal illustration: '+id);
  } finally {g.restore();}
  return true;
}
