import {preloadAssets} from '../../production/assets/bank/bank.mjs';
await preloadAssets(['commissioned-4a3f4b253c9b5d6a7c8a95922f40a017a8e00167edb16bf9e7a7357b997ada40']);
const W=480,H=854,PI=Math.PI,INK='#f4f1e6',AM='#f2b84b',BL='#0b3558',HL='rgba(190,215,255,.42)',R=[6.35,15.9,99,107,162,170];
const cl=x=>x<0?0:x>1?1:x,mix=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
function tx(g,s,x,y,z,c,a){g.save();g.font='bold '+z+'px Arial,sans-serif';g.textAlign=a||'center';g.textBaseline='middle';g.shadowColor='rgba(0,8,24,.75)';g.shadowBlur=8;g.shadowOffsetY=3;g.fillStyle=c||INK;g.fillText(s,x,y);g.restore()}
function ln(g,a,b,c,d,col,w,dh){g.save();g.beginPath();g.setLineDash(dh||[]);g.strokeStyle=col;g.lineWidth=w;g.moveTo(a,b);g.lineTo(c,d);g.stroke();g.restore()}
function bp(c,i,r,o){const a=-PI/2+i*PI/10+(o||0);return [c.x+Math.cos(a)*r*c.s,c.y+Math.sin(a)*r*c.s*c.k]}
function arc(g,c,r,col,w,u){g.beginPath();g.ellipse(c.x,c.y,r*c.s,r*c.s*c.k,0,-PI/2,-PI/2+PI*2*u);g.strokeStyle=col;g.lineWidth=w;g.stroke()}
function band(g,c,i,r0,r1,col){const a0=-PI/2+i*PI/10-PI/20,a1=a0+PI/10;g.beginPath();g.ellipse(c.x,c.y,r1*c.s,r1*c.s*c.k,0,a0,a1);g.ellipse(c.x,c.y,r0*c.s,r0*c.s*c.k,0,a1,a0,true);g.closePath();g.fillStyle=col;g.fill()}
const numbers=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5];
function board(g,c,q,hl){
  // Light and dark beds, then coloured scoring rings, then the wirework.
  // The number order and the reference centre never rotate between cuts.
  g.save();
  g.globalAlpha*=ss(0,.48,q);
  const disc=(r,colour)=>{
    g.beginPath();g.ellipse(c.x,c.y,r*c.s,r*c.s*c.k,0,0,2*PI);
    g.fillStyle=colour;g.fill();
  };
  if(c.s>=.9){
    g.save();g.shadowBlur=26;g.shadowOffsetY=12;g.shadowColor='#02182b';
    disc(191,'#061e34');g.restore();
  }else disc(178,'#061e34');
  for(let i=0;i<20;i++){
    const accent=i%2?'#219884':'#cf5345';
    band(g,c,i,15.9,170,i%2?'#e6d9b2':'#112c46');
    band(g,c,i,99,107,accent);band(g,c,i,162,170,accent);
  }
  disc(15.9,'#15917b');disc(6.35,'#cf5345');
  if(hl!=null)band(g,c,hl,99,107,'rgba(242,184,75,.56)');
  g.restore();
  R.forEach((r,j)=>{
    const d=(5-j)*.07,u=ss(d,d+.45,q);
    if(u>0)arc(g,c,r,j===5?INK:'rgba(242,246,250,.8)',j===5?1.85:.68,u)
  });
  const w=ss(.55,1,q);
  if(w>0)for(let k=0;k<20;k++){
    const a=-PI/2+(k-.5)*PI/10,x=Math.cos(a),y=Math.sin(a)*c.k,r=mix(15.9,170,w);
    ln(g,c.x+x*15.9*c.s,c.y+y*15.9*c.s,c.x+x*r*c.s,c.y+y*r*c.s,HL,.9);
    if(c.s>=.9 && c.k>.84 && w>.88){
      const [xx,yy]=bp(c,k,181);
      tx(g,''+numbers[k],xx,yy,14*c.s,INK)
    }
  }
  if(q>0&&q<.5){
    const a=-PI/2+PI*2*ss(0,.45,q);
    ln(g,c.x,c.y,c.x+Math.cos(a)*170*c.s,c.y+Math.sin(a)*170*c.s*c.k,INK,1.5)
  }
}
function stack(g,c,ex,hl){const L=[[0,15.9],[15.9,99],[99,107],[107,162],[162,170]];for(let i=4;i>=0;i--){const y=c.y+(i-2)*ex,a=L[i][0]*c.s,b=L[i][1]*c.s,on=i==2||i==hl;g.beginPath();g.ellipse(c.x,y,b,b*c.k,0,0,PI*2);g.moveTo(c.x+a,y);g.ellipse(c.x,y,a,a*c.k,0,0,PI*2);g.fillStyle=i==hl?'rgba(242,184,75,.4)':'rgba(244,241,230,.08)';g.fill('evenodd');g.strokeStyle=on?INK:HL;g.lineWidth=on?2.5:1.2;g.stroke()}}
function hit(g,x,y,e,s){s=s||1;g.save();g.fillStyle=AM;g.beginPath();g.arc(x,y,4*s,0,PI*2);g.fill();g.lineWidth=1.4;g.strokeStyle=INK;g.stroke();g.strokeStyle='rgba(242,184,75,'+(1-e)+')';g.lineWidth=2;g.beginPath();g.arc(x,y,(4+22*e)*s,0,PI*2);g.stroke();g.restore();ln(g,x-8*s,y,x+8*s,y,INK,1);ln(g,x,y-8*s,x,y+8*s,INK,1)}
function fly(g,a,b,p,t0,t1,s){s=s||1;const u=cl((p-t0)/(t1-t0));if(u<=0)return false;const k=u*u*(3-2*u);if(u<1){const x=mix(a[0],b[0],k),y=mix(a[1],b[1],k),j=Math.max(0,k-.2);ln(g,x,y,mix(a[0],b[0],j),mix(a[1],b[1],j),AM,4*s);g.fillStyle=INK;g.beginPath();g.arc(x,y,3*s,0,PI*2);g.fill();return false}hit(g,b[0],b[1],cl((p-t1)/.18),s);return true}
function cm(g,cx,cy,z,f){g.save();g.translate(240,335);g.scale(z,z);g.translate(-cx,-cy);f();g.restore()}
function bg(g,p,ox,oy){g.fillStyle=BL;g.fillRect(0,0,W,H);g.strokeStyle='rgba(170,205,255,.11)';g.lineWidth=1;for(let x=(ox%40)-40;x<W;x+=40){g.beginPath();g.moveTo(x,0);g.lineTo(x,H);g.stroke()}for(let y=(oy%40)-40;y<H;y+=40){g.beginPath();g.moveTo(0,y);g.lineTo(W,y);g.stroke()}for(let i=0;i<160;i++){const a=Math.sin(i*91.7)*43758.5,b=Math.sin(i*12.9+5)*24634.6;g.fillStyle='rgba(255,255,255,.045)';g.fillRect((a-Math.floor(a))*W,(b-Math.floor(b))*H,1.6,1.6)}g.strokeStyle='rgba(244,241,230,.45)';for(let y=(oy*1.6)%24;y<H;y+=24){g.beginPath();g.moveTo(0,y);g.lineTo(Math.round(y/24)%2?8:15,y);g.stroke()}const v=g.createRadialGradient(W/2,H*.4,130,W/2,H*.4,560);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,8,24,.6)');g.fillStyle=v;g.fillRect(0,0,W,H)}
const S={};
S.t00=(g,p)=>{
  // The camera follows two distinct contacts, then reveals the centre.
  const c={x:240,y:326,s:1,k:1}, A=bp(c,0,104,.06), B=bp(c,0,102,-.06);
  const e=ss(.09,.42,p),z=mix(1.75,1,e),u=ss(.55,.69,p);
  bg(g,p,0,55*e);
  g.save();g.beginPath();g.rect(0,120,480,412);g.clip();
  cm(g,240,mix(243,326,e),z,()=>{
    board(g,c,1,0);
    const q=ss(.07,.48,p);
    if(q>0 && q<1)arc(g,c,177,AM,1.5,q);
    fly(g,[A[0]+13,A[1]-63],A,p,-.055,.052,.82);
    fly(g,[B[0]-45,B[1]-115],B,p,.135,.24,.82);
    if(p>.24)arc(g,c,11,'rgba(242,184,75,'+(1-u)+')',5,1);
  });g.restore();
  tx(g,'ONE VISIT   /   '+(u<.5?170:169),240,76,35);
  tx(g,p<.052?'TREBLE 20':p<.24?'60':'60 + 60',240,557,33);
  tx(g,(p<.052?170:p<.24?110:u<.5?50:49)+' LEFT',240,602,42,AM);
};
S.t01=(g,p,t,A,id)=>{
  const bull=id.endsWith('-bull'), u=bull?ss(.18,.72,p):0;
  bg(g,p,0,0);
  // Keep the source artwork intact. Isolate the loupes from the alternative starting score.
  g.save();g.beginPath();g.rect(0,172,480,233);g.clip();
  g.translate(-44*u,-327-62*u);g.scale(1+.1*u,1+.1*u);
  A.draw(g,0,0,W,H);g.restore();
  if(bull){
    const k=ss(.18,.78,p);
    const bx=358-8*u,by=290;
    g.strokeStyle=AM;g.lineWidth=3;g.beginPath();g.arc(bx,by,40+4*u,0,PI*2*k);g.stroke();
    fly(g,[bx+50,by-130],[bx,by],p,.63,.75,1.8);
    if(p>.77)tx(g,'60 + 60 + 50',240,433,32,AM)
  }else{
    const k=ss(0,.42,p);
    ln(g,60,397,60+118*k,397,AM,3);
  }
  tx(g,bull?(p>=.75?'170 OUT':'170 − 120'):'169 − 120',240,88,48);
  if(!bull)tx(g,'FINISH ON A DOUBLE',240,142,28);
  tx(g,bull?(p>=.75?'0 LEFT':'50 LEFT'):'49 LEFT',240,505,60,AM);
  tx(g,bull?'BULL = DOUBLE 25':'NO DOUBLE FOR 49',240,582,34);
};
S.t02=(g,p)=>{bg(g,p,p*90,0);const c={x:355,y:195,s:.62,k:1},q=[11,2,9],v=[57,54,51],u=Math.min(2.99,p*3),i=u|0,e=ss(0,.6,u-i);board(g,c,1);const a=bp(c,i?q[i-1]:0,103),b=bp(c,q[i],103),x=mix(a[0],b[0],e),y=mix(a[1],b[1],e);for(let j=0;j<=i+1;j++){const val=j?v[j-1]:60,yy=345+j*88,w=val*6.5*(j==i+1?e:1);g.fillStyle=j?'rgba(244,241,230,.16)':'rgba(244,241,230,.34)';g.fillRect(30,yy-28,w,56);g.strokeStyle=INK;g.lineWidth=j?1.5:3;g.strokeRect(30,yy-28,w,56);if(w>90)tx(g,''+val,48,yy,38,INK,'left')}hit(g,x,y,cl((u-i-.6)/.3),.52);tx(g,'60 + '+v[i],120,143,34,AM);tx(g,'= '+(60+v[i]),120,186,34,INK)};
S.t03=(g,p,t,A,id)=>{
  const gap=id.endsWith('-gap'), tilt=gap?1:ss(.06,.68,p),c={x:240,y:215,s:.8,k:1-.54*tilt};
  bg(g,p,0,26*tilt);stack(g,c,tilt*31,gap?2:0);
  tx(g,'169 − 50 = 119',240,61,36);
  const X=v=>64+(v-116)*84;
  ln(g,40,472,440,472,INK,2);
  for(let n=117;n<=120;n++){
    const x=X(n);ln(g,x,457,x,487,INK,2);tx(g,String(n),x,523,32,n===119?AM:INK);
  }
  const x=X(119);ln(g,x,363,x,482,AM,3,[5,4]);tx(g,'NEED',x,346,24,AM);
  if(gap){
    const e=p>=.54?1:0,v=X(e?117:120);
    if(p>.32){
      g.save();g.strokeStyle=AM;g.lineWidth=3;g.setLineDash([6,4]);
      g.beginPath();g.moveTo(X(120),438);g.quadraticCurveTo(274,318,148,438);g.stroke();g.restore();
      ln(g,148,438,153,417,AM,3);ln(g,148,438,170,435,AM,3);
      if(e)for(const n of [118,119]){ln(g,X(n)-10,461,X(n)+10,482,AM,4);ln(g,X(n)+10,461,X(n)-10,482,AM,4)}
    }
    hit(g,v,472,e?ss(.54,.66,p):1,1.6);if(!e)ln(g,v,395,v,450,INK,4);
    tx(g,e===0?'60 + 60 = 120':e===1?'60 + 57 = 117':'60 + …',240,596,38,AM);
  }else tx(g,'TWO DARTS',240,593,36);
};
S.t04=(g,p)=>{const c={x:240,y:335,s:1.05,k:1},D=bp(c,0,166),e=ss(.08,.8,p);bg(g,p,e*120,e*150);cm(g,mix(240,D[0],e),mix(335,D[1],e),mix(1,3.4,e),()=>{board(g,c,1);for(let i=0;i<20;i++)if(p>.05+i*.03)band(g,c,i,162,170,'rgba(242,184,75,.32)');fly(g,[D[0]-90,D[1]-50],D,p,.45,.68,.3)});if(p>.62){g.fillStyle=BL;g.fillRect(98,495,284,76);tx(g,'D20 = 40',240,534,49,AM)}};
S.t05=(g,p)=>{
  const X=v=>35+2.32*v,shift=ss(.4,.74,p);
  bg(g,p,-shift*30,0);
  const c={x:240,y:214,s:.74,k:1-.42*shift};
  board(g,c,1,0);band(g,c,0,162,170,AM);
  tx(g,'DOUBLE 20 = 40',240,50,32);
  for(const [a,b,i] of [[0,60,1],[60,120,2],[120,160,0]]){
    let f=ss(.05+i*.09,.16+i*.09,p),x=X(a),w=X(b)-x;
    g.fillStyle=i===0?AM:'rgba(255,255,255,.20)';g.fillRect(x,375,w*f,66);
    g.strokeStyle=INK;g.lineWidth=2;g.strokeRect(x,375,w*f,66);
    if(f>.8)tx(g,String(b-a),x+w/2,408,33,i?INK:BL);
  }
  if(p>.35)tx(g,'MAXIMUM   160',240,502,38);
  if(shift){ln(g,X(169),361,X(169),449,AM,3);ln(g,X(160),360,X(160)+(X(169)-X(160))*shift,360,AM,4);tx(g,'9 SHORT OF 169',240,581,35,AM)}
};
S.t06=(g,p)=>{bg(g,p,0,p*30);const c={x:240,y:225,s:.75,k:1},u=ss(.18,.85,p),P=bp(c,13,103),m=[mix(P[0],c.x,u),mix(P[1],c.y,u)],A=bp(c,0,104,.06),B=bp(c,0,102,-.06);board(g,c,1);hit(g,A[0],A[1],1,.62);hit(g,B[0],B[1],1,.62);ln(g,P[0],P[1],m[0],m[1],AM,2,[5,5]);hit(g,m[0],m[1],0,.62);tx(g,u<.4?'120+48 = 168':u>.6?'120+50 = 170':'169 ?',240,55,32,AM);tx(g,'ONE DART SCORES',240,420,26);ln(g,40,470,440,470,INK,2);[48,49,50,51].forEach((n,i)=>{const x=70+i*120;ln(g,x,455,x,485,INK,2);if(n==49){g.save();g.strokeStyle=AM;g.lineWidth=3;g.setLineDash([6,5]);g.globalAlpha=.6+.4*Math.sin(p*30);g.beginPath();g.arc(x,520,32,0,PI*2);g.stroke();g.restore();tx(g,'49',x,520,44,AM)}else tx(g,''+n,x,520,44)});const x=mix(70,310,u);ln(g,x,448,x,492,AM,5)};
S.t07=(g,p,t,A,id)=>{
  const triples=id.endsWith('multiples'), c={x:240,y:250,s:.88,k:1};
  bg(g,p,0,0);board(g,c,1);const show=triples?ss(.21,.57,p):0;
  if(triples)arc(g,c,7,AM,4,1);
  for(let j=0;j<20;j++)if(j<20*show)band(g,c,j,99,107,AM);
  if(!triples){
    const pts=[bp(c,0,104,.06),bp(c,0,102,-.06),bp(c,13,103)];
    pts.forEach((v,i)=>fly(g,[v[0]+26,v[1]-72],v,p,.07+.17*i,.17+.17*i,.7));
  }
  tx(g,triples?'MULTIPLES OF 3':'48 OR LESS',240,53,32);
  tx(g,triples?'168           171':'60 + 60 + 48 = 168',240,468,36);
  if(triples){
    ln(g,114,533,366,533,INK,3);ln(g,198,519,198,547,AM,3);
    hit(g,114+252*ss(.55,.82,p),533,1,1.4);tx(g,'169',198,583,39,AM)
  }else if(p>.58)tx(g,'NO 49',240,570,46,AM);
};
S.t08=(g,p)=>{
  bg(g,p,0,0);const u=ss(.46,.89,p);
  const c={x:240,y:233,s:.90,k:1};board(g,c,1,0);
  arc(g,c,7,AM,5,1);tx(g,'170',240,56,44);
  ln(g,78,514,402,514,HL,3);
  for(let i=0;i<3;i++){
    const bull=i===2,x=98+142*i+(bull?-284:142)*u,y=514-(bull?96*Math.sin(PI*u):0);
    g.fillStyle=bull?AM:INK;g.beginPath();g.arc(x,y,39,0,PI*2);g.fill();
    tx(g,bull?'50':'60',x,y,34,BL)
  }
  tx(g,u>.5?'BULL FIRST?':'BULL LAST',240,602,32,AM);
};
S.t09=(g,p)=>{bg(g,p,0,p*40);const k=mix(.55,1,ss(.3,.9,p)),c={x:240,y:350,s:1.05,k},C=bp(c,0,0),A=bp(c,0,104,.06),B=bp(c,0,102,-.06);board(g,c,1);const a=fly(g,[C[0]+30,C[1]-120],C,p,.05,.2),b=fly(g,[A[0]-30,A[1]-120],A,p,.3,.42),d=fly(g,[B[0]+30,B[1]-120],B,p,.43,.52);if(!a)tx(g,'DART VALUES = 170',240,88,37,AM);else tx(g,p>=.79?'BULL LAST':d?'BUST · 0 SCORED':b?'60 LEFT':'120 LEFT',240,88,40,AM);if(d&&p<.79){const w=ss(.54,.67,p);ln(g,B[0]-20*w,B[1]-20*w,B[0]+20*w,B[1]+20*w,AM,5);ln(g,B[0]+20*w,B[1]-20*w,B[0]-20*w,B[1]+20*w,AM,5);tx(g,'NOT A DOUBLE',240,593,38)}if(p>=.79){arc(g,c,11,AM,4,1);tx(g,'60 + 60 + 50',240,593,38,AM)}};
S.t10=(g,p)=>{const X=r=>30+r*2.47,e=ss(.3,1,p),w=ss(0,.3,p);bg(g,p,-e*60,0);cm(g,mix(240,360,e),335,mix(1,1.7,e),()=>{[[0,6.35,'rgba(242,184,75,.55)'],[6.35,15.9,'rgba(244,241,230,.2)'],[15.9,99,'rgba(244,241,230,.07)'],[99,107,'rgba(244,241,230,.32)'],[107,162,'rgba(244,241,230,.07)'],[162,170,'rgba(244,241,230,.32)']].forEach(b=>{g.fillStyle=b[2];g.fillRect(X(b[0]),290,(X(b[1])-X(b[0]))*w,110)});if(w>.9){[0,6.35,15.9,99,107,162,170].forEach(r=>ln(g,X(r),280,X(r),410,INK,r==99||r==107||r==170?2.5:1));tx(g,'S',X(57),250,40);tx(g,'T',X(103),250,40);tx(g,'D',X(166),250,40,AM)}[[60,.3],[103,.5],[166,.7]].forEach(h=>{const x=X(h[0]);fly(g,[x+20,190],[x,345],p,h[1],h[1]+.14)})})};
S.t11=(g,p)=>{const s=mix(7,11,ss(0,.8,p)),c={x:240,y:335,s,k:1};bg(g,p,p*60,p*40);g.fillStyle='rgba(244,241,230,.16)';g.beginPath();g.arc(c.x,c.y,15.9*s,0,PI*2);g.fill();g.fillStyle='rgba(242,184,75,.45)';g.beginPath();g.arc(c.x,c.y,6.35*s,0,PI*2);g.fill();arc(g,c,15.9,INK,3,1);arc(g,c,6.35,INK,3,1);const T=[c.x+3*s,c.y+2*s];fly(g,[T[0]-110,T[1]-260],T,p,.3,.5);tx(g,'25',c.x,c.y-11*s,40);tx(g,'50',c.x-2*s,c.y-1.5*s,46);if(p>.59&&p<.8)arc(g,c,11,AM,3,ss(.59,.68,p));if(p>.8)arc(g,c,6.35,AM,4,ss(.8,.9,p));if(p>.79)tx(g,'D25 = 50',240,545,44,AM)};
S.t12=(g,p)=>{
  bg(g,p,0,0);tx(g,'169',240,107,80,AM);
  for(let i=0;i<84;i++){
    const f=ss(i*.007,i*.007+.16,p),x=46+35*(i%12),y=204+44*Math.floor(i/12);
    g.fillStyle=INK;
    for(let j=0;j<2;j++){g.beginPath();g.arc(x+j*12,y,4.8*f,0,PI*2);g.fill()}
  }
  if(p>.68)hit(g,240,514,ss(.68,.96,p),1.65);
  tx(g,'84 PAIRS + 1',240,585,39,AM);
};
S.t13=(g,p)=>{const X=v=>30+v*2.4,e=ss(.55,1,p);bg(g,p,0,0);cm(g,240,mix(335,395,e),1,()=>{const seg=(x0,x1,y,col,lab,f,dash)=>{const w=(X(x1)-X(x0))*f;g.fillStyle=col;g.fillRect(X(x0),y,w,70);g.strokeStyle=INK;g.lineWidth=2.5;g.setLineDash(dash||[]);g.strokeRect(X(x0),y,w,70);g.setLineDash([]);if(f>.9)tx(g,lab,X(x0)+w/2,y+35,34)};seg(0,57,230,'rgba(242,184,75,.35)','57',ss(0,.2,p));seg(57,169,230,'rgba(244,241,230,.06)','112 TO FIND',ss(.15,.35,p),[8,6]);seg(0,57,360,'rgba(242,184,75,.35)','57',ss(.3,.4,p));seg(57,117,360,'rgba(244,241,230,.2)','60',ss(.35,.5,p));seg(117,167,360,'rgba(244,241,230,.2)','50',ss(.45,.6,p));ln(g,X(169),190,X(169),450,AM,3,[10,7]);tx(g,'169',396,158,38,AM)});if(e>.5)tx(g,'2 SHORT',240,540,40,AM)};
S.t14=(g,p)=>{const c={x:240,y:335,s:1.2,k:1},A=bp(c,0,103),z=mix(4.5,5.2,p),cx=A[0]+mix(-15,15,p),Hh=[bp(c,0,102.4,-.07),bp(c,0,103.5,.01),bp(c,0,104.4,.07)];let n=0;bg(g,p,p*260,0);cm(g,cx,A[1],z,()=>{board(g,c,1,0);Hh.forEach((h,i)=>{if(fly(g,[h[0]+6,h[1]-30],h,p,.1+i*.28,.22+i*.28,1/z))n++})});Hh.forEach((h,i)=>{if(i<n)ln(g,240+(h[0]-cx)*z,335+(h[1]-A[1])*z,240,215,AM,1.5)});if(n)tx(g,''+60*n,240,160,76,AM)};
S.t15=(g,p)=>{bg(g,p,0,p*40);const ex=ss(0,.35,p)*34*(1-ss(.7,1,p)),k=mix(.42,1,ss(.5,.95,p)),c={x:240,y:340,s:1.1,k},T=bp(c,0,103),D=bp({x:c.x,y:c.y+2*ex,s:c.s,k},0,166),f=ss(.45,.75,p);stack(g,c,ex,4);hit(g,T[0],T[1],1);ln(g,T[0]-12,T[1]-12,T[0]+12,T[1]+12,INK,3);ln(g,T[0]+12,T[1]-12,T[0]-12,T[1]+12,INK,3);ln(g,T[0],T[1],mix(T[0],D[0],f),mix(T[1],D[1],f),AM,3,[8,6]);if(f>.95){g.strokeStyle=AM;g.lineWidth=3;g.beginPath();g.arc(D[0],D[1],14,0,PI*2);g.stroke()}tx(g,'180',240,64,64);if(p>.5)tx(g,'NEEDS A DOUBLE',240,575,36,AM)};
S.t16=(g,p)=>{bg(g,p,p*60,p*20);const cs=[{x:125,y:340,s:.55,k:1},{x:355,y:340,s:.55,k:1}],qs=ss(0,.5,p);cm(g,240,340,mix(1,1.12,p),()=>{cs.forEach((c,j)=>{board(g,c,qs);const pts=j?[bp(c,0,104,.06),bp(c,2,103),bp(c,0,0)]:[bp(c,0,104,.06),bp(c,0,102,-.06),bp(c,0,166)];pts.forEach((h,i)=>fly(g,[h[0]+10*(j?-1:1),h[1]-80],h,p,.25+i*.2+j*.06,.37+i*.2+j*.06,.46))})});tx(g,'160',125,190,80);tx(g,'164',355,190,80);if(p>.8){tx(g,'60+60+40',125,500,32,AM);tx(g,'60+54+50',355,500,32,AM)}};
S.t17=(g,p,t,A,id)=>{
  const swap=id.endsWith('clockwise'),e=swap?ss(.12,.38,p):0,b=swap?ss(.48,.625,p):0,c={x:240,y:312,s:1.09,k:1};
  bg(g,p,24*e,0);board(g,c,1,0);
  const first=bp(c,0,104,-.06),second=bp(c,0,102+e,mix(.06,PI/5,e)),last=bp(c,0,166*(1-b));
  if(swap){
    band(g,c,2,99,107,AM);
    if(b<1){const xy=b>0?last:second;g.save();g.strokeStyle=AM;g.lineWidth=3;
      g.beginPath();g.arc(...xy,17,0,PI*2);g.stroke();g.restore()}
    if(e>0){g.save();g.strokeStyle=AM;g.lineWidth=3;g.setLineDash([5,4]);
      g.beginPath();g.arc(c.x,c.y,c.s*103,-PI/2+.06,-PI/2+mix(.06,PI/5,e));g.stroke();g.restore()}
  }
  if(p>.18||swap)hit(g,...first,1);
  if(p>.35||swap)hit(g,...second,1);
  if(p>.52||swap)hit(g,...last,1);
  tx(g,swap?(e===1?'TREBLE 18':'20 → 18'):'DOUBLE 20',240,60,37);
  tx(g,swap?(b===1?'60 + 54 + 50 = 164':e===1?'60 + 54 + …':'60 + …'):'60 + 60 + 40 = 160',240,566,36,AM);
};
S.t18=(g,p)=>{const c={x:240,y:335,s:1.08,k:1},F=bp(c,0,104,.06),a0=-PI/2-.06,a1=-PI/2+11*PI/10-2*PI,e=ss(.55,.85,p),a=mix(a0,a1,e),r=mix(102,103,e),x=c.x+Math.cos(a)*r*c.s,y=c.y+Math.sin(a)*r*c.s;bg(g,p,p*50,0);cm(g,mix(240,200,p),mix(335,300,p),mix(1,1.14,p),()=>{board(g,c,1);hit(g,F[0],F[1],1);g.beginPath();g.ellipse(c.x,c.y,102.5*c.s,102.5*c.s,0,a0,a,true);g.strokeStyle='rgba(242,184,75,.6)';g.lineWidth=3;g.setLineDash([6,6]);g.stroke();g.setLineDash([]);if(p<.55){g.strokeStyle='rgba(242,184,75,'+(.5+.5*Math.sin(p*40))+')';g.lineWidth=3;g.beginPath();g.arc(x,y,14,0,PI*2);g.stroke()}hit(g,x,y,e<1?0:cl((p-.85)/.15));});tx(g,e===0?'60 + 60':e<1?'60 + …':'60 + 57',240,60,42,AM)};
S.t19=(g,p)=>{const k=mix(.5,1,ss(0,.5,p)),c={x:240,y:248,s:.9,k},hs=[bp(c,0,104,.06),bp(c,11,103),bp(c,0,0)],X=v=>30+v*2.4,sg=[[0,60],[60,117],[117,167]],vl=[60,57,50];bg(g,p,0,p*30);board(g,c,1,0);hs.forEach((h,i)=>{const t0=[.005,.082,.169][i],l=fly(g,[h[0]+10,h[1]-100],h,p,t0,t0+.063,.95),f=ss(.24+.06*i,.31+.06*i,p),x0=X(sg[i][0]),w=(X(sg[i][1])-x0)*f;if(l){ln(g,h[0],h[1],x0+w/2,505,AM,1.5);g.fillStyle=i==2?'rgba(242,184,75,.4)':'rgba(244,241,230,.2)';g.fillRect(x0,510,w,55);g.strokeStyle=INK;g.lineWidth=3;g.strokeRect(x0,510,w,55);if(f>.8)tx(g,''+vl[i],x0+w/2,538,36)}});ln(g,X(169),500,X(169),575,INK,2,[5,5]);if(p>.46){g.fillStyle=BL;g.fillRect(173,429,134,59);tx(g,'167',240,458,47,AM)}};
S.choice=(g,p)=>{
  const c={x:240,y:300,s:1.08,k:1};bg(g,p,0,0);board(g,c,1,0);
  const alt=p>=.53;band(g,c,alt?11:0,99,107,AM);
  [bp(c,0,104,.06),alt?bp(c,11,103):bp(c,0,102,-.06),bp(c,0,0)].forEach((h,i)=>hit(g,...h,alt&&i===1?ss(.53,.69,p):1));
  tx(g,'170 OR 167?',240,54,40,AM);
  tx(g,'60 + 60 + 50 = 170',240,544,34,alt?INK:AM);tx(g,'60 + 57 + 50 = 167',240,593,34,alt?AM:INK);
};
export function renderShot(g,id,p,o){const f=id.endsWith('-choice')?S.choice:S[String(id).slice(0,3)],x=o||{};p=cl(p);g.save();if(f)f(g,p,x.t,x.assetChoice,id);else bg(g,p,0,0);g.restore();return true}
