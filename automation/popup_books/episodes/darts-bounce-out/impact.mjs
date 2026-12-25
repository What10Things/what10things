const C={pe:'#14334a',or:'#e8742a',st:'#c4d0d8'},K=Math,E=x=>x<0?0:x>1?1:x*x*(3-2*x),L=(a,b,x)=>a+(b-a)*x;
const H=(g,x0,y0,x1,y1,s)=>{g.beginPath();for(let k=x0-(y1-y0);k<x1;k+=s){g.moveTo(k,y1);g.lineTo(k+y1-y0,y0)}g.stroke()};
function S(g,pa,x,y,w,h){g.save();pa();g.fillStyle='#b8c6d0';g.fill();g.clip();g.strokeStyle='rgba(20,51,74,.6)';g.lineWidth=1;H(g,x,y,x+w,y+h,5);g.restore();pa();g.strokeStyle=C.pe;g.lineWidth=2.5;g.stroke()}
function wr(g,x,y){S(g,()=>{g.beginPath();g.arc(x,y,38,0,7)},x-38,y-38,76,76);g.strokeStyle='#fff';g.lineWidth=4;g.lineCap='round';g.beginPath();g.arc(x,y,30,3.5,4.6);g.stroke()}
function wd(g,x,y){
S(g,()=>{g.beginPath();g.moveTo(x-14,y+104);g.lineTo(x-14,y+50);g.lineTo(x-2,y+12);g.lineTo(x+2,y+12);g.lineTo(x+14,y+50);g.lineTo(x+14,y+104);g.closePath()},x-14,y+12,28,92)
g.strokeStyle='#fff';g.lineWidth=3;g.beginPath();g.moveTo(x+3,y+24);g.lineTo(x+10,y+49);g.lineTo(x+10,y+98);g.stroke()}
function fib(g,y0,tx,ty,sx){g.fillStyle='#e6d9a8';g.fillRect(-100,y0,700,200);const cs=['#a98a3a','#c9a04a','#e0bf6a'];for(let l=0;l<3;l++){const off=sx*(.5+.3*l);g.save();g.translate(off,0);g.strokeStyle=cs[l];g.lineWidth=1.4+l*.4;g.beginPath();for(let x=-160;x<640;x+=5+l*2){const h=K.abs(K.sin(x*12.9+l*7.1)*437.5)%1;g.moveTo(x,y0);for(let j=1;j<=6;j++){const yy=y0+j*24;let xx=x+K.sin(j*.9+h*6)*1.5*j,sh=0;if(ty>y0+2){const d=xx+off-tx;if(K.abs(d)<30&&yy<ty+10)sh=(d<0?-1:1)*(30-K.abs(d))*.5*E((ty-y0)/25)*(1-j/9)}g.lineTo(xx+sh,yy)}}g.stroke();g.restore()}g.strokeStyle=C.pe;g.lineWidth=2;g.beginPath();g.moveTo(-100,y0);g.lineTo(600,y0);g.stroke()}
function dart(g,x,y,a,f){g.save();g.translate(x,y);g.rotate(a);g.fillStyle=C.st;g.strokeStyle=C.pe;g.lineWidth=1;g.beginPath();g.moveTo(0,0);g.lineTo(-34,-3.5);g.lineTo(-34,3.5);g.closePath();g.fill();g.stroke();g.strokeStyle='#fff';g.lineWidth=1.6;g.beginPath();g.moveTo(-30,-1.4);g.lineTo(-4,-.4);g.stroke();g.fillStyle=C.pe;g.fillRect(-112,-8,78,16);g.strokeStyle='rgba(196,208,216,.55)';g.lineWidth=1;g.beginPath();for(let k=-44;k>-108;k-=8){g.moveTo(k,-8);g.lineTo(k,8)}g.stroke();g.strokeStyle='rgba(255,255,255,.75)';g.lineWidth=2;g.beginPath();g.moveTo(-108,-5);g.lineTo(-38,-5);g.stroke();g.translate(-112,0);g.rotate(f);g.fillStyle='#2b5675';g.fillRect(-44,-3,44,6);g.fillStyle=C.or;g.strokeStyle=C.pe;g.lineWidth=1.2;for(const m of[-1,1]){g.beginPath();g.moveTo(-24,m*3);g.lineTo(-80,m*24);g.lineTo(-80,m*4);g.lineTo(-58,0);g.closePath();g.fill();g.stroke()}g.restore()}
export function paint(g,t,i,p){g.fillStyle='#f7f6ee';g.fillRect(0,0,480,854);g.save();g.beginPath();g.rect(0,105,480,490);g.clip('evenodd');
let z=1,cx=240,cy=400,sx=0,sh=0,wires=[],wedges=[],d=null,al=1,sp=0,spx=0,spy=0,tx=-999,ty=0,ring=0;
if(i==5){
wires=[240];cx=240;cy=360;z=1+.42*E(p/.37)-.36*E((p-.5)/.5);sx=-28*p;
let hit=E(p/.33),b=E((p-.4)/.45);
d=[240+102*b*b,302+52*hit-118*b,K.PI/2-.88*b,.09*K.sin(b*18)*(1-b)]
sp=1-E((p-.33)/.09);if(p<.33)sp=0;spx=240;spy=354
}else{
let u=i==6?E(p):1,xx=240+(1-u)*420;
if(i==6)wires=[240-u*420];
wedges=[[xx,380]];cx=240;cy=400;sx=-12*(i+p);z=i==6?1+.45*u:i==7?1.45+.44*K.sin(p*3.14):i==8?1.45-.36*E(p):1.09+.53*E(p);
let slide=(q)=>{let a=E(q/.32),b=E((q-.32)/.36),c=E((q-.68)/.32);let y=275+129*a+26*b+29*c,x=xx+5.79+8.21*b+12*c;
return [x,y,K.PI/2+.09*(1-c),.12*K.sin(b*8)*(1-b)]}
if(i==6)d=slide(0)
if(i==7){
 if(p<.67){d=slide(p/.62);al=1-E((p-.61)/.06)}
 else{let q=(p-.67)/.33,b=E((q-.48)/.52);al=E(q/.16);d=[240-92*b,298+94*E(q/.48)-152*b,K.PI/2+.8*b,0];sp=q<.48?0:1-E((q-.48)/.17);spx=240;spy=392}
}
if(i>=8)d=slide(i==8?.3*p:.30+.7*E(p/.78))
if(d){tx=d[0];ty=d[1]}
}
g.translate(cx,cy-24);g.scale(z,z);g.transform(1,0,sh,1,0,0);g.translate(-cx,-cy);
g.strokeStyle='rgba(20,51,74,.08)';g.lineWidth=1;g.beginPath();for(let k=-300;k<800;k+=40){g.moveTo(k+sx*.3,60);g.lineTo(k+sx*.3,640)}for(let k=100;k<640;k+=40){g.moveTo(-300,k);g.lineTo(800,k)}g.stroke();
fib(g,430,tx,ty,sx);wires.forEach(x=>wr(g,x,392));wedges.forEach(o=>wd(g,o[0],o[1]));
if(ring){g.strokeStyle='rgba(20,51,74,.25)';g.lineWidth=1.5;g.beginPath();g.arc(70,170,20,0,7);g.stroke()}
if(d){g.globalAlpha=K.max(0,K.min(1,al));dart(g,d[0],d[1],d[2],d[3]);g.globalAlpha=1}
if(sp>0){g.strokeStyle='#fff';g.lineWidth=2;g.lineCap='round';g.beginPath();for(let k=0;k<8;k++){const an=k*.785+.2,r0=4,r1=6+16*sp*(.6+.4*K.sin(t*40+k));g.moveTo(spx+K.cos(an)*r0,spy+K.sin(an)*r0);g.lineTo(spx+K.cos(an)*r1,spy+K.sin(an)*r1)}g.stroke()}
g.restore()}
export {dart,wd,fib}
