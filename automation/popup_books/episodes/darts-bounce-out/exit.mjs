const C=(u)=>u<0?0:u>1?1:u,E=(u)=>{u=C(u);return u*u*(3-2*u)},L=(a,b,u)=>a+(b-a)*u;
const K=[[236.469,1.62,240,400],[239.03,2.9,266,430],[240.35,3.05,266,428],[244.8,3.5,266,432],[245.1,3.5,266,432],[249.2,1.62,240,405]];
function cam(t){if(t<=K[0][0])return K[0].slice(1);for(let k=1;k<K.length;k++){if(t<=K[k][0]){const a=K[k-1],b=K[k],u=E((t-a[0])/(b[0]-a[0]));return[L(a[1],b[1],u),L(a[2],b[2],u),L(a[3],b[3],u)]}}return K[K.length-1].slice(1)}
export function paint(g,t,i,p,dart,wd,fib){
const[s,fx,fy]=cam(t);
g.save();g.fillStyle='#f7f6ee';g.fillRect(0,0,480,854);
g.beginPath();g.rect(0,105,480,490);g.clip();
/* parallax grid, far layer */
g.save();g.translate(240,376);g.scale(1+(s-1)*0.45,1+(s-1)*0.45);g.translate(-fx*0.8-48,-fy*0.8-40);
g.strokeStyle='rgba(120,130,125,0.16)';g.lineWidth=0.8;
for(let x=-200;x<=760;x+=40){g.beginPath();g.moveTo(x,-200);g.lineTo(x,900);g.stroke()}
for(let y=-200;y<=900;y+=40){g.beginPath();g.moveTo(-200,y);g.lineTo(760,y);g.stroke()}
g.restore();
/* main layer */
g.save();g.translate(240,376);g.scale(s,s);g.translate(-fx,-fy);
fib(g,430,266,459,-120);
wd(g,240,380);
/* gap */
const c=E((t-241.4)/3.4),w=(7+13*E((t-239.15)/.6))*(1-c)+1.5*c,d=32*(1-0.85*c);
const gr=g.createLinearGradient(0,430,0,430+d);gr.addColorStop(0,'#3a3222');gr.addColorStop(1,'#14100a');
g.fillStyle=gr;g.beginPath();g.moveTo(266-w/2,430);g.lineTo(266+w/2,430);g.lineTo(266+0.6*c,430+d);g.lineTo(266-0.6*c,430+d);g.closePath();g.fill();
g.strokeStyle='rgba(247,246,238,0.55)';g.lineWidth=0.5;g.beginPath();g.moveTo(266-w/2,430);g.lineTo(266,430+d);g.stroke();
/* gold fibres flexing back across the gap */
if(t>241.3){g.lineCap='round';for(let k=0;k<7;k++){const y=432+k*3.8,hw=(w/2+5)*(1-(y-430)/(d+6)*0.5)+2,reach=C(c*1.15-k*0.05),sag=(1-c)*(7+k);
g.strokeStyle=k%2?'#d4b13a':'#c29a1c';g.lineWidth=0.9+0.2*(k%3);
g.beginPath();g.moveTo(266-hw-3,y-1);g.quadraticCurveTo(266-hw+(2*hw+6)*reach*0.5,y+sag,266-hw+(2*hw+6)*reach,y+sag*0.3);g.stroke();
g.beginPath();g.moveTo(266+hw+3,y+1);g.quadraticCurveTo(266+hw-(2*hw+6)*reach*0.5,y+sag*1.1,266+hw-(2*hw+6)*reach,y+sag*0.4);g.stroke()}}
/* dart */
if(t<240.4){const u=E((t-239.15)/1.2),ty=459-360*u*u,tx=266+5*Math.sin(u*2.2),tilt=0.1*u;
g.save();g.translate(tx,ty);g.rotate(tilt);dart(g,0,0,Math.PI/2,0);g.restore()}
g.restore();
/* foreground fibre depth layer */
g.save();g.translate(240,376);g.scale(s*1.35,s*1.35);g.translate(-fx,-fy);
g.strokeStyle='rgba(201,162,39,0.22)';g.lineWidth=1.4;g.lineCap='round';
for(let k=0;k<9;k++){const x=fx-150+k*38+((k*37)%11),y=fy+90+((k*53)%40);g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+10,y-18,x+4+(k%3)*6,y-44);g.stroke()}
g.restore();
g.restore()}
