const TAU=Math.PI*2,BG=[240,235,222],INK=[46,38,30],WOOD=[200,190,170],PALE=[248,243,228],AMB=[238,160,22],RED=[190,38,36],SEAM=[243,230,200];
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mul=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const unit=a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]};
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=v=>(v=cl(v))*v*(3-2*v);
const mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k),rgb=c=>'rgb('+c.map(v=>Math.round(cl(v,0,255))).join()+')';
const LT=unit([-.45,.8,.5]),BR=[[-2.155,0],[-2.155,.2],[-1.065,.2],[-1.065,.5],[1.065,.5],[1.065,.2],[2.155,.2],[2.155,0]];
const shade=(c,n)=>{const l=dot(n,LT),k=l>.5?1.07:l>.12?.85:.62,r=c.map(v=>v*k);if(k<.7)r[2]*=1.08;return r};
const path=(g,pp)=>{g.beginPath();pp.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.closePath()};
const fill=(g,pp,c)=>{if(pp.length<3)return;path(g,pp);g.fillStyle=rgb(c);g.fill()};
const fg=(C,P)=>cl((dist(P,C.e)-50)/450,0,.7);
function cam(o){const e=o.cam||[16,22,46],T=o.target||[0,17,0],f=o.f||500,w=unit(sub(T,e)),r=unit(crs(w,[0,1,0])),u=crs(r,w);
 const q=P=>{const d=sub(P,e);return[dot(d,r),dot(d,u),dot(d,w)]};
 const s=P=>{const c=q(P),k=f/Math.max(c[2],.01);return[235+c[0]*k,355-c[1]*k,c[2]]};
 return{e,f,q,s,p:(x,y,z)=>{const a=s([x,y,z]);return[a[0],a[1],f/Math.max(a[2],.01)]}}}
function cpoly(C,pts){const q=pts.map(C.q),out=[];for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length],ia=a[2]>=.5,ib=b[2]>=.5;if(ia)out.push(a);if(ia!==ib){const k=(.5-a[2])/(b[2]-a[2]);out.push([a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,.5])}}return out.map(c=>[235+c[0]*C.f/c[2],355-c[1]*C.f/c[2]])}
function hatch(g,pp,fc,lc,dir,sp=3.4){if(pp.length<3)return;const xs=pp.map(p=>p[0]),ys=pp.map(p=>p[1]),x0=Math.min(...xs),y0=Math.min(...ys),w=Math.max(...xs)-x0,h=Math.max(...ys)-y0;
 g.save();path(g,pp);g.fillStyle=rgb(fc);g.fill();g.clip();g.strokeStyle=rgb(lc);g.lineWidth=.9;g.beginPath();
 for(let k=-h;k<w+h;k+=sp){g.moveTo(x0+k,y0);g.lineTo(x0+k+dir*h,y0+h)}g.stroke();g.restore();
 path(g,pp);g.strokeStyle=rgb(lc.map(v=>v*.6));g.lineWidth=1.6;g.lineJoin='round';g.stroke()}
function ground(g,C,soil){
 for(let z=-720,k=0;z<(soil?0:240);z+=30,k++)fill(g,cpoly(C,[[-600,0,z],[600,0,z],[600,0,z+30],[-600,0,z+30]]),mix(k%2?[233,227,209]:[224,218,198],BG,fg(C,[0,0,z+15])));
 const ln=(x0,x1,z0,z1)=>fill(g,cpoly(C,[[x0,.02,z0],[x1,.02,z0],[x1,.02,z1],[x0,.02,z1]]),[252,250,243]);
 ln(-52,52,-.7,.7);if(!soil)ln(-60,60,47.3,48.7);
 if(soil)hatch(g,cpoly(C,[[-12,0,0],[12,0,0],[12,-7,0],[-12,-7,0]]),[196,170,140],[120,92,64],-1,4)}
