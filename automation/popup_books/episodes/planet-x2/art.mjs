export function illustrate({P,L,R,pp,ellipse,obj,T,cue,dark,cream,gold}) {
  const navy='#173647', blue='#4d7f91', ice='#b8ddd5', rust='#c46f54', ink='#273943';
  const orbit=(rx,ry,cy=0)=>Array.from({length:57},(_,i)=>{
    const a=i*Math.PI*2/56;
    return [rx*Math.cos(a),cy+ry*Math.sin(a)];
  });
  const star=(x,y,r)=>Array.from({length:10},(_,i)=>{
    const a=i*Math.PI/5-Math.PI/2, q=i%2?r*.42:r;
    return [x+q*Math.cos(a),y+q*Math.sin(a)];
  });
  const cover=[P(ellipse(0,0,23,23),gold),L(orbit(76,36),1.6,cream),P(ellipse(72,-13,9,9),navy),L(pp(-35,-5,-9,-26,27,-28,58,-17),2,rust)];
  for(let i=0;i<16;i++)cover.push(P(star(-90+(i*37)%180,-62+(i*29)%105,i%4?1.1:2),i%3?cream:gold,.4));

  function space(pg,start){
    const marks=[P(pp(-207,0,-207,-146,207,-146,207,0),navy)];
    for(let i=0;i<58;i++)marks.push(P(ellipse(-195+(i*67)%391,-137+(i*43)%128,i%7?1:1.8,i%7?1:1.8),i%3?cream:gold,.3));
    const a=obj(pg,0,-6,start,.9,marks);a.ground=true;
  }
  space(0,T[1]);space(1,T[5]);

  const solar=[P(ellipse(-111,-59,18,18),gold),L(orbit(55,23,-59),1,cream),L(orbit(91,39,-59),1.2,'#8fb1b7'),L(orbit(145,62,-59),1.5,ice)];
  solar.push(P(ellipse(-56,-59,4,4),'#7fa89f'),P(ellipse(-20,-59,6,6),blue),P(ellipse(34,-59,8,8),'#416a84'));
  obj(0,95,50,T[1]+.2,2.1,solar);
  obj(0,-75,115,cue('footprints')-.3,1.4,[P(ellipse(0,-25,12,12),'#283a46'),L(pp(-41,-4,-18,-18,0,-25,23,-31,47,-20),2.4,rust)]);

  const sedna=[L(orbit(94,34,-52),1.7,ice),L(pp(-96,-52,-47,-84,25,-86,84,-64),2.2,rust),P(ellipse(-96,-52,6,6),gold),P(ellipse(82,-65,5,5),'#d38a63')];
  obj(0,18,77,cue('Sedna is')-.25,2.3,sedna);
  obj(0,-91,145,cue('thirty times')-.15,1.4,[P(ellipse(0,-20,10,10),'#416a84'),L(pp(-52,-20,52,-20),1.2,cream),P(ellipse(49,-20,3,3),gold)]);

  const timeline=[L(pp(-182,-8,180,-8),2.3,cream),P(ellipse(-176,-8,6,6),gold),P(ellipse(176,-8,6,6),rust)];
  for(let i=0;i<9;i++)timeline.push(L(pp(-176+i*44,-15,-176+i*44,-2),1,ice));
  obj(1,0,128,cue('four point five')-.2,2.1,timeline);
  for(let i=0;i<4;i++)obj(1,-120+i*80,43,cue('four known giant')+.15+i*.2,1.1,[P(ellipse(0,-23,11+i*2,11+i*2),['#d7b47b','#c9825a','#71a6ab','#416a84'][i])]);
  for(let i=0;i<8;i++)obj(1,-158+i*44,88,cue('fifteen hundred')+.2+i*.07,1,[P(ellipse(0,-13,3+(i%3),3+(i%3)),i%2?ice:cream)]);
  obj(1,-118,155,cue('thrown out')-.25,1.3,[P(ellipse(0,-18,11,11),rust),L(pp(-8,-19,21,-38,56,-59),3,gold)]);

  const scale=[P(ellipse(-174,-30,15,15),gold),L(pp(-155,-30,178,-30),2.4,cream),P(ellipse(-124,-30,4,4),blue),P(ellipse(160,-30,9,9),'#263946')];
  for(let i=0;i<10;i++)scale.push(L(pp(-152+i*34,-37,-152+i*34,-23),1,ice));
  obj(1,0,39,cue('one metre apart')-.25,2.4,scale);

  const tug=[L(orbit(118,53,-41),1.5,ice),L(orbit(89,29,-41),1.2,'#769ca6'),P(ellipse(105,-62,10,10),'#263946'),P(ellipse(-86,-23,5,5),rust)];
  obj(1,10,91,cue('gentle pull')-.35,2.1,tug);
  for(let i=0;i<5;i++)obj(1,-142+i*70,151,cue('billions of laps')-.1+i*.12,1,[L(pp(-18,-15,0,-25,20,-13),1.4,i%2?gold:ice)]);

  const scope=[P(pp(-92,0,-71,-49,37,-92,57,-61,-48,-21,-61,0),'#879b9d'),P(ellipse(45,-76,29,25),'#34566a'),L(pp(-36,-18,22,0,60,0),5,rust),P(pp(33,-80,55,-86,62,-70,42,-62),'#b5e2dd')];
  obj(1,62,165,cue('Rubin Observatory')-.3,2.2,scope);
  return cover;
}

