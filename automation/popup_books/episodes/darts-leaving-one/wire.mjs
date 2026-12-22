function ss(a,b,x){var v=(x-a)/(b-a);v=v<0?0:(v>1?1:v);return v*v*(3-2*v);}
function ln(a,b,x){var v=(x-a)/(b-a);return v<0?0:(v>1?1:v);}
function pl(g,p,f,s,w){g.beginPath();g.moveTo(p[0],p[1]);for(var i=2;i<p.length;i+=2){g.lineTo(p[i],p[i+1]);}g.closePath();if(f){g.fillStyle=f;g.fill();}if(s){g.lineWidth=w||2;g.strokeStyle=s;g.lineJoin='round';g.stroke();}}
function pill(g,txt,x,y,fill,line,ink,a){if(a<=0.01){return;}g.save();g.globalAlpha=a;g.font='bold 25px sans-serif';var w=g.measureText(txt).width+24;g.beginPath();g.moveTo(x-w/2,y-15);g.lineTo(x+w/2,y-15);g.lineTo(x+w/2,y+15);g.lineTo(x-w/2,y+15);g.closePath();g.fillStyle=fill;g.fill();g.lineWidth=2.5;g.lineJoin='round';g.strokeStyle=line;g.stroke();g.fillStyle=ink;g.textAlign='center';g.textBaseline='middle';g.fillText(txt,x,y+1);g.restore();}
function lead(g,x1,y1,x2,y2,c,a){if(a<=0.01){return;}g.save();g.globalAlpha=a;g.strokeStyle=c;g.lineWidth=2.5;g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.stroke();g.restore();}
// Editorial timing on the recorded dialogue. Compare single first, finish on double.
function dartState(t){
 const x=108+112*ss(70.63,71.4,t);
 const h=150-195*ss(67.32,68.28,t)+128*ss(69.93,70.6,t)-128*ss(71.45,72.05,t);
 return {x,h}
}
export function wire(g,t){
var yS=360;var d=dartState(t);
var k=ss(66.72,67.9,t);
var z=1+0.06*ss(68.0,70.40,t)-0.02*ss(72,75.42,t);
var cx=220+(d.x-220)*0.4;var cy=250+100*k;
var yT=yS-(1-k)*210;var sh=(1-k)*k*80;var hh=190*k;
var sx=function(x){return 240+(x-cx)*z;};var sy=function(y){return 330+(y-cy)*z;};
g.save();
g.fillStyle='#f7efdc';g.fillRect(0,0,480,853.34);
g.translate(240,330);g.scale(z,z);g.translate(-cx,-cy);
if(k>0.02){g.fillStyle='#e6d6ad';g.fillRect(-300,yS+hh,1100,900);g.fillStyle='#cdb98a';g.fillRect(-300,yS+hh,1100,6);}
if(k<0.995){
pl(g,[-300+sh,yT,140+sh,yT,140,yS,-300,yS],'#f6e9c6','#a8905c',2.5);
pl(g,[140+sh,yT,300+sh,yT,300,yS,140,yS],'#7fcf95','#2d7a49',2.5);
pl(g,[300+sh,yT,800+sh,yT,800,yS,300,yS],'#dcc592','#8e7544',2.5);
g.strokeStyle='rgba(150,115,60,0.55)';g.lineWidth=1.4;g.beginPath();
for(var gy=0;gy<10;gy++){var fy0=yS-(1-k)*210*(gy+0.5)/10;var fsh=sh*(gy+0.5)/10;for(var gx=-50;gx<460;gx+=15){var px=gx+(gy%2)*7+fsh;g.moveTo(px,fy0);g.lineTo(px+4,fy0-7*(1-k)-1);}}
g.stroke();
var ws=[140,300];for(var wi=0;wi<2;wi++){var xw=ws[wi];pl(g,[xw-2.5+sh,yT,xw+2.5+sh,yT,xw+2.5,yS,xw-2.5,yS],'#33363d','#15161a',1.5);}
}
if(k<0.9){var sc0=1/(1+Math.max(d.h,0)/260);g.save();g.globalAlpha=1-k;g.beginPath();g.ellipse(d.x+sh*0.5+0.12*Math.max(d.h,0)*(1-k)+6,yS-(1-k)*105+0.08*Math.max(d.h,0)*(1-k)+8,24*sc0,(24-14*k)*sc0,0,0,6.2832);g.fillStyle='#2d7a49';g.fill();g.restore();}
if(k>0.02){
g.fillStyle='#f1e2bb';g.fillRect(-300,yS,440,hh);
g.fillStyle='#8fd0a0';g.fillRect(140,yS,160,hh);
g.fillStyle='#d9c28f';g.fillRect(300,yS,500,hh);
if(hh>30){g.fillStyle='#e0cd9f';g.fillRect(-300,yS+hh-14,440,14);g.fillStyle='#6fb784';g.fillRect(140,yS+hh-14,160,14);g.fillStyle='#c4aa73';g.fillRect(300,yS+hh-14,500,14);}
g.lineWidth=2.5;g.strokeStyle='#a8905c';g.strokeRect(-300,yS,440,hh);g.strokeStyle='#2d7a49';g.strokeRect(140,yS,160,hh);g.strokeStyle='#8e7544';g.strokeRect(300,yS,500,hh);
var dep=Math.max(0,-d.h);var cc=dep/45;
g.lineWidth=1.8;g.strokeStyle='#b88f52';g.beginPath();
for(var fx=-54;fx<460;fx+=9){var wob=Math.sin(fx*0.7)*1.5;g.moveTo(fx+wob,yS);for(var fy=12;fy<=hh+0.1;fy+=12){var dx0=fx-d.x;var infl=Math.exp(-dx0*dx0/900)*Math.max(0,1-fy/(dep+44));var push=dx0/(Math.abs(dx0)+10)*20*cc*infl;g.lineTo(fx+wob+Math.sin(fy*0.09+fx)*1.5+push,yS+fy);}}
g.stroke();
if(cc>0.05){g.save();g.globalAlpha=Math.min(1,cc*1.2);g.strokeStyle='#7d5c26';g.lineWidth=2.5;g.beginPath();for(var j=0;j<5;j++){g.moveTo(d.x-22+j*3,yS+dep+8+j*5);g.lineTo(d.x+22-j*3,yS+dep+8+j*5);}g.stroke();g.restore();}
var wx=[140,300];for(var wj=0;wj<2;wj++){var xw2=wx[wj];g.fillStyle='#33363d';g.fillRect(xw2-3,yS-34*k,6,104*k);g.fillStyle='#555a64';g.fillRect(xw2-3,yS-34*k,2,104*k);g.lineWidth=1.8;g.strokeStyle='#15161a';g.strokeRect(xw2-3,yS-34*k,6,104*k);}
}
var tipX=d.x+sh*0.5;var tipY=yS-d.h*k-(1-k)*105;
if(k<0.6){var sc=(1/(1+Math.max(d.h,0)/260))*(1-k*0.8);for(var i=0;i<4;i++){g.save();g.translate(tipX,tipY);g.rotate(i*Math.PI/2+Math.PI/4);pl(g,[0,0,7*sc,-14*sc,0,-44*sc,-7*sc,-14*sc],i%2?'#c48d12':'#e7b22e','#8a5a00',2.5);g.restore();}
g.beginPath();g.arc(tipX,tipY,9*sc,0,6.2832);g.fillStyle='#e7b22e';g.fill();g.lineWidth=2.5;g.strokeStyle='#8a5a00';g.stroke();
g.beginPath();g.arc(tipX,tipY,3.5*sc,0,6.2832);g.fillStyle='#aeb4ba';g.fill();g.strokeStyle='#5c6269';g.lineWidth=1.5;g.stroke();}
if(k>0.25){g.save();g.translate(tipX,tipY);g.scale(1,k);
pl(g,[0,0,4,-24,-4,-24],'#aeb4ba','#5c6269',2.5);
pl(g,[-6,-24,6,-24,6,-70,-6,-70],'#e7b22e','#8a5a00',2.5);
pl(g,[1,-24,6,-24,6,-70,1,-70],'#c48d12','#8a5a00',2);
g.strokeStyle='#8a5a00';g.lineWidth=1.8;for(var r=0;r<3;r++){g.beginPath();g.moveTo(-6,-34-r*11);g.lineTo(6,-34-r*11);g.stroke();}
pl(g,[-3,-70,3,-70,3,-92,-3,-92],'#7a828c','#444a52',2);
pl(g,[-3,-90,3,-90,26,-132,0,-150,-24,-132],'#e7b22e','#8a5a00',2.5);
pl(g,[0,-92,3,-90,26,-132,0,-150],'#c48d12','#8a5a00',2);
g.restore();}
g.restore();
var a2=ss(70.34,70.49,t);
lead(g,sx(62)+24,sy(yS+206)-14,sx(140),sy(yS+74),'#33363d',a2);
pill(g,'WIRE',sx(62),sy(yS+206),'#d9dadd','#15161a','#15161a',a2);
var a4=ss(71.94,72.05,t);
pill(g,'DOUBLE 1 = 2',240,115,'#bfe8c9','#2d7a49','#14442a',a4);
var a5=ss(68.26,68.4,t)*(1-ss(69.9,70.15,t));
pill(g,'SINGLE 1 = 1',240,115,'#f6e9c6','#8a6a38','#4a3a1a',a5);
return true;
}
