import {readFileSync} from 'node:fs';
import {preloadAssets} from '../../production/assets/bank/bank.mjs';
import {studioPaper} from '../../production/assets/studio.mjs';

const decision = JSON.parse(readFileSync(new URL('./asset-choices/three-trails-one-radiant/request.json',import.meta.url)));
await preloadAssets([decision.selection.assetId],{maxEdge:1920});
const ink='#182441',night='#212e53',deep='#172541',blue='#495c88',mist='#bcc8de',cream='#fff0cf',mint='#70e0c5',sun='#ffca61',coral='#f99383',paper='#e6d8ae';
const clamp=t=>Math.max(0,Math.min(1,t));
const ease=t=>{const v=clamp(t);return v*v*(3-2*v);};
function rect(g,x,y,w,h,c,r=0){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill();}
function disc(g,x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();}
function ring(g,x,y,r,c,w){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.stroke();}
function line(g,x,y,X,Y,c,w,dash=[]){g.save();g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.setLineDash(dash);g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();g.restore();}
function poly(g,pts,c){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=c;g.fill();}
function type(g,txt,x,y,n,c=cream,align='center',w=375){g.textAlign=align;g.textBaseline='middle';for(;n>11;n--){g.font='bold '+n+'px sans-serif';if(g.measureText(txt).width<=w)break;}g.fillStyle=c;g.fillText(txt,x,y);}
function fore(g){poly(g,[[33,501],[76,487],[109,495],[139,479],[180,492],[226,472],[257,490],[310,484],[355,466],[408,484],[448,475],[448,536],[33,536]],'#304366');poly(g,[[33,520],[126,502],[190,512],[285,493],[342,506],[391,490],[448,503],[448,536],[33,536]],'#162d43');}
function book(g,title){studioPaper(g,'midnight');rect(g,10,51,460,569,'#815548',13);for(let i=3;i>=0;i--)rect(g,17+i*1.5,58+i*2.6,442,550,i%2?'#baa881':paper,9);rect(g,26,74,426,516,night,6);rect(g,30,79,418,452,deep,4);for(let y=101;y<572;y+=52){rect(g,17,y,11,15,'#6d4e41',4);rect(g,16,y,12,8,'#c5a26c',3);}
 type(g,title,49,107,23,cream,'left',364);line(g,49,130,429,130,blue,1.6);}
function dotfield(g,z=1,ox=0,oy=0){for(let i=0;i<43;i++){const x=232+(((i*131+15)%410)-205)*z+ox,y=328+(((i*101+47)%358)-179)*z+oy;if(x>34&&x<446&&y>144&&y<523)disc(g,x,y,1.15+(i%4)*.3,[mist,cream,'#7182a3'][i%3]);}}
function callout(g,txt){if(txt)type(g,txt,239,558,23,cream,'center',389);}
function pointer(g,x,y,targetX,targetY){const angle=Math.atan2(targetY-y,targetX-x);g.save();g.translate(x,y);g.rotate(angle);poly(g,[[-18,-10],[-6,-16],[17,-11],[22,0],[13,11],[-13,10]],'#bc824b');rect(g,-15,-9,30,18,sun,5);disc(g,4,0,8,cream);disc(g,6,0,5,blue);disc(g,8,0,2,night);g.restore();}
const centre=[222,279];
const marks=[[-.95,.312,85,52],[.64,-.768,74,43],[.54,.842,110,60]];
function sky(g,state,sec,p){
 const test=['odd','test','miss','choice'].includes(state), traced=['traced','ring','class','wide','close','match','choice','miss'].includes(state), trace=traced?1:state==='trace'?ease(sec/1.15):0;
 const z=state==='close'?Math.exp(Math.log(1.65)*ease(p)):state==='wide'?Math.exp(Math.log(1.35)*(1-ease(p))):1;

 const [cx,cy]=centre;g.save();g.beginPath();g.rect(31,136,417,391);g.clip();g.translate(cx,cy);g.scale(z,z);g.translate(-cx,-cy);dotfield(g,1+(z-1)*.1);
 marks.forEach(([dx,dy,start,len],i)=>{const off=0,ax=cx+off+dx*start,ay=cy+dy*start,bx=ax+dx*len,by=ay+dy*len;
 const tmark=state==='open'&&i===0?.68+.32*ease(sec/.40):1;
 const x=ax+(bx-ax)*tmark,y=ay+(by-ay)*tmark;const col=mint;
 const u=test?1:trace;
 if(u){line(g,ax,ay,ax-dx*(start-6)*u,ay-dy*(start-6)*u,sun,2.6,[5,6]);}
 poly(g,[[ax,ay],[x-dy*4,y+dx*4],[x+dy*4,y-dx*4]],col);disc(g,x,y,4,cream);
 });
 if(test){const add=state==='odd'?0:state==='test'?ease(sec/.65):1;
   if(add){const x=133,y=199;line(g,x,y,x-47*add,y-12.31*add,mint,5);disc(g,x-47*add,y-12.31*add,4,cream);
     const a=state==='miss'?ease((sec-2.25)/1.4):state==='choice'?1:0;
     line(g,x,y,x+168*a,y+44*a,coral,3,[5,7]);if(state==='choice'){const k=ease(sec/.35);line(g,x-58,y-27,x-58+14*k,y-27+14*k,coral,3);line(g,x-44,y-27,x-44-14*k,y-27+14*k,coral,3);}}
 }
 if(trace>.88||test){ring(g,cx,cy,14,sun,2.9);if(['traced','ring','class','match','choice'].includes(state))type(g,'GEMINI',cx+22,cy-16,16,sun,'left');}
 g.restore();fore(g);pointer(g,66,483,cx,cy);if(state==='close'||state==='wide'){rect(g,318,481,106,30,night,5);type(g,z.toFixed(2)+'× view',371,496,15,sun);}}
