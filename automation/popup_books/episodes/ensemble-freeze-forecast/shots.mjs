// A small paper weather observatory. Distances and temperatures are classroom examples.
import {readFileSync} from 'node:fs';
import {createCanvas} from '@napi-rs/canvas';
import {preloadAssets, creditsForAssets} from '../../production/assets/bank/bank.mjs';

// Preload the exact revision chosen on each phone-size contact sheet.
const choiceIds=['ensemble-at-one-time','sounding-in-flight'].map(name=>{
  const request=JSON.parse(readFileSync(new URL('./asset-choices/'+name+'/request.json',import.meta.url)));
  if(!request.selection?.assetId)throw Error('Unselected weather artwork: '+name);
  return request.selection.assetId;
});
await preloadAssets(choiceIds,{maxEdge:1280});

const ink='#193e49', deep='#122e3b', teal='#315865', green='#296761';
const paper='#fff2d8', shade='#d8c4a3', blue='#236f9d', frost='#94d5ef';
const ochre='#d8ab61', orange='#aa4e27', copper='#d38855', palm='#dae6d2';
const warm=['#ad5d30','#a6472e','#aa712e','#a4532f','#986a3e','#bf7245','#995838','#ab693c'];
const endpoint=[-3,-1,1,1,2,2,3,3,4,4];
const trajectories=[
  [1.3,1.65,.8,-.5,-2,-3], [1.44,1.1,1.6,.7,-.1,-1],
  [1.49,1.55,2.6,1.4,.8,1],[1.25,.5,.65,1.75,1.45,1],
  [1.18,1.15,1.85,2.9,2.45,2],[1.6,1.1,1.25,.55,1.14,2],
  [1.1,1.7,2.1,2,3.9,3],[1.47,1.95,2.55,1.8,2.2,3],
  [1.24,.96,1.6,2.85,2.81,4],[1.55,2.2,2.01,3.12,4.3,4]];
