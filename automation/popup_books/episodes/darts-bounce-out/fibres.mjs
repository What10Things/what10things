const PE='#14334a',OR='#f08a24',GO='#c8a04a',IV='#f7f6ee',ST='#d5dde2',WX=270,BY=150,CY=138,RR=24,F=[246,150],T=[267,116];
const R=n=>{const s=Math.sin(n*12.9898)*43758.5453;return s-Math.floor(s)};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>(x=cl(x))*x*(3-2*x);
function cut(g,f,x,y,w){g.save();g.beginPath();f();g.fillStyle=PE;g.fill();g.clip();g.strokeStyle='rgba(247,246,238,.4)';g.lineWidth=1;g.beginPath();for(let k=-w;k<w;k+=5){g.moveTo(x+k-w,y+w);g.lineTo(x+k+w,y-w)}g.stroke();g.restore();g.beginPath();f();g.strokeStyle=PE;g.lineWidth=2;g.stroke()}
function wire(g,k,ya,hl,j){const ox=ya*36,oy=-14;g.save();g.translate(j,0);g.fillStyle='rgba(20,51,74,.3)';g.strokeStyle='rgba(20,51,74,.3)';g.lineWidth=1;
if(k=='blade'){const pb=(x,y)=>()=>{g.moveTo(F[0]+x,F[1]+y);g.lineTo(T[0]+x,T[1]+y);g.lineTo(T[0]+5+x,T[1]+y);g.lineTo(F[0]+30+x,F[1]+y)};g.beginPath();pb(ox,oy)();g.fill();g.beginPath();g.moveTo(T[0],T[1]);g.lineTo(T[0]+ox,T[1]+oy);g.moveTo(F[0],F[1]);g.lineTo(F[0]+ox,F[1]+oy);g.stroke();cut(g,pb(0,0),267,130,40);g.strokeStyle='rgba(255,255,255,'+hl+')';g.lineWidth=2.5;g.beginPath();g.moveTo(F[0]+3,F[1]-5);g.lineTo(T[0]-1,T[1]+3);g.stroke()}
else{g.beginPath();g.arc(WX+ox,CY+oy,RR,0,7);g.fill();const b=Math.atan2(oy,ox)+1.5708,c=Math.cos(b)*RR,s=Math.sin(b)*RR;g.beginPath();g.moveTo(WX+c,CY+s);g.lineTo(WX+c+ox,CY+s+oy);g.lineTo(WX-c+ox,CY-s+oy);g.lineTo(WX-c,CY-s);g.fill();cut(g,()=>g.arc(WX,CY,RR,0,7),WX,CY,RR);g.strokeStyle='rgba(255,255,255,'+hl+')';g.lineWidth=3;g.beginPath();g.arc(WX,CY,RR-5,3.5,4.6);g.stroke()}
g.restore()}
function dart(g,x,y,a,hl,burr){g.save();g.translate(x,y);g.rotate(a);g.fillStyle=ST;g.beginPath();g.moveTo(0,0);g.lineTo(-34,-4.5);g.lineTo(-34,4.5);g.closePath();g.fill();g.strokeStyle=PE;g.lineWidth=1;g.stroke();
if(burr){g.beginPath();g.moveTo(-14,2.5);g.lineTo(-5,7.5);g.lineTo(-20,4);g.fill()}
g.fillStyle=PE;g.fillRect(-120,-9,86,18);g.strokeStyle='rgba(247,246,238,.3)';g.lineWidth=1;g.beginPath();for(let k=-112;k<-38;k+=7){g.moveTo(k,-9);g.lineTo(k+4,9)}g.stroke();
g.fillStyle=ST;g.fillRect(-120,-7,86,2.2);g.fillRect(-150,-2,32,4);g.fillStyle=OR;g.strokeStyle=PE;g.lineWidth=1.5;
for(const s of[-1,1]){g.beginPath();g.moveTo(-142,0);g.lineTo(-194,s*26);g.lineTo(-200,s*4);g.lineTo(-170,0);g.fill();g.stroke()}
g.fillStyle='#fff';g.globalAlpha=hl;g.beginPath();g.arc(-6,-1.5,2,0,7);g.fill();g.restore()}
function bed(g,t,L,h,pn,w){const cam=Math.sin(t*.6)*12*(L-1);g.strokeStyle=GO;g.globalAlpha=[.5,.9,.6][L];g.lineWidth=[1,1.9,1.3][L];g.beginPath();
for(let n=L;n<54;n+=3){if(w&&n%2==0)continue;const xi=100+n*6+R(n)*5+cam,top=BY+(w?8:1)+R(n+3)*(w?13:3);
for(let y=top;y<=h;y+=14){const dx=xi-pn.x,s=pn.a>0?pn.a*30*Math.tanh(dx/9)*Math.exp(-dx*dx/1400)*(y<pn.y?1:Math.exp(-(((y-pn.y)/26)**2))):0;const x=xi+Math.sin(y*.05+n)*2+s;y==top?g.moveTo(x,y):g.lineTo(x,y)}}
g.stroke();g.globalAlpha=1}
function side(g,t,q,o){const bl=o.kind=='blade',en=o.kind=='enter',d=o.d||[.77,.64],h=o.h||232,a0=Math.atan2(d[1],d[0]);let P,tx,ty,a=a0,am=0,j=0;
if(bl)P=[F[0]+.3*(T[0]-F[0]),F[1]+.3*(T[1]-F[1])];else if(en)P=[WX-40,BY];else P=[WX+RR*Math.cos(-2.2),CY+RR*Math.sin(-2.2)];
const ap=cl(q/.4),L=170*(1-ap*(2-ap));tx=P[0]-d[0]*L;ty=P[1]-d[1]*L;
if(q>=.4){const u=(q-.4)/.6;tx=P[0];ty=P[1];
if(en){const dp=sm((q-.4)/.2)*44,dd=o.drop?cl((q-.8)/.2):0;a=a0+(1.2-a0)*sm(dp/30)+dd*1.3;tx+=dp*.22-dd*30;ty+=dp-dd*28-dd*85;am=cl(dp/30)*(1-sm(dd*3))*(o.worn?.5:1)}
else if(bl){const s=sm(u/.4),dp=sm((u-.4)/.5)*38;tx+=(F[0]-P[0])*s-dp*.1;ty+=(F[1]-P[1])*s+dp;a=a0+(1.35-a0)*sm(u*1.6);am=cl(dp/26)}
else{const n=[(P[0]-WX)/RR,(P[1]-CY)/RR],dn=d[0]*n[0]+d[1]*n[1],vx=d[0]-2*dn*n[0],vy=d[1]-2*dn*n[1];tx+=vx*u*240;ty+=vy*u*240+22*u*u;a=a0+.5*sm(u);j=Math.sin(u*60)*3*Math.exp(-u*14)}}
g.fillStyle='rgba(200,160,74,.2)';g.fillRect(60,BY+4,360,h-BY);
for(let l=0;l<3;l++)bed(g,t,l,h,{x:tx,y:ty,a:am},o.worn);
const pk=Math.exp(-(((q-.4)*8)**2));wire(g,en?'round':o.kind,o.yaw||0,.4+.6*pk,j);dart(g,tx,ty,a,.5+.5*pk,o.burr);
if(q>.4&&q<.56&&!en){g.strokeStyle=OR;g.lineWidth=2;g.beginPath();g.arc(P[0],P[1],6+(q-.4)*150,0,7);g.stroke()}}
function rays(g,t,k,q){const pr=sm(q);g.fillStyle='rgba(200,160,74,.2)';g.fillRect(60,BY+4,360,80);for(let l=0;l<3;l++)bed(g,t,l,230,{x:0,y:0,a:0},0);wire(g,k,Math.sin(t)*.5,.7,0);
const bl=k=='blade',xa=bl?F[0]:WX-RR,xb=bl?T[0]+5:WX+RR;
for(let x=WX-130;x<=WX+130;x+=12){let y=BY+50;if(bl){if(x>=F[0]&&x<=T[0])y=F[1]+(T[1]-F[1])*(x-F[0])/(T[0]-F[0]);else if(x>T[0]&&x<=T[0]+5)y=T[1]}else if(Math.abs(x-WX)<RR)y=CY-Math.sqrt(RR*RR-(x-WX)**2);
const s=y<BY,y1=10+(y-10)*pr;g.strokeStyle=s?OR:PE;g.lineWidth=1.5;g.setLineDash([5,5]);g.beginPath();g.moveTo(x,10);g.lineTo(x,y1);g.stroke();g.setLineDash([]);g.fillStyle=s?OR:ST;g.beginPath();g.arc(x,y1,3,0,7);g.fill()}
g.strokeStyle=OR;g.lineWidth=4;g.globalAlpha=pr;g.beginPath();g.moveTo(xa,BY+18);g.lineTo(xb,BY+18);g.stroke();g.globalAlpha=1}
export function paint(g,t,i,p){const k=i-10,cm=Math.sin(t*.6)*18,e=sm(p),ys=Math.sin(t*.9);
g.fillStyle=IV;g.fillRect(0,0,480,854);g.strokeStyle='rgba(20,51,74,.07)';g.lineWidth=1;g.beginPath();
for(let x=-40;x<520;x+=40){g.moveTo(x+cm*.3,100);g.lineTo(x+cm*.3,600)}for(let y=100;y<=600;y+=40){g.moveTo(0,y+cm*.2);g.lineTo(480,y+cm*.2)}g.stroke();
g.save();g.beginPath();g.rect(0,105,480,490);g.clip();
const box=(y,h,f)=>{g.save();g.beginPath();g.rect(0,y,480,h);g.clip();g.translate(0,y);f();g.restore()};
const full=(z,fx,fy,f)=>{g.save();g.translate(240,350);g.rotate(Math.sin(t*.5)*.03);g.scale(z,z);g.translate(-fx,-fy);f();g.restore()};
const sd=(q,o)=>()=>side(g,t,q,o);
if(i===20||(i===21&&p<.46))overhead(g,t,i===20?.32*p:.32+.68*p/.46);else if(k==0){box(105,230,sd(.4+.6*p,{kind:'round',h:230,yaw:ys}));box(365,230,sd(.6+.4*p,{kind:'enter',drop:1,h:230}))}
else if(k==1){if(p<.46)full(1.25,240,138,sd(.34+.66*p/.46,{kind:'enter',drop:1,h:310}));else full(1.35+.34*e,262,112,sd(.12+.62*(p-.46)/.54,{kind:'round',h:300,yaw:ys}));}
else if(k<4){const z=k==2?1.7+1.1*e:2.8+2.45*e;full(z,233,151+15*e,sd(k==2?.12+.16*p:.28+.38*p,{kind:'enter',h:330,yaw:.4+ys*.3}))}
else if(k<6){const q=k==4?.5*p:.5+.5*p;box(105,230,()=>rays(g,t,'round',q));box(365,230,()=>rays(g,t,'blade',q))}
else if(k<8){const m=(k-6+p)/2,q=.12+.85*sm((m-.28)/.72);g.translate((.5-m)*50,0);box(105,230,()=>{side(g,t,q,{kind:'round',h:230,yaw:ys});g.strokeStyle=PE;g.lineWidth=8;g.beginPath();g.moveTo(235,198);g.lineTo(235,110);g.quadraticCurveTo(270,82,305,110);g.lineTo(305,198);g.stroke()});box(365,230,sd(q,{kind:'blade',h:230,yaw:ys}))}
else if(k==8)full(2.4,252,125,sd(.2+.5*p,{kind:'round',h:300,burr:1,yaw:ys}));
else if(k==9){const a=sm((p-.4)/.2);if(a<1){g.globalAlpha=1-a;full(1.6,262,125,sd(.25+.6*p,{kind:'blade',h:300,yaw:ys}))}
if(a>0){g.globalAlpha=a;const q=.2+.8*cl((p-.4)/.6);box(105,230,sd(q,{kind:'blade',d:[.5,.87],h:230}));box(365,230,sd(q,{kind:'blade',d:[.92,.38],h:230}))}g.globalAlpha=1}
else{const q=.22+.78*cl((p-.46)/.54);box(105,230,sd(q,{kind:'enter',h:230}));box(365,230,sd(q,{kind:'enter',worn:1,drop:1,h:230}))}
g.restore()}
export function overhead(g,t,p,clean=false){
 g.save();g.beginPath();g.rect(0,105,480,490);g.clip()
 g.translate(240,352);g.rotate(-.2+p*.44);g.scale(1+p*.75,.81+.55*p)
 g.strokeStyle=PE;g.lineWidth=3
 for(let i=0;i<20;i++){
  let a=i*Math.PI/10,b=a+Math.PI/10
  for(const [r,R,c] of [[0,110,i%2?'#f4e3bd':'#173648'],[110,125,i%2?'#347962':'#d75330'],[125,180,i%2?'#f4e3bd':'#173648'],[180,195,i%2?'#347962':'#d75330']]){
  g.fillStyle=c;g.beginPath();g.arc(0,0,R,a,b);g.arc(0,0,r,b,a,true);g.closePath();g.fill();g.strokeStyle='#b1c3c8';g.lineWidth=1.8;g.stroke()}
 }
 for(const [r,c] of [[23,'#347962'],[11,'#d75330']]){g.fillStyle=c;g.beginPath();g.arc(0,0,r,0,7);g.fill();g.stroke()}
 if(!clean)for(let j=0;j<40;j++){let x=R(j)*22-11,y=-112+R(99+j)*19-10;g.fillStyle='rgba(215,184,134,'+sm(2*p-j/40)+')';g.beginPath();g.arc(x,y,2.5,0,7);g.fill()}
 if(!clean)for(let j=0;j<3;j++){let q=sm((p-j*.22)*4);if(q>0){g.save();g.translate(j*14-12,-109+j*2-130*(1-q));g.scale(1.35-.68*q,1.35-.85*q);dart(g,0,0,1.2+j*.25,.6,0);g.restore()}}
 g.restore()
}
