const ink='#152d38', white='#fff6df', red='#d63430',gold='#ffa728', step=Math.PI/10
export function stage(g,t){
 const u=(a,b)=>{let f=Math.min(1,Math.max(0,(t-a)/(b-a)));return f*f*(3-2*f)}
 const poly=(c,ps)=>{g.fillStyle=c;g.beginPath();g.moveTo(...ps[0]);for(let p of ps.slice(1))g.lineTo(...p);g.closePath();g.fill()}
 const line=(c,w,a,b)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()}
 const dot=(x,y,r,c)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
 const label=(s,x,y,n=22)=>{g.save();g.font='bold '+n+'px DejaVu Sans';g.textAlign='center';g.textBaseline='middle';let w=Math.min(386,Math.min(x,460-x)*2-12,g.measureText(s).width+22);g.fillStyle=ink;g.beginPath();g.roundRect(x-w/2,y-n*.78,w,n*1.56,7);g.fill();g.fillStyle=white;g.fillText(s,x,y+1,w-14);g.restore()}
 function arrow(x,y,X,Y){let a=Math.atan2(Y-y,X-x);line(gold,4,[x,y],[X,Y]);poly(gold,[[X,Y],...[a+.5,a-.5].map(q=>[X-13*Math.cos(q),Y-13*Math.sin(q)])])}
 function camera(x,y,s,a,b){
  let C=Math.cos(a),S=Math.sin(a),B=Math.cos(b),D=Math.sin(b)
  return (i,j,z=0)=>{let r=i*C+z*S,v=z*C-i*S,k=s*360/Math.max(50,360-v*B+j*D);return [x+k*r,y-k*(j*B+v*D)]}
 }
 function dart(P,i,j,l,r){
  let at=(z,a=0,radius=0)=>P(i+radius*Math.cos(a+r),j+radius*Math.sin(a+r),l+z)
  function cone(z,Z,v,w,cols){
   let surfaces=[]
   for(let n=0;n<12;n++){let a=n*Math.PI/6,b=a+Math.PI/6;let points=[at(z,a,v),at(z,b,v),at(Z,b,w),at(Z,a,w)]
    let a0=points[0],a1=points[1],a2=points[2];if((a1[0]-a0[0])*(a2[1]-a0[1])-(a1[1]-a0[1])*(a2[0]-a0[0])<0)continue
    poly(cols[Math.floor((Math.cos(a+r+1)+1)*.499*cols.length)],points)
   }
  }
  let metal=['#32444a','#799097','#c6d8d8','#fff1cc']
  line(ink,3,at(0),at(27));cone(0,7,.05,1,metal);cone(7,26,1,1,metal);cone(26,30,1,3.4,metal)
  cone(30,66,3.4,3.4,['#764121','#bc732d','#e39935','#ffd578'])
  for(let z=31;z<66;z+=3)cone(z,z+.85,3.55,3.55,['#412e21','#7b502d','#a25e25'])
  cone(66,70,3.4,1.5,metal);cone(70,114,1.5,1.5,metal)
  for(let k=0;k<4;k++){let a=k*Math.PI/2;poly([red,gold,'#af3124','#fdd077'][k],[at(91),at(107,a,14),at(123,a,13),at(128)])}
 }
 function bed(x,y,s,a,b,dx=0,dy=0,lift=1000,roll=0){
  let P=camera(x,y,s,a,b),pt=(r,q,z=0)=>P(r*Math.sin(q),r*Math.cos(q)-164.5,z)
  function band(low,hi,left,right,c,z=0,n=16){
   let pp=[];for(let i=0;i<=n;i++)pp.push(pt(hi,left+(right-left)*i/n,z));for(let i=n;i>=0;i--)pp.push(pt(low,left+(right-left)*i/n,z));poly(c,pp)
  }
  for(let i=0;i<5;i++)band(.01,225,-Math.PI,Math.PI,i===4?'#1a2a32':'#b18a5e',i*6-24,128)
  for(let i=-9;i<=10;i++){
   let m=i*step,L=m-step/2,R=m+step/2,f=i%2?white:'#20262a',v=i%2?'#12856c':red
   band(15,170,L,R,f);band(159.75,169.25,L,R,v);band(97.15,106.65,L,R,v)
   let p=pt(15,L),q=pt(170,L);line('#a6b7ba',1.45*s,p,q)
   if(Math.abs(i)<5){let n=[13,6,18,1,20,1,18,4,13][i+4];if(i<0)n=[9,12,5,20][i+3]||14
    let [xx,yy]=pt(189,m);g.save();g.fillStyle=white;g.font='bold '+s*13+'px DejaVu Sans';g.textAlign='center';g.textBaseline='middle';g.fillText(n,xx,yy);g.restore()}
  }
  band(.001,15,-Math.PI,Math.PI,"#12856c",0,96);band(.001,6.5,-Math.PI,Math.PI,red,0,64)
  for(let r of [169.25,159.75,106.65,97.15,15,6.5]){
   band(r-.75,r+.75,-Math.PI,Math.PI,'#92a6ab',.4,192);band(r-.25,r+.18,-Math.PI,Math.PI,'#eeeee3',1.3,192)
  }
  if(lift<300){let a=P(dx,dy);if(lift<1)dot(...a,5,'#0009');dart(P,dx,dy,Math.max(lift,0),roll)}
  return P
 }
 return {bed,arrow,label,u,poly,line,dot,camera,dart}
}
