import {preloadAssets} from '../../production/assets/bank/bank.mjs';await preloadAssets(['commissioned-da0bcf0dbecdc036ad8c71028520fd4aab8b3efc905eecf597f38b76ceef0c3a']);
const N='#1D2052',R1='#252A63',R2='#30367C',B='#58BEFF',B2='#3A5FD9',M='#3FD8AE',M2='#22B38C',M3='#1B8F72',C='#FF9252',Y='#FFC84A',Y2='#F2A12F',W='#FFF4E2',W2='#F0DCC0',I='#9298D4',K='#12153B',PI=Math.PI;
const cl=x=>x<0?0:x>1?1:x,S=x=>{x=cl(x);return x*x*(3-2*x)},ph=(p,a,b)=>S((p-a)/(b-a)),mx=(a,b,t)=>a+(b-a)*t,ob=v=>{v=cl(v);return 1+2.7*Math.pow(v-1,3)+1.7*Math.pow(v-1,2)};
const E=(g,x,y,a,b,c)=>{g.fillStyle=c;g.beginPath();g.ellipse(x,y,Math.max(a,.01),Math.max(b,.01),0,0,7);g.fill()};
const T=(g,x,y,a,b,c,d)=>{E(g,x,y,a,b,d);E(g,x-a*.1,y-b*.1,a*.9,b*.9,c)};
const Ln=(g,P,c,w)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.lineJoin='round';g.beginPath();P.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.stroke()};
const Ar=(g,x,y,r,c,w,d)=>{g.strokeStyle=c;g.lineWidth=w;g.setLineDash(d||[]);g.beginPath();g.arc(x,y,Math.max(r,.01),0,7);g.stroke();g.setLineDash([])};
const Tx=(g,s,x,y,z,c,q)=>{g.font='700 '+z+'px Jost,Arial,sans-serif';g.textAlign='center';
const m=g.measureText(s).width;q=q==null?1:q;g.save();g.beginPath();g.rect(x-m/2-9,y-z,(m+18)*q,z*1.4);g.clip();g.fillStyle=N;g.fillRect(x-m/2-9,y-z*.85,m+18,z*1.2);g.fillStyle=c;g.fillText(s,x,y);g.restore()};
const ST=[];for(let i=0,s=7;i<90;i++){s=s*16807%2147483647;
const a=s%1200-360;s=s*16807%2147483647;ST.push([a,s%1600-380,i%3,i%10==0])}const Ly=(g,z,x,y,f,fn)=>{g.save();g.translate(240,427);
const s=Math.pow(z,f);g.scale(s,s);g.translate(-x,-y);fn();g.restore()};
const Bg=(g,z,x,y,t,c)=>{g.fillStyle=c||N;g.fillRect(0,0,480,854);Ly(g,z,x,y,.18,()=>ST.forEach(q=>{const k=[I,W,Y][q[2]];if(q[3]){const r=3.4*(1+.16*Math.sin(t*1.9+q[0]));Ln(g,[[q[0]-r,q[1]],[q[0]+r,q[1]]],k,1.6);Ln(g,[[q[0],q[1]-r],[q[0],q[1]+r]],k,1.6)}else E(g,q[0],q[1],1.5+q[2]*.4,1.5+q[2]*.4,k)}))};
const Or=(g,t)=>{for(let r=0;r<4;r++)for(let c=0;c<8;c++){g.save();g.translate(c*70-40+(r%2)*35,[96,170,690,770][r]);g.rotate(Math.sin(t+c*.9+r)*.12-.3);Ln(g,[[0,26],[0,0]],M3,3);T(g,0,-14,12,24,M3,R2);g.restore()}};
const hh=u=>Math.max(.14,Math.abs(Math.cos(u*PI)));
const Lf=(g,sw,u)=>{const un=Math.cos(u*PI)<0,v=un?W2:W;g.save();g.translate(240,420);g.rotate(sw);g.scale(1,hh(u));g.rotate(-.35);g.beginPath();g.moveTo(-169,0);g.bezierCurveTo(-141,-124,56,-140,178,-4);g.bezierCurveTo(71,117,-120,140,-169,0);g.fillStyle=un?M3:M2;g.fill();g.save();g.clip();
g.beginPath();g.moveTo(-169,0);g.bezierCurveTo(-141,-124,56,-140,178,-4);g.bezierCurveTo(44,83,-110,115,-169,0);g.fillStyle=un?M2:M;g.fill();
for(let n=0;n<5;n++){const xx=-114+n*48;for(let j of [-1,1])for(let m=1;m<=3;m++)Ln(g,[[xx+10*m,j*10*m],[xx+10*m+6,j*(10*m+24)]],M2,1.9)}
g.restore();Ln(g,[[-208,7],[-170,0],[-145,0]],M3,9);Ln(g,[[-160,0],[160,0]],v,3);for(let i=0;i<5;i++)if(i!=3){const x=-110+i*48;Ln(g,[[x,0],[x+34,-32]],v,2.5);Ln(g,[[x,0],[x+34,32]],v,2.5)}Ln(g,[[40,0],[95,-48]],W,5);Ln(g,[[40,0],[95,48]],W,5);g.restore()};
const LW=(x,y,sw,u)=>{const a=-.35,X=x*Math.cos(a)-y*Math.sin(a),V=(x*Math.sin(a)+y*Math.cos(a))*hh(u);return[240+X*Math.cos(sw)-V*Math.sin(sw),420+X*Math.sin(sw)+V*Math.cos(sw)]};
const Tg=(g,x,y,r,q)=>{const s=ob(q);if(s>.01){Ar(g,x,y,r*s,Y,5);Ar(g,x,y,r*s*1.5,Y2,3,[7,9])}};
const SL=(g,a,b,c,d,q,t)=>{for(let i=0;i<10;i++){const u=((i+t*.6)%10)/10,v=ob(q*13-i),r=3.6*v*Math.min(1,u*6,(1-u)*6);if(r>.05)E(g,mx(a,c,u),mx(b,d,u),r,r,Y)}};
const Gd=(g,x,y,s,tx,ty,w,t)=>{const a=Math.atan2(ty-y,tx-x),r=22*s,j=Math.sin(t*3);Ln(g,[[x,y-r],[x+5*s*j,y-r-12*s]],Y2,2.5);E(g,x+5*s*Math.sin(t*3-.8),y-r-13*s,3.5*s,3.5*s,Y);T(g,x,y,r,r,Y,Y2);E(g,x-12*s,y+8*s,4*s,3*s,C);E(g,x+12*s,y+8*s,4*s,3*s,C);E(g,x,y-2*s,13*s,13*s,W);E(g,x+Math.cos(a)*3*s,y-2*s+Math.sin(a)*3*s,7*s*w,7*s*w,B);E(g,x+Math.cos(a)*4*s,y-2*s+Math.sin(a)*4*s,3*s,3*s,N)};
const Sm=(g,x,y,r,c,d)=>{E(g,x,y,r*2.1,r*2.1,R1);E(g,x,y,r*1.5,r*1.5,R2);T(g,x,y,r,r,c,d)};
const Rb=(g,q)=>{Ln(g,[[452,140],[452,560]],R2,4);for(let i=0;i<5;i++)E(g,452,140+i*105,6,6,q>=i/4-.01?Y:R2);E(g,452,140+q*420,10,10,Y);E(g,452,140+q*420,4,4,N)};
const FM=(g,x,y,s,c)=>{g.save();g.translate(x,y);g.rotate(-.35);g.scale(s,s);Ln(g,[[-60,0],[0,0],[55,-48]],c,6);Ln(g,[[0,0],[55,48]],c,6);Ar(g,32,-26,14,Y,5);g.restore()};
const Ins=(g,x,y,r)=>{E(g,x,y,r+9,r+9,R2);E(g,x,y,r+4,r+4,Y);g.save();g.beginPath();g.arc(x,y,r,0,7);g.clip();T(g,x,y,r*1.3,r*1.3,M2,M3);FM(g,x-r*.2,y+r*.1,r/110,W);g.restore()};
const PP=(g,s,k,w,pl,L)=>{const f=i=>{const v=-1+i/12,y=v*L/2,r=Math.abs(y)<pl/2?Math.sqrt(1-Math.pow(2*y/pl,2)):0;return[v,y,r]};g.beginPath();for(let i=0;i<=24;i++){const[v,y,r]=f(i);g.lineTo(s*(w*r/2+15*Math.sqrt(1-v*v))*k,y*k)}for(let i=24;i>=0;i--){const[v,y,r]=f(i);g.lineTo(s*w*r/2*k,y*k)}g.closePath()};
const Pr=(g,x,y,k,o,d,r)=>{const w=2+10.5*o,pl=17+5*o,L=45+2*o;g.save();g.translate(x,y);g.rotate(r||0);E(g,0,0,w/2*k+1,pl/2*k,d?R1:K);for(const s of[-1,1]){g.save();PP(g,s,k,w,pl,L);g.fillStyle=d?R1:M3;g.fill();g.clip();g.translate(-k*1.3,-k*1.3);PP(g,s,k,w,pl,L);g.fillStyle=d?R2:M;g.fill();
if(!d)for(let j=-2;j<=2;j++){let a=j*.36;let u=Math.sqrt(Math.max(0,1-(a*L/pl)**2));
  let dx=s*k*(.5*w*u+7.1*Math.sqrt(1-a*a));E(g,dx,a*L/2*k,k*1.8,k*2.5,M3);E(g,dx-k*.38,a*L/2*k-k*.55,k*1.2,k*1.7,M2)}
g.restore()}g.restore()};
const Ms=(g,x,y,k)=>{for(let i=-5;i<=5;i++)for(let j=-5;j<=5;j++)if(i||j)T(g,x+(i*36+(j&1?18:0)+Math.sin(i*7+j*3)*4)*k,y+j*27*k,17*k,13*k,B2,R2)};
const Fl=(g,x,y,k,t,ib,ic)=>{const f=k/7;for(let i=0;i<14;i++){const a=i*.4488+.2,u=(t*.5+i*.331)%1,e=Math.min(1,u*7,(1-u)*7),ex=Math.cos(a),ey=Math.sin(a)*1.15;if(i%2){if(ic){const r=(6+u*125)*f,s=(4+8*u)*e*ic*f;E(g,x+ex*r,y+ey*r,s,s,C)}}else if(ib){const r=(6+(1-u)*125)*f,s=(4+8*(1-u))*e*ib*f;E(g,x+ex*r,y+ey*r,s,s,B)}}};
const PS=(g,x,y,k,o,t,ib,ic,r)=>{g.fillStyle=N;g.fillRect(-500,-500,1500,2000);Ms(g,x,y,k);Pr(g,x,y,k,o,0,r);Fl(g,x,y,k,t,ib,ic)};
const Rt=(g,a,fn)=>{g.save();g.translate(240,427);g.rotate(a);g.translate(-240,-427);fn();g.restore()};
const Cs=(g,a,o,t,q)=>{g.save();g.translate(240,400);g.rotate(a);for(let j=0;j<3;j++)for(const s of[-1,1])T(g,s*(80+j*66),0,31,19,B2,R2);for(let i=0;i<7;i++)for(let j=0;j<2;j++)T(g,(i-3)*70+j*35,78+j*56,30,22,M,M2);for(const s of[-1,1])T(g,s*(17+o*14),0,16,26,M,M2);for(let i=0;i<6;i++){const u=(t*.45+i/6)%1,e=Math.min(1,u*6,(1-u)*6)*q,v=u*2%1,A=u<.5?[mx(-90,0,v),mx(-170,0,v)]:[mx(0,-45,v),mx(0,95,v)];E(g,A[0],A[1],7*e,7*e,B);
const w=(u+.5)%1,v2=w*2%1,e2=Math.min(1,w*6,(1-w)*6)*q,D=w<.5?[mx(55,0,v2),mx(110,0,v2)]:[mx(0,95,v2),mx(0,-170,v2)];E(g,D[0],D[1],7*e2,7*e2,C)}g.restore()};
const cm=(p,a,b,x,y,u,v)=>{const q=ph(p,.06,.92);return[Math.exp(mx(Math.log(a),Math.log(b),q)),mx(x,u,q),mx(y,v,q)]};
const LV=(g,p,c,o)=>{const[z,cx,cy]=c,sw=o.sw||0,u=o.u||0,r=LW(72,-26,sw,u),sx=240+(r[0]-cx)*z,sy=427+(r[1]-cy)*z,t=p*8;Bg(g,z,cx,cy,t,o.bg);Ly(g,z,cx,cy,.4,()=>Or(g,p*6));Ly(g,z,cx,cy,1,()=>Lf(g,sw,u));if(o.rg!=null){
 const q=ob(o.rg);
 if(q>.01){E(g,sx,sy,26*z*q,26*z*q,N);Pr(g,sx,sy,1.02*z*q,.65)}
 Tg(g,sx,sy,26*z,o.rg)
}if(o.gd>0){const x=mx(-30,84,ob(o.gd));if(o.sl)SL(g,x+14,544,sx,sy,o.sl,t);Gd(g,x,548,1.5,sx,sy,1+(o.w||0),t)}Rb(g,0)};
const DV=(g,q,zs)=>{const Zm=26,z=Math.exp(mx(Math.log(zs),Math.log(Zm),q)),x=299,y=371;Bg(g,z,x,y,q*8);Ly(g,z,x,y,.4,()=>Or(g,q*6));Ly(g,z,x,y,1,()=>Lf(g,0,0));g.save();g.beginPath();g.arc(240,427,26*z,0,7);g.clip();PS(g,240,427,mx(1.31,7.5,q),mx(.65,.45,q),q*8,0,0);g.restore();Tg(g,240,427,26*z,1);
const s=1.5*(1-ph(q,.55,.85));if(s>.02){SL(g,98,544,240,427,1,q*8);Gd(g,84,548,s,240,427,1.3,q*8)}
const k=ob(ph(q,.7,.9));if(k>.02)Ins(g,70,122,42*k);Rb(g,.75*q)};

