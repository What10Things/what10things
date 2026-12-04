import {createCanvas} from '@napi-rs/canvas';

const ink='#102c36', deep='#123c47', pale='#fff2d5', brass='#ffc66d', aqua='#65d5cf', silver='#c4d3ca', coral='#ed8a63';
const tau=2*Math.PI;
const clamp=x=>Math.max(0,Math.min(1,x));
function ease(x){x=clamp(x);return x*x*(3-2*x)}
function rect(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function points(g,p){g.beginPath();g.moveTo(...p[0]);for(const xy of p.slice(1))g.lineTo(...xy)}
function polygon(g,p,c){points(g,p);g.closePath();g.fillStyle=c;g.fill()}
function line(g,p,c,w=2){points(g,p);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function circle(g,x,y,r,c){g.beginPath();g.arc(x,y,r,0,tau);g.fillStyle=c;g.fill()}
function ring(g,x,y,r,c,w){g.beginPath();g.arc(x,y,r,0,tau);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function oval(g,x,y,rx,ry,c){g.beginPath();g.ellipse(x,y,rx,ry,0,0,tau);g.fillStyle=c;g.fill()}
function rounded(g,x,y,w,h,r,c){g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill()}
function label(g,s,x,y,n=14,c=pale,align='left',face='sans-serif'){
  g.font='bold '+n+'px '+face;g.textAlign=align;g.textBaseline='alphabetic';g.fillStyle=c;g.fillText(s,x,y);
}
function grad(g,y1,y2,colors){const f=g.createLinearGradient(0,y1,0,y2);colors.forEach((c,i)=>f.addColorStop(i/(colors.length-1),c));return f}
function arrow(g,x,y,dx,dy,c,w=3){const l=Math.hypot(dx,dy);if(l<1)return;const u=dx/l,v=dy/l;
 line(g,[[x,y],[x+dx,y+dy]],c,w);polygon(g,[[x+dx,y+dy],[x+dx-9*u+5*v,y+dy-9*v-5*u],[x+dx-9*u-5*v,y+dy-9*v+5*u]],c)}
function wave(g,x,y,w,t,col,amp=2){const p=[];for(let i=0;i<=28;i++)p.push([x+w*i/28,y+amp*Math.sin(i*.55-t*1.9)]);line(g,p,col,2)}
function background(mode){
 const c=createCanvas(600,1068),g=c.getContext('2d');g.scale(1.25,1.25);
 if(mode==='field'){
  rect(g,0,0,480,854,grad(g,0,854,['#173e4e','#5c949b','#e5b988','#153a42']));
  circle(g,386,205,52,'#edd19b');circle(g,386,205,42,'#f5dca8');
  for(let j=0;j<4;j++){const p=[];for(let x=-10;x<=500;x+=8)p.push([x,321+32*j-28*Math.cos(x*.013+j*2)-12*Math.sin(x*.032+j)]);
   p.push([500,562],[-10,562]);polygon(g,p,['#81a6a7','#618e8a','#527e76','#345f5b'][j])}
  for(let i=0;i<76;i++){const x=(i*113)%492,y=421+14*Math.sin(x*.023),h=7+i%13;polygon(g,[[x-2,y],[x,y-h],[x+3,y]],'#315852')}
  rect(g,0,466,480,388,grad(g,466,854,['#579399','#2e6674','#142e3a']));
  for(let i=0;i<180;i++){const x=(i*113)%490,y=473+(i*41)%215;line(g,[[x,y],[x+5+(i%17),y]],'rgba(207,227,205,.2)',1)}
 }else{
  rect(g,0,0,480,854,grad(g,0,845,mode==='bench'?['#102c35','#275356','#192f36']:['#0d2937','#184753','#10323e']));
  if(mode==='bench'){
   polygon(g,[[0,372],[480,326],[480,854],[0,854]],grad(g,300,800,['#795744','#3e3934','#1b2e32']));
   for(let j=0;j<45;j++){const y=366+j*8;line(g,[[0,y],[165,y-14+2*Math.sin(j)],[480,y-39]],j%9===0?'rgba(16,29,30,.46)':'rgba(247,205,151,.09)',j%9===0?2:.8)}
  }else{for(let i=0;i<480;i+=24)line(g,[[i,123],[i,646]],'rgba(180,218,217,.07)',1);for(let y=130;y<650;y+=24)line(g,[[0,y],[480,y]],'rgba(180,218,217,.07)',1)}
 }
 // Fine, fixed grain belongs to the drawn surface and never flickers.
 let seed=74;function rnd(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
 for(let i=0;i<21000;i++){const x=rnd()*480,y=rnd()*854;g.fillStyle=i%2?'rgba(255,247,218,.048)':'rgba(22,34,31,.07)';g.fillRect(x,y,.8,.8)}
 return c;
}
const bgs=new Map();
function stage(g,mode,section,title,sub){
 if(!bgs.has(mode))bgs.set(mode,background(mode));g.drawImage(bgs.get(mode),0,0,480,854);
 rect(g,0,0,480,181,grad(g,0,181,['rgba(12,33,40,.75)','rgba(12,33,40,0)']));
 rounded(g,29,53,23,6,3,brass);label(g,section.toUpperCase(),60,60,12,'#e6e2c6');
 label(g,title,28,109,title.length>21?29:35,pale,'left','serif');label(g,sub,31,138,15,'#c4d8d1');
}
function note(g,title,sub){rounded(g,29,554,422,68,10,'rgba(12,39,49,.92)');rect(g,40,568,3,37,brass);
 label(g,title,55,581,18,pale);g.font='bold 13px sans-serif';const size=Math.min(13,13*383/g.measureText(sub).width);label(g,sub,55,604,size,'#bed9d4')}
function boat(g,choice,x,wl,w){const size=w*512/408;choice.draw(g,x-28*size/512,wl-317*size/512,size,size)}
function toy(g,x,wl,w,heavy=0){
 g.save();g.translate(x,wl);g.scale(w/120,w/120);polygon(g,[[0,-9],[119,-9],[100,12],[20,12]],ink);
 polygon(g,[[3,-7],[114,-7],[109,-1],[9,0]],coral);rounded(g,22,-27,66,17,4,'#eab873');
 for(let i=0;i<4;i++)rect(g,29+i*14,-24,10,9,'#326069');
 if(heavy){rounded(g,54,-43,26,16,3,'#bb8a46');ring(g,67,-44,5,brass,3)}g.restore()
}
function tank(g,x,y,w,h,t){
 rounded(g,x,y,w,h,7,'#76999a');rounded(g,x+5,y+4,w-10,h-11,5,'#102b37');
 rect(g,x+7,y+12,w-14,h-20,grad(g,y,y+h,['#69ceca','#328b9d','#2c6578']));
 wave(g,x+7,y+13,w-14,t,'#caf6e2');for(const u of [.12,.88])circle(g,x+w*u,y+h-4,2,brass);
}
function pan(g,x,y,w){line(g,[[x-w/2,y],[x+w/2,y]],silver,5);polygon(g,[[x-w/2,y],[x+w/2,y],[x+w/2-12,y+7],[x-w/2+12,y+7]],'#648085')}
function balance(g,y){const x=240;polygon(g,[[x-46,y+94],[x,y-2],[x+46,y+94]],'#ad8551');polygon(g,[[x-25,y+88],[x,y+28],[x+25,y+88]],deep);
 rounded(g,x-65,y+90,130,10,4,silver);line(g,[[91,y],[389,y]],brass,7);circle(g,x,y,10,ink);circle(g,x,y,5,silver);
 for(const k of [116,364]){line(g,[[k,y],[k,y-27]],silver,4);pan(g,k,y-28,163)}}
// All drop shots use seconds from the spoken cue. The soundtrack splashes at 0.90 s.
const contactAt = .90;
function dropOffset(age, height, dip) {
  if(age < contactAt) {
    const fall = clamp((age - .22) / (contactAt - .22));
    return -height * (1 - fall * fall);
  }
  const wet = age - contactAt;
  return dip * Math.exp(-4 * wet) * Math.sin(10 * wet);
}
function hullSplash(g, left, right, surface, age) {
  const wet = age - contactAt;
  if(wet < 0 || wet > 1.15) return;
  const progress = wet / 1.15;
  g.save();
  for(const [edge,sign] of [[left,-1],[right,1]]) {
    for(const [life,reach,peak] of [[.41,8,10],[.58,13,19],[.49,5,23]]) {
      const u=wet/life;
      if(u>=1) continue;
      g.globalAlpha=1-u*u;
      oval(g,edge+sign*reach*u,surface-4*peak*u*(1-u),1.5,2.6,'#c9f2e4');
    }
    const x=edge+sign*12*progress;
    g.globalAlpha=(1-progress)*.9;
    g.beginPath();g.ellipse(x,surface+1,2+9*progress,1+2*progress,0,0,Math.PI);
    g.strokeStyle='#dcf8eb';g.lineWidth=1.5;g.stroke();
  }
  g.restore();
}
function waterInFront(g,x,w,y,t) {
  rect(g,x,y,w,21,grad(g,y,y+21,['rgba(65,151,159,.50)','rgba(65,151,159,0)']));
  wave(g,x,y,w,t,'rgba(202,243,224,.83)',1.1);
}
function tankOverflow(g, surface, age) {
  const wet=age-contactAt;
  if(wet<=0||wet>4.9)return;
  const head=Math.min(1,wet*2.8), tail=clamp((wet-2.7)/2.2);
  const ribbon=[];
  for(let i=0;i<=16;i++){
    const u=tail+(head-tail)*i/16;
    ribbon.push([48-26*u,surface-3*Math.sin(u*Math.PI)+50*u*u]);
  }
  line(g,ribbon,aqua,3.4*(1-tail)+.4);
}
function paired(g,id,p,t,ch,age){
 const intro=id==='duel',flow=id==='trade',finish=id==='answer',level=id==='equal-datum';
 stage(g,'plan',intro?'Falkirk • Scotland':'Falkirk • the weigh-in',intro?'Which side is heavier?':flow?'Where did the water go?':finish?'The scales stay level.':'Read the waterlines.',intro?'One boat. Two water-filled tanks.':flow?'Follow the water over the lip.':'Identical tanks, filled to the same level.');
 const y=348;balance(g,y+98);tank(g,39,y,155,66,t);tank(g,286,y,155,66,t+.8);
 const surface=y+13;
 boat(g,ch,52,surface+(intro?dropOffset(age,94,12):0),117);
 waterInFront(g,46,141,surface,t);
 if(intro){hullSplash(g,58,159,surface,age);tankOverflow(g,surface,age)}
 if(flow){tankOverflow(g,surface,t)}
 label(g,'WITH BOAT',116,y+85,12,pale,'center');label(g,'WATER ONLY',364,y+85,12,pale,'center');
 if(flow){arrow(g,70,y+35,-39,0,brass);for(let i=0;i<4;i++)circle(g,70-(i*9+t*18)%40,y+33,2,brass)}
 if(level||finish){g.setLineDash([5,6]);line(g,[[27,y+13],[452,y+13]],'#faf1cb',1.5);g.setLineDash([])}
 label(g,intro?'?':'=',240,263,63,brass,'center','serif');
 if(intro)note(g,'Make your prediction','Does the cabin change the reading?');
 else if(finish)note(g,'Boat weight = displaced water weight','The gondola can turn again carrying only water.');
 else note(g,flow?'A floating boat replaces water':'Same height on both sides',flow?'The boat displaces water as it settles.':'The hull occupies the missing water’s space.');
}
function gauge(g,x,y,r,v){
 circle(g,x,y,r+5,'#263b3e');circle(g,x,y,r+2,'#ad8c59');circle(g,x,y,r,'#e9dcba');circle(g,x,y,r-4,'#f5e9cc');
 for(let i=0;i<=22;i++){const a=(.8+i*1.4/22)*Math.PI;const b=i%4===0?9:5;line(g,[[x+(r-6-b)*Math.cos(a),y+(r-6-b)*Math.sin(a)],[x+(r-6)*Math.cos(a),y+(r-6)*Math.sin(a)]],ink,i%4===0?2:1)}
 const a=(-.53+v*.26)*Math.PI;line(g,[[x-4*Math.cos(a),y-4*Math.sin(a)],[x+(r-10)*Math.cos(a),y+(r-10)*Math.sin(a)]],'#b94935',3);circle(g,x,y,3,ink);
}
function scale(g,x,y,w,v){pan(g,x,y,w);polygon(g,[[x-w*.32,y+9],[x+w*.32,y+9],[x+w*.4,y+74],[x-w*.4,y+74]],'#385958');
 rounded(g,x-w*.43,y+68,w*.86,13,4,'#203d40');gauge(g,x,y+42,26,v)}
function bowl(g,t){
 g.beginPath();g.moveTo(53,323);g.lineTo(258,323);g.lineTo(281,317);g.lineTo(271,333);g.lineTo(253,337);
 g.bezierCurveTo(250,383,231,417,207,438);g.lineTo(103,438);g.bezierCurveTo(77,414,58,367,53,323);g.closePath();
 g.fillStyle=grad(g,320,438,['#86d5c5','#409a9d','#295f70']);g.fill();g.strokeStyle='#e3e5c8';g.lineWidth=4;g.stroke();
 wave(g,60,327,194,t,'#e0f3d5');line(g,[[74,348],[82,380],[94,401]],'#b4e0d2',3)
}
function jug(g,ch,x,y,s,v){
 // Position in the same 512-unit elevation used by the approved glass.
 g.save();g.translate(x,y);g.scale(s/512,s/512);
 if(v>0){const level=415-238*v;polygon(g,[[113,level],[298,level],[298,405],[283,416],[124,416],[111,405]],'#58b9bf');line(g,[[113,level],[298,level]],'#d6f1d8',4)}
 g.restore();ch.draw(g,x,y,s,s)
}
function drops(g,t,intensity){
 if(intensity<=0)return;
 const count=Math.ceil(intensity*11);
 for(let i=0;i<count;i++){const u=(i/count+t*1.15)%1, x=273+47*u,y=322+124*u*u;oval(g,x,y,1.8+u,2.7+u,aqua)}
}
function bench(g,id,p,t,ch,age){
 const titles={bench:['The kitchen test','Start with the bowl full to the lip.'],immersion:['Drop the toy boat.','The weighing pan supports the bowl alone.'],spill:['Follow the spill.','The jug sits on the table, outside the scales.'],together:['Move the jug.','Now the weighing platform includes both.'],'second-spill':['A bigger spill.','A heavier load settles deeper in the water.'],'last-jug':['What gave it away?','The water by the hull, or the water in the jug?']};
 stage(g,'bench','Workshop • displacement',...titles[id]);const moving=id==='together';const collected=['together','last-jug'].includes(id)?1:id==='spill'?.2+.8*ease(p*1.3):id==='second-spill'?.5+.5*ease(p):0;
 const slide=moving?ease(p*1.45):0;const cast=moving?385:213;
 oval(g,171,528,130,14,'rgba(12,28,29,.4)');scale(g,155,443,210,slide);
 if(moving){pan(g,222,443,cast);bowl(g,t)}else bowl(g,t);
 if(id!=='bench'){const yy=324+(id==='immersion'?dropOffset(age,60,9):0);toy(g,103,yy,98,id==='second-spill')}
 if(id==='bench')toy(g,103,264,98);
 const jy=369-60*slide;const jx=273-5*slide;jug(g,ch,jx,jy,165,collected*.6);
 if(id==='spill'||id==='second-spill')drops(g,t,Math.sin(Math.PI*clamp(p*1.17)));
 if(id==='immersion'){waterInFront(g,60,192,326,t);hullSplash(g,112,189,326,age);drops(g,t,.6*ease((age-contactAt)*2))}
 if(id==='last-jug')note(g,'Collected water and boat weigh the same','The scales count only what is on their pan.');
 else if(moving)note(g,'Bowl + boat + collected water','With the jug on the pan, the pointer rises.');
 else note(g,id==='spill'?'Watch the pointer settle':'Bowl on scales • jug on table',id==='spill'?'The floating boat has replaced its own weight of water.':'Follow what crosses the edge of the weighing pan.');
}
function proportion(g,t,p,ch){
 stage(g,'bench','Workshop • weigh the evidence','Two ways to weigh it.','Zero the scales for the empty containers first.');
 balance(g,431);jug(g,ch,61,283,139,.7);toy(g,304,389,114);
 note(g,'Water collected = floating boat','Both measure the same weight after the containers are allowed for.');
}
function hull(g,id,p,t){
 const load=id==='load',glass=id==='glass';
 stage(g,'plan','Workshop • hull section',glass?'Look through the tank.':load?'Add one brass weight.':'How low will it float?',glass?'The blue space is shared by water and hull.':'Watch the painted stripe against the surface.');
 tank(g,35,382,410,112,t);const f=load?ease(p*2):glass?1:0;
 g.save();g.translate(92,374+f*15);g.scale(2.35,2.35);toy(g,0,0,120);
 if(load||glass){const lift=load?(1-ease(p*3))*35:0;rounded(g,52,-44-lift,36,17,3,'#bd8d47');ring(g,69,-46-lift,6,brass,3)}
 g.restore();rect(g,42,395,396,92,'rgba(28,123,147,.35)');wave(g,43,395,395,t,'#cef4df');
 arrow(g,380,326,0,51,brass);note(g,glass?'Look below the surface':'More weight means more displacement',glass?'Some of this space holds the hull. The rest holds water.':'When it floats freely, the displaced water matches the whole load.');
}
function aqueduct(g,x,y,w){
 rect(g,x,y,w,11,'#a6aaa0');rect(g,x,y+8,w,7,'#527574');rect(g,x,y-2,w,4,aqua);
 for(let a=x+33;a<x+w;a+=57){polygon(g,[[a-4,y+14],[a+5,y+14],[a+9,y+143],[a-8,y+143]],'#799089');line(g,[[a+2,y+18],[a+4,y+142]],'#c4bfa6',2)}
 line(g,[[x,y-12],[x+w,y-12]],'#d7d4b8',2);for(let i=x;i<x+w;i+=13)line(g,[[i,y-12],[i,y]],'#bcc5b2',1.6)
}
function gondola(g,x,y,occupied,focus,t,s){
 g.save();g.translate(x,y);g.scale(s,s);ring(g,0,0,38,'#3a5860',9);ring(g,-2,-2,38,'#c6c7b9',6);
 polygon(g,[[-35,0],[35,0],[26,19],[-25,19]],'#375e68');polygon(g,[[-33,1],[33,1],[27,11],[-28,11]],'#55b3ba');
 if(occupied){polygon(g,[[-16,-2],[17,-2],[11,7],[-9,7]],ink);rounded(g,-12,-15,23,13,3,'#da926c');rect(g,-8,-12,14,6,'#c4dbcd')}
 wave(g,-30,2,60,t,'#d0efde',.9);line(g,[[-35,-1],[35,-1]],focus?brass:silver,focus?3:1.5);g.restore()
}
function wheel(g,a,t,focus=false,x=224,y=370,r=103){
 const sx=r*Math.cos(a),sy=r*Math.sin(a);
 polygon(g,[[x-63,y+139],[x-18,y-4],[x+18,y-4],[x+52,y+139]],'#617d7c');
 polygon(g,[[x-40,y+134],[x-3,y+38],[x+19,y+134]],'#35595c');
 // The swept steel tips swing with the arm. Each gondola pivots around its own axle.
 g.save();g.translate(x,y);g.rotate(a);
 for(const flip of [0,Math.PI]){g.save();g.rotate(flip);
  g.beginPath();g.moveTo(-10,-18);g.bezierCurveTo(r*.42,-16,r*.65,-50,r+8,-45);g.bezierCurveTo(r+30,-43,r+46,-27,r+55,-18);
  g.bezierCurveTo(r+23,-34,r-10,-26,r*.68,3);g.bezierCurveTo(r*.43,26,14,28,-8,18);g.closePath();
  g.fillStyle='#557177';g.fill();g.strokeStyle='#d8d4bf';g.lineWidth=4;g.stroke();
  line(g,[[10,1],[r*.52,-7],[r*.81,-24]],'#95abaa',3);g.restore()}
 g.restore();
 gondola(g,x+sx,y+sy,true,focus,t,1);gondola(g,x-sx,y-sy,false,focus,t+.3,1);
 circle(g,x,y,22,'#49666a');ring(g,x,y,20,'#c8c7b0',4);circle(g,x,y,12,'#a4aa96');circle(g,x,y,5,'#364f55');
 for(let i=0;i<8;i++){const b=i*tau/8+a;circle(g,x+16*Math.cos(b),y+16*Math.sin(b),1.5,'#344953')}
}
function landscape(g,id,p,t){
 const content={
 site:['Falkirk, Scotland','Two water-filled gondolas on opposite arms.'],field:['Where does the water go?','The canal takes the place of our collecting jug.'],
 counterturn:['Keep your eye on the rim.','The arm turns. The tank stays level.'],'level-top':['A horizontal pencil line.','Follow the rim through the last quarter turn.'],
 drive:['Two loads in balance.','One gondola rises as its partner descends.'],align:['Meet the aqueduct.','The tanks must stop at the right place.']};
 stage(g,'field','On site • Falkirk Wheel',...content[id]);
 aqueduct(g,225,268,270);const f=ease(p);const a=id==='counterturn'?Math.PI/2+Math.PI*f:id==='level-top'?Math.PI+Math.PI/2*f:id==='align'?Math.PI*1.29+.21*Math.PI*ease(p*1.65):Math.PI/2+Math.PI*(id==='field'?.2+.15*f:f);
 wheel(g,a,t,['level-top','counterturn','align'].includes(id));
 line(g,[[0,496],[480,496]],'#9acbc0',3);
 if(id==='drive'){arrow(g,52,350,0,72,brass);arrow(g,401,424,0,-66,brass)}
 if(id==='counterturn'||id==='level-top'){g.setLineDash([6,5]);line(g,[[20,370+103*Math.sin(a)],[440,370+103*Math.sin(a)]],brass,1.6);g.setLineDash([])}
 const captions={site:['The Falkirk Wheel','Each end carries a level tank of water.'],field:['Forth & Clyde Canal • Scotland','A boat can enter through the open canal entrance.'],counterturn:['Level throughout the lift','The gondola rotates relative to its supporting arms.'],'level-top':['Same horizontal rim','The water stays in the tank through the turn.'],drive:['Rising load • descending load','The two ends help offset one another.'],align:['Stop. Align. Open.','The channel and the gondola must meet.']};note(g,...captions[id]);
}
function channel(g,id,p,t,ch,age){
 const leaving=id==='return'||id==='refill', sealing=id==='seal';
 stage(g,leaving?'field':'plan',leaving?'Canal • side elevation':'Working model • open gondola',leaving?'Watch behind the stern.':sealing?'Now close the gate.':'Drop the model boat.',leaving?'Water returns as the boat clears the tank.':'The open gate connects the tank to the canal.');
 polygon(g,[[0,411],[115,405],[174,387],[480,387],[480,511],[0,511]],'#566f67');
 rect(g,0,399,480,99,grad(g,399,498,['#58adae','#346f80','#254e61']));
 rect(g,177,479,247,14,'#b2b4a3');rect(g,419,377,11,115,'#9caaa0');
 if(leaving){
   const travel=id==='return'?30*ease(p):30+140*ease(p*1.03);
   g.save();g.translate(232-travel+173,0);g.scale(-1,1);boat(g,ch,0,405,173);g.restore();
 }else{
   const offset=sealing?0:dropOffset(age,104,14);
   boat(g,ch,192,405+offset,173);
   waterInFront(g,177,240,405,t);
   if(!sealing)hullSplash(g,201,353,405,age);
 }
 const gate=sealing?ease(p*2.1):0;rect(g,172,488-gate*97,10,gate*97+4,'#d4ba82');
 wave(g,0,405,419,t,'#d2f1db');
 if(leaving||(!sealing&&age>=contactAt))for(let i=0;i<4;i++){
 const x=leaving?145+(t*22+i*21)%115:185-(t*25+i*22)%100;arrow(g,x,437+(i%2)*14,leaving?21:-20,0,brass,2)}
 label(g,'CANAL',92,511,12,pale,'center');label(g,'GONDOLA',318,511,12,pale,'center');
 note(g,leaving?'The gap fills with canal water':sealing?'The exchange is already complete':'Watch the moving water',leaving?'As the hull leaves, canal water takes its place.':sealing?'With the level matched, the gondola is ready to move.':'Water can leave through the same open entrance.');
}
function top(g,p,t){
 stage(g,'plan','Side by side • overhead','Spot the difference.','A cabin roof hides part of the water.');
 for(const [i,x] of [77,275].entries()){
 rounded(g,x,205,128,300,25,silver);rounded(g,x+7,212,114,285,21,'#338896');
 for(let j=0;j<12;j++)wave(g,x+13,224+j*22,100,t+j,'#76beb9',1.3);
 if(i){const y=241+18*ease(p);polygon(g,[[x+64,y],[x+91,y+34],[x+92,y+145],[x+64,y+178],[x+38,y+147],[x+38,y+33]],ink);
 rounded(g,x+43,y+29,43,115,9,coral);for(let k=0;k<3;k++)rounded(g,x+50,y+38+k*30,29,20,3,'#bfdbd1')}
 }
 note(g,'The roof changes what you can see','The surface below it holds the answer.');
}
function gears(g,x,y,r,angle,n){
 g.save();g.translate(x,y);g.rotate(angle);
 const p=[];for(let i=0;i<n;i++)for(const [f,k] of [[0,.9],[.13,1],[.49,1],[.63,.9]]){const a=(i+f)*tau/n;p.push([r*k*Math.cos(a),r*k*Math.sin(a)])}
 polygon(g,p,'#aa8b5b');ring(g,0,0,.74*r,'#e3c68e',3);circle(g,0,0,.54*r,'#1b3d45');
 for(let i=0;i<5;i++){g.rotate(tau/5);line(g,[[0,0],[r*.63,0]],'#b39a70',r*.13)}
 circle(g,0,0,.2*r,silver);circle(g,0,0,.09*r,ink);g.restore()
}
function mechanism(g,id,p,t){
 const motor=id==='motor';stage(g,'plan','Machine room • schematic',motor?'Why use a motor?':'Two kinds of rotation.',motor?'Starting, friction and stopping all matter.':'The arms turn while the gondolas stay upright.');
 gears(g,179,370,83,t*.26,20);gears(g,294,370,41.5,-t*.52+.12,10);
 if(!motor){gondola(g,295,370,true,true,t,.69);line(g,[[251,369],[355,369]],brass,2)}
 else{rect(g,39,405,103,33,'#6e8b88');for(let i=0;i<8;i++)rect(g,47+i*11,407,4,27,'#bed1bd');line(g,[[126,406],[158,382]],silver,6)}
 note(g,motor?'Balanced loads still need control':'The waterline is the reference',motor?'The machine has to stop exactly at the opening.':'Opposing motion keeps the gondolas upright.');
}
function tea(g,p,t){
 stage(g,'bench','Passenger’s view','What about your tea?','Keep the cup against a fixed window line.');
 rounded(g,53,210,374,207,22,'#b5a986');rounded(g,65,221,350,182,14,'#6eaaa9');
 polygon(g,[[65,350],[135,305],[225,342],[301,287],[415,329],[415,403],[65,403]],'#4a7b73');
 rect(g,65,354,350,49,'#549da1');wave(g,66,362,348,t,'#b7dbce');
 rect(g,48,451,381,12,'#cfab77');ring(g,304,395,25,'#e3d5ae',9);
 g.beginPath();g.moveTo(151,374);g.lineTo(289,374);g.quadraticCurveTo(282,450,250,450);g.lineTo(194,450);g.quadraticCurveTo(157,443,151,374);g.fillStyle='#efe0bb';g.fill();
 oval(g,220,374,70,10,'#d4bc8c');oval(g,220,374,61,6,'#945b35');for(let i=0;i<2;i++){const pts=[];for(let j=0;j<18;j++)pts.push([198+32*i+4*Math.sin(t+j*.28),353-j*2]);line(g,pts,'rgba(246,235,202,.48)',2)}
 note(g,'Watch a horizontal edge','The surface of the tea follows the same rule as the tank.');
}
function swing(g,p,t){
 stage(g,'field','A familiar comparison','Catch it at the right spot.','Balanced motion still needs a controlled stop.');
 const a=.54*Math.cos(p*3*Math.PI)*(1-ease(p)),cx=242,cy=215;
 line(g,[[87,474],[145,205],[335,205],[399,474]],'#c9c5a6',8);line(g,[[145,205],[335,205]],brass,6);
 const x=cx+155*Math.sin(a),y=cy+155*Math.cos(a);
 for(const v of [-22,22])line(g,[[cx+v,cy],[x+v,y]],pale,3);rounded(g,x-42,y,84,10,4,coral);
 g.setLineDash([4,5]);line(g,[[cx,cy+60],[cx,451]],'#ead69d',1);g.setLineDash([]);
 note(g,'The stopping point matters','At Falkirk, a moving tank must meet a fixed channel.');
}
function heights(g,id,p,t){
 stage(g,'plan','Route profile • schematic',id==='rise'?'Two different heights.':'How high is the lift?','Lower basin to the Union Canal.');
 rect(g,38,471,109,18,'#518f94');rect(g,146,319,127,13,'#77a8a4');for(const x of [161,216,263])rect(g,x,333,7,139,'#68898b');
 for(let i=0;i<3;i++){const x=270+i*37,y=319-i*23;rect(g,x,y,41,13,'#7f9b95');rect(g,x,y+1,41,4,aqua)}
 rect(g,380,252,66,16,'#638c8e');line(g,[[383,252],[447,252]],aqua,3);
 for(const [x,y0,y1,c] of [[110,469,324,brass],...(id==='rise'?[[424,469,270,aqua]]:[])]){
 const end=y0+(y1-y0)*ease(Math.min(1,p*2+.16));arrow(g,x,y0,0,end-y0,c);line(g,[[x-11,y0],[x+11,y0]],c,2)}
 label(g,'24 m',64,386,22,brass,'center');if(id==='rise')label(g,'35 m',376,361,22,aqua,'center');
 label(g,'BASIN',41,515,12,pale);label(g,'AQUEDUCT',173,305,12,pale);label(g,'LOCKS',294,237,12,pale);
 note(g,id==='rise'?'35 m across the route':'24 m on the wheel',id==='rise'?'The locks account for the remaining rise.':'A bridge carries the boat and the water away together.');
}
export function renderShot(g,id,p,{t,shot,assetChoice:ch}){
 const age=t-shot.start;
 g.save();g.lineJoin='round';g.lineCap='round';
 if(['duel','trade','answer','equal-datum'].includes(id))paired(g,id,p,t,ch,age);
 else if(['bench','immersion','spill','together','second-spill','last-jug'].includes(id))bench(g,id,p,t,ch,age);
 else if(id==='equivalence')proportion(g,t,p,ch);
 else if(id==='bare-scale'){stage(g,'bench','Workshop • control','Start on dry land.','Put the boat directly on the pan.');scale(g,236,420,300,ease(p*1.4));boat(g,ch,121,420-43*(1-ease(p*1.4)),225);note(g,'The reading goes up','Now try the same boat floating in a full bowl.')}
 else if(['freeboard','load','glass'].includes(id))hull(g,id,p,t);
 else if(['site','field','counterturn','level-top','drive','align'].includes(id))landscape(g,id,p,t);
 else if(['entry','seal','return','refill'].includes(id))channel(g,id,p,t,ch,age);
 else if(id==='plan')top(g,p,t);
 else if(id==='gear'||id==='motor')mechanism(g,id,p,t);
 else if(id==='tea')tea(g,p,t);
 else if(id==='swing')swing(g,p,t);
 else if(id==='journey'||id==='rise')heights(g,id,p,t);
 else {g.restore();return false}
 g.restore();return true;
}
