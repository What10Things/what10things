// One fixed attacking view. Left and right always belong to the same end line.
import {readFileSync} from 'node:fs';
import {draw,preloadAssets} from '../../production/assets/bank/bank.mjs';
import {renderCornerRestart} from './corner-restart.mjs';
import {studioPaper} from '../../production/assets/studio.mjs';
const choice=JSON.parse(readFileSync(new URL('./asset-choices/keeper-catches-ball/request.json',import.meta.url)));
const keeperId=choice.selection.assetId;
await preloadAssets([keeperId],{maxEdge:1280});
const chalk='#fff4d8', ink='#1e3336', amber='#ffba4e';
const clamp=x=>Math.max(0,Math.min(1,x));
function line(g,x,y,X,Y,c,w){g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();}
function disc(g,x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();}
function poly(g,points,c){g.beginPath();points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=c;g.fill();}
function rect(g,x,y,w,h,col){g.fillStyle=col;g.fillRect(x,y,w,h);}
function label(g,s,x,y,n,col){g.textAlign='center';g.fillStyle=col;g.font='bold '+n+'px sans-serif';g.fillText(s,x,y);}
function ball(g,x,y,r){disc(g,x+2,y+2,r,ink);disc(g,x,y,r,chalk);poly(g,Array.from({length:5},(_,i)=>[x+r*.48*Math.sin(i*2*Math.PI/5),y-r*.48*Math.cos(i*2*Math.PI/5)]),ink);line(g,x-r*.83,y+r*.22,x-r*.69,y+r*.45,ink,2);line(g,x+r*.61,y-r*.49,x+r*.8,y-r*.27,ink,2);}
function flag(g,x){line(g,x,275,x,221,chalk,3);poly(g,[[x,221],[x+15,226],[x,235]],amber);}
function pitch(g){
 studioPaper(g,'parchment');rect(g,12,75,456,505,'#925731');rect(g,17,68,446,505,'#ceba87');rect(g,23,63,434,505,chalk);
 rect(g,31,75,418,469,'#365c5a');rect(g,31,192,418,42,'#719387');rect(g,31,234,418,310,'#427758');
 for(let i=0;i<4;i++)rect(g,31,269+i*74,418,28,'#4c805c');
 line(g,48,277,432,277,chalk,2);line(g,48,277,33,511,chalk,2);line(g,432,277,447,511,chalk,2);
 line(g,102,278,73,480,chalk,2);line(g,73,480,407,480,chalk,2);line(g,407,480,378,278,chalk,2);
 for(let x=142;x<=338;x+=12)line(g,x,180,x,273,'#b9cabb',1);
 for(let y=180;y<275;y+=12)line(g,142,y,338,y,'#b9cabb',1);
 line(g,142,275,142,180,chalk,4);line(g,142,180,338,180,chalk,4);line(g,338,180,338,275,chalk,4);flag(g,48);flag(g,432);
}
function referee(g,x,y,count,point){
 g.save();g.translate(x,y);
 line(g,-5,49,-10,73,ink,7);line(g,6,49,10,73,ink,7);rect(g,-12,13,24,39,ink);disc(g,0,2,9,'#bb8168');
 line(g,-11,19,-17,45,'#bb8168',5);
 if(point){line(g,point*9,20,point*55,0,'#ddac85',8);line(g,point*50,2,point*62,-4,'#ffe1ae',4);}
 else if(count!==null){line(g,10,20,19,-10,'#bb8168',6);line(g,19,-10,18,-32,'#bb8168',6);disc(g,18,-32,6,'#f8cb90');for(let i=0;i<count;i++)line(g,15+i*1.5,-34,10+i*4,-43+Math.abs(2-i),'#f8cb90',2);}
 else line(g,12,19,18,44,'#bb8168',5);
 g.restore();
}
function ring(g,x,y,r,colour,width){
 g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.strokeStyle=colour;g.lineWidth=width;g.stroke();
}
function markNearestCorner(g,x,target,u){
 const pinY=432,endY=277;
 // The map pin is anchored on the turf where the keeper stands.
 ring(g,x,pinY,10,ink,5);ring(g,x,pinY,10,amber,3);disc(g,x,pinY,3,chalk);
 if(u===0)return;
 g.setLineDash([5,7]);
 line(g,x,pinY,x+(target-x)*u,pinY+(endY-pinY)*u,amber,4);
 g.setLineDash([]);
 if(u>=1){
  ring(g,target,endY,13,amber,4);
  ring(g,target+6,229,16,amber,3);
 }
}
function recapCard(g,text){
 rect(g,105,117,270,46,ink);
 label(g,text,240,149,23,chalk);
}
function countHandInset(g,count){
 const x=359,y=176,skin='#ffd097';
 disc(g,x,y,36,ink);
 // Each finger has its own silhouette at phone size. The thumb folds last.
 line(g,x-1,y+19,x,y+4,skin,13);disc(g,x,y+3,11,skin);
 for(const [i,dx,dy] of [[1,-19,-5],[2,-10,-20],[3,-2,-25],[4,7,-22],[5,16,-17]]){
  if(i<=count)line(g,x+dx*.42,y+1,x+dx,y+dy,skin,4);
 }
}
const legends={boundary:'Over the goal line',parry:'Touch or control?',palm:'Held on an open hand',ground:'Hand and ground',five:'Watch the final five',bounce:'Still in control',challenge:'Give the keeper space',release:'Released in time',nearest:'Which corner?',opposite:'Try the other side'};
export function renderShot(g,id,p,{t,shot,assetChoice}){
 const state=shot.scene?.state||'catch';
 if(state.startsWith('corner-'))return renderCornerRestart(g,id,p,{t,shot,assetChoice});
 const [turn,phrase]=shot.at;
 const opening=turn<=1, sec=t-(shot.start??0);
 let countTime=null;
 if(opening)countTime=t-.5;
 else if(state==='five'){
  // The question freezes the five-finger clue. The answer plays it, then
  // replays the instant the hand rises on "Watch the clock as the hand comes up".
  if(turn===8)countTime=3;
  else if(phrase===0)countTime=Math.min(8,sec);
  else if(sec<1.8)countTime=1.2+sec;
  else countTime=Math.min(8,3+Math.max(0,sec-7.7));
 }else if(state==='bounce')countTime=Math.min(7.9,1.0+sec);
 else if(state==='award')countTime=Math.min(8.1,5+sec);
 pitch(g);const x=state==='opposite'?296:174, y=273, side=state==='opposite'?1:-1;
 let bx=x,by=y+80,r=15;
 const feetY=432,armHeight=feetY-by;
 let feetX=x,lean=0,depth=1;
 const smooth=v=>{const a=clamp(v);return a*a*(3-2*a);};
 if(opening||state==='clock-running'){const u=clamp((opening?t:sec)/.5);bx=x-78*(1-u);by+=77*(1-u);r+=6*(1-u);}
 if(state==='parry'){
  // Incoming shot touches the right glove. The rebound travels away, loses
  // speed on the turf and stays there until the keeper collects it.
  const age=turn===5&&phrase>0?12:sec, angle=65*Math.PI/180, crouch=.67;
  const restX=x+98, restY=feetY-armHeight*crouch*Math.cos(angle);
  const follow=smooth((age-4.2)/(10.08-4.2)), rise=smooth((age-10.08)/1.32);
  lean=angle*follow*(1-rise);depth=1-(1-crouch)*follow*(1-rise);
  feetX=x+(restX-armHeight*crouch*Math.sin(angle)-x)*follow;
  if(age>=10.08)feetX=restX-armHeight*depth*Math.sin(lean);
  if(age<=2.68){
   const u=clamp(age/2.68);bx=x+105-89*u;by+=35*(1-u);
  }else if(age<10.08){
   const u=clamp((age-2.68)/2.92),deceleration=1-(1-u)**2;
   bx=x+16+(restX-x-16)*deceleration;
   by+=(restY-by)*deceleration-12*Math.sin(Math.PI*deceleration);
  }else{bx=restX;by=feetY-armHeight*depth*Math.cos(lean);}
 }
 if(state==='release'){
  // Lower the ball in both gloves, then roll it on the turf to the
  // full-back's near boot. Keep the official to the left of this lane.
  const lower=turn===14?smooth((sec-.96)/1.08):1,angle=28*Math.PI/180,crouch=.42;
  const roll=turn===14?.44*clamp((sec-2.04)/1.36):.44+.56*clamp(sec/3.04);
  const stand=smooth(roll/.40);lean=angle*lower*(1-stand);depth=1-(1-crouch)*lower*(1-stand);
  const launchX=x+armHeight*crouch*Math.sin(angle),launchY=feetY-armHeight*crouch*Math.cos(angle);
  if(roll===0){bx=x+armHeight*depth*Math.sin(lean);by=feetY-armHeight*depth*Math.cos(lean);}
  else{bx=launchX+(322-launchX)*roll;by=launchY+(397-launchY)*roll;}
 }
 g.save();g.translate(feetX,feetY);g.rotate(lean);g.scale(1,depth);g.translate(-x,-feetY);
 if(assetChoice)assetChoice.draw(g,x-83,y,166,166,"contain");
 else draw(g,keeperId,x-83,y,166,166);
 g.restore();
 if(state==='bounce'){
  const toss=shot.line.includes('toss');
  if(!toss)line(g,bx-17,y+162,bx+17,y+162,'#315444',3);
  const u=toss?clamp((sec-.28)/1.5):turn===11?clamp((sec-.36)/2):clamp(sec/1.1);
  by+=(toss?-49:67)*Math.sin(Math.PI*u);
 }
 if(state==='boundary'){
  // At 5.88s the defender touches the ball. At 9.44s its trailing edge clears the line.
  const age=turn===3?sec:0,travel=clamp((age-5.88)/4.1);
  bx=98+14*(1-clamp(age/5.88));by=320-68*travel;
  line(g,98,318,98,261,amber,2);disc(g,78,277,7,'#c89070');rect(g,72,285,14,21,'#7452ac');line(g,75,305,70,321,ink,5);line(g,82,306,95,323,ink,5);
 }
 const isMap=['nearest','opposite'].includes(state);
 const prediction=turn===16||turn===20;
 const recap=turn===21&&phrase===0;
 const catchProof=recap&&sec>=9.76&&sec<11.49;
 const lateProof=recap&&sec>=11.49&&sec<13.87;
 if(isMap){
  ball(g,bx,by,r);
  if(!prediction){
   const target=side<0?48:432;
   const pinX=recap&&sec<1.48?174+(x-174)*clamp((sec-.60)/.88):x;
   const route=phrase>0?1:recap?clamp((sec-1.48)/1.28):clamp((sec-2.9)/1.3);
   if(!catchProof&&!lateProof)markNearestCorner(g,pinX,target,route);
   if(catchProof){
    ring(g,bx,by,25,amber,4);
    recapCard(g,'Catch: clock starts');
   }else if(lateProof){
    recapCard(g,'Held past 8.0 s');
    ring(g,bx,by,24,amber,3);
   }else if(recap&&sec>=13.87){
    recapCard(g,'Keeper → nearer flag');
   }
  }
 }
 else if(state==='ground'||state==='palm'){
 rect(g,80,275,320,195,'#254b45');const h=state==='ground'?420:364;
 if(state==='ground')line(g,104,446,378,446,'#86bf70',6);
 const palmY=state==='ground'?h-24:h+25;
 line(g,121,palmY+12,209,palmY, '#8255ac',30);line(g,209,palmY,256,palmY,chalk,17);ball(g,236,h,24);
 }else ball(g,bx,by,r);
 const expired=countTime!==null&&countTime>8;
 const fingers=countTime!==null&&countTime>=3&&countTime<8?8-Math.floor(countTime):null;
 const pointMap=isMap&&!prediction&&!catchProof&&(phrase>0||sec>=(recap?2.76:4.2));
 if(!['palm','ground'].includes(state)) referee(g,state==='opposite'?169:state==='release'?86:state==='parry'?352:309,330,fingers,expired||pointMap?side:0);
 if(state==='five'){
  const left=110,right=370;
  if(fingers!==null)countHandInset(g,fingers);
  if(turn===9&&((phrase===0&&sec<3)||(phrase===1&&sec<7.7)))label(g,'Signal replay',240,109,16,chalk);
  rect(g,73,432,334,59,ink);
  for(const [yy,from,col] of [[451,0,chalk],[474,3,amber]]){const start=left+(right-left)*from/8;line(g,start,yy,right,yy,'#526862',6);line(g,start,yy,start+(right-start)*clamp((countTime-from)/(8-from)),yy,col,6);}
  label(g,'0',92,456,15,chalk);label(g,'3',193,482,15,amber);label(g,'8',386,466,17,chalk);
 }
 if(state==='release'){rect(g,194,126,92,35,ink);label(g,'7.0 s',240,151,21,chalk);disc(g,350,334,8,'#b98165');rect(g,341,343,19,32,'#7452ac');line(g,346,376,336,397,ink,5);line(g,354,376,359,395,ink,5);}
 if(state==='challenge'){g.save();const approach=turn===13&&phrase>0?0:34*(1-clamp(sec/1.04));g.translate(approach,0);line(g,265,370,246,370,amber,4);disc(g,274,338,8,'#c39774');rect(g,264,346,20,31,'#ca674d');line(g,269,375,260,395,ink,5);line(g,277,375,281,393,ink,5);g.restore();}
 if(countTime!==null&&countTime>=0){rect(g,179,119,122,46,ink);const shown=expired&&countTime<8.1?'>8.0':(Math.floor(Math.min(8.1,countTime)*10+1e-8)/10).toFixed(1);label(g,shown+' s',240,150,27,chalk);}
 if(expired){rect(g,95,482,290,50,ink);label(g,'Corner awarded',240,517,32,chalk);}
 else label(g,opening?'':legends[state]||'',240,519,21,chalk);
 return true;
}
