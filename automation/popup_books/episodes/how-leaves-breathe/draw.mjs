import {createCanvas} from '@napi-rs/canvas';
import {writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const save=(name,data)=>writeFileSync(fileURLToPath(new URL(name,import.meta.url)),data);
const labels=['Twin lenses','Two strips of skin','Measure the gap'];
const views=['Two pores in one field seen side by side','Stacked skin samples with width callouts','End-on ruler through horizontal pores'];
let designs=[];
for(let i=0;i<3;i++){
 const c=createCanvas(1080,1920),g=c.getContext('2d');
 const navy='#182147',sun='#ffcc39',ice='#fff1d2';
 function oval(x,y,w,h,f){g.beginPath();g.ellipse(x,y,w,h,0,0,2*Math.PI);g.fillStyle=f;g.fill()}
 function txt(t,x,y,s,col=ice){g.fillStyle=col;g.font='bold '+s+'px sans-serif';g.textAlign='center';g.fillText(t,x,y)}
 g.fillStyle=navy;g.fillRect(0,0,1080,1920);
 for(let j=0;j<2;j++){
 const x=i?540:286+j*508,y=i?380+j*616:648,scale=[9.4,10.3,11][i];
 g.save();g.translate(x,y);
 if(i===0){oval(0,0,250,269,'#324578');oval(0,0,236,250,'#12625c')}
 if(i===1){g.save();g.beginPath();g.roundRect(-504,-258,1008,516,110);g.clip();g.fillStyle='#143e59';g.fillRect(-504,-258,1008,516);for(let a=-3;a<4;a++)for(let b=-2;b<3;b++){g.save();g.translate(a*193+32*Math.sin(b*3.4+a),b*154);g.rotate(Math.cos(a+b)*.38);g.fillStyle=(a+b)%2?'#135763':'#1a696b';g.beginPath();g.roundRect(-91,-75,183,142,42);g.fill();g.restore()}g.restore()}
 if(i===2){g.fillStyle='#374571';for(let a=-8;a<=8;a++){g.fillRect(a*55,-259,3,518);g.fillRect(-440,a*55,880,3)}g.rotate(Math.PI/2)}
 g.scale(scale,scale);
 const len=j?47:45,L=j?22:17,w=j?12.5:2;
 oval(0,0,w/2,L/2,'#071331');
 for(let side of [-1,1]){
 g.save();g.scale(side,1);
 g.beginPath();g.moveTo(0,-L/2);
 g.bezierCurveTo(0,-len/2,2,-len/2,4,-len/2);
 g.bezierCurveTo(w/2+12,-len/2,w/2+15,-11,w/2+15,0);
 g.bezierCurveTo(w/2+15,11,w/2+12,len/2,4,len/2);
 g.bezierCurveTo(2,len/2,0,len/2,0,L/2);
 g.ellipse(0,0,w/2,L/2,0,Math.PI/2,-Math.PI/2,true);
 g.closePath();g.fillStyle=side>0?'#47ce91':'#72dfa9';g.fill();
 for(let a=-2;a<=2;a++)oval(w/2+8-1.1*a*a,7*a,1.65,2.3,'#187263');
 g.restore()}
 g.fillStyle=sun;g.fillRect(-w/2,-.35,w,.7);
 for(let sign of [-1,1])g.fillRect(sign*w/2-.32,-1.9,.64,3.8);
 g.restore();txt(j?'12.5 µm':'2 µm',x,y+(i?343:366),i?65:74,sun)}
 if(!i){txt('ONE PORE',540,222,86);txt('Same scale',540,1175,56)}
 if(i===2)txt('Width',540,89,61);
 const file='view'+i+'.png';save(file,c.toBuffer('image/png'));designs.push({label:labels[i],file,view:views[i],source:'What10Things original broad bean illustration',license:'Project artwork',source_url:'https://pmc.ncbi.nlm.nih.gov/articles/PMC5637902/'})
}
save('designs.json',JSON.stringify({designs},null,2))
