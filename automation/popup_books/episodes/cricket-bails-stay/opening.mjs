import {wicket} from './wicket.mjs';
const D=Math.PI/180,C=(x,a=0,b=1)=>x<a?a:x>b?b:x,S=x=>{x=C(x);return x*x*(3-2*x)},L=(a,b,s)=>a+(b-a)*s;
// camera keys: t,azimuth,elevation,distance,target xyz. Hermite with monotone tangents so holds stay still.
const K=[[0,10,7,36,2.5,13.5,0],[3.7,38,9,32,1.5,15,0],[5.8,28,30,17,.4,26.6,0],[8.65,20,33,15,.4,26.8,0],[9.6,8,6,20,0,0,0],[10.7,4,7,20,0,0,0],[11.7,12,12,36,1.5,13.5,0],[12.4,12,12,36,1.5,13.5,0],[13.6,165,9,34,2.5,13.5,0],[17.4,190,6,28,4.5,12.5,0],[18.9,198,8,30,3,13,0],[19.7,296,12,40,2,16,0],[20.4,322,14,40,2,16,0],[24,330,12,40,3,16,0],[27,338,6,30,3.8,7,0],[29.6,348,5,25,3.8,6,0],[30.8,384,24,14.5,1.9,27.6,0],[33.6,370,18,13,1.9,27.6,0],[36,368,12,28,1.5,18,0],[41.6,368,12,28,1.5,18,0],[42.6,409,22,17,1.9,27,0],[45.6,400,22,17,1.9,27,0],[48.6,388,20,15,1.9,27.2,0],[50.6,370,14,11,.2,27.3,0],[53.9,370,14,11,.2,27.3,0],[55.4,334,8,11,3.4,27.8,0],[57.5,350,12,12,1.9,27.8,0],[58.3,368,16,15,1.9,27.6,0],[60.6,372,20,17,1.9,30,0],[64.4,370,16,15,1.9,27.6,0],[68.9,370,16,15,1.9,27.6,0],[69.8,374,10,36,2,16,0],[74.5,384,12,20,3.5,25,0],[76,395,22,20,4,34,-1],[79.2,390,12,14,6,1,-3],[81,390,12,14,6,1,-3],[83.4,368,15,12,.5,27.4,0],[88.7,366,14,12.5,.5,27.4,0],[90,372,14,14,1.5,27.4,0],[93,372,12,15,1.5,25,0],[94.8,374,9,36,1.5,14,0],[97.5,378,8,36,1.5,14,0]];
const tn=(k,j)=>{if(k<=0||k>=K.length-1)return 0;const a=(K[k][j]-K[k-1][j])/(K[k][0]-K[k-1][0]),b=(K[k+1][j]-K[k][j])/(K[k+1][0]-K[k][0]);return a*b<=0?0:(a+b)/2};
const view=t=>{let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],h=b[0]-a[0],s=C((t-a[0])/h),s2=s*s,s3=s2*s;return [1,2,3,4,5,6].map(j=>(2*s3-3*s2+1)*a[j]+(s3-2*s2+s)*h*tn(i,j)+(3*s2-2*s3)*b[j]+(s3-s2)*h*tn(i+1,j))};
// bail pose: rocks about whichever stump still supports it
const pose=(c,th,dy=0)=>{const v=th>=0?c-1.89:c+1.89,o=c-v;return [v+o*Math.cos(th),27.9+o*Math.sin(th)+dy,0,th]};
const J=(u,k,ph)=>{const h=u>0&&u<1.8?Math.sin(Math.PI*u/1.8):0;return [.14*k*h*Math.cos(8*u+ph),0]};
const sh=(t,a,b,A,f)=>t>a&&t<b?A*Math.pow(1-(t-a)/(b-a),1.5)*Math.sin(6.283*f*(t-a)):0;
const uJ=t=>t<12.9?t:t<20.2?(17.4-t)*.5:t<22.9?t-20.5:t>=74.55&&t<76.5?t-74.55:-1;
const arc=(a,b,s,h)=>[L(a[0],b[0],s),L(a[1],b[1],s)+h*Math.sin(Math.PI*s),L(a[2],b[2],s),0];
const amber=t=>{
if(t<22.9){const [th,dy]=J(uJ(t),1,0);return pose(1.89,th+sh(t,5,7.9,.2,2.4),dy)}
if(t<24.3){const s=S((t-22.9)/1.4);return [1.89+.3*s,27.9+5*s,0,.25*s]}
if(t<25.7){const f=(t-24.3)/1.4;return [2.19+3.81*f,32.9-32.2*f*f,3*f,.25*(1-f)]}
if(t<29.4)return [6,.7,3,0];
if(t<30.4)return arc([6,.7,3],[1.89,27.9,0],S(t-29.4),7);
if(t<43.9)return pose(1.89,sh(t,31.8,33.6,.22,3));
if(t<69.7){const u=S((t-43.9)/1.3)*(1-S((t-69)/.7));return pose(1.89,.42*u+.008*u*Math.sin(9*t))}
if(t<74.55)return pose(1.89,0);
if(t<97.6){const q=t-74.55;if(q<4.4)return [1.89+1.3*q,Math.max(.7,27.9+14*q-4.585*q*q),-.9*q,1.428*q];const b=C((t-78.95)/.6);return [7.61+.4*b,.7+1.1*Math.sin(Math.PI*b),-3.96,0]}
return arc([8.01,.7,-3.96],[1.89,27.9,0],S((t-93.4)/1.3),6)};
const pale=t=>{const [th,dy]=J(uJ(t),.6,1.1);return pose(-1.89,th,dy)};
// ball: graze path (u = seconds from contact), harder strike, next delivery
const gz=u=>{const a=Math.abs(u);return [5.93+(u<0?1.4:2.6)*a*(1+.2*a),Math.max(1.43,12+.8*u-.3*u*u),-2.4*u*(1+.15*a),-8*u]};
const sb=t=>{const u=t-74.5,a=Math.abs(u);return u<0?[3.78,25.8+a*(1+.2*a),2.15+9*a*(1+.15*a),12*u]:[3.78+2.2*u,Math.max(1.43,25.8+2*u-8*u*u),2.15+5*u,12*u]};
const ball=t=>t<3?gz(t):t>=13&&t<20.1?gz((17.4-t)*.5):t>=70&&t<80.5?sb(t):t>=95&&t<97.5?[.6,15-.5*(t-95),6+(97.5-t)*3.5,7*t]:0;
const post=t=>{if(t<1.4){const e=Math.exp(-4*t);return [.05*e*Math.sin(40*t),0,.012*e*Math.sin(34*t)]}if(t>=27.3&&t<29.8){const e=S((t-27.3)/1.3)*(1-S((t-29.2)/.5));return [1.2*e,6.5*e,.22*e]}if(t>=74.5&&t<77){const q=t-74.5,f=Math.exp(-1.8*q)*(1-Math.exp(-30*q));return [.5*f*Math.cos(9*q),0,.16*f*Math.cos(9*q+.8)]}};
const soil=t=>(t>=9&&t<11.6)||(t>=27.25&&t<29.9);
const cut=t=>t>=48.8&&t<69.3?.9*(1-S(t-48.8)):t>=83.4&&t<93.3?.9-.64*S(t-83.4):undefined;
// layered camera: keyed orbit + drift, amber follow-track, ball-flight dolly
const rig=t=>{const [az,el,d,x,y,z]=view(t),A=(az+Math.sin(t*.8))*D,E=(el+.5*Math.sin(t*.55+1))*D,off=[d*Math.sin(A)*Math.cos(E),d*Math.sin(E),d*Math.cos(A)*Math.cos(E)];let T=[x,y,z];
const wa=S((t-74.55)/.5)*(1-S((t-80.8)/2.2));if(wa>0){const m=amber(t);T=T.map((v,i)=>L(v,m[i],wa))}
let c=T.map((v,i)=>v+off[i]);
const w=S((t-69.8)/.9)*(1-S((t-74)/.7));if(w>0){const b=sb(t),bt=[3.8,24.5,0],s=S((t-70.2)/3.8),bo=[1.3,2.6,17];c=c.map((v,i)=>L(v,b[i]+bo[i],w));T=T.map((v,i)=>L(v,L(b[i],bt[i],s),w))}
return [c,T]};
const aE=t=>{const a=amber(t);return [a[0]+2.155*Math.cos(a[3]),a[1]+2.155*Math.sin(a[3])+.7,0]},aC=t=>{const a=amber(t);return [a[0],a[1]+.9,a[2]]};
// one annotation at a time; each clears before the next begins
const N=[[6.5,7.7,[['BAIL',[-1.89,28.9,0],110],['BAIL',[1.89,28.9,0],370]]],[8,9,[['BOTH BAILS ON',[0,28.9,0],240]]],[9.5,10.9,[['STUMPS STILL PLANTED',[0,-2.5,0],240]]],[11.2,12.8,[['NOT BOWLED',[0,28.5,0],240]]],[14,16.6,[['MOVED, STILL ON',[0,29,0],240]]],[17,18.3,[['BALL HITS WOOD',[5.93,12,0],240]]],[20.6,22.6,[['MOVED IS NOT REMOVED',[0,29,0],240]]],[24.9,27.1,[['OFF THE TOPS = REMOVED',aC,240]]],[27.6,29.6,[['STUMP OUT OF GROUND',[5,2.5,0],240]]],[32,33.5,[['ROCKS, RATTLES',aC,240]]],[33.7,35.8,[['SETTLES IN GROOVE',aC,240]]],[36.1,38.3,[['WICKET STILL STANDING',[0,28.5,0],240]]],[38.7,41.6,[['HIT STUMP, NOT BROKEN',[3.78,14,0],240]]],[44.4,48.4,[['ONE END UP',aE,240]]],[50.8,53.7,[['FAR END RESTS IN GROOVE',[0,27.9,0],240]]],[54,55,[['DAYLIGHT UNDER ONE END',[3.4,28.4,0],240]]],[55.3,58.1,[['STILL SUPPORTED',[0,27.9,0],240]]],[58.3,60.3,[['STILL ON THE TOPS',[0,27.9,0],240]]],[60.8,64.3,[['REMOVED = CLEAR OF BOTH',[1.89,34,0],240]]],[64.8,68.8,[['LIFTED END: WICKET STANDS',aE,240]]],[75,76.7,[['BOTH ENDS LEAVE GROOVES',aC,240]]],[77,78.8,[['LIFTS CLEAR OF TOPS',aC,240]]],[79.3,80.8,[['DROPS ON TURF',aC,240]]],[83.5,85.9,[['PALE END STILL SEATED',[0,28.4,0],240]]],[86.2,88.5,[['AMBER HALF EMPTY',[1,28.2,0],240]]],[88.9,93,[['BAIL REMOVED = WICKET BROKEN',[.8,28.3,0],240]]],[94.95,97.3,[['NEXT BALL',t=>ball(t)||[0,12,0],240]]]];
const SM=[[-1,3.2,'SLOW MOTION - ILLUSTRATIVE'],[13,20.1,'REVERSE REPLAY - SLOW MOTION - ILLUSTRATIVE'],[22.9,36,'SLOW MOTION - ILLUSTRATIVE'],[70,81,'SLOW MOTION - ILLUSTRATIVE'],[95,97.4,'SLOW MOTION - ILLUSTRATIVE']];
const HIT=[[0,[5.93,12,0]],[17.4,[5.93,12,0]],[74.5,[3.78,25.8,2.15]]];
const tx=(g,s,x,y,w)=>{g.lineWidth=w;g.strokeStyle='#f6f0e2';g.strokeText(s,x,y);g.fillStyle='#2b2118';g.fillText(s,x,y)};
export function draw(g,t){
const [c,T]=rig(t),o={cam:c,target:T,f:500,amber:amber(t),pale:pale(t)},b=ball(t),q=post(t),k=cut(t);
if(b)o.ball=b;if(q)o.post=q;if(k!==undefined)o.cut=k;if(soil(t))o.soil=true;
const p=wicket(g,o);if(typeof p!=='function')return;
g.save();g.lineJoin='round';g.lineCap='round';
for(const [h,a] of HIT){const r=Math.abs(t-h);if(r<.35){const [x,y,s]=p(...a);g.globalAlpha=1-r/.35;g.strokeStyle='#2b2118';g.lineWidth=2;g.beginPath();for(let i=0;i<8;i++){const an=i*.785+.3,r0=(1.8+r*4)*s,r1=(3+r*8)*s;g.moveTo(x+r0*Math.cos(an),y+r0*Math.sin(an));g.lineTo(x+r1*Math.cos(an),y+r1*Math.sin(an))}g.stroke()}}
if(t>=60.6&&t<64.4){const f=Math.min(C((t-60.6)/.3),C((64.4-t)/.3)),A=p(-.265,34,0),B=p(4.045,34,0),a=Math.atan2(B[1]-A[1],B[0]-A[0]),r=.62*A[2];g.globalAlpha=f;g.beginPath();g.arc(B[0],B[1],r,a-1.5708,a+1.5708);g.arc(A[0],A[1],r,a+1.5708,a+4.7124);g.closePath();g.fillStyle='rgba(224,150,28,.4)';g.fill();g.setLineDash([6,4]);g.strokeStyle='#8a4f06';g.lineWidth=1.8;g.stroke();g.setLineDash([]);const u0=p(1.89,29.3,0),u1=p(1.89,32.6,0);g.strokeStyle='#2b2118';g.lineWidth=2;g.beginPath();g.moveTo(u0[0],u0[1]);g.lineTo(u1[0],u1[1]);g.moveTo(u1[0]-5,u1[1]+8);g.lineTo(u1[0],u1[1]);g.lineTo(u1[0]+5,u1[1]+8);g.stroke()}
g.font='bold 20px sans-serif';g.textAlign='center';g.textBaseline='middle';
for(const [a,z,it] of N){if(t<a||t>z)continue;g.globalAlpha=Math.min(C((t-a)/.2),C((z-t)/.2));for(const [s,an,lx] of it){const [x,y]=p(...(typeof an==='function'?an(t):an));g.strokeStyle='#f6f0e2';g.lineWidth=4;g.beginPath();g.moveTo(lx,574);g.lineTo(x,y);g.stroke();g.strokeStyle='#2b2118';g.lineWidth=1.6;g.stroke();g.fillStyle='#2b2118';g.beginPath();g.arc(x,y,3.2,0,6.283);g.fill();tx(g,s,lx,588,5)}}
g.font='bold 15px sans-serif';
for(const [a,z,s] of SM)if(t>=a&&t<z){g.globalAlpha=Math.min(C((t-a)/.2),C((z-t)/.2),1);tx(g,s,240,94,4)}
g.globalAlpha=1;g.restore()}