const minmax=x=>Math.min(1,Math.max(0,x));
const smooth=x=>{x=minmax(x);return x*x*(3-2*x)};
const mix=(a,b,p)=>a+(b-a)*p;
function rect(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function shape(g,points,c){g.fillStyle=c;g.beginPath();points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill()}
function line(g,pts,c,w=1){g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.lineJoin='round';g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.stroke()}
function disc(g,x,y,r,c){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=c;g.fill()}
function label(g,s,x,y,n,c=ink,align='left',weight='bold',family='sans-serif'){
  g.fillStyle=c;g.textAlign=align;g.textBaseline='alphabetic';g.font=weight+' '+n+'px '+family;g.fillText(s,x,y);
}
function gradient(g,x1,y1,x2,y2,stops){const a=g.createLinearGradient(x1,y1,x2,y2);for(const [at,c] of stops)a.addColorStop(at,c);return a}
function panel(g,x,y,w,h,c=paper){
  shape(g,[[x+4,y+6],[x+w+5,y+6],[x+w+3,y+h+7],[x+2,y+h+6]],'#102c37');
  rect(g,x,y,w,h,gradient(g,x,y,x+w,y+h,[[0,'#fff7e3'],[.55,c],[1,'#f1dfbc']]));
  rect(g,x,y+h-3,w,1,'#c1a889'); rect(g,x+2,y+h-1,w-2,1,shade);
}
function inset(g,s,x,y){label(g,s,x+1,y+1,11,'#15323b');label(g,s,x,y,11,'#c6d7c9')}
function pin(g,x,y){disc(g,x+1.2,y+2.5,5.1,'#192e38');disc(g,x,y,4.5,ochre);disc(g,x-1,y-1,1.5,'#fff1cc')}
// A reusable translucent fibre tile gives the paper a tooth at output resolution.
const fibreTile=createCanvas(144,144);
{
  const f=fibreTile.getContext('2d');
  let seed=1389;
  function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  for(let i=0;i<3400;i++){
    const value=random(),x=random()*144,y=random()*144;
    f.fillStyle=value>.49?'rgba(58,40,29,.075)':'rgba(255,254,225,.17)';
    f.fillRect(x,y,random()*1.3+.3,random()+.5);
  }
  for(let i=0;i<100;i++){
    let x=random()*144,y=random()*144;line(f,[[x,y],[x+random()*5,y+random()*2-1]],'rgba(95,68,41,.07)',.5)
  }
}
let fibrePattern;
function material(g){fibrePattern??=g.createPattern(fibreTile,'repeat');rect(g,0,0,480,854,fibrePattern)}
function setting(g,kicker){
  rect(g,0,0,480,854,gradient(g,0,0,480,854,[[0,'#1b404e'],[.48,'#325d65'],[1,'#142e3a']]));
  // Panes of the observatory window, distant hills and lamps seen before dawn.
  for(let i=0;i<3;i++){
    const x=23+i*148;
    rect(g,x,18,136,89,'#49737c');
    for(let j=0;j<4;j++)line(g,[[x+8+j*29,84],[x+26+j*29,58]],'#567e85',1);
    shape(g,[[x,94],[x,77],[x+34,63-i*3],[x+61,75],[x+96,53+i*3],[x+135,68],[x+135,94]],'#315764');
    for(let j=0;j<4;j++)rect(g,x+20+j*25,84-(j%2)*4,2,2,'#e7be78');
    rect(g,x,95,136,8,'#244551');
  }
  rect(g,0,110,480,10,'#153341');rect(g,0,119,480,4,'#b38e59');
  for(let i=0;i<11;i++)line(g,[[0,142+i*68],[480,146+i*68]],'#2b4e54',1);
  shape(g,[[0,597],[480,576],[480,854],[0,854]],'#5f4d41');
  for(let i=0;i<8;i++)line(g,[[-60,648+i*49],[492,613+i*42]],'#725d49',2);
  for(let i=0;i<4;i++)line(g,[[50+i*125,596],[i*153,854]],'#574536',2);
  // Visible front edge of the worn drawing desk.
  shape(g,[[0,747],[480,711],[480,733],[0,771]],'#977250');
  shape(g,[[0,770],[480,733],[480,854],[0,854]],'#3f3834');
  line(g,[[0,750],[480,714]],'#b29069',2);
  for(let row=0;row<3;row++){
    const yy=794+row*32;line(g,[[15,yy],[227,yy-16],[227,yy+10],[15,yy+27]],'#5b483b',2);
    line(g,[[122,yy+7],[143,yy+5]],'#a0805d',3);
  }
  rect(g,21,142,4,22,copper);label(g,kicker,34,159,16,'#f1d9ac');
}
function cardFoot(g,s){rect(g,27,571,398,44,'#173f49');label(g,s,42,598,17,'#f7e4bc')}
function paperTag(g,s,x,y,w){rect(g,x+2,y+3,w,23,'#8c785f');rect(g,x,y,w,23,'#edce87');label(g,s,x+w/2,y+16,12,ink,'center')}
const x0=84, x1=386, y0=374, yScale=23;
const point=(at,temp)=>[mix(x0,x1,at),y0-temp*yScale];
function paths(g,indices,upto=1){
  for(const i of indices){
    const series=trajectories[i],pts=[point(0,series[0])];
    for(let j=0;j<series.length-1;j++){
      const u=minmax(upto*(series.length-1)-j);
      if(!u)break;
      pts.push(point((j+u)/(series.length-1),mix(series[j],series[j+1],u)));
    }
    line(g,pts,i===0?blue:i===1?'#417f8d':warm[i-2],i<2?3.6:2.35);
    if(upto>=1)disc(g,...point(1,endpoint[i]),i<2?4.1:3.4,i<2?blue:orange);
  }
}
function board(g,title='Air temperature',subtitle='ONE PLACE  /  WORKED EXAMPLE'){
  panel(g,27,186,402,351);pin(g,39,198);pin(g,416,198);
  label(g,subtitle,52,219,13,teal);label(g,title,49,251,24,ink,'left','bold','serif');
  for(const d of [-4,-2,0,2,4]){
    const y=point(0,d)[1];line(g,[[x0,y],[x1+4,y]],d===0?ink:'#d4c8ac',d===0?2.3:1);
    label(g,d>0?'+'+d+'°':d.toString().replace('-','−')+'°',x0-10,y+4,14,ink,'right');
  }
  line(g,[[x0,264],[x0,475]],ink,1);
  label(g,'Start',x0,503,15,ink);label(g,'Dawn',x1,503,15,ink,'right');
  for(let j=1;j<=5;j++)line(g,[[mix(x0,x1,j/5),267],[mix(x0,x1,j/5),474]],'#ddcfb6',.85);
}
function dash(g,x,y1,y2){g.save();g.setLineDash([5,5]);line(g,[[x,y1],[x,y2]],teal,2);g.restore()}
const all=[2,3,4,5,6,7,8,9,1,0];
function flap(g,progress){
  // An ivory leaf hides the other members; its free edge rolls towards the spine.
  const top=263,bottom=479,left=x0-2,right=x1+8,edge=mix(left,right,smooth(progress));
  if(progress>=1)return;
  g.save();g.beginPath();g.rect(edge,top,right-edge,bottom-top);g.clip();
  for(let i=0;i<4;i++)rect(g,edge+i*2,top,2,bottom-top,['#837c6e','#b4a994','#e8d7ad','#fff0cd'][i]);
  rect(g,edge+8,top,right-edge,bottom-top,paper);
  for(const d of [-4,-2,0,2,4])line(g,[[left,point(0,d)[1]],[right,point(0,d)[1]]],d===0?ink:'#d4c8ac',d===0?2.3:1);
  paths(g,[0]);g.restore();
}
// Two members can land at precisely the same value. Show their multiplicity
// on an attached tally tab, without changing the time or temperature of either.
function tiedValues(g){
  for(const value of [1,2,3,4]){
    const y=point(1,value)[1];
    line(g,[[x1+4,y],[x1+23,y]],'#ad8c68',1);
    for(const offset of [12,23]){disc(g,x1+offset,y,4.7,paper);disc(g,x1+offset,y,3.25,orange)}
  }
}
function endpoints(g,number){
  const y=550;
  label(g,'Members',44,y+4,13,paper);
  for(let i=0;i<10;i++){
    const x=129+i*29;disc(g,x,y,8,i<number?(i<2?frost:'#e8a46e'):'#739193');
    if(i<number&&i<2)line(g,[[x-3,y],[x+3,y]],deep,2);
  }
}
function sky(g){
  rect(g,30,204,390,280,gradient(g,30,204,30,484,[[0,'#2a586f'],[.55,'#78acac'],[1,'#ecce93']]));
  // Nested paper cloud silhouettes are separate from the measuring stations.
  for(const [x,y,w] of [[85,288,59],[248,249,85],[291,305,44]]){
    shape(g,[[x,y],[x+w*.15,y-2],[x+w*.28,y-9],[x+w*.41,y-8],[x+w*.52,y-13],
      [x+w*.67,y-10],[x+w*.76,y-4],[x+w,y],[x+w*.89,y+2]],'#acc7bc');
  }
  shape(g,[[30,412],[97,362],[182,409],[246,369],[298,385],[349,348],[420,384],[420,485],[30,485]],'#688f87');
  shape(g,[[30,445],[102,406],[176,437],[243,411],[317,438],[371,413],[420,432],[420,484],[30,484]],'#4b746e');
}
function mast(g,x,y){
  line(g,[[x,y],[x,y-58]],'#fbd390',3);line(g,[[x-10,y],[x,y-53],[x+12,y]],ink,2);
  line(g,[[x-12,y-56],[x+13,y-56]],ink,2);disc(g,x-14,y-56,3,ink);disc(g,x+14,y-56,3,ink);
  rect(g,x-6,y-25,12,9,paper);for(let j=0;j<3;j++)rect(g,x-5,y-23+j*2,10,1,'#698784');
}
function missingReadings(g,u){
  panel(g,25,185,402,351);sky(g);mast(g,95,447);mast(g,346,441);
  label(g,'Observations',52,239,22,whiteTint(),'left','bold','serif');
  const x=190+u*42,y=376-u*14;
  for(const [cx,cy] of [[95,386],[346,382]]){disc(g,cx,cy,8,'#f4d58e');disc(g,cx,cy,3,ink)}
  g.save();g.setLineDash([5,4]);g.beginPath();g.arc(x,y,34,0,Math.PI*2);g.strokeStyle=paper;g.lineWidth=2;g.stroke();g.restore();
  label(g,'?',x,y+10,31,paper,'center');label(g,'Between instruments',48,514,20,ink);
}
function whiteTint(){return '#fff5df'}
function rails(g,u,mode){
  panel(g,27,187,402,350);
  label(g,mode==='start'?'Slightly different starts':'Let time advance',51,233,25,ink,'left','bold','serif');
  label(g,'ILLUSTRATION',52,259,12,teal);
  const x=74, w=323,y=361;
  for(let j=0;j<6;j++)line(g,[[x+j*w/5,291],[x+j*w/5,461]],'#dccbb0',1);
  const tt=mode==='start'?.07+.18*smooth(u):.23+.77*smooth(u);
  for(let i=9;i>=0;i--){
    const yy=v=>y-20*(v-1.3);
    const p=[];
    for(let k=0;k<6;k++){
      const t=k/5;if(t>tt)break;p.push([x+t*w,yy(trajectories[i][k])]);
    }
    const j=Math.min(4,Math.floor(tt*5)), fraction=tt*5-j;
    const here=[x+tt*w,yy(mix(trajectories[i][j],trajectories[i][j+1],fraction))];
    line(g,[...p,here],i<2?blue:orange,i===0?3:2);
    disc(g,...here,i===0?4:2,i<2?blue:orange);
  }
  if(mode==='start'){
    // Magnifier — distinct vertical pins for ten slightly different initial estimates.
    const cx=280,cy=359;
    disc(g,cx+3,cy+5,71,shade);disc(g,cx,cy,71,ink);disc(g,cx,cy,65,'#f2e3c1');
    for(let i=0;i<10;i++){const xx=cx-44+i*10, yy=cy-(trajectories[i][0]-1.3)*102;
      line(g,[[xx,cy+41],[xx,yy]],'#bba88b',1.2);disc(g,xx,yy,3.7,i<2?blue:orange);}
    line(g,[[x+10,y-8],[cx-68,cy-19]],teal,1);
    label(g,'Enlarged start',cx,cy+55,12,teal,'center');
  }
  label(g,'Start',x,498,16,ink);label(g,'Later',x+w,498,16,ink,'right');
}
function credit(g,assetId,y=552){
  const {credit}=creditsForAssets([assetId])[0];
  g.save();g.font='bold 15px sans-serif';
  const lines=[''];
  for(const w of credit.split(/\s+/)){
    const k=lines.length-1,next=lines[k]?lines[k]+' '+w:w;
    if(lines[k]&&g.measureText(next).width>353)lines.push(w);else lines[k]=next;
  }
  rect(g,26,y-17,392,lines.length*19+12,'#173944');
  lines.forEach((s,i)=>label(g,s,38,y+2+i*19,15,'#f3e2bd'));g.restore();
}
function profile(g,phase){
  const x=263,w=130,y=274,h=186;
  rect(g,x,y,w,h,'#f1e4c6');
  for(let k=1;k<5;k++)line(g,[[x+9,y+k*32],[x+w-8,y+k*32]],'#cdbea0');
  const p=[[x+77,y+h-15],[x+70,y+140],[x+87,y+104],[x+47,y+64],[x+62,y+25]];
  g.save();g.setLineDash([3,5]);line(g,p,'#9c805e',2);g.restore();
  const cloudSamples=[[x+76,y+153],[x+77,y+110],[x+56,y+63]];
  for(let i=0;i<3;i++){if(phase>.15+i*.13)disc(g,...cloudSamples[i],4,blue)}
  if(phase>.55)line(g,[[x+77,y+h-15],...cloudSamples,[x+62,y+25]],green,2);
  label(g,'Air above site',x+8,y+16,13,ink);
}
function observation(g,z,choice){
  panel(g,24,188,401,340);
  // Keep the complete illustrated card inside its mount, including its own heading.
  choice.draw(g,41,203,177,306,'contain');
  const a=z<.27?'Local sample':z<.69?'Join the readings':'Estimate the start';
  label(g,a,234,240,17,ink);profile(g,z);
  line(g,[[214,361],[235,361],[247,347]],ochre,2);
  if(z>.30){disc(g,245,348,4,orange);label(g,'Earlier forecast',247,487,14,ink)}
  credit(g,choice.id);
}
function ruler(g,x){
  g.save();g.globalAlpha=.82;rect(g,x-6,264,13,211,'#ebbe6d');g.restore();
  for(let i=0;i<28;i++)line(g,[[x-6,269+i*7],[x+(i%4===0?2:-2),269+i*7]],'#855a36',1);
  line(g,[[x+7,264],[x+7,475]],'#926743',1.5);
}
function tracked(g,u){
  for(let i=0;i<10;i++){g.save();g.globalAlpha=.25;paths(g,[i]);g.restore()}
  paths(g,[0],u);
  const s=trajectories[0],j=Math.min(4,Math.floor(u*5)),pos=point(u,mix(s[j],s[j+1],u*5-j));
  disc(g,...pos,7,paper);disc(g,...pos,4.5,blue);
}
function token(g,x,y,val){
  const c=val<0?blue:orange;
  disc(g,x+1,y+2,14.7,'#736b54');disc(g,x,y,14.2,c);
  label(g,(val<0?'−':'+')+Math.abs(val),x,y+5,13,'#fff5d8','center');
}
function tray(g,n,stamp,highlight){
  panel(g,27,183,402,363);label(g,'Ten dawn readings',52,222,26,ink,'left','bold','serif');
  label(g,'ONE TOWN  /  AIR TEMPERATURE (°C)',52,245,12,teal);
  rect(g,45,272,361,112,'#e8d0a2');rect(g,45,386,361,112,'#c4dadd');
  line(g,[[45,384],[406,384]],ink,3);
  label(g,'Above zero',56,297,18,orange);label(g,'Below zero',56,413,18,blue);
  for(let i=0;i<8;i++){const x=78+i*42,y=339;
    token(g,x,y,endpoint[i+2]);if(highlight)line(g,[[x-8,362],[x+8,362]],orange,2);
  }
  for(let i=0;i<2;i++){
    const p=smooth(minmax(n*1.6-i*.6)),x=mix(357+i*28,125+i*69,p),y=mix(389,456,p)-12*Math.sin(Math.PI*p);
    token(g,x,y,endpoint[i]);
  }
  if(stamp){paperTag(g,'2 / 10  =  20%',239,438,147)}
  label(g,'WORKED EXAMPLE',48,528,12,teal);
}
function topography(g){
  rect(g,45,243,354,221,'#e3dbb4');
  const ridge=[[45,280],[80,273],[122,286],[151,270],[180,266],[221,285],[267,276],[302,259],[346,267],[399,246]];
  for(let r=0;r<7;r++){
    const p=ridge.map(([x,y],i)=>[x,y+19*r+7*Math.sin(i+r*.55)]);
    line(g,p,r%2===0?'#b7b98f':'#cac7a0',1.4);
  }
  const river=[[45,402],[87,385],[129,393],[161,384],[190,364],[215,365],[236,378],[275,370],[306,357],[344,360],[399,335]];
  line(g,river,'#8fb9bc',7);line(g,river,'#bdd6cc',3);
  line(g,[[45,292],[111,307],[167,349],[203,341],[259,296],[324,305],[399,280]],'#f5ebca',6);
  for(const [ox,oy] of [[168,347],[305,308]]){
    for(let i=0;i<10;i++){
      const xx=ox+((i*29)%34)-16,yy=oy+((i*11)%23)-11;
      rect(g,xx,yy,4+i%4,4,'#8d745e');
    }
  }
}
function mapPanel(g,u,later=false){
  panel(g,27,185,401,357);
  label(g,'Which town? Which hour?',48,220,23,ink,'left','bold','serif');
  topography(g);
  const move=later?smooth((u-.47)*3):0;
  const x=mix(171,305,move),y=mix(346,306,move);
  disc(g,x,y,11,paper);disc(g,x,y,6.5,blue);
  for(const [cx,cy,text] of [[171,346,'Town A'],[305,306,'Town B']]){
    rect(g,cx-29,cy+16,59,20,'#f5e7ca');label(g,text,cx,cy+31,13,ink,'center');
  }
  const clockX=later?mix(300,202,smooth(u*2.7)):300;
  label(g,'Time',47,502,15,teal);line(g,[[104,497],[372,497]],teal,2);
  for(let j=0;j<7;j++)line(g,[[120+j*36,492],[120+j*36,502]],teal,1);
  shape(g,[[clockX-6,484],[clockX+6,484],[clockX,493]],orange);
  label(g,later&&u>.25?'Earlier hour':'Dawn',clockX,522,13,ink,'center');
  cardFoot(g,'Schematic town map');
}
function signed(g,v){return (v<0?'−':v>0?'+':'')+Math.abs(v)+'°'}
function slips(g,u,slide){
  panel(g,27,187,401,348);
  label(g,'Two slips, another example',48,223,21,ink,'left','bold','serif');
  label(g,'TEMPERATURE (°C)',49,248,12,teal);
  const middle=226,delta=94;
  line(g,[[75,383],[378,383]],ink,2);
  for(let i=-4;i<=4;i++){
    const x=middle+i*delta/3;line(g,[[x,377],[x,390]],ink,1.5);
    if(i%3===0)label(g,signed(g,i),x,413,17,ink,'center');
  }
  for(const sign of [-1,1]){
    const xx=middle+sign*delta;
    rect(g,xx-22,313,44,48,'#e3d4b9');label(g,signed(g,sign*3),xx,344,18,ink,'center');
    const xx2=middle+sign*delta*(1-u), yy=slide?mix(324,285,u):324;
    if(slide){
      line(g,[[xx,371],[xx2,yy+45]],sign<0?blue:orange,1.4);
      if(u<.94){
        rect(g,xx2-17,yy,34,32,sign<0?blue:orange);
        label(g,signed(g,sign*3),xx2,yy+22,14,paper,'center');
      }
    }else{
      rect(g,xx-22,311,44,48,sign<0?blue:orange);
      label(g,signed(g,sign*3),xx,341,18,paper,'center');
    }
  }
  if(slide&&u>.72){
    disc(g,middle,286,24,goldTone());label(g,'0°',middle,294,22,ink,'center');
    label(g,'Mean',middle,259,16,ink,'center');
    line(g,[[middle,311],[middle,375]],teal,2);
    label(g,'Both original slips still count.',48,489,18,teal);
  }
}
function goldTone(){return '#edbc64'}
function archiveCards(g,u,check){
  panel(g,25,185,402,359);
  label(g,'The forecast record',47,225,25,ink,'left','bold','serif');
  label(g,'ILLUSTRATIVE OCCASIONS',47,249,12,teal);
  const count=check?10:Math.min(10,Math.floor(1+u*11));
  const cold=[2,7];
  for(let i=0;i<count;i++){
    const x=58+(i%5)*68,y=285+Math.floor(i/5)*71;
    rect(g,x+2,y+3,52,56,'#ae9879');rect(g,x,y,52,56,'#f5ddad');
    rect(g,x,y,52,7,'#b7986d');label(g,'20%',x+26,y+31,18,ink,'center');
    if(check&&i<Math.floor(u*13)){
      let yes=cold.includes(i);
      rect(g,x+4,y+36,44,17,yes?blue:'#d6c7a6');
      label(g,yes?'FROZE':'MILD',x+26,y+48,10,yes?paper:ink,'center');
    }
  }
  label(g,check?'Compare forecasts with observations':'Save each issued chance',47,486,17,ink);
}
function finalChoice(g,u){
  panel(g,26,185,400,331);
  label(g,'What would you change?',48,224,23,ink,'left','bold','serif');label(g,'WORKED EXAMPLE  /  ONE PLACE AT DAWN',49,478,13,teal);
  for(let i=0;i<2;i++){
    const x=55+i*178;rect(g,x+4,263,145,178,'#d2bc98');rect(g,x,257,145,178,i===0?'#dce4c8':'#e9d5ad');
    const cx=x+72,cy=330;
    if(i===0){
      line(g,[[x+8,347],[x+29,325],[x+47,341],[x+72,322],[x+99,328],[x+132,309]],'#83a9a4',4);
      disc(g,cx,cy-2,16,blue);shape(g,[[cx-10,cy+8],[cx+10,cy+8],[cx,cy+25]],blue);disc(g,cx,cy-3,5.5,paper);
    }else{
      disc(g,cx,cy,33,ink);disc(g,cx,cy,29,paper);
      for(let j=0;j<12;j++){let a=j*Math.PI/6;disc(g,cx+25*Math.sin(a),cy-25*Math.cos(a),1.2,ink)}
      const a=.8+smooth(u)*1.1;line(g,[[cx,cy-16],[cx,cy],[cx+21*Math.sin(a),cy-21*Math.cos(a)]],ink,3);
    }
    label(g,i===0?'Another town':'Another hour',cx,409,16,ink,'center');
  }
}
function pinMotion(g,x,y,z){const y2=y-23*(1-smooth(z));line(g,[[x+3,y2+4],[x,y+6]],'#785e43',2);pin(g,x,y2)}
export function renderShot(g,id,progress,{t,shot,assetChoice}){
  const elapsed=Math.max(0,t-shot.start),u=minmax(progress);
  setting(g,{
    'missing-readings':'OBSERVATION FIELD','observation-net':'UPPER-AIR SOUNDING','map-point':'PLACE AND TIME',
    'grid-area':'PLACE AND TIME','archive-forecasts':'VERIFYING THE FORECAST','check-outcomes':'VERIFYING THE FORECAST',
    'alternate-outcomes':'THE AVERAGING BENCH','average-zero':'THE AVERAGING BENCH'
  }[id]??'THE FORECAST WORKROOM');
  switch(id){
    case 'one-blue-line':
    case 'replay-blue':{
      board(g);const replay=id==='replay-blue';paths(g,[0],replay?1:.55+.45*smooth(elapsed/3.1));
      shape(g,[[372,265],[394,265],[394,286]],ochre);
      if(!replay)pinMotion(g,414,199,elapsed/.28);
      cardFoot(g,'One run at a single town');break;
    }
    case 'lift-the-flap':
    case 'payoff-reveal':{
      board(g);paths(g,all);flap(g,elapsed/1.55);
      const revealed=elapsed>1.5;if(revealed)tiedValues(g);endpoints(g,revealed?10:0);
      if(id==='lift-the-flap'&&elapsed>4.40){const z=point(1,-1);g.strokeStyle=blue;g.lineWidth=2;g.beginPath();g.arc(...z,7,0,Math.PI*2);g.stroke()}
      cardFoot(g,'Same place. Same dawn.');break;
    }
    case 'read-the-endpoints':board(g);paths(g,all);tiedValues(g);dash(g,x1,263,477);endpoints(g,10);cardFoot(g,'Ten members at one moment');break;
    case 'missing-readings':missingReadings(g,u);cardFoot(g,'Where has the air been sampled?');break;
    case 'observation-net':observation(g,u,assetChoice);break;
    case 'start-spread':rails(g,u,'start');cardFoot(g,'Starting estimates, enlarged');break;
    case 'advance-runs':rails(g,minmax(u*1.45),'advance');cardFoot(g,elapsed<12?'One trace per model run':'An ensemble of possible futures');break;
    case 'follow-one-line':{
      board(g);tracked(g,.08+.92*smooth(elapsed/7.4));cardFoot(g,elapsed<9?'Keep the same member':'One path through time');
      if(elapsed>9&&elapsed<15){label(g,'↓',176,328,24,blue);label(g,'↑',238,319,22,orange)}
      break;
    }
    case 'slice-at-dawn':board(g);paths(g,all);ruler(g,mix(x0+12,x1,smooth(elapsed/1.6)));endpoints(g,elapsed>1.5?10:0);cardFoot(g,'Read one time from bottom to top');break;
    case 'count-members':tray(g,smooth((elapsed-4.52)/1.63),false,false);cardFoot(g,'Count the sub-zero members');break;
    case 'shade-eight':tray(g,1,elapsed>=2.6,true);cardFoot(g,'Two colder, eight milder');break;
    case 'map-point':mapPanel(g,u);break;
    case 'grid-area':mapPanel(g,u,true);break;
    case 'alternate-outcomes':slips(g,0,false);cardFoot(g,'Two different forecast members');break;
    case 'average-zero':slips(g,smooth(elapsed/3.25),true);cardFoot(g,'Zero is the average');break;
    case 'archive-forecasts':archiveCards(g,smooth(Math.max(0,elapsed-4)/8),false);cardFoot(g,'Several past occasions');break;
    case 'check-outcomes':archiveCards(g,smooth(elapsed/5),true);cardFoot(g,'Worked example, invented observations');break;
    case 'pin-the-ten-runs':{
      panel(g,16,181,449,330);assetChoice.draw(g,20,188,440,320);
      pinMotion(g,37,199,elapsed/.8);pin(g,445,199);credit(g,assetChoice.id);
      break;
    }
    case 'final-evidence':finalChoice(g,u);credit(g,choiceIds[0]);break;
    default:return false;
  }
  material(g);
  return true;
}