function arrow(g,x,y,X,Y,c,w=3){line(g,x,y,X,Y,c,w);const a=Math.atan2(Y-y,X-x);poly(g,[[X,Y],[X-13*Math.cos(a-.45),Y-13*Math.sin(a-.45)],[X-13*Math.cos(a+.45),Y-13*Math.sin(a+.45)]],c);}
function lanes(g,state,p){const t=ease(p);dotfield(g);const end=state==='end';const tilt=state==='turn'?t:end?1:0;
 const tx=(x,y)=>[x*(1-tilt)+(239+(x-239)*.28)*tilt, y*(1-tilt)+(329+(y-329)*.81)*tilt];for(let i=0;i<3;i++){const a=tx(72,240+i*58),b=tx(410,216+i*58);arrow(g,...a,...b,mint,3.3);const s=.18+.53*t;disc(g,a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s,6.5,cream);}
 if(state==='ruler'){const x=97+266*ease((p-.30)/.45), y=240-(x-72)*24/338;
    rect(g,x-10,y-10,20,138,sun,3);
    for(let i=0;i<=12;i++){const yy=y+i*116/12;line(g,x-10,yy,x-(i%6?4:0),yy,ink,2);}
 }
 type(g,'SIDE VIEW',238,179,17,mist);pointer(g,91,463,239,317);}
function rails(g,state,p){const side=state==='plan'?1:state==='fold'?ease(p):0,v=(x,y,X,Y)=>[x*(1-side)+X*side,y*(1-side)+Y*side];
 const a=v(218,235,142,203),b=v(48,488,142,481),c=v(254,235,332,203),d=v(432,488,332,481);
 for(let i=0;i<11;i++){const u=(i/10)**1.65;line(g,a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,c[0]+(d[0]-c[0])*u,c[1]+(d[1]-c[1])*u,blue,2+u*6);}
 line(g,...a,...b,mint,6);line(g,...c,...d,mint,6);pointer(g,86,454,237,230);}
function grain(g,x,y,r){poly(g,[[x-r,y-r*.13],[x-r*.35,y-r],[x+r*.55,y-r*.81],[x+r,y+r*.22],[x+r*.19,y+r],[x-r*.73,y+r*.62]],'#bc856b');poly(g,[[x-r,y-r*.13],[x-r*.35,y-r],[x+r*.55,y-r*.81],[x+r*.19,y+r*.1],[x-r*.73,y+r*.62]],'#edbd88');}
function entry(g,state,p){dotfield(g);disc(g,245,731,354,'#527c93');disc(g,245,754,351,'#35596f');disc(g,245,790,357,'#296672');g.save();g.beginPath();g.rect(32,138,416,390);g.clip();const sx=187+83*ease(p),sy=381+41*ease(p);if(state==='grain'){grain(g,235,320,63);type(g,'MAGNIFIED',237,424,16,mist);}else{line(g,sx-39,sy-35,sx,sy,mint,8);disc(g,sx,sy,6,cream);type(g,'AIR',375,451,17,cream);}g.restore();}
function orbits(g,state,p){dotfield(g);const cx=232,cy=340;g.save();g.beginPath();g.rect(31,140,417,383);g.clip();
 disc(g,cx,cy,22,'#735845');disc(g,cx,cy,15,'#b58253');disc(g,cx,cy,9,sun);
 g.strokeStyle=blue;g.lineWidth=3;g.beginPath();g.ellipse(cx,cy,113,87,0,0,7);g.stroke();
 const points=[];for(let i=0;i<=102;i++){let a=i/102*Math.PI*2;let x=cx-46+166*Math.cos(a),y=cy+48*Math.sin(a)-.35*(x-cx);points.push([x,y]);if(i%2===0)disc(g,x,y,2.8,sun);}
 const crossAngle=-0.24958208;
 const a=state==='cross'?crossAngle-.85+.85*ease(p):state==='lap'?crossAngle+Math.PI*2*ease(p):crossAngle;const x=cx+113*Math.cos(a),y=cy+87*Math.sin(a);disc(g,x,y,12,'#446797');disc(g,x-2,y-2,8,mint);type(g,'Earth',x-4,y+25,15,cream);if(state==='parent'){grain(g,points[34][0],points[34][1],12);type(g,'Phaethon',143,238,18,cream);}g.restore();type(g,'ORBIT DIAGRAM · NOT TO SCALE',238,496,15,mist);}
