// Original paper pitch and optical sections. Every view uses the net-side edge
// of the painted strip as x=0. All distances are explanatory, not match data.
import {readFileSync} from 'node:fs';
import {createCanvas} from '@napi-rs/canvas';
import {draw, preloadAssets} from '../../production/assets/bank/bank.mjs';
import {shape, line, disc, studioPaper} from '../../production/assets/studio.mjs';

const ballId = 'props-panelled-football';
const requestFile = new URL('./asset-choices/whole-ball-goal-line/request.json', import.meta.url);
const chosenId = JSON.parse(readFileSync(requestFile)).selection.assetId;
await preloadAssets([ballId, chosenId], {maxEdge: 1600});
const C = {ink:'#102e35', green:'#24654e', field:'#387a56', net:'#184c44', white:'#fff8e2', ochre:'#ffbf59', red:'#c95a4a', blue:'#aee6e5', muted:'#9bbbb0', kraft:'#d2a76b'};
const clamp = x => Math.max(0,Math.min(1,x));
const ease = x => { x=clamp(x);return x*x*(3-2*x); };
const mix = (a,b,t) => a+(b-a)*t;
const rectangle = (g,x,y,w,h,colour) => {g.fillStyle=colour;g.fillRect(x,y,w,h);};
function label(g,text,x,y,size,colour=C.white,{align='left',weight=700,font='sans-serif'}={}) {
  g.fillStyle=colour; g.font=weight+' '+size+'px '+font; g.textAlign=align;g.textBaseline='middle';g.fillText(text,x,y);
}
function round(g,x,y,w,h,rad,fill,stroke,width=1) {
  g.beginPath();g.roundRect(x,y,w,h,rad);if(fill){g.fillStyle=fill;g.fill();}if(stroke){g.strokeStyle=stroke;g.lineWidth=width;g.stroke();}
}
function top(g,heading,sub='GOAL-LINE MODEL') {
  rectangle(g,0,0,480,98,C.ink);label(g,sub,23,27,13,C.ochre);label(g,heading,22,67,29);
}
function card(g,text,x,y,colour=C.ink) {
  g.font='bold 17px sans-serif';const w=g.measureText(text).width+25;
  round(g,x,y,w,32,4,colour);label(g,text,x+12,y+17,17);
}
function dashed(g,pts,c,w=2,d=[5,6]) {g.save();g.setLineDash(d);line(g,pts,c,w);g.restore();}
function arrow(g,x1,y1,x2,y2,col=C.ochre,w=3) {
  const a=Math.atan2(y2-y1,x2-x1),s=9;
  line(g,[[x1,y1],[x2,y2]],col,w);
  shape(g,[[x2,y2],[x2-s*Math.cos(a-.5),y2-s*Math.sin(a-.5)],[x2-s*Math.cos(a+.5),y2-s*Math.sin(a+.5)]],col);
}

