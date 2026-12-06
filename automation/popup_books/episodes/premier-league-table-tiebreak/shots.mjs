// An imaginary programme desk. The graphic reconstructs the September 2021
// matchweek-five table; the painted tunnel is a generic editorial setting.
import {readFileSync} from 'node:fs';
import {preloadAssets, draw, creditsForAssets} from '../../production/assets/bank/bank.mjs';
const painted = 'painted-night-match-in-a-football-stadium';
const request = JSON.parse(readFileSync(new URL('./asset-choices/joint-lead-scorecard/request.json',import.meta.url)));
const board = request.selection.assetId;
await preloadAssets([painted, board], {maxEdge:1600});
const ink='#14383c', forest='#214d45', moss='#426c59', cream='#ffefcf', white='#fff8e5', pale='#e5cfa8';
const gold='#f0bd66', copper='#a97846', red='#994337', blue='#335f88', slate='#334750';
const clamp=v=>Math.max(0,Math.min(1,v));
const ease=v=>{const t=clamp(v); return t*t*(3-2*t)};
function rect(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h);}
function path(g,pts,c,closed=false,width=2){
 if(typeof closed==='number'){width=closed;closed=false;}
 g.beginPath();for(let j=0;j<pts.length;j++)j?g.lineTo(...pts[j]):g.moveTo(...pts[j]);
 if(closed){g.closePath();g.fillStyle=c;g.fill();}else{g.strokeStyle=c;g.lineWidth=width;g.lineJoin='round';g.lineCap='round';g.stroke();}
}
function text(g,s,x,y,fs,c=ink,align='left',family='sans-serif',weight=700){
 g.textAlign=align;g.textBaseline='middle';g.font=weight+' '+fs+'px '+family;g.fillStyle=c;g.fillText(s,x,y);
}
function bg(g){
 draw(g,painted,0,0,480,854,{fit:'cover'});
 const haze=g.createLinearGradient(0,0,0,854);haze.addColorStop(0,'rgba(9,26,32,.03)');haze.addColorStop(.25,'rgba(9,27,31,.16)');haze.addColorStop(.75,'rgba(8,28,32,.77)');g.fillStyle=haze;g.fillRect(0,0,480,854);
 // A raised, sloping programme desk in the foreground, separate from the pitch.
 path(g,[[0,532],[480,497],[480,854],[0,854]],'#76543b',true);
 for(let i=0;i<8;i++)path(g,[[-8,552+44*i],[480,516+44*i]],i%2?'#644531':'#826046',1);
 path(g,[[0,537],[480,502]],'#be915f',4);
 rect(g,0,759,480,95,'#343732');
}
function tag(g,s,y=135){const w=Math.min(445,Math.max(100,s.length*8.4+25));
 rect(g,20,y-14,w,28,ink);rect(g,20,y-14,4,28,gold);text(g,s,32,y+1,14,cream);}