const sproj=P=>[P[0]-LT[0]*P[1]/LT[1],.03,P[2]-LT[2]*P[1]/LT[1]];
function shadow(g,C,A,B,r){const a=sproj(A),b=sproj(B),d=unit(sub(b,a)),n=[-d[2]*r,0,d[0]*r];fill(g,cpoly(C,[add(a,n),add(b,n),sub(b,n),sub(a,n)]),mix([186,178,155],BG,fg(C,a)))}
function bshadow(g,C,c,R){const u=unit(crs(LT,[0,0,1])),v=crs(LT,u),pts=[];for(let k=0;k<16;k++){const t=k/16*TAU;pts.push(sproj(add([c[0],c[1],c[2]],add(mul(u,R*Math.cos(t)),mul(v,R*Math.sin(t))))))}fill(g,cpoly(C,pts),mix([186,178,155],BG,fg(C,c)))}
function lathe(g,C,L,O,ax,rings,n,col,o={}){
 const a=unit(ax),h=Math.abs(a[2])<.9?[0,0,1]:[1,0,0],e1=unit(sub(h,mul(a,dot(h,a)))),e2=crs(a,e1),R=rings.length-1;
 const pt=(i,j)=>{const th=(j%n)/n*TAU,r=rings[i][1];return add(add(O,mul(a,rings[i][0])),add(mul(e1,r*Math.cos(th)),mul(e2,r*Math.sin(th))))};
 const F=[];
 for(let i=0;i<R;i++){F[i]=[];const[t0,r0]=rings[i],[t1,r1]=rings[i+1],l=Math.hypot(t1-t0,r1-r0);
  for(let j=0;j<n;j++){const th=(j+.5)/n*TAU,nm=add(mul(a,(r0-r1)/l),mul(add(mul(e1,Math.cos(th)),mul(e2,Math.sin(th))),(t1-t0)/l)),c=[pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)],m=mul(add(add(c[0],c[1]),add(c[2],c[3])),.25);
   F[i][j]={c,m,nm,v:l>0&&!(o.skip&&o.skip(i,j,m))&&dot(nm,sub(C.e,m))>0}}}
 for(let i=0;i<R;i++)for(let j=0;j<n;j++){const f=F[i][j];if(!f.v)continue;const pp=f.c.map(C.s);if(pp.some(p=>p[2]<.8))continue;
  const base=o.col?o.col(i,j):col,k=cl(C.f/pp[0][2]*.05,.8,2.6),fgk=fg(C,f.m);
  L.push([dist(f.m,C.e)+(o.bias?o.bias(i):0),()=>{
   const xy=pp.map(p=>[p[0],p[1]]),fc=mix(shade(base,f.nm),BG,fgk);
   path(g,xy);g.fillStyle=g.strokeStyle=rgb(fc);g.lineWidth=.7;g.fill();g.stroke();
   if(o.deco)o.deco(i,j,xy,k);
   const nb=[F[i-1]&&F[i-1][j],F[i][(j+1)%n],F[i+1]&&F[i+1][j],F[i][(j+n-1)%n]],oc=mix(base.map(v=>v*.38),BG,fgk);
   g.strokeStyle=rgb(oc);g.lineCap='round';
   nb.forEach((b,e)=>{const sil=!b||!b.v;if(sil||dot(b.nm,f.nm)<.35){const A=xy[e],B=xy[(e+1)%4];g.lineWidth=sil?k:k*.6;g.beginPath();g.moveTo(A[0],A[1]);g.lineTo(B[0],B[1]);g.stroke()}})}])}}
function stump(g,C,L,x,po,zc,soil){
 const[dx=0,dy=0,tl=0]=po||[],B=[x+dx,dy,0],a=[Math.sin(tl),Math.cos(tl),0],u=[Math.cos(tl),-Math.sin(tl),0],cut=zc<.99;
 const W=(lx,ly,lz)=>add(add(B,mul(u,lx)),add(mul(a,ly),[0,0,lz]));
 const put=(P,c,k)=>{const pp=P.map(C.s);if(pp.some(q=>q[2]<.8))return;L.push([k,()=>{path(g,pp);g.fillStyle=g.strokeStyle=rgb(c);g.lineWidth=.7;g.fill();g.stroke()}])};
 lathe(g,C,L,B,a,[[-4,0],[0,.72],[14,.72],[22,.72],[25,.72],[26.5,.72],[28,.72],[28,0]],18,WOOD,{bias:i=>i===6?2.4:0,skip:(i,j,m)=>(i===0&&!soil)||(cut&&i>=4&&m[2]>zc)});
 const top=W(0,28,0),k0=dist(top,C.e);
 if(dot(a,sub(C.e,top))>0){const w0=.671,z1=cut?Math.min(.26,zc):.26;
  if(z1>-.26){
   put([W(-w0,27.7,-.26),W(w0,27.7,-.26),W(w0,27.7,z1),W(-w0,27.7,z1)],WOOD.map(v=>v*.5),k0+1.8);
   if(C.e[2]>-.26)put([W(-w0,27.7,-.26),W(w0,27.7,-.26),W(w0,28,-.26),W(-w0,28,-.26)],WOOD.map(v=>v*.78),k0+1.7);
   if((!cut||zc>.26)&&C.e[2]<.26)put([W(-w0,27.7,.26),W(w0,27.7,.26),W(w0,28,.26),W(-w0,28,.26)],WOOD.map(v=>v*.6),k0+1.7)}}
 if(cut&&Math.abs(zc)<.72&&C.e[2]>zc){
  const w=Math.sqrt(.5184-zc*zc),tp=Math.abs(zc)<.26?27.7:28,k=dist(W(0,26,zc),C.e)-3,pp=[W(-w,25,zc),W(w,25,zc),W(w,tp,zc),W(-w,tp,zc)].map(C.s);
  if(!pp.some(q=>q[2]<.8))L.push([k,()=>hatch(g,pp,[232,224,204],[110,98,76],1)]);
  if(C.e[1]>25){const s=[];for(let i=0;i<=10;i++){const ph=(i/5-1)*Math.acos(zc/.72);s.push(W(.72*Math.sin(ph),25,.72*Math.cos(ph)))}put(s,shade(WOOD,a),k-1)}}}
