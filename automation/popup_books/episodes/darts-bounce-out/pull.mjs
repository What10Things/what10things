const C="#14334a",O="#f08a24",G="#c9a24b",TAU=Math.PI*2,D=Math.PI/180;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>(x=cl(x))*x*(3-2*x),mx=(a,b,k)=>a+(b-a)*k;
const P0=[135.1,388.7],V=[-.9,-.43],L=[282,449],CW=[316.7,372],B0=[304.5,418];
function tip(n,p){
 if(n==0){const q=.3+.69*p;
  if(q<.3){const e=Math.pow(q/.3,1.4);return[P0[0]-.105*400*(1-e),P0[1]-.995*400*(1-e),84,0]}
  const r=(q-.3)/.7,r2=cl((r-.08)/.92),e=1-(1-r2)*(1-r2);
  return[P0[0]+V[0]*260*e,P0[1]+V[1]*260*e+120*r2*r2,84+75*sm(r2*1.5)+2.5*Math.sin(r*60)*(1-r2),cl(1-r/.25)]}
 if(n==1){
  if(p<.35){const e=Math.pow(p/.35,1.3);return[CW[0]-.17*330*(1-e),CW[1]-.985*330*(1-e),80,0]}
  if(p<.55){const k=sm((p-.35)/.2);return[mx(CW[0],B0[0],k),mx(CW[1],B0[1],k),mx(80,93,k),1-k]}
  const k=sm((p-.55)/.45);return[mx(B0[0],L[0],k),mx(B0[1],L[1],k),mx(93,96,k),0]}
 if(n==2)return[L[0],L[1],96+2.2*Math.exp(-p*6)*Math.sin(p*45),0];
 const k=sm((p-.01)/.55);return[L[0]+.105*330*k,L[1]-.995*330*k,96,0]}
function cam(n,p){const k=sm(p);
 if(n==0)return[mx(2.4,1.2,k),mx(140,240,k),mx(395,380,k),mx(.06,-.05,k),240];
 if(n==1)return[mx(1.2,2,k),mx(240,292,k),mx(380,450,k),mx(-.05,.04,k),240];
 if(n==2)return[mx(2,2.4,k),mx(292,290,k),mx(450,465,k),mx(.04,0,k),mx(240,150,sm((p-.5)/.5))];
 return[mx(2.4,.65,k),mx(290,240,k),mx(465,420,k),0,150]}