function page(g,x,y,w,h){
 rect(g,x+4,y+6,w,h,'#313a32');rect(g,x+2,y+3,w,h,pale);rect(g,x,y,w,h,cream);
 path(g,[[x+w-35,y+h],[x+w,y+h-16],[x+w,y+h]],'#d0b992',true);
}
function panel(g,title,sub){
 tag(g,'THE PROGRAMME DESK   /   SEP 2021',92);
 page(g,15,171,450,385);rect(g,15,171,450,62,forest);text(g,title,33,203,24,white);
 if(sub)text(g,sub,32,261,17,forest);
}
function captionStrip(g,s){
 rect(g,24,571,432,42,ink);text(g,s,240,593,18,cream,'center');
}
function dot(g,x,y,r,col){g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();}
function clip(g,x,y,p){
 g.save();g.translate(x,y);g.rotate(-.18+.09*ease(p));
 path(g,[[0,15],[0,-6],[26,-6],[26,17],[7,17],[7,1],[19,1],[19,8]],'#303e3f',6);
 path(g,[[0,13],[0,-8],[26,-8],[26,15],[7,15],[7,-1],[19,-1],[19,6]],gold,3);g.restore();
}
// The name flap covers only the two printed names; all six numerical cells
// and their row-colour reference remain visible throughout its movement.
function table(g,choice,mask=0,p=1){
 const x=10,y=232,w=460,h=w*.625;
 choice.draw(g,x-w*.05,y-h*.05,w*1.10,h*1.10);
 const sx=w/960,sy=h/600;
 const left=x+40*sx,top=y+271*sy,mw=328*sx,mh=226*sy;
 if(mask>0){g.save();g.beginPath();g.rect(left,top,mw,mh);g.clip();
  const xx=left-mw*(1-clamp(mask));rect(g,xx+3,top+2,mw,mh,'#726956');rect(g,xx,top,mw,mh,'#d8b577');
  for(let i=0;i<9;i++)path(g,[[xx+8,top+8+13*i],[xx+mw-7,top+8+13*i]],'#c59d60',1);
  g.restore();}
 clip(g,316,y+6,ease(p));
}
function tab(g,x,y,name,n,c,w=205){
 rect(g,x+2,y+3,w,88,'#cfb995');rect(g,x,y,w,88,white);
 rect(g,x,y,7,88,c);text(g,name,x+17,y+21,17,c);
 text(g,n,x+w/2,y+57,35,ink,'center');
}
function fixture(g,head,l,r,v,foot,t){
 panel(g,head,'Score from the named club’s side');
 const shift=7*(1-ease(t*4));
 for(const [i,team,opp,c] of [[0,'Chelsea',l,blue],[1,'Liverpool',r,red]]){
  const y=300+i*99+shift;
  rect(g,29,y,422,82,white);rect(g,29,y,7,82,c);text(g,team,48,y+22,21,c);text(g,opp,48,y+55,17,slate);
  text(g,v,397,y+40,46,ink,'right','serif');
 }
 captionStrip(g,foot);
}
function tally(g,kind,s){
 const arr=['3–0','2–0','1–1','3–0','3–0'];
 panel(g,kind==='middle-slip'?'The middle match':kind==='last-two'?'The five results':'The points ledger','After five league matches');
 for(let i=0;i<2;i++){
  const y=301+111*i;
  text(g,i?'Liverpool':'Chelsea',30,y,20,i?red:blue);
  arr.forEach((v,j)=>{
   const active=kind==='middle-slip'?j===2:kind==='last-two'?j>2:s<3.2?j!==2:j===2;
   const x=30+j*85;
   rect(g,x,y+18,76,52,active?forest:'#e4d6b9');
   text(g,kind==='points-count'?(j===2?'+1':'+3'):v,x+38,y+43,26,active?white:slate,'center');
  });
 }
 captionStrip(g,kind==='middle-slip'?'Game 3  ·  Anfield':kind==='last-two'?'The final two results match, too.':'4 wins × 3   +   1 draw   =   13 points');
}
function diff(g,example,p){
 panel(g,example?'Imaginary records':'Goal difference','Goals scored less goals conceded');
 const rows=example?[['Side A','12 − 1','= +11',moss],['Side B','13 − 2','= +11',copper]]:[['Chelsea','12 − 1','= +11',blue],['Liverpool','12 − 1','= +11',red]];
 rows.forEach(([name,calc,answer,c],i)=>{
  const y=298+i*95;rect(g,29,y,421,80,white);rect(g,29,y,7,80,c);text(g,name,45,y+20,18,c);
  const active=example||p>=(i?10.65:4.65);
  text(g,active?calc:'For  −  Against',49,y+53,active?29:21,active?ink:slate);
  if(active)text(g,answer,413,y+46,41,ink,'right');
 });
 captionStrip(g,example?'Example teams  ·  same points':'September 2021  ·  both +11');
}
function headBoard(g,tagText='SEPTEMBER 2021   /   MATCHWEEK FIVE'){
 tag(g,tagText,135);
}
export function renderShot(g,id,p,{t,shot,assetChoice}){
 const s=t-shot.start;
 bg(g);
 switch(id){
 case 'printed-order':{
  headBoard(g);g.save();g.translate(0,2*(1-ease(s/.45)));table(g,assetChoice,0,s/.5);g.restore();
  captionStrip(g,'After five matches');return true;}
 case 'cover-names':{
  headBoard(g);table(g,assetChoice,ease(s/.38));
  if(s>.38){g.strokeStyle=gold;g.lineWidth=3;g.strokeRect(211,355,64,118);}
  captionStrip(g,'13 points     =     13 points');return true;}
 case 'lift-to-read':headBoard(g);table(g,assetChoice,1-ease(s/.45));captionStrip(g,'Two clubs   ·   five matches each');return true;
 case 'opening-weekend':fixture(g,'Opening weekend','v Crystal Palace','v Norwich City','3–0','Six goals across the two matches',p);return true;
 case 'second-weekend':fixture(g,'The next weekend','v Arsenal','v Burnley','2–0','Two matches each',p);return true;
 case 'two-wins':panel(g,'Two weekends in','Each opening pair of matches');tab(g,31,307,'Chelsea','2 wins',blue);tab(g,245,307,'Liverpool','2 wins',red);text(g,'3 + 2 = 5 goals each',240,471,30,ink,'center');return true;
 case 'middle-slip':case 'last-two':case 'points-count':tally(g,id,s);return true;
 case 'anfield':{
  panel(g,'One match at Anfield','Goals in order'); const eq=ease((s-1.1)/.6);
  tab(g,30,310,'Chelsea','1',blue);tab(g,243,310,'Liverpool',eq>.55?'1':'0',red);
  text(g,eq>.55?'Equaliser  ·  draw':'Opening goal',240,467,30,ink,'center');return true;}
 case 'margin-points':panel(g,'League points','Two winning margins');tab(g,30,311,'Win by one','3 pts',moss);tab(g,243,311,'Win by three','3 pts',moss);text(g,'The win counts the same.',240,466,25,ink,'center');return true;
 case 'goal-difference':diff(g,false,s);return true;
 case 'imaginary-records':diff(g,true,p);return true;
 case 'goals-scored-order':{
  panel(g,'Goals scored','Imaginary sides  ·  equal points and GD');
  const move=ease(s/.70);
  for(const [i,n,v,c] of [[0,'Side A','12',moss],[1,'Side B','13',copper]]){
   const y=296+92*(i+(1-2*i)*move);rect(g,33,y,414,73,white);rect(g,33,y,7,73,c);
   text(g,n,51,y+35,27,c);text(g,v+' goals',418,y+35,30,ink,'right');
  }captionStrip(g,'The higher goal total breaks this tie.');return true;}
 case 'actual-twelve':headBoard(g);table(g,assetChoice,0);captionStrip(g,'Actual goals for  ·  12 each');return true;
 case 'tottenham-goal':case 'stop-clock':case 'stoppage-time':{
  const change=id==='stoppage-time',hyp=id==='stop-clock';
  panel(g,hyp?'Suppose it ends here':'Tottenham v Chelsea',hyp?'Hypothetical final score':'19 September 2021');
  const added=change&&s>.25;const score=hyp?'0 – 2':change?(added?'0 – 3':'0 – 2'):'0 – 3';
  text(g,score,240,342,76,ink,'center','serif');
  text(g,hyp?'Chelsea total  ·  11 for, 1 against':change?'Rüdiger  ·  stoppage time':'Final score',240,426,23,forest,'center');
  if(hyp||change)text(g,hyp?'Chelsea +10    Liverpool +11':added?'Chelsea +11    Liverpool +11':'Chelsea +10    Liverpool +11',240,480,23,ink,'center');
  return true;}
 case 'title-tie':case 'head-to-head':case 'away-goals':case 'neutral-playoff':{
  const k=['title-tie','head-to-head','away-goals','neutral-playoff'].indexOf(id);
  panel(g,'If the title is at stake','End-of-season decision path');
  if(k===0){
   ['Points','Goal difference','Goals scored'].forEach((a,i)=>{const y=293+i*75;rect(g,30,y,420,58,white);text(g,a,52,y+29,23,ink);text(g,'=',421,y+29,36,moss,'right');});
  }else if(k===1||k===2){
   for(let i=0;i<2;i++){
    const y=292+i*93;
    text(g,'Meeting '+(i+1),32,y+9,16,forest);
    for(let c=0;c<2;c++){const x=34+209*c,team=(c+i)%2?'B':'A',highlight=k===1||c===1;
     rect(g,x,y+31,195,49,highlight?forest:'#d4c6a7');
     text(g,(c?'Away':'Home')+'  ·  Team '+team,x+97,y+55,19,highlight?white:slate,'center');}
   }
   captionStrip(g,k===1?'Points from these two meetings':'Compare the away side’s goals');
  }else{
   rect(g,49,295,381,173,moss);g.strokeStyle=cream;g.lineWidth=3;g.strokeRect(59,305,361,153);
   path(g,[[240,305],[240,458]],cream,2);g.beginPath();g.arc(240,381,33,0,2*Math.PI);g.stroke();
   for(const [x,c] of [[140,blue],[340,red]]){dot(g,x,381,23,c);text(g,x<240?'A':'B',x,381,22,white,'center');}
   captionStrip(g,'One neutral ground  ·  play-off');
  }
  return true;}
 case 'blind-table':headBoard(g);table(g,assetChoice,1);captionStrip(g,'Two rows   ·   names covered');return true;
 case 'hidden-initials':headBoard(g);table(g,assetChoice,1);captionStrip(g,'Names still covered');return true;
 case 'three-equal-columns':{
  headBoard(g);
  // Keep the full card inset above the enlarged comparison; every number is repeated once per team.
  if(s<7.7){
   // All three comparisons retain the two colour keys; one pair enlarges as named.
   g.save();g.translate(130,117);g.scale(.47,.47);table(g,assetChoice,1);g.restore();
   const i=s<2.45?0:s<4.95?1:2;
   const fields=['Points','Goal difference','Goals for'],nums=['13','+11','12'];
   page(g,19,361,442,176);text(g,fields[i],240,396,26,ink,'center');
   text(g,nums[i],117,474,65,blue,'center');text(g,'=',240,469,34,ink,'center');text(g,nums[i],364,474,65,red,'center');
  }else{
   table(g,assetChoice,1);
   if(s>12){const cx=217+132*ease((s-12)/1.3);path(g,[[213,462],[cx,462]],gold,3);}
  }
  return true;}
 case 'alphabet-reveal':headBoard(g);table(g,assetChoice,1-ease(s/.45));captionStrip(g,'C  ·  Chelsea      L  ·  Liverpool');return true;
 case 'joint-first':case 'final-choice':{
  headBoard(g);g.save();g.translate(17,14);g.scale(.955,.955);table(g,assetChoice,0);
  // Single bracket beside both rows; never place a '2' beside Liverpool.
  const end=426;let u=id==='joint-first'?ease(s/.48):1;
  path(g,[[18,368],[7,368],[7,368+(end-368)*u],[18,368+(end-368)*u]],gold,4);g.restore();
  if(id==='final-choice'){
   rect(g,18,525,444,97,ink);
   text(g,'JOINT FIRST',240,547,22,gold,'center');
   const c=creditsForAssets([board,painted]).map(row=>row.credit);
   for(const [i,line] of c.entries()){
    const parts=line.split(' · ');
    text(g,parts[0],240,563+30*i,12.8,white,'center');
    text(g,parts.slice(1).join(' · '),240,577+30*i,11.2,cream,'center');
   }
  }else captionStrip(g,'JOINT FIRST');
  return true;}
 default:return false;
 }
}
