// A soft-focus practical set, painted once and reused behind the moving leaves.
export function workshop(g) {
 let seed=401;const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 function gradient(x,y,X,Y,stops){const v=g.createLinearGradient(x,y,X,Y);stops.forEach(([p,c])=>v.addColorStop(p,c));return v}
 function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
 function dot(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
 function radial(x,y,r,a,b){let v=g.createRadialGradient(x,y,0,x,y,r);v.addColorStop(0,a);v.addColorStop(1,b);dot(x,y,r,v)}
 g.save();g.filter='blur(5px)';
 rect(-15,-15,510,335,gradient(0,0,460,280,[[0,'#dec599'],[.42,'#dac8a8'],[.76,'#8a9287'],[1,'#525c5a']]));
 for(let i=0;i<6;i++)rect(-22+i*99,-5,6,270,'#998d78');for(let i=0;i<3;i++)rect(-10,i*86+17,500,5,'#a69c87');
 for(let i=0;i<41;i++){let x=rand()*490,y=rand()*115;radial(x,y,8+rand()*18,'rgba(255,233,170,.65)','rgba(255,226,151,0)')}
 rect(-10,218,510,29,'#785b48');
 // Stacked art books with printed spines, beside a ceramic pencil pot.
 for(let j=0;j<5;j++){let x=-50+rand()*12,y=221-j*17;rect(x,y,138-j*4,14,['#925a4b','#dfbd78','#437b75','#c59d7c','#526879'][j]);rect(x+10,y+4,58,2,'#ded0af')}
 for(let j=0;j<13;j++){let x=395+j*4;g.save();g.translate(x,199);g.rotate((j-6)*.055);let h=73+rand()*56;rect(-2,-h,5,h,['#946048','#8c9a92','#b58455','#534c49'][j%4]);rect(-2,-h,5,12,'#bead91');g.fillStyle='#59483f';g.beginPath();g.ellipse(0,-h-4,3,9,0,0,7);g.fill();g.restore()}
 rect(386,178,68,61,gradient(386,0,454,0,[[0,'#687873'],[.45,'#c3c2a7'],[1,'#737d6c']]));
 g.restore();
 rect(0,244,480,610,gradient(0,240,180,854,[[0,'#917765'],[.23,'#ae8d6c'],[.65,'#80634e'],[1,'#513d34']]));
 for(let j=0;j<740;j++){let y=245+rand()*621,xx=rand()*530-30;g.beginPath();g.moveTo(xx,y);g.bezierCurveTo(xx+40,y-2,xx+80,y+4,xx+80+95*rand(),y+3);g.strokeStyle=rand()>.53?'rgba(55,33,27,.10)':'rgba(255,227,183,.10)';g.lineWidth=.45+rand();g.stroke()}
 let shade=gradient(0,0,0,854,[[0,'rgba(19,28,29,.05)'],[.46,'rgba(20,22,24,0)'],[.73,'rgba(26,25,26,.16)'],[1,'rgba(16,24,28,.66)']]);rect(0,0,480,854,shade);
}