function foreshorten(g,state,p){const v=state==='short'?1:state==='tilt'?ease((p-.53)/.24):0;
 for(let i=0;i<2;i++){const y=258+120*i;line(g,98,y,373,y,blue,1.2,[3,7]);const k=i?.18+(1-v)*.82:1;line(g,120,y,120+223*k,y,i?sun:mint,7);disc(g,120+223*k,y,7,cream);}
 type(g,'ACROSS',104,222,16,mist,'left');type(g,'TOWARDS',104,342,16,mist,'left');}
function horizon(g,state,p){dotfield(g);fore(g);const y=state==='rise'?349-141*ease(p):347;ring(g,324,y,14,sun,3);line(g,324,y+19,324,482,blue,2,[4,8]);type(g,'GEMINI',324,y-34,16,sun);
 if(state==='field'){ring(g,140,311,69,mint,3);const ax=281+56*ease(p),ay=253-46*ease(p);line(g,281,253,ax,ay,mint,4);disc(g,ax,ay,4,cream);}
 pointer(g,79,483,324,y);}

function viewAlong(g,p){dotfield(g);const x=236,y=228;
 for(const [dx,dy] of [[-157,207],[0,230],[156,207]]){line(g,x+dx*.16,y+dy*.16,x+dx,y+dy,mint,4);}
 for(const h of [.23,.90]){const w=157*h,yy=y+207*h;line(g,x-w,yy,x+w,yy,sun,3,[6,5]);}
 pointer(g,237,482,x,y);
}
function sight(g,p){dotfield(g);const x=249,y=303;
 disc(g,x,y,11,blue);disc(g,x,y,6,cream);
 line(g,65,457,x-8,y+6,mist,2,[5,7]);const z=ease(p);ring(g,x,y,24+22*z,sun,4);
 line(g,x+42,y-4,365,242,mist,2);type(g,'Distant star',362,221,16,cream);
 pointer(g,67,459,x,y);
}
function hinge(g,p){const v=ease(Math.min(1,p*1.8));
 if(v<.5){g.save();g.translate(238,0);g.scale(Math.max(.04,1-2*v),1);g.translate(-238,0);sky(g,'traced',1,1);g.restore();}
 else{g.save();g.translate(238,0);g.scale(Math.max(.04,2*v-1),1);g.translate(-238,0);lanes(g,'apart',v);g.restore();}
}
function threeKinds(g){dotfield(g);grain(g,105,280,23);line(g,192,310,241,247,mint,6);disc(g,241,247,6,cream);
 line(g,313,339,389,225,sun,3,[5,6]);[['Grain',105],['Flash',226],['Guide',352]].forEach(([v,x])=>type(g,v,x,388,20,cream));}

export function renderShot(g,id,progress,{t,shot,assetChoice}){const {view,state,title,note}=shot.scene;book(g,title);const sec=t-shot.start;g.save();g.beginPath();g.rect(31,137,417,391);g.clip();
 if(view==='hinge')hinge(g,progress);
 else if(view==='along')viewAlong(g,progress);
 else if(view==='sight')sight(g,progress);
 else if(view==='kinds')threeKinds(g);
 else if(view==='sky')sky(g,state,sec,progress);
 else if(view==='lanes')lanes(g,state,progress);
 else if(view==='rails')rails(g,state,progress);
 else if(view==='grain')entry(g,state,progress);
 else if(view==='orbits')orbits(g,state,progress);
 else if(view==='length')foreshorten(g,state,progress);
 else if(view==='horizon')horizon(g,state,progress);
 else if(view==='plate'){dotfield(g);assetChoice.draw(g,49,137,380,380,'contain');}
 g.restore();callout(g,note);return true;}