// Fixed grass fibres and cut-paper grain stay tied to the plane in every view.
let grassCanvas;
function grass(g) {
  if(!grassCanvas){
    const c=createCanvas(1080,1920), b=c.getContext('2d'); b.scale(2.25,2.25);
    const light=b.createLinearGradient(0,0,480,854);light.addColorStop(0,'#43805b');light.addColorStop(.49,'#2b6a4d');light.addColorStop(1,'#173e36');
    rectangle(b,0,0,480,854,light);
    for(let i=0;i<8;i++) if(i%2)rectangle(b,0,i*115,480,115,'rgba(206,220,159,.07)');
    let seed=19;const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    for(let j=0;j<4200;j++){
      const x=480*rnd(),y=854*rnd(),h=1+2*rnd();
      line(b,[[x,y],[x+h*.5,y-h]], j%4?'rgba(239,231,161,.14)':'rgba(7,41,34,.21)',.6);
    } grassCanvas=c;
  }
  g.drawImage(grassCanvas,0,0,480,854);
}
function football(g,x,y,r,rotation=0){
  // The checked-in 512px native art has an outer circle of radius 181 at 256,256.
  // Crop away its printed drop shadow, so a rim always marks exactly one position.
  g.save();g.translate(x,y);g.rotate(rotation);g.beginPath();g.arc(0,0,r,0,2*Math.PI);g.clip();
  const span=r*512/181; draw(g,ballId,-span/2,-span/2,span,span);g.restore();
  g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.strokeStyle=C.ink;g.lineWidth=1.2;g.stroke();
}
function glove(g,x,y,s=1){
  g.save();g.translate(x,y);g.scale(s,s);g.rotate(-.10);
  shape(g,[[133,0],[250,-18],[257,65],[124,70]],'#21618b',C.ink,2);
  round(g,92,-9,61,77,10,C.ink);
  shape(g,[[14,3],[52,-11],[95,-7],[109,3],[111,53],[91,68],[60,68],[27,53],[4,30]],'#efa34f',C.ink,2);
  for(const [fx,fy,len] of [[-4,-33,66],[-14,-15,76],[-17,4,76],[-10,23,63]]){
    round(g,fx,fy,len,19,9,'#ffd48d',C.ink,2);
    line(g,[[fx+13,fy+3],[fx+14,fy+14]],'#bd8246',1);
  }shape(g,[[36,36],[67,43],[51,58],[30,68],[15,68],[10,60],[16,52]],'#ffd48d',C.ink,2);
  line(g,[[70,4],[89,3],[96,13],[94,51]],'#ffda99',3);g.restore();
}
function pitch(g,edge=204,paint=55,showReference=true) {
  grass(g);
  rectangle(g,edge-paint,98,paint,756,C.white);
  if(showReference) {
    dashed(g,[[edge,105],[edge,632]],C.ochre,2.3,[8,6]);
    label(g,'PITCH',40,146,15,C.white);label(g,'GOAL SIDE',457,146,15,C.white,{align:'right'});
  }
}
function rimWitness(g,edge,x,r,y,t) {
  const rx=x-r;
  line(g,[[rx,y],[rx,y+99],[rx-49,y+123]],C.ochre,2.8);
  disc(g,rx,y,4,C.ochre,C.ink,1);
  card(g,'Ball’s rim',Math.max(12,rx-135),y+111);
  line(g,[[edge,y+170],[edge+35,y+195],[edge+88,y+195]],C.ochre,2.6);
  card(g,'Back edge of paint',edge+3,y+192);
}
function overhead(g,p,key,t){
  const edge=204,r=85,y=340;
  const states={
    hook:['On the line?',-20,-11,true], rim:['Find the rim',-11,-11,true], sliver:['Above the paint',-11,-11,true],
    'keeper-position':['Behind the line',-11,-11,true], 'replay':['The save, in section',-11,-11,true],
    'clear-line':['Past the back edge',-11,18,false], 'whole-ball':['Follow the whole rim',-11,18,false],
    'return':['Was it all across?',-11,-11,true], 'edge-only':['Which edge counts?',-11,-11,false],
  };
  const [title,from,to,held]=states[key];const delta=mix(from,to,ease(key==='hook'?t/.64:p*1.7));
  const x=edge+r+delta;pitch(g,edge);
  if(held)glove(g,x+r+8,y-9,.78);
  football(g,x,y,r,(delta-from)/r-.18);
  if(['rim','sliver','return','edge-only','replay'].includes(key))rimWitness(g,edge,x,r,y,t);
  if(key==='hook'){ // Frame zero contains the overlap. The hand meets the ball as the question begins.
    line(g,[[edge-10,230],[edge,218],[edge+10,230]],C.ochre,3);
    const freeze=ease(t/.85);
    const rx=x-r;
    dashed(g,[[rx,y],[rx,y+107]],C.ochre,2,[5,5]);
    line(g,[[rx,y+101],[edge,y+101]],C.ochre,3);
    line(g,[[rx,y+95],[rx,y+108]],C.ochre,2);line(g,[[edge,y+95],[edge,y+108]],C.ochre,2);
    g.save();g.globalAlpha=freeze;
    line(g,[[rx,y+106],[rx-36,y+138],[70,y+138]],C.ochre,2);
    card(g,'Overhang',18,y+139);g.restore();
  }
  if(['whole-ball','clear-line'].includes(key)){
    if(delta>0){rectangle(g,edge+1,y-3,Math.max(0,delta-2),6,C.ochre);}
    card(g,delta>1?'Clear gap':'Rim over paint',29,529);
  }
  if(key==='keeper-position')card(g,'Keeper on goal side',269,510);
  top(g,title,'OVERHEAD  /  EXPLANATORY MODEL');
}
function section(g,p,mode,elapsed){
  const edge=209,r=79,ground=493,delta=mode==='clear-section'?17:-12;
  const lift=mode==='airborne'?91*ease(p*1.8):mode==='air-held'?91:0;
  grass(g);rectangle(g,0,99,480,ground-99,'#254c53');
  const glow=g.createLinearGradient(0,100,0,ground);glow.addColorStop(0,'#294551');glow.addColorStop(1,'#547f75');rectangle(g,0,99,480,ground-99,glow);
  rectangle(g,0,ground,480,20,'#34563c'); rectangle(g,edge-71,ground-2,71,15,C.white);
  rectangle(g,0,ground+19,480,135,'#72533d');
  for(let k=0;k<40;k++){const xx=(k*83)%480, yy=ground+31+(k*37)%90;line(g,[[xx,yy],[xx+5,yy-2]],'#8c6c4c',1.4);}
  const x=edge+r+delta, y=ground-r-lift;
  if(mode==='gate'||mode==='airborne'||mode==='air-held'||mode==='clear-section'){
    const high=mode==='gate'?mix(11,237,ease(p*1.8)):237;
    rectangle(g,edge-2,ground-high,4,high,'#f2bc5c');dashed(g,[[edge,ground-high],[edge,148]],C.ochre,1.4);
    label(g,'Vertical plane',edge+9,187,17,C.white);
  }
  if(mode==='shadow'||lift>0){g.save();g.globalAlpha=.25;g.fillStyle='#142821';g.beginPath();g.ellipse(x,ground,29-lift*.10,5,0,0,2*Math.PI);g.fill();g.restore();}
  football(g,x,y,r,-.16);
  if(['contact','shadow','rim-section'].includes(mode)){
    if(mode!=='contact'||elapsed>=.14)disc(g,x,ground,5,C.ochre,C.ink,1);
    line(g,[[x,ground+7],[x+17,ground+30],[x+36,ground+30]],C.ochre,2.3);card(g,'Contact',x+34,ground+14);
    if(mode==='rim-section'){
      disc(g,x-r,y,4,C.ochre); line(g,[[x-r,y],[x-r-28,y-18],[x-r-60,y-18]],C.ochre,2);card(g,'Rim',x-r-117,y-33);
    }
  }
  top(g,({contact:'The contact point',shadow:'A spot on the turf','rim-section':'Rim and contact',gate:'Raise the back edge',airborne:'Lift the ball','air-held':'Still over the paint','clear-section':'Now there’s daylight'})[mode],'SIDE SECTION  /  EXPLANATORY MODEL');
}

