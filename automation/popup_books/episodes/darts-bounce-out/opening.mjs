const P='#14334a',O='#e8731c',T=[.04,3.89,10.87,16.96,22.89],X=Math,cl=(x,a=0,b=1)=>X.min(b,X.max(a,x)),sm=x=>(x=cl(x),x*x*(3-2*x)),mx=(a,b,x)=>a+(b-a)*x;
function hat(g,x,y,w,h){g.strokeStyle=P;g.globalAlpha=.45;g.lineWidth=1;g.beginPath();for(let k=-h;k<w;k+=5)g.moveTo(x+k,y+h),g.lineTo(x+k+h,y);g.stroke();g.globalAlpha=1}
function cut(g,pa,x,y,w,h){g.save();pa();g.fillStyle='#b7c7d1';g.fill();g.clip();hat(g,x,y,w,h);g.restore();pa();g.strokeStyle=P;g.lineWidth=3;g.stroke()}
function wire(g,x,y,e,f,s){const R=36;if(e[0]||e[1]){const l=X.hypot(e[0],e[1]),nx=-e[1]/l*R,ny=e[0]/l*R,an=X.atan2(ny,nx);g.fillStyle='#9fb2be';g.strokeStyle=P;g.lineWidth=2;g.beginPath();g.moveTo(x+nx,y+ny);g.lineTo(x+e[0]+nx,y+e[1]+ny);g.arc(x+e[0],y+e[1],R,an,an-X.PI,true);g.lineTo(x-nx,y-ny);g.closePath();g.fill();g.stroke()}
cut(g,()=>{g.beginPath();g.arc(x,y,R,0,7)},x-R,y-R,72,72);g.strokeStyle='#fff';g.lineWidth=3+f*4;g.beginPath();g.arc(x,y,R-7,3.5+s,4.3+s);g.stroke()}
function wedge(g,x,y,f){cut(g,()=>{g.beginPath();g.moveTo(x-14,y+68);g.lineTo(x-14,y+34);g.lineTo(x,y-34);g.lineTo(x+14,y+34);g.lineTo(x+14,y+68);g.closePath()},x-14,y-34,70,68);g.strokeStyle='#fff';g.lineWidth=3+f*4;g.beginPath();g.moveTo(x-2,y-28);g.lineTo(x+8,y+28);g.stroke()}
function dart(g,x,y,a,al,s){g.save();g.globalAlpha=al;g.translate(x,y);g.rotate(a);g.scale(s,s);g.lineWidth=1.5;g.strokeStyle=P;g.fillStyle='#c3d0d8';g.beginPath();g.moveTo(0,0);g.lineTo(28,-3.5);g.lineTo(28,3.5);g.closePath();g.fill();g.stroke();g.fillStyle=P;g.fillRect(28,-8,70,16);g.fillStyle='#8aa0ae';g.fillRect(98,-2.5,26,5);g.fillStyle='#e8f1f5';g.fillRect(32,-6,58,2);g.fillStyle='#fff';g.fillRect(3,-1,20,1.4);g.fillStyle=O;for(const v of[-1,1]){g.beginPath();g.moveTo(112,0);g.lineTo(134,v*22);g.lineTo(156,v*22);g.lineTo(150,0);g.closePath();g.fill();g.stroke()}g.restore()}
function fib(g,x0,x1,y0,y1,k,s,q){g.lineWidth=1+k;g.strokeStyle=k<1?'#b39448':'#c9a24a';g.beginPath();for(let n=0;n<46;n++){const x=x0+(n*53+s*29)%97/97*(x1-x0),w=((n*7+s)%9-4)*5;let d=0;if(q&&q[2]>0){const v=x-q[0];d=X.sign(v||1)*q[2]*26*X.exp(-v*v/700)}g.moveTo(x,y0);g.quadraticCurveTo(x+w+d,(y0+y1)/2,x+w*.6+d*.3,y1)}g.stroke()}
function rp(x,y,a,u){const n=[X.sin(a),-X.cos(a)],d=[.178,.984],c=d[0]*n[0]+d[1]*n[1],r=[d[0]-2*c*n[0],d[1]-2*c*n[1]],K=[x+36*n[0],y+36*n[1]],A=X.atan2(-d[1],-d[0]);if(u<0)return{p:[K[0]+d[0]*u*420,K[1]+d[1]*u*420],an:A,j:0,n,K};const k=(1-X.exp(-2.2*u))/2.2,j=2.2*X.exp(-14*u)*X.sin(80*u);return{p:[K[0]+r[0]*240*k-n[0]*j,K[1]+r[1]*240*k+12*(u-(1-X.exp(-2*u))/2)-n[1]*j],an:A+X.sign(r[0])*.61*(1-X.exp(-3*u)),j,n,K}}
function wp(x,y,u){const A=-1.74;let p;if(u<0)p=[x+5+.12*u*420,y-10.2+.99*u*420];else if(u<.49)p=[x+18.8+63.5*u,y-10.2+89.9*u];else p=[x+50,y+34+X.min(45,90*(u-.49))];return{p,an:A+(-2-A)*sm(u/.5),K:[x+18.8,y-10.2]}}
function unit(g,C,o,u,al,e,sh){const{x,y,w,h,s=1}=o,B=y+(w?34:36),L=v=>w?wp(x,y,v):rp(x,y,o.a,v),m=L(u),p=m.p,f=u<0?0:X.exp(-4*u),q=w&&p[1]>B?[p[0],p[1],cl((p[1]-B)/30)]:null,b=x-170,E=x+170,H=B+h,K=m.K,wx=x-(m.n?m.n[0]*m.j:0),wy=y-(m.n?m.n[1]*m.j:0);
C(.94);g.fillStyle="#e9d8a9";g.fillRect(b,B,340,h);fib(g,b,E,B,H,.9,1,q);g.restore();
C(1);g.fillStyle="#f0d695";g.fillRect(b,B,340,h);fib(g,b,E,B,H,1,2,q);w?wedge(g,x,y,f):wire(g,wx,wy,e,f,sh);if(o.gh){const n=L(-.125);dart(g,n.p[0],n.p[1],n.an,.2,s)}dart(g,p[0],p[1],m.an,al,s);if(f>.02){g.strokeStyle=O;g.lineWidth=2.5;g.globalAlpha=f;g.beginPath();g.arc(K[0],K[1],6+(1-f)*34,0,7);g.stroke();g.globalAlpha=1}g.restore();
C(1.07);fib(g,b,E,B+25,H,1.1,3,q);g.restore()}
export function paint(g,t,i,p){g.fillStyle='#f7f6ee';g.fillRect(0,0,480,854);g.save();g.beginPath();g.rect(0,105,480,490);g.clip();
const l=t-T[i],R={x:240,y:330,a:i>2?-.3:.45,h:230};let z=1,cx=240,cy=350,u=l,al=1,e=[0,0],sh=.3*X.sin(t*2.5),k,pt;
const C=q=>{g.save();g.translate(240,350);g.scale(z*q,z*q);g.translate(-cx,-cy)};
if(i==0){u=t*.39;pt=rp(240,330,.45,u).p;k=sm((t-1.5)/1.4);z=mx(1,1.9,k);cx=mx(240,pt[0],.8*k);cy=mx(350,pt[1],.8*k);al=cl((3.8-u)*1.5)}
else if(i==1){u=-.3+X.min(l,2.1)*.15+X.max(0,l-2.1)*.17;k=sm(l/2);z=mx(1.2,2,k);cx=mx(300,285,k);cy=mx(380,320,k);k=1-sm(l/1.4);e=[-170*k,-70*k]}
else if(i==3){k=sm(l/5.4);u=-.3*(1-k);z=mx(1,2.6,k);cx=mx(240,290,k);cy=mx(350,280,k);k=(.5+.5*X.sin(l*1.1))*(1-sm((l-3.5)/2));e=[-70*k,-26*k]}
else if(i==4){u=l*.42;pt=rp(240,330,-.3,u).p;k=sm(l/1.2);z=mx(2.6,1.3,sm(l/2.1));cx=mx(290,pt[0]+90/z,k);cy=mx(280,pt[1]-60/z,k);al=cl((3.6-u)*1.5)}
else{z=mx(.84,1,sm(l/5.6));cy=mx(330,350,sm(l/5.6))}
g.strokeStyle='rgba(20,51,74,.07)';g.lineWidth=1;g.beginPath();for(let n=0;n<14;n++){const a=((n*40-(cx-240)*z*.4)%560+560)%560-40,b=((n*40-(cy-350)*z*.4)%560+560)%560-40;g.moveTo(a,0);g.lineTo(a,854);g.moveTo(0,b);g.lineTo(480,b)}g.stroke();
if(i==2){const v=-.21+.195*sm(l/6),a=1;unit(g,C,{x:240,y:250,a:.45,h:60,s:.6,gh:0},v,a,e,sh);unit(g,C,{x:240,y:470,w:1,h:91,s:.6,gh:0},v,a,e,sh)}else unit(g,C,R,u,al,e,sh);
g.restore()}