export function camera(t,T,cue){
  const shots=[
    [T[1],1.38,5,4],[cue('footprints'),1.72,-52,30],[T[3],1.42,0,0],
    [cue('Sedna is'),1.82,26,35],[T[5],1.36,0,0],[cue('four point five'),1.58,0,42],
    [cue('thrown out'),1.75,-72,40],[T[7],1.42,0,0],[cue('one metre apart'),1.75,0,28],
    [T[9],1.44,0,0],[cue('gentle pull'),1.76,12,37],[T[11],1.42,0,0],
    [cue('Rubin Observatory'),1.72,48,48],[cue('honest answer'),1.38,0,0]
  ];
  let out=[1.34,0,0];
  for(const [at,z,x,y] of shots){
    if(t<at)break;
    let u=Math.min(1,(t-at)/1.25);u=u*u*(3-2*u);
    out=out.map((v,i)=>v+([z,x,y][i]-v)*u);
  }
  return {zoom:out[0],x:out[1],y:out[2]};
}

function palette(g,top='#0d2433',bottom='#31566a'){
  const grad=g.createLinearGradient(0,0,0,854);grad.addColorStop(0,top);grad.addColorStop(1,bottom);g.fillStyle=grad;g.fillRect(0,0,480,854);
}
function paper(g,pts,fill='#f3e4c9',shadow=true){
  g.save();if(shadow){g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=12;g.shadowOffsetY=7}
  g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=fill;g.fill();g.strokeStyle='rgba(36,48,53,.7)';g.lineWidth=2;g.stroke();g.restore();
}
function line(g,pts,c='#e9d3a2',w=3,dash=[]){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.strokeStyle=c;g.lineWidth=w;g.setLineDash(dash);g.stroke();g.setLineDash([])}
function circle(g,x,y,r,c,edge='#213540'){paper(g,Array.from({length:32},(_,i)=>[x+r*Math.cos(i*Math.PI/16),y+r*Math.sin(i*Math.PI/16)]),c,false);g.strokeStyle=edge}
function text(g,s,x,y,n=26,c='#f8e9ca',align='center'){g.font=`bold ${n}px sans-serif`;g.textAlign=align;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y)}
function stars(g,seed=1){for(let i=0;i<75;i++){const x=(i*73+seed*31)%480,y=(i*47+seed*17)%650,r=i%11===0?2.2:1;g.fillStyle=i%4?'#d9e6dc':'#eac688';g.fillRect(x,y,r,r)}}
function orbit(g,cx,cy,rx,ry,a,c='#b8ddd5',w=3){g.save();g.translate(cx,cy);g.rotate(a);g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.ellipse(0,0,rx,ry,0,0,Math.PI*2);g.stroke();g.restore()}
function arrow(g,x1,y1,x2,y2,c='#d37b5c'){line(g,[[x1,y1],[x2,y2]],c,5);const a=Math.atan2(y2-y1,x2-x1);paper(g,[[x2,y2],[x2-15*Math.cos(a-.55),y2-15*Math.sin(a-.55)],[x2-15*Math.cos(a+.55),y2-15*Math.sin(a+.55)]],c,false)}

