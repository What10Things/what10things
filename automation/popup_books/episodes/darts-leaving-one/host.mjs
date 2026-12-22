const order=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5],step=Math.PI/10;
export function hostFor(g,assetChoice){
 const ink='#153946', jade='#158471', red='#c74838', steel='#acb8bc', gold='#efb63d', paper='#fff1d2';
 function text(s,x,y,n,c=ink,w=365){g.save();g.font='bold '+n+'px "DejaVu Sans"';g.textAlign='center';g.textBaseline='middle';g.fillStyle=c;g.fillText(String(s),x,y,w);g.restore()}
 function disc(x,y,r,c){g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.fillStyle=c;g.fill()}
 function poly(c,...a){g.fillStyle=c;g.beginPath();g.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)g.lineTo(a[i],a[i+1]);g.closePath();g.fill()}
 function dart(x,y,a=0,k=1){
 g.save();g.translate(x,y);g.rotate(a);g.scale(k,k);
 poly(ink,0,0,30,-5,56,-5,59,-2,95,-2,95,2,59,2,56,5,30,5);
 poly(steel,0,0,30,-2,30,2);
 poly('#75959b',28,-3,55,-4,55,3,28,3);poly('#e6edef',30,-3,54,-3,54,0,30,0);
 for(let i=31;i<=54;i+=4){g.fillStyle=ink;g.fillRect(i,-4,1,8)}
 poly('#97622d',72,0,93,-15,108,-11,104,0,108,11,93,15);
 poly(gold,72,0,94,-14,107,-10,103,0);poly('#e28e22',72,0,94,14,107,10,103,0);
 poly('#ffdc74',72,0,102,-3,106,0,102,3);g.restore()}
 function pos(x,y,r,tilt,n,d=133){let a=order.indexOf(n)*step;return [x+Math.sin(a)*r*tilt*d/170,y-Math.cos(a)*r*d/170]}
 function board(x,y,r,tilt=1,hits=[]){
 g.save();g.translate(x,y);g.scale(r/170,r/170);disc(0,8,202*tilt,'#16354037');g.scale(tilt,1);
 disc(-7,6,199,'#0f2530');disc(0,0,200,'#243c43');disc(0,0,171,'#ced1b8');
 for(let i=0;i<20;i++){let a=i*step-Math.PI/2,b=a-step/2,e=a+step/2;
 for(let [low,high,c] of [[0,99,i%2?paper:'#24252b'],[99,107,i%2?jade:red],[107,162,i%2?paper:'#24252b'],[162,170,i%2?jade:red]]){
 g.beginPath();g.arc(0,0,high,b,e);if(low)g.arc(0,0,low,e,b,true);else g.lineTo(0,0);g.closePath();g.fillStyle=c;g.fill();g.strokeStyle='#cbbaa0';g.lineWidth=.83;g.stroke()}
 text(order[i],184*Math.cos(a),184*Math.sin(a),17,'#fff4db',39)}
 disc(0,0,16.3,steel);disc(0,0,15.9,jade);disc(0,0,6.8,steel);disc(0,0,6.35,red);g.restore();
 for(let n of hits)dart(...pos(x,y,r,tilt,n),1.17,.63*r/170)}
 function hand(x,y,k=1,o=0){
 g.save();g.translate(x,y);g.scale(k,k);const skin='#ca7952',lit='#eeaa7a';
 poly(skin,72,-23,115,-29,157,-3,254,5,254,74,133,56,81,32);poly(ink,148,-3,255,1,255,76,137,57);
 function finger(x0,y0,x1,y1,x2,y2,w){
 g.lineCap='round';g.beginPath();g.moveTo(x0,y0);g.quadraticCurveTo(x1,y1,x2,y2);g.lineWidth=w+2;g.strokeStyle='#9e533d';g.stroke();g.lineWidth=w;g.strokeStyle=lit;g.stroke()}
 for(let i=0;i<3;i++)finger(116+i*10,18,111+i*10,49,76+i*12-o*19,16+i*6+o*15,18);
 finger(114,-16,78,-56-20*o,46-30*o,-11-27*o,22);
 if(o<.5)dart(0,0,0,1);finger(115,20,83,34+15*o,54-14*o,9+30*o,23);
 g.restore()}
 function plate(){assetChoice.draw(g,0,0,480,480*16/9,'cover')}
 return {dart,text,hand,pos,plate,board}
}