function bail(g,C,L,b,col,lc,dir,zc){
 const[cx,cy,cz,an=0,yw=0]=b,O=[cx,cy,cz],a=[Math.cos(an)*Math.cos(yw),Math.sin(an),-Math.cos(an)*Math.sin(yw)],cut=zc<.99,dz=zc-cz;
 lathe(g,C,L,O,a,BR,12,col,{skip:cut?(i,j,m)=>m[2]>zc:0});
 if(cut&&Math.abs(dz)<.5&&Math.abs(yw)<.02&&C.e[2]>zc){
  const n=[-Math.sin(an),Math.cos(an),0],pt=(t,r)=>{const q=add(add(O,mul(a,t)),mul(n,r));return[q[0],q[1],zc]},rr=r=>Math.sqrt(Math.max(0,r*r-dz*dz));
  const pp=[...BR.map(([t,r])=>pt(t,rr(r))),...BR.slice().reverse().map(([t,r])=>pt(t,-rr(r)))].map(C.s);
  if(!pp.some(q=>q[2]<.8))L.push([dist(O,C.e)-4,()=>hatch(g,pp,mix(col,[255,255,255],.45),lc,dir)])}}
function ball(g,C,L,b){const[x,y,z,s=0]=b,R=1.43,rings=[];for(let i=0;i<=12;i++){const f=i/12*Math.PI;rings.push([-R*Math.cos(f),R*Math.sin(f)])}
 lathe(g,C,L,[x,y,z],[.35,Math.cos(s),Math.sin(s)],rings,16,RED,{col:i=>i===5||i===6?SEAM:RED,deco:(i,j,q,k)=>{if(i===5||i===6){const A=i===5?[q[0],q[2]]:[q[1],q[3]];g.strokeStyle=rgb([120,28,26]);g.lineWidth=k*.7;g.beginPath();g.moveTo(A[0][0],A[0][1]);g.lineTo(A[1][0],A[1][1]);g.stroke()}}})}
export function wicket(g,o={}){
 const C=cam(o),L=[],zc=typeof o.cut==='number'?o.cut:1,sd=[[-1.89,27.9,0,0],[1.89,27.9,0,0]];
 g.save();
 const gr=g.createLinearGradient(0,0,0,854);gr.addColorStop(0,'rgb(249,245,235)');gr.addColorStop(1,'rgb(236,230,214)');g.fillStyle=gr;g.fillRect(0,0,480,854);
 ground(g,C,o.soil);
 [-3.78,0,3.78].forEach((x,i)=>{shadow(g,C,[x,0,0],[x,28,0],.72);stump(g,C,L,x,i===2?o.post:0,zc,o.soil)});
 [[o.pale,sd[0],PALE,[140,132,112],1],[o.amber,sd[1],AMB,[150,92,10],-1]].forEach(([b,d,c,l,r])=>{b=b===undefined?d:b;if(!b)return;const an=b[3]||0,yw=b[4]||0,a=[Math.cos(an)*Math.cos(yw),Math.sin(an),-Math.cos(an)*Math.sin(yw)],O=[b[0],b[1],b[2]];shadow(g,C,sub(O,mul(a,2.155)),add(O,mul(a,2.155)),.4);bail(g,C,L,b,c,l,r,zc)});
 if(o.ball){bshadow(g,C,o.ball,1.43);ball(g,C,L,o.ball)}
 L.sort((a,b)=>b[0]-a[0]).forEach(f=>f[1]());
 g.restore();return C.p}
