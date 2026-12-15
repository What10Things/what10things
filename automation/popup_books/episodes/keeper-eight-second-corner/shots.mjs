// One fixed attacking view. Left and right always belong to the same end line.
import {readFileSync} from 'node:fs';
import {draw,preloadAssets} from '../../production/assets/bank/bank.mjs';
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
 if(point){line(g,10,20,point*51,1,'#bb8168',6);disc(g,point*51,1,3,chalk);}
 else if(count!==null){line(g,10,20,19,-10,'#bb8168',6);line(g,19,-10,18,-32,'#bb8168',6);disc(g,18,-32,6,'#f8cb90');for(let i=0;i<count;i++)line(g,15+i*1.5,-34,10+i*4,-43+Math.abs(2-i),'#f8cb90',2);}
 else line(g,12,19,18,44,'#bb8168',5);
 g.restore();
}
function arcToCorner(g,x,target,u){const X=x+(target-x)*u,Y=358+(277-358)*u-28*Math.sin(Math.PI*u);g.setLineDash([3,7]);line(g,x,365,target,282,amber,2);g.setLineDash([]);disc(g,target,277,11,'#f6a83c');ball(g,X,Y,9);}
const legends={boundary:'Over the goal line',parry:'Touch or control?',palm:'Held on an open hand',ground:'Hand and ground',five:'Watch the final five',bounce:'Still in control',challenge:'Give the keeper space',release:'Released in time',nearest:'Which corner?',opposite:'Try the other side'};
export function renderShot(g,id,p,{t,shot,assetChoice}){
 const state=shot.scene?.state||'catch', opening=['catch','clock-start','clock-running','award'].includes(state);
 const sec=t-(shot.start??0), countTime=opening?t-.5:state==='five'?3+Math.min(sec,5.2):null;
 pitch(g);const x=state==='opposite'?296:174, y=273, side=state==='opposite'?1:-1;
 if(assetChoice)assetChoice.draw(g,x-83,y,166,166,"contain");
 else draw(g,keeperId,x-83,y,166,166);
 let bx=x,by=y+80,r=15;
 if(opening){const u=clamp(t/.5);bx=x+130*(1-u);by+=69*(1-u);r+=6*(1-u);}
 if(state==='parry'){const parryTime=shot.at?.[0]===5&&shot.at?.[1]>0?4:sec;const path=[[100,35],[16,0],[86,42],[44,30],[0,0]];const phase=clamp(parryTime/3.2)*4,i=Math.min(3,Math.floor(phase)),f=phase-i;bx+=path[i][0]*(1-f)+path[i+1][0]*f;by+=path[i][1]*(1-f)+path[i+1][1]*f;}
 if(state==='bounce'){const toss=shot.line?.includes('toss');by+=(toss?-49:67)*Math.sin(Math.PI*clamp(sec/1.1));}
 if(state==='release'){const u=shot.at?.[0]===15?1:clamp((sec-1)/1.2);bx+=161*u;by+=47*u-35*Math.sin(Math.PI*u);}
 if(state==='boundary'){const u=clamp(sec/2);bx=98;by=320-66*u;line(g,98,318,98,261,amber,2);disc(g,78,277,7,'#c89070');rect(g,72,285,14,21,'#7452ac');line(g,75,305,70,321,ink,5);line(g,82,306,95,323,ink,5);}
 const isMap=['nearest','opposite'].includes(state);
 if(isMap){
 const prediction=[16,18].includes(shot.at?.[0]);
 if(prediction)ball(g,bx,by,r);
 else{arcToCorner(g,x,side<0?48:432,shot.at?.[1]>0?1:clamp((sec-1.5)/1.5));disc(g,x,371,5,amber);}
 }
 else if(state==='ground'||state==='palm'){
 rect(g,80,275,320,195,'#254b45');const h=state==='ground'?420:364;
 if(state==='ground')line(g,104,446,378,446,'#86bf70',6);
 const palmY=state==='ground'?h-24:h+25;
 line(g,121,palmY+12,209,palmY, '#8255ac',30);line(g,209,palmY,256,palmY,chalk,17);ball(g,236,h,24);
 }else ball(g,bx,by,r);
 const expired=countTime!==null&&countTime>8;
 const fingers=countTime!==null&&countTime>=3&&!expired?Math.max(1,8-Math.floor(countTime)):null;
 if(!['palm','ground'].includes(state)) referee(g,state==='opposite'?169:309,330,fingers,expired||(isMap&&![16,18].includes(shot.at?.[0]))?side:0);
 if(state==='five'){
  const left=110,right=370;
  rect(g,73,432,334,59,ink);
  for(const [yy,from,col] of [[451,0,chalk],[474,3,amber]]){const start=left+(right-left)*from/8;line(g,start,yy,right,yy,'#526862',6);line(g,start,yy,start+(right-start)*clamp((sec-from)/(8-from)),yy,col,6);}
  label(g,'0',92,456,15,chalk);label(g,'3',193,482,15,amber);label(g,'8',386,466,17,chalk);
 }
 if(state==='release'){rect(g,194,126,92,35,ink);label(g,'7.0 s',240,151,21,chalk);disc(g,350,334,8,'#b98165');rect(g,341,343,19,32,'#7452ac');line(g,346,376,336,397,ink,5);line(g,354,376,359,395,ink,5);}
 if(state==='challenge'){line(g,265,370,246,370,amber,4);disc(g,274,338,8,'#c39774');rect(g,264,346,20,31,'#ca674d');line(g,269,375,260,395,ink,5);line(g,277,375,281,393,ink,5);}
 if(countTime!==null&&countTime>=0){rect(g,179,119,122,46,ink);label(g,Math.min(8.1,countTime).toFixed(1)+' s',240,150,27,chalk);}
 label(g,expired?'Corner awarded':opening?'':legends[state]||'',240,519,21,chalk);return true;
}