export function paint(g,t,i,p){
 const n=cl(i-32,0,3),T=tip(n,p),[z,cx,cy,rot,sx]=cam(n,p),amp=n>=1;
 g.fillStyle="#f7f6ee";g.fillRect(0,0,480,854);
 const base=()=>{g.translate(sx,350);g.rotate(rot);g.scale(z,z);g.translate(-cx,-cy)};
 g.save();base();g.translate(.3*(cx-200),0);g.strokeStyle="rgba(20,51,74,.07)";g.lineWidth=1/z;g.beginPath();
 for(let a=-500;a<1000;a+=40){g.moveTo(a,-200);g.lineTo(a,1000);g.moveTo(-500,a);g.lineTo(1000,a)}g.stroke();g.restore();
 g.save();g.beginPath();g.rect(0,105,480,490);g.clip();base();
 g.fillStyle="#efe6c4";g.fillRect(-500,420,1600,400);
 const fib=(f,col,lw,s,al)=>{const sh=-(f-1)*(cx-200),sa=Math.sin(T[2]*D),ca=Math.cos(T[2]*D);
  g.save();g.translate(sh,0);g.strokeStyle=col;g.lineWidth=lw;g.globalAlpha=al;
  for(let j=-14;j<52;j++){const bx=j*14+((j*j*7+s)%9);g.beginPath();
   for(let y=420+(j%3)*2;y<=660;y+=20){let x=bx+3*Math.sin(y*.05+j+s);
    if(amp&&y<T[1]){const u=T[1]-y,ax=T[0]-ca*u/sa-sh,dx=x-ax;x+=dx/(Math.abs(dx)+4)*12*sm(u/30)*Math.exp(-dx*dx/700)}
    y==420+(j%3)*2?g.moveTo(x,y):g.lineTo(x,y)}
   g.stroke()}
  g.restore()};
 fib(.88,"#b79a4a",1.2,3,.55);fib(1,G,1.7,0,.95);
 g.strokeStyle=C;g.lineWidth=1.5;g.beginPath();g.moveTo(-500,420);g.lineTo(1100,420);g.stroke();
 const hatch=(x0,y0,x1,y1)=>{g.lineWidth=.9;g.strokeStyle=C;g.beginPath();for(let k=x0-(y1-y0);k<x1;k+=5){g.moveTo(k,y1);g.lineTo(k+(y1-y0),y0)}g.stroke()};
 const sh0=n==0?T[3]*Math.sin(t*90)*1.8:0,sh1=n==1?T[3]*Math.sin(t*90)*1.5:0;
 g.save();g.translate(sh0,0);g.beginPath();g.arc(150,410,26,0,TAU);g.fillStyle="#e9eff2";g.fill();
 g.save();g.clip();hatch(120,380,180,440);g.restore();g.beginPath();g.arc(150,410,26,0,TAU);g.lineWidth=2.5;g.strokeStyle=C;g.stroke();
 g.strokeStyle="#fff";g.lineWidth=3;g.beginPath();g.arc(150,410,20,-2.7,-1.8);g.stroke();g.restore();
 g.save();g.translate(sh1,0);g.beginPath();[[304,440],[304,420],[322,352],[330,352],[330,440]].forEach((q,k)=>k?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();
 g.fillStyle="#e9eff2";g.fill();g.save();g.clip();hatch(300,350,334,442);g.restore();g.beginPath();g.moveTo(304,440);g.lineTo(304,420);g.lineTo(322,352);g.lineTo(330,352);g.lineTo(330,440);g.closePath();g.lineWidth=2.5;g.strokeStyle=C;g.stroke();
 g.strokeStyle="#fff";g.lineWidth=2.5;g.beginPath();g.moveTo(306.5,414);g.lineTo(320.5,358);g.stroke();g.restore();
 g.save();g.translate(T[0],T[1]);g.rotate(T[2]*D);g.lineJoin="round";g.strokeStyle=C;g.lineWidth=1.6;
 g.fillStyle="#ccd8e0";g.beginPath();g.moveTo(0,0);g.lineTo(-34,-2.4);g.lineTo(-34,2.4);g.closePath();g.fill();g.stroke();
 const gr=g.createLinearGradient(0,-4.6,0,4.6);gr.addColorStop(0,"#fff");gr.addColorStop(.45,"#aebdc8");gr.addColorStop(1,"#6f8392");
 g.fillStyle=gr;g.fillRect(-92,-4.6,58,9.2);g.strokeRect(-92,-4.6,58,9.2);
 g.lineWidth=.8;g.beginPath();for(let a=-40;a>-90;a-=6){g.moveTo(a,-4.6);g.lineTo(a,4.6)}g.stroke();
 g.fillStyle=C;g.fillRect(-122,-2.6,30,5.2);
 g.fillStyle=O;g.lineWidth=1.5;
 g.beginPath();g.moveTo(-118,-2.6);g.lineTo(-146,-16);g.lineTo(-158,-16);g.lineTo(-150,-2.6);g.closePath();g.fill();g.stroke();
 g.beginPath();g.moveTo(-118,2.6);g.lineTo(-142,12);g.lineTo(-152,12);g.lineTo(-146,2.6);g.closePath();g.fillStyle="#c9651a";g.fill();g.stroke();
 g.strokeStyle="#fff";g.lineWidth=1.4;g.beginPath();g.moveTo(-3,-.8);g.lineTo(-32,-2);g.moveTo(-40,-3.4);g.lineTo(-88,-3.4);g.stroke();
 g.restore();
 fib(1.12,"#a98532",.8,5,.4);
 if(T[3]>0){const c=T[3];g.save();g.globalAlpha=c;g.strokeStyle=O;g.lineWidth=2;g.beginPath();g.arc(T[0],T[1],4+(1-c)*24,0,TAU);g.stroke();
  g.strokeStyle="#fff";g.beginPath();for(let k=0;k<7;k++){const a=k*TAU/7+.3,r1=5+(1-c)*8,r2=r1+8+8*c;g.moveTo(T[0]+Math.cos(a)*r1,T[1]+Math.sin(a)*r1);g.lineTo(T[0]+Math.cos(a)*r2,T[1]+Math.sin(a)*r2)}g.stroke();g.restore()}
 if(n==3){const a=sm((p-.55)/.4);g.save();g.globalAlpha=a*.45;g.beginPath();g.rect(-500,425,1600,400);g.clip();g.strokeStyle=C;g.lineWidth=5;
  g.beginPath();g.arc(240,900,500,0,TAU);g.stroke();g.lineWidth=2;g.beginPath();for(let k=0;k<20;k++){const b=k*TAU/20;g.moveTo(240,900);g.lineTo(240+Math.cos(b)*700,900+Math.sin(b)*700)}g.stroke();g.restore()}
 g.restore()}