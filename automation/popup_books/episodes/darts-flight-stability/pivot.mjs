const CX=250,CY=370,INK='#1B1F2A',RED='#B0182E',A0=.314,FT='bold 22px DejaVu Sans';
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),rp=(t,a,b)=>cl((t-a)/(b-a)),sm=u=>u*u*(3-2*u);
const PB=['#4A74C4','#17357F','#0A1A4A'];
function view(t){const u=sm(rp(t,21.916,23.3));return{yaw:(1-u)*.96,pit:(1-u)*.28,sc:1+(1-u)*.08,a:A0*(1-sm(rp(t,26.3,30)))};}
function pj(v,x,y,z){const c=Math.cos(v.a),s=Math.sin(v.a),X=x*c+y*s,Y=-x*s+y*c,cy=Math.cos(v.yaw),sy=Math.sin(v.yaw),xs=X*cy+z*sy,zd=-X*sy+z*cy,cp=Math.cos(v.pit),sp=Math.sin(v.pit),ys=Y*cp-zd*sp,z2=zd*cp+Y*sp,p=v.sc/(1-z2/900);return{x:CX+xs*p,y:CY-ys*p,p,z:z2,X:xs,Y:ys};}
function head(g,x,y,a,h,c){g.fillStyle=c;g.beginPath();g.moveTo(x+Math.cos(a)*h,y+Math.sin(a)*h);g.lineTo(x+Math.cos(a+2.5)*h*.8,y+Math.sin(a+2.5)*h*.8);g.lineTo(x+Math.cos(a-2.5)*h*.8,y+Math.sin(a-2.5)*h*.8);g.closePath();g.fill();}
function arrow(g,x1,y1,x2,y2,w,h,c){const a=Math.atan2(y2-y1,x2-x1),bx=x2-Math.cos(a)*h,by=y2-Math.sin(a)*h;g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x1,y1);g.lineTo(bx,by);g.stroke();head(g,bx,by,a,h,c);}
function txt(g,s,x,y,al,ali,c){g.globalAlpha=al;g.font=FT;g.textAlign=ali;g.lineWidth=6;g.strokeStyle='#EEF0EA';g.strokeText(s,x,y);g.fillStyle=c;g.fillText(s,x,y);g.globalAlpha=1;}
function cyl(g,A,B,r0,r1,pal,hi){const dx=B.x-A.x,dy=B.y-A.y,L=Math.hypot(dx,dy)||1;let nx=-dy/L,ny=dx/L;if(-.5*nx-.85*ny<0){nx=-nx;ny=-ny;}const ra=r0*A.p,rb=r1*B.p,mx=(A.x+B.x)/2,my=(A.y+B.y)/2,rm=(ra+rb)/2+.01;
g.beginPath();g.moveTo(A.x+nx*ra,A.y+ny*ra);g.lineTo(B.x+nx*rb,B.y+ny*rb);g.lineTo(B.x-nx*rb,B.y-ny*rb);g.lineTo(A.x-nx*ra,A.y-ny*ra);g.closePath();
const gr=g.createLinearGradient(mx+nx*rm,my+ny*rm,mx-nx*rm,my-ny*rm);gr.addColorStop(0,pal[0]);gr.addColorStop(.4,pal[1]);gr.addColorStop(1,pal[2]);g.fillStyle=gr;g.fill();g.lineWidth=2;g.strokeStyle='#10162A';g.stroke();
if(hi){g.strokeStyle='rgba(255,255,255,.35)';g.lineWidth=Math.max(1.5,rm*.22);g.beginPath();g.moveTo(A.x+nx*ra*.5,A.y+ny*ra*.5);g.lineTo(B.x+nx*rb*.5,B.y+ny*rb*.5);g.stroke();}
return{nx,ny};}
function fin(g,v,ph){const co=Math.cos(ph),si=Math.sin(ph),V=(x,r,n)=>pj(v,x,r*co-n*si,r*si+n*co),A=V(-92,4,0),B=V(-150,4,0),C=V(-150,34,8),D=V(-114,34,0);
[[A,B,C],[A,C,D]].forEach(([p,q,r])=>{const u=[q.X-p.X,q.Y-p.Y,q.z-p.z],w=[r.X-p.X,r.Y-p.Y,r.z-p.z];let n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];const m=Math.hypot(n[0],n[1],n[2])||1;n=n.map(c=>c/m);if(n[2]<0)n=n.map(c=>-c);const s=cl(.2+.9*Math.max(0,-.5*n[0]+.7*n[1]+.5*n[2]));g.fillStyle='rgb('+[190+62*s,78+78*s,10+42*s].map(Math.round).join(',')+')';g.beginPath();g.moveTo(p.x,p.y);g.lineTo(q.x,q.y);g.lineTo(r.x,r.y);g.closePath();g.fill();g.lineWidth=1.8;g.strokeStyle='#6B2A05';g.stroke();});
g.strokeStyle='rgba(255,235,200,.6)';g.lineWidth=1.5;g.beginPath();g.moveTo(A.x,A.y);g.lineTo(C.x,C.y);g.stroke();}
export function pivot(g,t){
t=cl(t,21.916,29.41);const v=view(t),u=sm(rp(t,21.916,23.3));
g.save();g.setLineDash([]);g.lineCap='round';g.lineJoin='round';g.globalAlpha=1;
g.fillStyle='#EEF0EA';g.fillRect(0,0,480,854);
const L0={x:38,y:CY},L1={x:398,y:CY};
g.globalAlpha=.6+.4*rp(t,22.2,23);g.strokeStyle='#2F3542';g.lineWidth=3.5;g.setLineDash([14,9]);g.beginPath();g.moveTo(L0.x,L0.y);g.lineTo(L1.x,L1.y);g.stroke();g.setLineDash([]);
head(g,L1.x,L1.y,Math.atan2(L1.y-L0.y,L1.x-L0.x),16,'#2F3542');g.globalAlpha=1;
const T=pj(v,-120,0,0),xh=T.x+22,sa=rp(t,22.3,22.8);
g.lineWidth=3.5;g.strokeStyle='rgba(52,112,160,'+(.9*sa)+')';
[-28,-20,-12,-4].forEach((o,i)=>[0,1].forEach(j=>{const s=(t*250+i*97+j*165)%330,h=410-s,a=Math.max(h,xh),b=Math.min(h+52,410);if(sa>0&&b-a>3){g.beginPath();g.moveTo(a,T.y+o);g.lineTo(b,T.y+o);g.stroke();}}));
const items=[];
items.push([pj(v,86,0,0).z-.2,()=>cyl(g,pj(v,62,0,0),pj(v,112,0,0),4.6,.8,['#FFFFFF','#BCC4CC','#6F7983'],1)]);
items.push([pj(v,10,0,0).z,()=>{cyl(g,pj(v,-46,0,0),pj(v,-34,0,0),10,13,PB);const n=cyl(g,pj(v,-34,0,0),pj(v,44,0,0),13,13,PB,1);cyl(g,pj(v,44,0,0),pj(v,64,0,0),13,7,PB);for(let x=-26;x<=38;x+=8){const q=pj(v,x,0,0),w=13*q.p;g.lineWidth=2.4;g.strokeStyle='rgba(5,12,40,.8)';g.beginPath();g.moveTo(q.x+n.nx*w,q.y+n.ny*w);g.lineTo(q.x-n.nx*w,q.y-n.ny*w);g.stroke();g.lineWidth=1.2;g.strokeStyle='rgba(160,190,255,.5)';g.beginPath();g.moveTo(q.x+n.nx*w+2.5,q.y+n.ny*w);g.lineTo(q.x-n.nx*w+2.5,q.y-n.ny*w);g.stroke();}}]);
items.push([pj(v,-80,0,0).z+.1,()=>cyl(g,pj(v,-44,0,0),pj(v,-132,0,0),3.8,3.8,['#7A7F88','#454952','#23262D'],1)]);
[0,1,2,3].forEach(k=>{const ph=.35+k*1.5708;items.push([pj(v,-120,20*Math.cos(ph),20*Math.sin(ph)).z,()=>fin(g,v,ph)]);});
items.sort((a,b)=>a[0]-b[0]).forEach(i=>i[1]());
const pk=sm(rp(t,23,23.6)),f=.45+.55*v.a/A0,tipY=T.y-38;
if(pk>0){const len=74*f*pk;arrow(g,T.x,tipY-len,T.x,tipY,7,18,RED);txt(g,'Air push',T.x,tipY-len-12,pk,'center',RED);}
const ka=rp(t,26,26.8);
if(ka>0){const R=74,a0=4.05,e=a0-1.82*sm(ka);g.lineWidth=12;g.strokeStyle='rgba(238,240,234,.9)';g.beginPath();g.arc(CX,CY,R,a0,e,true);g.stroke();g.lineWidth=6;g.strokeStyle=INK;g.beginPath();g.arc(CX,CY,R,a0,e,true);g.stroke();head(g,CX+R*Math.cos(e),CY+R*Math.sin(e),e-1.5708,22,INK);}
const lk=rp(t,24.1,24.7);
if(lk>0){const y2=384+94*sm(lk);[['#EEF0EA',8],[INK,3.5]].forEach(([c,w])=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(CX,CY+14);g.lineTo(CX,y2);g.stroke();});g.fillStyle=INK;g.beginPath();g.arc(CX,y2,4.5,0,6.29);g.fill();txt(g,'Centre of mass',CX,506,rp(t,24.5,24.8),'center',INK);}
const tk=rp(t,23.3,23.8);
if(tk>0){g.strokeStyle='#2F3542';g.lineWidth=3;g.beginPath();g.moveTo(402,386);g.lineTo(402,386+44*tk);g.stroke();txt(g,'Travel line',418,458,tk,'right','#2F3542');}
const pu=.5+.5*Math.sin(t*7),sc=1+.5*(1-u);
g.fillStyle='rgba(255,224,74,.4)';g.beginPath();g.arc(CX,CY,(17+4*pu)*sc,0,6.29);g.fill();
g.strokeStyle='#fff';g.lineWidth=4;g.beginPath();g.arc(CX,CY,14*sc,0,6.29);g.stroke();
g.fillStyle='#FFE04A';g.strokeStyle=INK;g.lineWidth=3.5;g.beginPath();g.arc(CX,CY,9*sc,0,6.29);g.fill();g.stroke();
g.restore();}
