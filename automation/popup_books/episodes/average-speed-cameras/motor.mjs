export function stage(g,t){
 const ink='#14373d',paper='#fff5de',amber='#ffb733',red='#ec5038',teal='#0a9e91'
 const u=(a,b)=>{let k=Math.min(1,Math.max(0,(t-a)/(b-a)));return k*k*(3-2*k)}
 function box(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
 function dot(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
 function line(c,w,...pts){g.lineWidth=w;g.strokeStyle=c;g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.stroke()}
 function poly(c,...pts){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=c;g.fill()}
 function label(s,x,y,size=22){g.font='bold '+size+'px sans-serif';g.textAlign='center';g.textBaseline='middle';g.strokeStyle=paper;g.lineWidth=5;g.lineJoin='round';g.strokeText(s,x,y);g.fillStyle=ink;g.fillText(s,x,y)}
 function car(x,y,s,v,spin){
 g.save();g.translate(x,y);g.scale(s,s)
 g.fillStyle='#102f3b55';g.beginPath();g.ellipse(0,69,99,13,0,0,7);g.fill()
 const d=55*v
 g.translate(-d/2,0)
 for(let z of [-1,1]){
 const a=z*76
 box(a-11,24,22,46,ink)
 if(z*v>0){
 poly('#08746e',[a,0],[a+0.84*d,-39],[a+d,-6],[a+d,23],[a,56])
 for(let [b,r,h] of [[a+d,11,20],[a+9*z,16,49]]){
 g.save();g.translate(b,h);g.scale(.32*Math.abs(v),1);dot(0,0,r+5,ink);dot(0,0,r,'#cde2df');g.rotate(spin);line(ink,4,[-r,0],[r,0]);line(ink,4,[0,-r],[0,r]);g.restore()
 }
 }}
 poly('#08746e',[-85,3],[-50,-59],[-40+d,-70],[46+d,-70],[61+d,-47],[85,4])
 poly('#54d5ba',[-55,-57],[-39+d,-70],[45+d,-70],[55,-57])
 poly(ink,[-75,3],[-48,-51],[48,-51],[75,3])
 poly('#7cb8be',[-62,-5],[-43,-44],[42,-44],[61,-5])
 poly('#b8e4df',[-37,-44],[-4,-44],[-35,-5],[-60,-5])
 line(ink,4,[0,-4],[28,-20])
 box(-90,0,180,54,teal);box(-90,0,180,6,'#40d5bd')
 for(let a of [-83,49]){box(a,10,34,17,ink);box(a+2,12,30,13,red);box(a+5,15,24,3,'#ffb580')}
 box(-88,45,176,11,ink);box(-37,12,74,25,amber)
 g.font='bold 13px sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillStyle=ink;g.fillText('DEMO • A',0,25)
 g.restore()
 }
 function road(p,c,h,v){
 const horizon=285+24*c,van=242+v*70,back=p*(1-c)-.24-1.35*c
 function pos(z){let q=1/(1+(z-back)*1.85);return [van-v*100*q,horizon+(248+170*c)*q,q]}
 const [xx,yy,q]=pos(p)
 box(0,0,480,855,paper)
 for(let j=0;j<3;j++){let arr=[];for(let x=-5;x<490;x+=4)arr.push([x,horizon+3+j*18-24*Math.sin(x*.017+j*4+p*(j+1))]);poly(['#d3e4cf','#b3d5ba','#75b3a2'][j],...arr,[490,870],[-5,870])}
 const near=back-.33
 const point=(z,l)=>{let [x,y,k]=pos(z);return [x+k*l,y]}
 function strip(a,b,l,r,c){poly(c,point(a,l),point(b,l),point(b,r),point(a,r))}
 strip(near,80,-244,244,'#435763')
 for(let f of [-1,1]){strip(near,80,219*f,226*f,paper);strip(near,80,244*f,254*f,'#eab153')}
 for(let i=45;i>=-20;i--){
 let z=i*.155;if(z<near)continue
 let [x,y,k]=pos(z);strip(z,z+.07,106,114,paper)
 let side=i%2===0?1:-1,X=x+side*282*k
 box(X-5*k,y-45*k,10*k,45*k,paper);box(X-5*k,y-40*k,10*k,10*k,red)
 if(i%3===0){let b=x+side*360*k;box(b-6*k,y-90*k,12*k,90*k,ink);dot(b,y-113*k,46*k,'#286862');dot(b-12*k,y-132*k,31*k,'#459881')}
 }
 function mast(z){
 if(z<near)return
 let [x,y,k]=pos(z);if(z===0&&p>0)x-=Math.pow(p/.29,2)*550;g.save();g.translate(x,y);g.scale(k,k)
 box(-295,-185,25,185,ink);box(-290,-182,6,182,'#91a4a4')
 box(-295,-200,349,17,ink);box(-285,-196,336,4,'#95b7b8')
 box(-48,-212,96,72,amber);box(-54,-215,108,12,ink);dot(0,-174,27,ink);dot(0,-174,17,'#336272');dot(5,-180,7,'#d4faf3')
 if(Math.abs(z-p)<.084){line('#f8c747',4,[0,-145],[-60,-12],[60,-12],[0,-145])}
 g.restore()
 }
 if(p<=2)mast(2);if(p<=0)mast(0)
 car(xx,yy-34*q,q*(.95+.42*h+.9*c),v,90*p)
 if(p>0&&p<.29)mast(0);if(p>2)mast(2)
 }
 function time(sec,x,y,s=1){
 g.save();g.translate(x,y);g.scale(s,s);dot(0,0,45,ink);dot(0,0,41,paper)
 for(let i=0;i<12;i++){g.rotate(Math.PI/6);box(-1.5,-39,3,6,ink)}
 let r=sec*Math.PI/30;line(red,4,[0,0],[31*Math.sin(r),-31*Math.cos(r)]);dot(0,0,5,ink)
 let k=Math.floor(sec);label(Math.floor(k/60)+':'+String(k%60).padStart(2,'0'),0,61,22);g.restore()
 }
 function track(p,x,y,w,c){box(x-w/2,y-5,w,10,paper);box(x-w/2,y-5,p*w/2,10,c);for(let i=-1;i<2;i++)dot(x+i*w/2,y,8,ink);car(x+(p-1)*w/2,y-12,.25,0,p*45)}
 box(0,0,480,855,paper);return {u,box,line,dot,label,car,road,time,track}
}