function key(g,co=true,h=true,night=false){
 if(co){E(g,144,104,9,9,B);Tx(g,night?'CO₂ OUT':'CO₂ IN',227,114,31,W)}
 if(h){E(g,144,151,9,9,C);Tx(g,'VAPOUR OUT',274,161,31,W)}
}
function arrow(g,x,y,dir,col){
 Ln(g,[[x,y-30*dir],[x,y+30*dir]],col,5);Ln(g,[[x-11,y+17*dir],[x,y+30*dir],[x+11,y+17*dir]],col,5)
}

// One function per literal speech cue. p follows recorded alignment.
const Z={'leaf-sways':(g,p)=>LV(g,p,cm(p,1,1.04,240,427,240,427),{sw:.1*Math.sin(2*PI*p),u:.27*Math.sin(PI*ph(p,.05,.72)),gd:ph(p,.18,.39),sl:ph(p,.26,.45),rg:ph(p,.38,.52)}),'ring-locks':(g,p)=>LV(g,p,cm(p,1.04,1.3,240,427,299,371),{sw:.1*Math.sin(2*PI*p),gd:1,sl:1,rg:1,w:.5*ph(p,.3,.5)}),'dive-ring':(g,p)=>DV(g,ph(p,.35,.92),1.3),'one-way-guess':(g,p)=>{PS(g,240,427,mx(7.5,7.9,p),.45,p*8,1,ph(p,.85,1)*.7);Ins(g,70,122,42);Rb(g,.75)},
'doorway-swap':(g,p)=>{const q=ph(p,.06,.92);Rt(g,mx(.35,.12,q),()=>PS(g,240,mx(380,450,q),mx(8,6.4,q),.55,p*8,1,1));Ins(g,70,122,42);Rb(g,.78)},
'water-cost':(g,p)=>{const q=ph(p,.06,.95);g.fillStyle=N;g.fillRect(0,0,480,854);Cs(g,mx(.15,0,q),.95,p*7,1);key(g);
 arrow(g,130,280,1,B);arrow(g,330,280,-1,C);Tx(g,'SIDE VIEW',240,600,27,W);Rb(g,.8)},
'plain-hole':(g,p)=>{const q=ph(p,.06,.9),k=5.5,x=mx(420,240,q);g.fillStyle=N;g.fillRect(0,0,480,854);Ms(g,x,427,k);T(g,x,427,21*k,25*k,p>.88?M:B2,p>.88?M2:R2);E(g,x,427,3*k,12*k,K);Tg(g,x,427,150,ph(p,.55,.75));Rb(g,.75)},
'guard-cells':(g,p)=>{PS(g,240,427,8,.5,p*8,0,0);Tg(g,240,427,140,ph(p,.05,.2));Ln(g,[[250,170],[222,330]],Y,3);Tx(g,'guard cells',300,150,40,W,ph(p,.12,.32));Ins(g,70,122,42);Rb(g,.78)},
'cells-bow':(g,p)=>{const f=ph(p,.15,.5),r=ph(p,.7,.95),o=f*(1-.8*r);PS(g,240,427,mx(6,9,f)-1.2*r,o,p*8,0,0);Ins(g,70,122,42);Rb(g,.8)},
'measure-guess':(g,p)=>{const q=ph(p,.3,.85),k=mx(7,7.4,p);Rt(g,-.22,()=>{PS(g,240,427,k,0,0,0,0);
const d=mx(130,k+3,q);Ln(g,[[240-d,360],[240-d,494]],Y,5);Ln(g,[[240+d,360],[240+d,494]],Y,5);Ln(g,[[240-d,427],[240-d-24,427]],Y,3);Ln(g,[[240+d,427],[240+d+24,427]],Y,3)});Rb(g,.78)},
'width-proof':(g,p,o)=>{const a=o&&o.assetChoice;g.fillStyle=N;g.fillRect(0,0,480,854);g.save();
const s=1;g.translate(240,288);g.scale(s,s);g.translate(-240,-288);if(a&&a.draw)a.draw(g,0,0,480,854);else{Pr(g,127,288,4.8,0);Pr(g,353,288,4.8,1)}g.restore();
g.save();g.fillStyle='#182147';g.fillRect(10,35,440,110);Tx(g,'PORE WIDTHS',240,100,38,W);g.restore();
const q1=ph(p,.32,.53),q2=ph(p,.69,.81);const x=p<.69?127:353;
 Ar(g,x,288,107,Y,5);const edge=(p<.69?q1*2:q2*12.5)*9.4/4.5;
 for(const sign of [-1,1])Ln(g,[[x+sign*edge,277],[x+sign*edge,299]],Y,3);
 Ln(g,[[x-edge,288],[x+edge,288]],Y,4);Rb(g,1)},
'slit-remains':(g,p)=>{const q=ph(p,.55,.95),k=mx(9,12,ph(p,.05,.5))*(1-.45*q);g.fillStyle=N;g.fillRect(0,0,480,854);Pr(g,240,427,k,1,1);Pr(g,240,427,k,0);Ln(g,[[240-k,427],[240+k,427]],Y,6);Ln(g,[[240-k,415],[240-k,439]],Y,4);Ln(g,[[240+k,415],[240+k,439]],Y,4);Tx(g,'2 µm',240,193,34,W);Rb(g,1)},
'other-traffic':(g,p)=>{const q=ph(p,.06,.92);Rt(g,mx(.45,0,q),()=>PS(g,240,427,mx(7,6.2,q),1,p*8,1,ph(p,.55,.8)));Tx(g,'6.25× AS WIDE',240,251,32,Y,ph(p,.18,.35));Ins(g,70,122,42);Rb(g,.78)},
'same-gap':(g,p)=>{const q=ph(p,.06,.92);Rt(g,-.15,()=>PS(g,240,mx(380,470,q),mx(6.8,5.4,q),.75,p*8,1,1));Ins(g,70,122,42);Rb(g,.78)},
'fill-relax':(g,p)=>{const o=1-.9*ph(p,.08,.68);Rt(g,PI/2,()=>PS(g,240,427,5.5+1.45*p,o,p*6,o,o));Gd(g,70,566,1.3,240,427,1+.6*o,p*8);Rb(g,.8);key(g)},
'thirsty-guess':(g,p)=>{const q=ph(p,.25,.85);LV(g,p,cm(p,1.1,1.4,240,500,265,430),{sw:-.55*q});Sm(g,390,140,34,Y,Y2);for(let i=0;i<4;i++)E(g,170+i*40,600+(p*70+i*23)%50,5,8,B)},
'stress-narrows':(g,p)=>{const o=.9-.75*ph(p,.24,.72),k=mx(6.5,7.4,p);PS(g,240,427,k,o,p*8,o*.7,o*.7);Ins(g,70,122,42);g.fillStyle=R2;g.fillRect(40,150,14,350);
const h=350*(.9-.65*ph(p,.26,.72));g.fillStyle=B;g.fillRect(40,500-h,14,h);Tx(g,'WATER',84,548,29,B);Rb(g,.78)},
'trade-off':(g,p)=>{const x=mx(60,-60,ph(p,.06,.92)),k=2.86;g.fillStyle=N;g.fillRect(0,0,480,854);Rt(g,.1,()=>{Ms(g,240+x,427,k);for(let i=-3;i<=3;i++)if(i)Pr(g,240+x+(i*36+Math.sin(i*7)*4)*k,427,k,.15);Fl(g,240+x+(36+Math.sin(7)*4)*k,427,k,p*8,.5,.5)});[[40,B],[64,C]].forEach(a=>{g.fillStyle=R2;g.fillRect(a[0],200,14,260);
const h=260*(.85-.4*ph(p,.2,.8));g.fillStyle=a[1];g.fillRect(a[0],460-h,14,h)});key(g);Rb(g,.78)},
'night-guess':(g,p)=>{LV(g,p,cm(p,1,1.3,240,427,300,420),{bg:K});
const m=ph(p,.1,.5);Sm(g,mx(-40,370,ob(m)),mx(300,130,m),30,W,W2);for(let i=0;i<5;i++)Pr(g,95+i*72,585,1.3*ob(p*7-1-i*.8),0)},
'night-many':(g,p)=>{const q=ph(p,0,.9),k=3.4,x=mx(361,110,q),O=[0,0,.1,0,.8,.05,0];g.fillStyle=K;g.fillRect(0,0,480,854);Ms(g,x,427,k);O.forEach((o,i)=>Pr(g,x+(i-3)*128,427,k,o));Tg(g,x+128,427,82,ph(p,.53,.68));Sm(g,390,120,28,W,W2);Tx(g,'PARTLY OPEN',240,221,34,W,ph(p,.42,.6));Rb(g,.78)},
'net-uptake':(g,p)=>{const w=ph(p,.4,.67);Bg(g,1,240,427,p*8,K);E(g,240,427,w*700,w*700,N);Sm(g,80,mx(130,-80,w),29,W,W2);Sm(g,400,mx(-80,130,w),33,Y,Y2);Ly(g,1,240,427,1,()=>Lf(g,.05,0));
 for(let i=0;i<5;i++){let v=(p*2+i/5)%1;E(g,300+40*v,365-v*139,7,7,B);if(w>.32)for(let j=0;j<3;j++)E(g,122+j*39+23*v,248+150*v,7*w,7*w,B)}
 arrow(g,363,280,-1,B);if(w>.45)arrow(g,120,322,1,B);Tx(g,'RESPIRATION',240,109,29,W);Tx(g,'CO₂ OUT',240,155,29,B);
 if(w>.55){Tx(g,'PHOTOSYNTHESIS',240,553,30,Y);Tx(g,'MORE CO₂ IN',240,598,28,B)}Rb(g,.4)},
'stoma-length-guess':(g,p)=>{const q=ph(p,.06,.92),o=ph(p,.3,.8),L=(45+2*o)*6.4,r=mx(PI/2*.6,PI/2,q);g.fillStyle=N;g.fillRect(0,0,480,854);Pr(g,240,400,6.4,o,0,r);g.save();g.translate(240,400);g.rotate(r);Ln(g,[[150,-L/2],[150,L/2]],Y,5);Ln(g,[[135,-L/2],[165,-L/2]],Y,5);Ln(g,[[135,L/2],[165,L/2]],Y,5);g.restore();Rb(g,.85)},
'length-readings':(g,p)=>{const a=ph(p,.19,.48),b=ph(p,.5,.70);g.fillStyle=N;g.fillRect(0,0,480,854);Pr(g,240,170,5,0,0,PI/2);Pr(g,240,430,5,1,0,PI/2);Ln(g,[[240-112.5*a,270],[240+112.5*a,270]],Y,5);Ln(g,[[240-117.5*b,560],[240+117.5*b,560]],Y,5);if(a>.95)Tx(g,'45 µm',240,308,32,W);if(b>.95){Tx(g,'47 µm',240,600,32,W);g.setLineDash([6,8]);Ln(g,[[127.5,270],[127.5,560]],I,2);Ln(g,[[352.5,270],[352.5,560]],I,2);g.setLineDash([])}Rb(g,1)},
'pore-cell-readings':(g,p)=>{const o=ph(p,.33,.39),k=7.4,w=2+10.5*o,pl=(17+5*o)*k,a=ph(p,.04,.17),b=ph(p,.33,.39),c=ph(p,.59,.71),lab=c>.9?'15 µm':b>.9?'22 µm':a>.9&&p<.5?'17 µm':'';g.fillStyle=N;g.fillRect(0,0,480,854);Pr(g,240,400,k,o,0,PI/2);Ln(g,[[240-pl/2,400],[240-pl/2+pl*a,400]],Y,6);Ln(g,[[240-pl/2,386],[240-pl/2,414]],Y,5);if(a>.9)Ln(g,[[240+pl/2,386],[240+pl/2,414]],Y,5);
const y0=400-w/2*k;if(c>.01)Ln(g,[[240,y0],[240,mx(y0,400-(w/2+15)*k,c)]],Y,6);if(lab)Tx(g,lab,240,180,36,W);Rb(g,1)},
'fork-landmark':(g,p)=>{PS(g,240,427,7.5,.45,p*8,0,0);SL(g,240,427,70,122,ph(p,.2,.6),p*8);Ins(g,70,122,42*(1+.15*Math.sin(PI*ph(p,.55,.9))));Tg(g,70,122,70,ph(p,.5,.7));Rb(g,.75)},
'reverse-zoom':(g,p)=>DV(g,1-ph(p,.05,.92),1.3),'sway-return':(g,p)=>LV(g,p,cm(p,1.3,1,299,371,240,427),{sw:.1*Math.sin(2*PI*p)*ph(p,.12,.4),rg:1-ph(p,.1,.4),gd:1-ph(p,.1,.5)}),'orchard-recap-q':(g,p)=>{const q=ph(p,.06,.68),cx=mx(200,280,q),z=1.1;Bg(g,z,cx,427,p*8);Ly(g,z,cx,427,.4,()=>Or(g,p*6));Ly(g,z,cx,427,1,()=>{[[-330,60,.45,4],[-190,40,.55,1],[360,50,.5,2],[190,-30,.65,3],[0,0,1,0]].forEach(n=>{g.save();g.translate(240+n[0],420+n[1]);g.scale(n[2],n[2]);g.translate(-240,-420);Lf(g,.16*Math.sin(2*PI*p+n[3])*(1-ph(p,.46,.64)),0);g.restore()})});Gd(g,84,548,1.5,240,420,1+.4*ph(p,.4,.7),p*8);Rb(g,0)},
'recap-exchange':(g,p)=>{const f=ph(p,.15,.45),o=.82*f,q=ph(p,.06,.92);Rt(g,mx(-.3,0,q),()=>PS(g,240,mx(380,427,q),mx(9,6,q),o,p*8,o*1.2,o*1.2));
Ins(g,70,122,42);Rb(g,.8)},
'viewer-choice':(g,p)=>{Bg(g,1,240,427,p*8);Sm(g,120,170,30,Y,Y2);Sm(g,360,170,30,W,W2);[[120,-.5],[360,0]].forEach(n=>{g.save();g.translate(n[0],360);g.scale(.5,.5);g.translate(-240,-420);Lf(g,n[1],0);g.restore()});
const t=mx(-1,1,ph(p,.62,.7));Gd(g,240,540,1.5,240+t*200,430,1+.3*Math.abs(t),p*8);Ar(g,t<0?120:360,360,103,Y,4);Rb(g,0)}};
export function renderShot(g,id,p,o){const f=Z[id];g.save();if(f)f(g,cl(p),o||{});else{g.fillStyle=N;g.fillRect(0,0,480,854)}if(['doorway-swap','other-traffic','same-gap','trade-off','recap-exchange','stress-narrows'].includes(id))key(g,true,id!=='other-traffic'||p>.55);
 if(id==='one-way-guess')key(g,true,false);
 g.restore();return true}