const K=[[219.36,0,15,0,-48,-14,40],[221,0,19,0,-28,-9,36],[223,2,23,0,-14,-4,30],[224.34,.5,27.6,0,-20,36,24],[226,.8,27.8,0,-16,34,20],[227.6,1.2,28.5,0,-10,26,24],[230.8,1.9,31,0,0,26,26],[233.7,1.9,25,0,8,10,22],[234.4,1.9,24.5,0,12,6,21],[235.5,1.9,24,0,12,4,22],[237,1.9,14,0,14,-10,34],[237.4,1.9,15,0,14,-8,32],[241.8,0,19,0,-28,-9,36],[243.3,0,19,0,-28,-9,36],[244.6,1.9,24.6,0,8,6,26],[246,0,24.4,0,0,3,15],[250.9,0,24.4,0,0,3,14]];
function track(K,t){let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;
 const a=K[i],b=K[i+1],p=K[i-1]||a,q=K[i+2]||b,h=b[0]-a[0],s=cl((t-a[0])/h),s2=s*s,s3=s2*s,m=(x,y)=>x*y>0?(x+y)/2:0;
 return a.slice(1).map((v,j)=>{j++;const sp=p===a?0:(a[j]-p[j])/(a[0]-p[0]),sn=(b[j]-a[j])/h,sq=q===b?0:(q[j]-b[j])/(q[0]-b[0]),m0=m(sp,sn)*h,m1=m(sn,sq)*h;
  return(2*s3-3*s2+1)*v+(s3-2*s2+s)*m0+(3*s2-2*s3)*b[j]+(s3-s2)*m1})}
const PV=[-.265,27.9],pv=a=>[PV[0]+2.155*Math.cos(a),PV[1]+2.155*Math.sin(a),0,a,0];
function amberAt(t){
 if(t<223.45)return[1.89,27.9,0,0,0];
 const q=t-223.45;
 if(t<227.6)return pv(.55*ease(q/2)+Math.abs(.03*Math.exp(-q*1.2)*Math.sin(q*9)));
 if(t<230.2){const s=ease((t-227.6)/2.6),c0=pv(.55);return[c0[0]+(2.2-c0[0])*s,c0[1]+(33.6-c0[1])*s,0,.55+(.15-.55)*s,0]}
 if(t<230.82)return[2.2,33.6+.1*Math.sin((t-230.2)*5),0,.15,0];
 if(t<232.6){const s=ease((t-230.82)/1.78);return[2.2-.31*s,33.6-2*s,0,.15+(1.4+TAU-.15)*s,1.2*Math.sin(Math.PI*s)]}
 if(t<233.66){const s=(t-232.6)/1.06;return[1.89,31.6-7*s*s,0,1.4-.31*s*s,0]}
 const r=t-233.66;return[1.89,24.6+.25*Math.exp(-r*7)*Math.abs(Math.sin(r*11)),0,1.092,0]}
function amberShown(t){
 if(t<241.8)return amberAt(t);
 if(t<243.4)return[1.89,27.9,0,0,0];
 if(t<244.58){const s=(t-243.4)/1.18;if(s<.3){const e=ease(s/.3);return[1.89+.31*e,27.9+5.7*e,0,.15*e,0]}return amberAt(230.9+(s-.3)/.7*2.76)}
 return amberAt(240)}
function paleAt(t){if(t<246.1)return[-1.89,27.9,0,0,0];const a=.55*ease((t-246.1)/.7);return[-4.045+2.155*Math.cos(a),27.9+2.155*Math.sin(a),0,a,0]}
function ballAt(t){if(t<219.3||t>225.6)return false;const C=[5.43,25.5,1.38],S=[34.5,29,25.8],s=4.5*(t-219.36)+.4;
 if(t<223.45){const k=(t-219.36)/4.09;return[S[0]+(C[0]-S[0])*k,S[1]+(C[1]-S[1])*k,S[2]+(C[2]-S[2])*k,s]}
 const q=t-223.45;return[C[0]+6*q,Math.max(1.43,25.5+3.2*q-12*q*q),C[2]+8*q,s]}