function replay(g,p,stage){
  grass(g);
  const x=42,y=184,w=394,h=343;
  rectangle(g,x,y,w,h,'#255345');g.strokeStyle=C.white;g.lineWidth=3;g.strokeRect(x,y,w,h);
  // A top-down corner of an illustrative pitch. Players are tactical markers.
  g.strokeRect(x,y+71,136,h-142);g.strokeRect(x,y+127,49,h-254);
  line(g,[[x,y+145],[x-15,y+145],[x-15,y+198],[x,y+198]],C.white,2);
  label(g,'MODEL',x+w-13,y+23,13,'#d0e0cb',{align:'right'});
  dashed(g,[[x+20,y+9],[x+88,y+132],[x+34,y+166]],C.ochre,2.1);
  const f=ease(p*1.16),travel=f<.62?f/.62:(f-.62)/.38;
  const bx=f<.62?mix(x+20,x+88,travel):mix(x+88,x+34,travel),by=f<.62?mix(y+9,y+132,travel):mix(y+132,y+166,travel);
  if(stage==='corner') {football(g,bx,by,9,.3+f);card(g,'Corner → shot → block',105,561);}
  else {football(g,x+34,y+166,10);card(g,'Illustration of the save',117,561);}
  disc(g,x+88,y+132,10,'#edf1e8',C.ink,2);label(g,'Kane',x+105,y+135,18);
  disc(g,x+14,y+180,10,C.ochre,C.ink,2);label(g,'Ospina',x+26,y+202,17,C.ochre);
  top(g,'A shot from close range','5 MARCH 2016  /  ACTION SCHEMATIC');
}
function matchPage(g,mode,p){
  studioPaper(g,'midnight');
  const end=mode==='final', name=end?'FULL TIME':'AT THE SAVE';
  const shift=5*(1-ease(p*3));
  g.save();g.translate(0,shift);g.rotate(-.007);
  shape(g,[[32,159],[448,151],[457,494],[30,505]],'#b49868');
  shape(g,[[26,148],[443,143],[450,483],[24,492]],'#f0e3bd');
  rectangle(g,39,165,389,4,'#a3814e');
  label(g,'WHITE HART LANE',45,202,29,C.ink,{font:'serif'});
  label(g,'5 MARCH 2016',45,245,20,'#516553');
  dashed(g,[[42,270],[427,266]],'#887553',2,[4,5]);
  label(g,name,43,300,14,'#486051');label(g,'Tottenham',47,358,22,C.ink);label(g,'Arsenal',47,419,22,C.ink);
  label(g,end?'2':'0',387,356,42,C.ink,{align:'right'});label(g,end?'2':'1',387,418,42,C.ink,{align:'right'});g.restore();
  if(end){ finalCredits(g); }
  top(g,end?'A different shot':'A north London derby','THE MATCH RECORD');
}
function ballDot(g,p,showDot){
  const edge=204, r=85, x=edge+r-11,y=342; pitch(g,edge);
  football(g,x,y,r,-.16);
  // Cutaway inset: the dot is invisible from above, so use an explicit overlay.
  dashed(g,[[x,y-r-28],[x,y+r+29]],C.ochre,2,[6,7]);
  disc(g,x,y,6,C.ochre,C.ink,1.3);disc(g,x-r,y,5,C.ochre,C.ink,1.3);
  line(g,[[x,y],[x+49,y+90],[x+86,y+90]],C.ochre,2);card(g,'Centre',x+29,y+88);
  line(g,[[x-r,y],[x-r-38,y+69],[x-r-81,y+69]],C.ochre,2);card(g,'Outer rim',x-r-141,y+69);
  card(g,'Dot shown through the ball',82,547);top(g,'One point or the whole ball?','OVERHEAD  /  CUTAWAY OVERLAY');
}
function orange(g,p){
  studioPaper(g,'parchment');
  round(g,35,195,410,361,25,'#cd9557','#7a4b31',3);
  for(let i=0;i<11;i++){let yy=215+i*29;line(g,[[51,yy],[157,yy+3],[295,yy-3],[429,yy]],'#b98550',1.5);}
  const x=234,y=368,r=95;
  const gr=g.createRadialGradient(x-28,y-32,3,x,y,r);gr.addColorStop(0,'#ffce5c');gr.addColorStop(.65,'#ef902e');gr.addColorStop(1,'#bc5824');
  disc(g,x,y,r,gr,'#865022',2);
  for(let j=0;j<113;j++){const a=j*2.3999,rr=r*.92*Math.sqrt(j/113);disc(g,x+rr*Math.cos(a),y+rr*Math.sin(a),1.4,'#c77c30');}
  shape(g,[[x-9,y-4],[x-2,y-12],[x+11,y-13],[x+8,y-5],[x+1,y+1]],'#557246');
  label(g,'Small patch underneath',240,607,18,C.ink,{align:'center'});top(g,'Look down on an orange','A CHOPPING-BOARD COMPARISON');
}
function edges(g,p,mode,elapsed){
  const edge=248,left=139,y=367;pitch(g,edge,edge-left,false);
  dashed(g,[[left,125],[left,586]],'#28404b',2,[7,5]);dashed(g,[[edge,125],[edge,586]],C.ochre,3,[7,5]);
  if(mode==='middle'){dashed(g,[[(edge+left)/2,125],[(edge+left)/2,575]],C.ink,2,[9,6]);card(g,'Middle',39,280);arrow(g,115,295,(edge+left)/2,295,C.ink);}
  card(g,'Pitch',26,148);card(g,'Net side',323,148);
  const e=mode==='net-edge'?ease((elapsed-.04)/.23):1;
  g.save();g.translate(edge+5,y);g.scale(.1+.9*e,1);
  shape(g,[[0,0],[25,-15],[121,-15],[121,15],[25,15]],C.ochre,C.ink,2);label(g,'BACK EDGE',29,0,15,C.ink);g.restore();
  line(g,[[left,y+45],[left-26,y+65],[left-72,y+65]],C.white,2);card(g,'Front edge',17,y+62);
  top(g,mode==='middle'?'Halfway is still paint':'A stripe has two edges','RULE MODEL  /  VIEW FROM ABOVE');
}
function movingGate(g,p,mode){
  const edge=229,r=67,y=444;let x;
  if(mode==='front-centre')x=mix(edge-r-11,edge+9,ease(p*.99));
  else if(mode==='rear-clear')x=mix(edge+9,edge+r+18,ease(p*1.6));
  else x=mix(edge+r-10,edge+r+18,ease(p*1.55));
  const lift=mode==='air-pass'?87:0;
  grass(g);rectangle(g,0,98,480,460,'#315758');rectangle(g,0,y+6,480,115,'#395b3d');
  rectangle(g,edge-63,y+4,63,21,C.white);rectangle(g,0,y+26,480,126,'#72553d');
  const startY=y-255;shape(g,[[edge,startY],[edge+55,startY-31],[edge+55,y-31],[edge,y]],'rgba(166,231,222,.2)','#aee6d9',1.8);
  line(g,[[edge,startY],[edge,y+4]],C.ochre,3);
  const cy=y-r-lift;football(g,x,cy,r,(x-edge)/r+.1);
  const name=mode==='front-centre'?(x<edge?'Front edge':'Centre'):mode==='rear-clear'?'Trailing edge':'Airborne crossing';
  if(mode==='rear-clear' || mode==='air-pass'){disc(g,x-r,cy,4,C.ochre);line(g,[[x-r,cy],[x-r-40,cy-44]],C.ochre,2);}
  card(g,name,22,556);top(g,'Crossing the plane','SIDE SECTION  /  EXPLANATORY MODEL');
}
function airbornePair(g,p){
  grass(g);const cx=245,r=51,edge=cx-r+7;
  rectangle(g,16,145,448,187,'#2f7454');rectangle(g,edge-38,145,38,187,C.white);
  football(g,cx,239,r,-.16);card(g,'Above',27,156);
  rectangle(g,16,359,448,206,'#355a5e');rectangle(g,16,522,448,43,'#6e593e');
  rectangle(g,edge-38,519,38,12,C.white);dashed(g,[[edge,380],[edge,518]],C.ochre,2);football(g,cx,439,r,-.16);
  card(g,'Side',27,369);line(g,[[cx,494],[cx,517]],C.ochre,2);label(g,'Air gap',cx+12,507,17,C.white);
  top(g,'Same ball, two views','AIRBORNE MODEL  /  HEIGHT AND CROSSING');
}
function viewAngle(g,p,key){
  const theta=key==='eye-moves'?mix(0,.78,ease(p*1.3)):key==='back-overhead'?mix(.78,0,ease(p*2)):key==='oblique'?.78:key==='frozen' ? 0 : mix(.51,.78,ease(p));
  const edge=203,r=78,x=edge+(r-12)*Math.cos(theta)+r*Math.sin(theta),y=344;
  pitch(g,edge,54*Math.cos(theta));
  g.save();g.fillStyle='#193f34';g.globalAlpha=.48;g.beginPath();g.ellipse(edge+(r-12)*Math.cos(theta),y+13,33,10,0,0,2*Math.PI);g.fill();g.restore();
  football(g,x,y,r,-.16);dashed(g,[[edge,y+104],[edge,511]],C.ochre,2);
  // Camera track below the principal image identifies the movement as the eye's.
  line(g,[[86,552],[391,552]],'#bacbbe',2);
  const cam=86+305*theta/.78;
  round(g,cam-17,531,35,22,5,C.ink,C.white,1.8);disc(g,cam,541,6,C.blue,C.ink,1.5);
  label(g,'Overhead',86,583,15,C.white,{align:'center'});label(g,'Oblique',391,583,15,C.white,{align:'center'});
  top(g,key==='back-overhead'||key==='frozen'?'Back above the stripe':'Move the viewing position','ONE FROZEN BALL  /  CAMERA MODEL');
}

