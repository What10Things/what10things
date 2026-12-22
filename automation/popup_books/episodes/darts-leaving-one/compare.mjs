export function compare(g,t,host){
host={...host,text:(f=>((s,x,y,n,c,w)=>f(s,x,y-n*.34,n,c,w)))(host.text)};
const PI=Math.PI,SY=380;
const TE='#0f4f57',CR='#f6ecd4',VE='#d9482b',GN='#2f8f5b',IN='#2b2a28';
const K20={f:'#2a7f86',l:'#124a50',t:CR},K19={f:'#e0603f',l:'#8d2a14',t:CR},K18={f:'#e6b13a',l:'#8a6210',t:IN},KD={f:'#3b9a62',l:'#1a5a35',t:CR};
const LA={x:230,y:400,r:160,tl:0.78},LB={x:218,y:470,r:115,tl:0.86};
function cl(x,a,b){return Math.max(a,Math.min(b,x));}
function ss(a,b,x){const u=cl((x-a)/(b-a),0,1);return u*u*(3-2*u);}
function eo(u){u=cl(u,0,1);return 1-Math.pow(1-u,3);}
function lp(a,b,u){return a+(b-a)*u;}
function rr(x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();}
function box(x,y,w,h,r,f,s,lw){rr(x,y,w,h,r);if(f){g.fillStyle=f;g.fill();}if(s){g.strokeStyle=s;g.lineWidth=lw||3;g.stroke();}}
const lu=eo((t-30.3)/0.8);
const orbit=ss(31.55,34,t)-ss(40.4,43.2,t);
const L={x:lp(LA.x,LB.x,lu)-67*orbit,y:lp(LA.y,LB.y,lu),r:lp(LA.r,LB.r,lu)-14*orbit,tl:lp(LA.tl,LB.tl,lu)-.36*orbit};
function pos(n,rad){return host.pos(L.x,L.y,L.r,L.tl,n,rad);}
function chip(x,y,txt,k,a){g.save();g.globalAlpha=a;box(x,y,58,58,10,k.f,k.l,3.5);host.text(txt,x+29,y+39,txt.length>2?20:28,k.t,52);g.restore();}
function palm(x,y,sc,a){g.save();g.globalAlpha=a;g.translate(x,y);g.scale(sc,sc);for(let i=0;i<4;i++){box(-21+i*11,-(i===1||i===2?52:46),9,36,4,CR,VE,2.5);}box(-24,-18,48,36,12,CR,VE,2.5);g.save();g.rotate(-0.9);box(-34,-14,12,28,5,CR,VE,2.5);g.restore();g.restore();}
function stamp(txt,x,y,a){g.save();g.globalAlpha=a;g.translate(x,y);g.rotate(-0.05);box(-90,-22,180,40,8,CR,VE,3.5);host.text(txt,0,8,22,VE,170);g.restore();}
function heading(s,hv){g.save();if(hv)g.setLineDash([7,5]);box(40,74,356,32,16,CR,hv?VE:TE,2.5);g.restore();host.text(s,218,97,20,hv?VE:TE,340);}
function fall(t1,x0,y0,x1,y1){const d=t-t1;if(d<=0)return[x0,y0];const y=y0+1100*d*d;const x=lp(x0,x1,eo(d*3.2));if(y>=y1){const b=d-Math.sqrt((y1-y0)/1100);return[x,y1-Math.abs(Math.sin(b*14))*10*Math.exp(-b*9)];}return[x,y];}
function hitsNow(){if(t<30.9)return[20,19];if(t<31.55)return[20];if(t<43.65)return[];if(t<44.45)return[20];if(t<45.12)return[20,19];if(t<46.55)return[20];return[20,18];}
const TH=[{s:20,ti:36.15,t0:43.25,dur:0.4},{s:19,ti:43.55,t0:44.1,dur:0.35},{s:18,ti:45.5,t0:46.1,dur:0.45}];
function extras(){
if(t<23.6){const p=pos(1,133);const bob=Math.sin(t*4)*3;g.save();g.strokeStyle=VE;g.lineWidth=3;g.setLineDash([5,4]);g.beginPath();g.arc(p[0],p[1],14+2*Math.sin(t*6),0,PI*2);g.stroke();g.restore();host.hand(p[0]+24+bob,p[1]+8,0.9,0);}
if(t>=30.4&&t<32.0){const p19=pos(19,133),p20=pos(20,133);let x,y,al=1,u;if(t<30.9){u=eo((t-30.4)/0.5);x=lp(p19[0]+160,p19[0]+8,u);y=lp(p19[1]+10,p19[1],u);}else if(t<31.1){u=eo((t-30.9)/0.2);x=lp(p19[0]+8,p19[0]+130,u);y=lp(p19[1],p19[1]-30,u);}else if(t<31.55){u=eo((t-31.1)/0.45);x=lp(p19[0]+130,p20[0]+8,u);y=lp(p19[1]-30,p20[1],u);}else{u=eo((t-31.55)/0.4);x=lp(p20[0]+8,p20[0]+160,u);y=lp(p20[1],p20[1]-10,u);al=1-u;}g.save();g.globalAlpha=al;host.hand(x,y,0.9,0);g.restore();}
if(t>=32.6&&t<35.6){const sx=300,sy=L.y-15;const u=eo((t-32.6)/0.5);let x=sx+110*(1-u),al=u;if(t>=35.0){x=sx+110*eo((t-35.0)/0.5);al=1-eo((t-35.0)/0.5);}g.save();g.globalAlpha=al;host.hand(x,sy,0.9,0);host.text('OPPONENT',331,sy-79,18,TE,120);g.restore();}
if(t>=43.04&&t<43.6){const a=ss(43.04,43.2,t)*(1-ss(43.4,43.6,t));g.save();g.globalAlpha=a;g.fillStyle=TE;g.beginPath();g.moveTo(196,290);g.lineTo(220,276);g.lineTo(220,304);g.closePath();g.fill();g.beginPath();g.moveTo(220,290);g.lineTo(244,276);g.lineTo(244,304);g.closePath();g.fill();g.restore();}
TH.forEach(function(th){
const tg=pos(th.s,133);const sx=315+28*Math.cos(t*1.7),sy=tg[1]+32+14*Math.sin(t*2);const t0=th.t0;
if(t>=th.ti&&t<t0+0.6){let x=sx,y=sy,o=0,a=1;
if(t<th.ti+0.45){const u=eo((t-th.ti)/0.45);x=sx+110*(1-u);a=u;}
else if(t<t0-0.3){x=sx+4*Math.sin(t*5);y=sy+3*Math.sin(t*3);}
else if(t<t0){const u=ss(t0-0.3,t0,t);x=sx+34*u;y=sy+8*u;}
else{const u=(t-t0)/0.35;x=sx+34-90*eo(u);y=sy+8-26*eo(u);o=1;a=1-ss(t0+0.2,t0+0.55,t);}
if(a>0.02){g.save();g.globalAlpha=a;host.hand(x,y,0.9,o);g.restore();}}
if(t>=t0&&t<t0+th.dur){const S={x:sx+30,y:sy+6};function pt(u){return[lp(S.x,tg[0],u),lp(S.y,tg[1],u)-46*Math.sin(u*PI)];}const u=(t-t0)/th.dur;const p=pt(u);const vx=tg[0]-S.x,vy=(tg[1]-S.y)-46*PI*Math.cos(u*PI);const an=-Math.atan2(vy,-vx);g.save();g.strokeStyle='rgba(230,177,58,0.5)';g.lineWidth=3;g.beginPath();for(let k=5;k>=0;k--){const q=pt(Math.max(0,u-k*0.05));if(k===5)g.moveTo(q[0]+20,q[1]);else g.lineTo(q[0]+20,q[1]);}g.stroke();g.restore();host.dart(p[0],p[1],an,0.8);}
});
if(t>=45.3&&t<46.9){const pr=eo((t-45.3)/0.8);const a0=198*PI/180,a1=36*PI/180,R=L.r*1.14;g.save();g.globalAlpha=1-ss(46.5,46.9,t);g.strokeStyle=VE;g.lineWidth=3.5;g.setLineDash([9,7]);g.beginPath();const n=40;for(let i=0;i<=n*pr;i++){const a=lp(a0,a1,i/n);const px=L.x+R*L.tl*Math.sin(a),py=L.y-R*Math.cos(a);if(i===0)g.moveTo(px,py);else g.lineTo(px,py);}g.stroke();g.setLineDash([]);g.restore();}
}
let H,hv=false;
if(t<29.33){H='COULD YOU FINISH FROM 1?';hv=true;}else if(t<29.8)H='BUST: VISIT LOST';else if(t<36.2)H='BUST: VISIT LOST';else if(t<43.0)H='NEW VISIT: 40 LEFT';else if(t<47.9)H='REWIND: 18 INSTEAD OF 19';else if(t<48.6)H='CAN 2 WIN IT?';else if(t<51.3)H='SECTION: DOUBLE 1';else if(t<56.05){H='HYPOTHETICAL: MISS INWARD';hv=true;}else H='DOUBLE ONE FINISH';
let s=1,bA=0,sA=0,Fp=pos(1,150);
if(t<24){s=1+5*eo((t-22.2)/1.4);bA=1-ss(22.9,23.5,t);sA=ss(23.1,23.7,t);}
else if(t<29.3){sA=1;}
else if(t<30.4){s=1+5*(1-eo((t-29.3)/1.0));bA=ss(29.4,30.0,t);sA=1-ss(29.3,29.9,t);}
else if(t<47.9){bA=1;Fp=pos(1,170);}
else{Fp=pos(1,170);if(t<49.2){s=1+5*eo((t-47.9)/1.0);bA=1-ss(48.4,48.9,t);sA=ss(48.6,49.1,t);}else sA=1;}
if(t>=45.4&&t<47.9){s=1+0.13*(ss(45.6,46.3,t)-ss(47.2,47.8,t));Fp=pos(18,133);bA=1;}
function boardLayer(){g.save();g.globalAlpha=bA;g.translate(Fp[0],Fp[1]);g.scale(s,s);g.translate(-Fp[0],-Fp[1]);host.board(L.x,L.y,L.r,L.tl,hitsNow());extras();g.restore();}
function secLayer(a){
const darts=t<29.6?[{tx:150,t0:23.55,dur:0.85,out:25.55},{tx:285,t0:26.55,dur:0.75,out:29.0}]:[{tx:232,t0:52.4,dur:0.8,g:1,wipe:55.6},{tx:285,t0:56.15,dur:0.65}];
const cam=t<29.6?20*ss(23.2,24.2,t)-40*ss(25.4,26.6,t):-20*ss(48.6,49.4,t);
g.save();g.globalAlpha=a;g.beginPath();g.rect(35,225,366,255);g.clip();
g.fillStyle='#fbf3dc';g.fillRect(35,225,366,255);
g.save();g.translate(cam*0.6,0);g.fillStyle='#e3cf9c';g.fillRect(-80,SY+66,640,26);g.strokeStyle='rgba(15,79,87,0.16)';g.lineWidth=2;for(let x=-60;x<540;x+=28){g.beginPath();g.moveTo(x,240);g.lineTo(x,SY-44);g.stroke();}g.restore();
g.save();g.translate(cam,0);
const bH=66;
function band(x0,x1,f,l){g.fillStyle=f;g.fillRect(x0,SY,x1-x0,bH);g.strokeStyle=l;g.lineWidth=3;g.strokeRect(x0,SY,x1-x0,bH);}
band(-90,250,'#f0e0b2','#9c7f3a');band(250,320,'#3b9a62','#1a5a35');band(320,540,'#1e5a60','#0c3236');
for(let x=-80;x<530;x+=9){const k=(x>250&&x<320)?'#1a5a35':(x>=320?'#0c3236':'#b99a52');const o=Math.abs(x*7%11);g.strokeStyle=k;g.lineWidth=1.5;g.beginPath();g.moveTo(x,SY+8+o);g.lineTo(x+4,SY+17+o);g.stroke();}
[250,320].forEach(function(wx){g.strokeStyle='#4a5256';g.lineWidth=5;g.beginPath();g.moveTo(wx,SY-38);g.lineTo(wx,SY+6);g.stroke();g.strokeStyle='#d5dcdf';g.lineWidth=1.6;g.beginPath();g.moveTo(wx-1,SY-36);g.lineTo(wx-1,SY+4);g.stroke();});
host.text('SINGLE 1',128,SY+40,17,TE,100);host.text('D1',285,SY+43,20,CR,60);host.text('OUT',353,SY+40,16,CR,60);
host.text('SISAL',185,SY+60,13,TE,60);
g.strokeStyle=TE;g.lineWidth=2;g.beginPath();g.moveTo(250,SY-42);g.lineTo(250,SY-60);g.stroke();host.text('WIRE',228,SY-66,14,TE,60);
if(t>=49.55&&t<51.6){const p=0.5+0.5*Math.sin((t-49.55)*9);g.strokeStyle='#7fd69b';g.lineWidth=4+3*p;g.strokeRect(250,SY-6,70,bH+12);}
const ar=ss(49.5,49.8,t)*(1-ss(51.6,51.9,t));
if(ar>0.02){g.save();g.globalAlpha=ar;g.fillStyle=TE;const by=SY-96+6*Math.sin(t*8);g.beginPath();g.moveTo(285,by+26);g.lineTo(269,by);g.lineTo(301,by);g.closePath();g.fill();host.text('AIM',285,by-6,16,TE,60);g.restore();}
const ga=ss(52.8,53.2,t)*(1-ss(55.6,56.0,t));
if(ga>0.02){g.save();g.globalAlpha=ga;g.setLineDash([5,4]);box(85,SY-150,130,28,8,CR,VE,2.5);g.beginPath();g.moveTo(215,SY-136);g.lineTo(232,SY+6);g.strokeStyle=VE;g.stroke();g.setLineDash([]);host.text('MISS INWARD',150,SY-130,16,VE,120);g.restore();}
darts.forEach(function(d){
if(t<d.t0)return;
const u=(t-d.t0)/d.dur;let x,y,an=-1.15,a2=d.g?0.6:1;
if(u<1){const e=u*u;x=lp(d.tx+123,d.tx,e);y=lp(SY-257,SY+16,e);}
else{const w=t-d.t0-d.dur;x=d.tx;y=SY+16;an+=Math.sin(w*42)*0.07*Math.exp(-w*7);}
if(d.out&&t>d.out){const v=eo((t-d.out)/0.45);y-=120*v;x+=50*v;a2*=1-v;}
if(d.wipe&&t>d.wipe)a2*=1-ss(d.wipe,d.wipe+0.45,t);
if(a2<0.02)return;
g.save();g.globalAlpha=a2;
if(d.g){g.strokeStyle=VE;g.lineWidth=2.5;g.setLineDash([4,6]);g.beginPath();g.moveTo(x,y);g.lineTo(d.tx+123,SY-257);g.stroke();g.setLineDash([]);}
else if(u<1){g.strokeStyle='rgba(230,177,58,0.6)';g.lineWidth=4;g.beginPath();g.moveTo(x+40,y-88);g.lineTo(x+40+29,y-88-64);g.stroke();}
host.dart(x,y,an,0.9);g.restore();});
g.restore();

g.restore();}
function bars(){const f=1-ss(29.0,29.3,t);const a1=ss(24.29,24.48,t)*f,a2=ss(26.65,27.01,t)*f;if(a1>0.02){g.save();g.globalAlpha=a1;box(60,520,90,40,8,'#f0e0b2','#9c7f3a',3);host.text('1 POINT',105,546,17,TE,84);g.restore();}if(a2>0.02){g.save();g.globalAlpha=a2;box(160,520,180,40,8,GN,'#1a5a35',3);host.text('2 POINTS',250,546,17,CR,170);g.restore();}}
function ledger(){const pl=(t>34.6&&t<36.1)?3:0;box(35,124,80,58,10,CR,TE,3+pl);host.text('START',75,143,13,TE,74);host.text('40',75,172,28,TE,74);g.save();g.setLineDash([4,4]);for(let i=0;i<3;i++)box(124+i*66,124,58,58,10,null,'rgba(15,79,87,0.4)',2);g.restore();}
function chips(){
const trayA=ss(31.2,31.7,t)*(1-ss(35.6,36.2,t));
if(trayA>0.02){g.save();g.globalAlpha=trayA;box(70,236,260,66,10,'#eadbb0','#8a7436',3);g.restore();}
if(t<36.2){const a=1-ss(35.6,36.2,t);const f0=fall(31.82,124,124,110,240),f1=fall(31.92,190,124,180,240);chip(f0[0],f0[1],'20',K20,a);chip(f1[0],f1[1],'19',K19,a);}
if(trayA>0.02){g.save();g.globalAlpha=trayA;box(70,272,260,32,8,'#d9c58a','#8a7436',3);host.text('LOST',200,296,20,VE,120);g.restore();}
if(t>=43.7){const u=eo((t-43.7)/0.25);chip(124,124-18*(1-u),'20',K20,u);}
if(t>=44.5&&t<45.6){const u=eo((t-44.5)/0.2);let y=124-18*(1-u),a=u;if(t>=45.1){const v=eo((t-45.1)/0.45);y=124-40*v;a=1-v;}chip(190,y,'19',K19,a);}
if(t>=46.6){const u=eo((t-46.6)/0.25);chip(190,124-18*(1-u),'18',K18,u);}
if(t>=56.85){const u=eo((t-56.85)/0.25);chip(256,124-18*(1-u),'D1',KD,u);}
}
function tile(){
const vals=[1,0,1,-1,1,40,20,1,20,2,1,2,0];
const tm=[24.45,25.15,27.35,29.0,29.32,43.7,44.5,45.2,46.6,53.25,56.05,56.85];
let shown=vals[0],sy=1;
for(let i=0;i<tm.length;i++){const u=(t-tm[i])/0.3;if(u>=1){shown=vals[i+1];}else{if(u>0){shown=u<0.5?vals[i]:vals[i+1];sy=Math.max(0.08,Math.abs(Math.cos(u*PI)));}break;}}
const col=shown===0?GN:(shown<0?VE:TE);
g.save();g.translate(364,153);g.scale(1,sy);box(-36,-29,72,58,10,CR,shown===0?GN:TE,3.5);g.restore();
if(sy>0.55)host.text(String(shown),364,164,shown>9?30:34,col,66);

}
function drawS(){
if(bA>0.01)boardLayer();
if(sA>0.01){secLayer(sA);bars();}
heading(H,hv);if(t<29.33){host.text('IMAGINE 1 LEFT',151,161,24,VE,205);tile()}else{ledger();chips();tile()}
const s1=ss(24.55,24.7,t)*(1-ss(25.4,25.6,t));if(s1>0.02)stamp('NO DOUBLE',218,205,s1);
const s2=ss(27.4,27.55,t)*(1-ss(28.8,29.0,t));if(s2>0.02)stamp('OVER: BUST',218,205,s2);
const pa=ss(53.3,53.5,t)*(1-ss(55.4,55.7,t));if(pa>0.02)palm(365,240,0.8,pa);
}
function pulse(p){return ss(p,p+0.15,t)*(1-ss(p+0.5,p+0.9,t));}
function seg(x,y,w,h,k,lab,t0,t1,lift){const p=eo((t-t0)/(t1-t0));const ww=w*p;if(ww<2)return;box(x,y-lift,ww,h,6,k.f,k.l,3+lift*0.3);if(ww>=w-1&&w>60)host.text(lab,x+w/2,y-lift+h/2+9,26,k.t,w-8);}
function drawR(){
heading('TWO ROUTES FROM 40',false);
const it=[['20',K20,58.2,62.9],['18',K18,59.2,63.7],['D1 = 2',KD,60.3,64.6],['= 40',null,61.3,65.3]];
for(let i=0;i<4;i++){const u=eo((t-it[i][2])/0.28);if(u<=0.01)continue;const pu2=pulse(it[i][3]);const k=it[i][1];g.save();g.globalAlpha=u;g.translate(77+i*94,164);const sc=(0.7+0.3*u)*(1+0.08*pu2);g.scale(sc,sc);box(-42,-40,84,80,12,k?k.f:CR,k?k.l:TE,3.5+2*pu2);host.text(it[i][0],0,i===2?9:13,i===2?24:36,k?k.t:TE,76);g.restore();}
g.save();g.translate(-6*ss(58,61.7,t),0);
g.strokeStyle=TE;g.lineWidth=2;g.beginPath();g.moveTo(40,262);g.lineTo(400,262);g.stroke();
for(let v=0;v<=40;v+=10){const x=40+v*9;g.beginPath();g.moveTo(x,262);g.lineTo(x,272);g.stroke();host.text(String(v),x,256,13,TE,34);}
host.text('POINTS',218,238,13,TE,100);
const aA=ss(61.8,62.1,t);
if(aA>0.02){g.save();g.globalAlpha=aA;host.text('BUST: 20 + 19 = 39',218,302,17,TE,200);g.restore();}
seg(40,312,180,58,K20,'20',62.0,62.5,0);
seg(220,312,171,58,K19,'19',62.6,63.2,0);
const lA=ss(63.3,63.5,t);
if(lA>0.02){g.save();g.globalAlpha=lA;box(391,312,9,58,3,CR,VE,3);g.strokeStyle=VE;g.lineWidth=5;g.beginPath();g.moveTo(401,304);g.lineTo(401,378);g.stroke();host.text('1',396,392,15,VE,20);palm(372,306,0.55,1);g.restore();}
const rA=ss(63.6,63.9,t);
if(rA>0.02){g.save();g.globalAlpha=rA;host.text('1 LEFT • TURN LOST',218,416,17,VE,330);g.restore();}
const aB=ss(58.0,58.3,t);
if(aB>0.02){g.save();g.globalAlpha=aB;g.restore();}
seg(40,446,180,58,K20,'20',58.2,58.8,5*pulse(62.9));
seg(220,446,162,58,K18,'18',59.2,59.9,5*pulse(63.7));
seg(382,446,18,58,KD,'',60.3,60.7,5*pulse(64.6));
const wB=ss(60.2,60.5,t);
if(wB>0.02){g.save();g.globalAlpha=wB;g.strokeStyle='#4a5256';g.lineWidth=4;[382,400].forEach(function(wx){g.beginPath();g.moveTo(wx,438);g.lineTo(wx,512);g.stroke();});g.restore();}
const dB=ss(60.7,61.0,t);
if(dB>0.02){g.save();g.globalAlpha=dB;host.text('D1',391,526,14,'#1a5a35',30);g.restore();}
const rB=ss(61.4,61.7,t);
if(rB>0.02){g.save();g.globalAlpha=rB;host.text('ZERO • DOUBLE FINISH',218,554,17,'#1a5a35',340);g.restore();}
g.restore();
}
const pu=eo((t-57.2)/0.9);
if(pu<1){g.save();g.globalAlpha=1-ss(0,0.6,pu);g.translate(0,-50*pu);drawS();g.restore();}
if(pu>0){g.save();g.globalAlpha=ss(0.35,1,pu);g.translate(0,50*(1-pu));drawR();g.restore();}
if(t>=36.40&&t<39.43){host.text('Follow for more',218,236,34,TE,365);host.text('darts rules in motion',218,276,28,TE,365);}
return true;
}