const cutAt=t=>t<224.6?1:t<225.4?1-ease((t-224.6)/.8):t<227.5?0:t<228.1?ease((t-227.5)/.6):1;
function box(g,x,y,w,h,f,s){const r=6;g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();g.fillStyle=rgb(f);g.fill();g.strokeStyle=rgb(s);g.lineWidth=1.6;g.stroke()}
function note(g,p,P,txt,lx,ly){
 g.save();g.font='bold 19px sans-serif';g.textAlign='center';g.textBaseline='middle';
 const w=g.measureText(txt).width+20,h=32,a=p(P[0],P[1],P[2]);lx=cl(lx,44+w/2,426-w/2);ly=cl(ly,150+h/2,566-h/2);
 const hz=Math.abs(ly-a[1])<h,sx=hz?(a[0]>lx?lx+w/2:lx-w/2):lx,sy=hz?ly:(a[1]>ly?ly+h/2:ly-h/2);
 g.strokeStyle=rgb(INK);g.lineWidth=1.6;g.beginPath();g.moveTo(sx,sy);g.lineTo(a[0],a[1]);g.stroke();
 g.beginPath();g.arc(a[0],a[1],3.2,0,TAU);g.fillStyle=rgb(INK);g.fill();
 box(g,lx-w/2,ly-h/2,w,h,[255,252,244],INK);g.fillStyle=rgb(INK);g.fillText(txt,lx,ly+1);g.restore()}
function overlay(g,p,t,am){
 const on=(a,b)=>t>=a&&t<b;
 g.save();
 if(on(224.34,233.7)||t>=241.86){const a=p(-6.5,28.15,0),b=p(6.5,28.15,0);g.setLineDash([7,5]);g.strokeStyle='rgba(46,38,30,.55)';g.lineWidth=1.4;g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(b[0],b[1]);g.stroke();g.setLineDash([])}
 const tx=t<237.5?'SLOW MOTION · ILLUSTRATIVE':t>=243.4&&t<244.6?'REPLAY · ILLUSTRATIVE':'ILLUSTRATIVE';
 g.font='bold 13px sans-serif';g.textBaseline='middle';g.textAlign='left';
 const w=g.measureText(tx).width+20;box(g,40,100,w,24,INK,INK);g.fillStyle=rgb([250,246,236]);g.fillText(tx,50,112.5);
 if(on(221.05,223.2))note(g,p,[1.89,28.4,0],'BOTH BAILS ON THE TOPS',150,175);
 else if(on(224.34,225.52))note(g,p,[0,28,0],'THE TEST: THE TOPS',140,175);
 else if(on(225.52,227.6))note(g,p,[-.265,27.9,0],'END STILL IN THE GROOVE',150,175);
 else if(on(228.4,230.65))note(g,p,[am[0],am[1],am[2]],'CLEAR OF THE TOPS',330,180);
 else if(on(233.8,235.4))note(g,p,[1.89,24.6,0],'WEDGED BETWEEN TWO STUMPS',235,175);
 else if(on(235.55,237.2)){const tip=[am[0]-2.155*Math.cos(am[3]),am[1]-2.155*Math.sin(am[3])],low=tip[1]-.2*Math.cos(am[3]),a=p(tip[0],low,0),b=p(tip[0],0,0),m=p(tip[0],low/2,0);
  g.setLineDash([6,4]);g.strokeStyle=rgb(INK);g.lineWidth=1.6;g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(b[0],b[1]);g.stroke();g.setLineDash([]);
  g.beginPath();g.ellipse(b[0],b[1],14,4,0,0,TAU);g.stroke();
  note(g,p,[tip[0],low/2,0],'CLEAR OF THE GRASS',m[0]+120,m[1])}
 else if(on(241.9,243.3))note(g,p,[0,28.2,0],'START: BOTH BAILS ON',150,175);
 else if(on(244.62,246.3))note(g,p,[1.89,24.6,0],'NOW: ONE HANGS IN THE GAP',235,175);
 else if(t>=246.9){note(g,p,[-4.045,27.9,0],'STILL ON TOP',125,365);note(g,p,[1.89,24.6,0],'OFF THE TOPS',330,510)}
 g.restore()}
export function finale(g,t,choice){
 if(choice&&choice.draw)choice.draw(g,0,0,480,854,'cover');
 if(t>=237.46&&t<=241.8)return;
 const[tx,ty,tz,az,el,d]=track(K,t),A=az*Math.PI/180,E=el*Math.PI/180,cm=[tx+d*Math.cos(E)*Math.sin(A),ty+d*Math.sin(E),tz+d*Math.cos(E)*Math.cos(A)];
 const am=amberShown(t),q=t-223.45;
 g.save();
 const p=wicket(g,{cam:cm,target:[tx,ty,tz],f:500,amber:am,pale:paleAt(t),ball:ballAt(t),post:[0,0,q>0&&q<5?-.018*Math.exp(-2*q)*Math.cos(9*q):0],cut:cutAt(t)});
 overlay(g,p,t,am);
 g.restore()}