export function cutaway(g,t,T,cue){
  let k=t<T[0]?0:T.length-1;for(let i=0;i<T.length-1;i++)if(t>=T[i]&&t<T[i+1]){k=i;break}
  const local=t-T[k],end=(k+1<T.length?T[k+1]:Infinity)-T[k];
  const visible=k%2===0 || (k%2===1 && local>Math.max(7,end*.48) && local<Math.max(13,end*.72));
  if(!visible)return false;
  palette(g);stars(g,k+2);
  const wobble=Math.sin(t*1.8),pulse=.5+.5*Math.sin(t*2.4);
  if(k<=1){
    text(g,'THE INVISIBLE TUG',240,52,24,'#eac688');
    circle(g,86,331,42,'#e7b96f');
    orbit(g,232,330,178,106,-.18,'#b8ddd5',3);
    const a=2.65+t*.20,x=232+178*Math.cos(a)*Math.cos(.18)-106*Math.sin(a)*Math.sin(.18),y=330+178*Math.cos(a)*Math.sin(-.18)+106*Math.sin(a)*Math.cos(.18);
    circle(g,x,y,12,'#c46f54');circle(g,400,176,24,'#263946');
    arrow(g,374,195,x+12,y-18,'#d37b5c');
    line(g,[[x-112,y+52],[x-55,y+28],[x,y]],'#f3e4c9',3,[8,7]);
    text(g,'seen',x,y+36,18,'#f3e4c9');text(g,'not seen',400,218,18,'#f3e4c9');
  }else if(k<=3){
    text(g,'ONE VERY ODD ORBIT',240,52,24,'#eac688');circle(g,240,305,34,'#e7b96f');
    orbit(g,240,305,126,66,0,'#779fa8',3);text(g,'Neptune',240,398,18,'#b8ddd5');
    orbit(g,240,305,200,120,-.38,'#d37b5c',4);
    const a=-.85+t*.08;circle(g,240+200*Math.cos(a)*Math.cos(.38)-120*Math.sin(a)*Math.sin(-.38),305+200*Math.cos(a)*Math.sin(-.38)+120*Math.sin(a)*Math.cos(.38),10,'#d99772');
    text(g,'Sedna stays far away',240,500,24,'#f3e4c9');
  }else if(k<=5){
    text(g,'REWIND 4.5 BILLION YEARS',240,52,22,'#eac688');
    line(g,[[45,550],[435,550]],'#f3e4c9',5);for(let i=0;i<9;i++)line(g,[[50+i*48,540],[50+i*48,560]],'#b8ddd5',2);
    for(let i=0;i<5;i++){circle(g,85+i*70,310+(i%2)*38,18+i*2,['#c46f54','#d9b777','#74a6aa','#456d88','#283a46'][i]);orbit(g,240,320,65+i*35,28+i*13,i*.08,'rgba(243,228,201,.45)',2)}
    const ex=250+local*22,ey=255-local*16;circle(g,ex,ey,15,'#c46f54');arrow(g,ex-25,ey+20,ex+40,ey-35,'#eac688');text(g,'temporary planet ejected',240,625,20,'#f3e4c9');
  }else if(k<=7){
    text(g,'IF EARTH–SUN = 1 METRE',240,52,23,'#eac688');circle(g,52,295,32,'#e7b96f');circle(g,82,295,7,'#5a8a99');
    line(g,[[84,295],[430,295]],'#f3e4c9',3);circle(g,132,295,11,'#456d88');circle(g,417,295,20,'#263946');
    text(g,'Earth',82,342,17,'#b8ddd5');text(g,'Neptune',132,372,18,'#b8ddd5');text(g,'X2 never closer',417,350,17,'#eac688');
    text(g,'30 m',132,410,30,'#f3e4c9');text(g,'200 m',417,410,30,'#f3e4c9');
    arrow(g,390,235,418,270,'#d37b5c');
  }else if(k<=9){
    text(g,'A TINY TUG, REPEATED',240,52,23,'#eac688');circle(g,240,305,30,'#e7b96f');
    for(let i=0;i<5;i++){orbit(g,240,305,75+i*28,35+i*14,-.15+i*.05,i===4?'#d37b5c':'rgba(184,221,213,.65)',2+i*.3)}
    const a=t*.55;circle(g,240+184*Math.cos(a),305+90*Math.sin(a),11,'#d99772');circle(g,395,172,22,'#263946');
    for(let i=0;i<4;i++)arrow(g,372-i*8,194+i*27,340-i*12,226+i*31,`rgba(234,198,136,${.4+i*.15})`);
    text(g,'billions of laps',240,555,28,'#f3e4c9');
  }else{
    text(g,'EVIDENCE, NOT A SIGHTING',240,52,22,'#eac688');
    paper(g,[[43,128],[332,128],[332,540],[43,540]],'#f3e4c9');
    text(g,'MODEL',187,182,25,'#273943');
    for(let i=0;i<5;i++){line(g,[[78,240+i*48],[270,240+i*48]],i===3?'#c46f54':'#78959b',5);circle(g,85+(i*33)%150,240+i*48,7,i===3?'#c46f54':'#4d7f91')}
    g.save();g.translate(388,310);g.rotate(-.32);paper(g,[[-42,-110],[42,-110],[42,110],[-42,110]],'#283a46');circle(g,0,-32,25,'#79a6aa');line(g,[[-6,-10],[-24,78],[24,78],[7,-10]],'#d9b777',7);g.restore();
    const scan=140+(local*55)%340;line(g,[[350,scan],[440,scan]],`rgba(184,221,213,${.45+.4*pulse})`,4);
    text(g,'Rubin scans again',240,605,24,'#f3e4c9');
  }
  return true;
}