const cameras=[[70,230],[174,202],[299,201],[410,248],[425,420],[269,495],[61,457]];
function sevenViews(g,p,mode) {
  grass(g); const x=234,y=285;
  round(g,25,167,430,368,17,'#194f43','#b3c4a2',2);
  rectangle(g,113,283,253,124,'#34795c');g.strokeStyle=C.white;g.lineWidth=2.5;g.strokeRect(113,283,253,124);
  g.strokeRect(154,283,170,81);line(g,[[208,283],[208,265],[263,265],[263,283]],C.white,2);
  for(const [i,[a,b]] of cameras.entries()){
    if(mode==='triangulate'||i<1+Math.floor(ease(p*1.3)*7))line(g,[[a,b],[x,y]],i%2?'rgba(250,200,88,.65)':'rgba(160,218,209,.65)',1.7);
  }
  football(g,x,y,15,.24);
  for(const [i,[a,b]] of cameras.entries()){
    round(g,a-18,b-14,36,28,5,C.ink,C.ochre,1.8);disc(g,a,b,8,'#3c6970',C.white,1.3);
    disc(g,a-15,b-14,10,C.white,C.ink,1);label(g,String(i+1),a-15,b-13,13,C.ink,{align:'center'});
  }
  card(g,'One goal, seven views',110,563);
  top(g,mode==='triangulate'?'Combine the views':'Seven cameras per goal','SCHEMATIC  /  POSITIONS ILLUSTRATIVE');
}
function watch(g,p,mode){
  studioPaper(g,'midnight');const shake=mode==='pulse'&&p<.35?2.7*Math.sin(p*60):0;
  g.save();g.translate(shake,0);
  round(g,177,154,126,436,25,'#30464b',C.ink,3);
  for(let y=171;y<573;y+=15)line(g,[[185,y],[295,y]],'#526467',1);
  round(g,116,249,248,219,35,'#899488',C.ink,4);round(g,133,265,214,187,21,C.ink);
  round(g,145,278,190,157,15,'#b7d2a9');
  label(g,'MATCH OFFICIAL',240,305,15,'#2c503e',{align:'center'});
  const delivered=mode==='pulse'||mode==='narrow'||p>.17;label(g,delivered?'GOAL':'···',240,361,45,'#244c3e',{align:'center'});
  if(delivered)line(g,[[213,400],[225,411],[250,387]],'#356649',4);
  if(mode==='pulse')for(let i=0;i<3;i++){
    const u=clamp(p*2.9-i*.17);if(u>0&&u<1){
      g.globalAlpha=1-u;g.strokeStyle=C.ochre;g.lineWidth=2;g.beginPath();g.arc(346,353,26+23*u,-.69,.69);g.stroke();g.globalAlpha=1;
    }
  }
  g.restore();card(g,'Illustrative display',134,555);
  top(g,mode==='narrow'?'What did it measure?':'Signal to the watch','AFTER A CROSSING  /  MODEL');
}
function mouth(g,p,key){
  grass(g);const lx=79,rx=400,bar=276,base=498;
  // Looking squarely at the goal opening. Net behind posts.
  shape(g,[[lx+6,bar+4],[rx-6,bar+4],[rx-6,base],[lx+6,base]],'#183d37');
  for(let i=0;i<19;i++)line(g,[[lx+i*(rx-lx)/18,bar+6],[lx+i*(rx-lx)/18,base]],'#507366',.8);
  for(let i=0;i<11;i++)line(g,[[lx,bar+i*(base-bar)/10],[rx,bar+i*(base-bar)/10]],'#507366',.8);
  line(g,[[lx,base],[lx,bar],[rx,bar],[rx,base]],'#f5ecd4',9);
  rectangle(g,lx-4,base,rx-lx+9,5,C.white);
  const v=ease(p*1.8), end=key==='outside'?[38,407]:key==='above'?[252,223]:[246,380];
  const sx=key==='outside'?64:270,sy=495;
  if(key==='outside'||key==='above') {
    dashed(g,[[sx,sy],[end[0],end[1]]],C.ochre,2);
    football(g,mix(sx,end[0],v),mix(sy,end[1],v),mix(18,13,v),v);
    card(g,key==='outside'?'Outside post':'Over crossbar',132,551);
  }else if(key==='crossbar'){
    const h=220*ease(p*2);rectangle(g,lx+5,base-h,rx-lx-10,h,'rgba(213,177,104,.26)');label(g,'Goal opening',239,387,23,C.white,{align:'center'});
  }else {
    football(g,...end,14); card(g,'Crossing verified',126,534);card(g,'Foul decision: referee',108,578);
  }
  top(g,key==='outside'?'Past the wrong side':key==='above'?'Too high':key==='crossbar'?'Up to the crossbar':'A separate decision','FRONT ELEVATION  /  ILLUSTRATIVE GOAL');
}
function choice(g,p,ctx){
  studioPaper(g,'midnight');top(g,'Compare the two rims','OVERHEAD  /  GOAL TOWARDS TOP');
  ctx.assetChoice.draw(g,0,109,480,480,'contain');
}
function centreTest(g,p) {
  const edge=223,r=78,y=339;pitch(g,edge);const x=mix(edge+r-11,edge,ease(p*1.6));
  football(g,x,y,r,-.16+(x-edge)/r);disc(g,x,y,6,C.ochre,C.ink);
  dashed(g,[[edge,y-r-16],[edge,y+r+16]],C.ochre,2);
  card(g,p<.52?'Roll back to the edge':'Centre on back edge',99,538);top(g,'Test the centre dot','OVERHEAD  /  CUTAWAY OVERLAY');
}
function keeperReach(g,p){
  grass(g);const edge=172,r=38,x=edge+r-6,y=378;pitch(g,edge,33);
  // Cut paper silhouette viewed from above, reaching towards the field of play.
  const skin='#aa795a',sleeve='#296286';
  shape(g,[[300,305],[379,286],[449,319],[444,387],[373,420],[285,397]],sleeve,C.ink,2);
  shape(g,[[354,385],[346,412],[447,458],[476,451],[481,432],[402,399]],'#243743',C.ink,2);
  shape(g,[[375,305],[393,281],[474,250],[485,258],[482,277],[419,321]],'#243743',C.ink,2);
  shape(g,[[313,317],[291,318],[244,354],[248,373],[266,373],[327,349]],sleeve,C.ink,2);
  glove(g,242,y-12,.35);disc(g,320,335,24,skin,C.ink,1.8);shape(g,[[300,329],[301,313],[319,307],[337,315],[344,330],[332,326],[325,320],[305,331]],'#303433');
  football(g,x,y,r,-.16);card(g,'Hands reach towards pitch',82,540);top(g,'Where is the keeper?','OVERHEAD  /  BODY POSITION SCHEMATIC');
}
function hiddenGlove(g,p){
  const edge=204,r=85,y=340;pitch(g,edge);const x=edge+r-11;
  if(p<.3){g.save();g.globalAlpha=1-ease(p/.3);glove(g,x+r+8,y-9,.78);g.restore();}
  football(g,x,y,r,-.18);rimWitness(g,edge,x,r,y);top(g,'Take away the glove','ONE FROZEN BALL  /  OVERHEAD');
}
function finalCredits(g){
  round(g,17,501,446,125,9,C.ink);
  label(g,'What10Things studio · Original editorial',29,523,16,C.white);
  label(g,'illustrations · Project artwork',29,548,16,C.white);
  label(g,'What10Things studio · Commissioned editorial',29,580,16,C.white);
  label(g,'illustrations · Project artwork',29,606,16,C.white);
}
function closing(g){
  grass(g);top(g,'Your next camera angle','THE GOAL-LINE MODEL');
  round(g,25,187,205,236,9,'#254f54',C.white,1);
  round(g,249,187,205,236,9,'#285d45',C.white,1);
  rectangle(g,39,337,178,12,'#887445');rectangle(g,101,337,25,12,C.white);
  football(g,154,302,35,-.16);
  rectangle(g,314,215,29,145,C.white);football(g,371,286,35,-.16);
  label(g,'Side',129,389,24,C.white,{align:'center'});label(g,'Overhead',351,389,24,C.white,{align:'center'});
  finalCredits(g);
}
function compareFinal(g,p,ctx){
  // Selected full-width twin schematic supplies the stable overhead reference;
  // an amber pointer travels from the historic-side model to the counterexample.
  choice(g,p,ctx);
  const pos=mix(119,361,ease((p-.25)/.45));
  shape(g,[[pos-9,603],[pos,591],[pos+9,603]],C.ochre);
}
export function renderShot(g,id,p,ctx) {
  const elapsed=ctx.t-ctx.shot.start;g.save();
  try{
    switch(id){
      case 'hook':case 'rim':case 'sliver':case 'keeper-position':case 'replay':case 'return':case 'edge-only':case 'clear-line':case 'whole-ball':
        overhead(g,p,id,elapsed);break;
      case 'contact':case 'shadow':case 'rim-section':case 'gate':case 'airborne':case 'air-held':case 'clear-section':
        section(g,p,id,elapsed);break;
      case 'front-centre':case 'rear-clear':case 'air-pass':movingGate(g,p,id);break;
      case 'eye-moves':case 'oblique':case 'slide':case 'back-overhead':case 'frozen':viewAngle(g,p,id);break;
      case 'outside':case 'above':case 'crossbar':case 'foul':mouth(g,p,id);break;
      case 'seven':case 'triangulate':sevenViews(g,p,id);break;
      case 'watch':case 'pulse':case 'narrow':watch(g,p,id);break;
      case 'net-edge':case 'middle':case 'two-edges':edges(g,p,id,elapsed);break;
      case 'match':case 'final':matchPage(g,id,p);break;
      case 'corner':replay(g,p,id);break;
      case 'keeper':keeperReach(g,p);break;
      case 'air-pair':airbornePair(g,p);break;
      case 'hidden-glove':hiddenGlove(g,p);break;
      case 'centre-test':centreTest(g,p);break;
      case 'dot-overhead':ballDot(g,p,true);break;
      case 'orange':orange(g,p);break;
      case 'two-states':compareFinal(g,p,ctx);break;
      case 'viewer-choice':closing(g);break;
      default:return false;
    }
  }finally{g.restore();}
  return true;
}
