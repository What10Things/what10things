export function illustrate({P,L,R,pp,ellipse,obj,T,cue,dark,cream,gold}) {
  const red='#b8463e', navy='#173847', mint='#a9d5c8', blue='#5f8fa2', ink='#263940';
  const booth=[
    P(pp(-84,54,-84,-66,-68,-88,2,-88,18,-66,18,54),red),
    P(pp(-75,43,9,43,9,-57,-75,-57),'#e9d5af'),
    L(pp(-33,-57,-33,43),2,ink),L(pp(-75,-8,9,-8),2,ink),
    P(ellipse(-33,-30,15,20),navy),L(pp(-48,-30,-18,-30),3,gold),
    P(pp(35,-60,92,-60,92,42,35,42),'#efe2c6'),
    L(pp(44,-42,82,-42,82,-20,44,-20,44,-42),2,navy),
    L(pp(47,-6,80,-6,47,8,80,8,47,22,80,22),2,blue)
  ];
  const film=[P(pp(-93,-16,93,-16,93,16,-93,16),navy)];
  for(let x=-85;x<90;x+=24){film.push(R(x,-12,13,8,cream),R(x,4,13,8,cream));}
  film.push(P(ellipse(0,0,24,24),gold),P(ellipse(0,0,8,8),navy));
  const cover=[...booth.map(m=>m),...film.map(m=>({ ...m, pts:m.pts?.map(([x,y])=>[x,y+78]) ?? m.pts }))];

  const city=[P(pp(-207,0,-207,-145,207,-145,207,0),navy)];
  for(let x=-198,i=0;x<205;x+=28,i++)city.push(P(pp(x,0,x,-38-(i%4)*18,x+22,-38-(i%4)*18,x+22,0),i%2?'#355b67':'#294b59'));
  const ground0=obj(0,0,-3,T[1],.8,city);ground0.ground=true;
  obj(0,-104,94,T[1]+.2,1.2,[...booth]);
  obj(0,91,112,cue('cinema was showing')-.35,1.1,[P(pp(-80,-46,80,-46,80,40,-80,40),'#e8d6b3'),L(pp(-70,-23,70,-23),2,red),L(pp(-62,-5,62,-5),2,navy),L(pp(-50,14,50,14),2,gold)]);

  const stage=[P(pp(-207,0,-207,-145,207,-145,207,0),'#203e49'),P(pp(-207,-145,-128,-96,-98,-145),red),P(pp(207,-145,128,-96,98,-145),red)];
  const ground1=obj(1,0,-3,T[5],.8,stage);ground1.ground=true;
  obj(1,-95,82,T[5]+.25,1.1,[P(ellipse(0,-34,25,29),'#d9b48d'),P(pp(-29,-3,29,-3,47,54,-47,54),navy),L(pp(-17,-38,-3,-42,10,-39),3,ink),L(pp(-20,-29,-7,-27,7,-28,20,-25),3,ink)]);
  obj(1,86,97,cue('six acting nominations')-.25,1.2,[P(ellipse(0,-48,13,13),gold),P(pp(-9,-35,9,-35,18,20,-18,20),gold),P(pp(-32,20,32,20,39,36,-39,36),navy)]);
  obj(1,0,146,cue('passport and the cinema')-.25,1.1,[P(pp(-77,-32,77,-32,77,32,-77,32),'#efe1c1'),L(pp(-66,-18,66,-18),2,red),L(pp(-66,-2,50,-2,-66,14,38,14),2,blue)]);
  return cover;
}

export function camera(t,T,cue){
  const shots=[
    [T[1],1.38,-18,5],[cue('cinema was showing'),1.72,73,28],
    [T[5],1.40,0,0],[cue('six acting nominations'),1.68,60,35],
    [cue('passport and the cinema'),1.65,0,48]
  ];
  let out=[1.32,0,0];
  for(const [at,z,x,y] of shots){
    if(t<at)break;
    let u=Math.min(1,(t-at)/1.15);u=u*u*(3-2*u);
    out=out.map((v,i)=>v+([z,x,y][i]-v)*u);
  }
  return {zoom:out[0],x:out[1],y:out[2]};
}

function background(g,a='#102c38',b='#315d68'){
  const grad=g.createLinearGradient(0,0,0,854);grad.addColorStop(0,a);grad.addColorStop(1,b);g.fillStyle=grad;g.fillRect(0,0,480,854);
  g.globalAlpha=.12;for(let i=0;i<70;i++){g.fillStyle=i%3?'#f4e5c8':'#d6aa62';g.fillRect((i*83)%480,(i*47)%660,1+(i%2),1+(i%2));}g.globalAlpha=1;
}
function poly(g,pts,fill,stroke='#263940',width=2){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=fill;g.fill();g.strokeStyle=stroke;g.lineWidth=width;g.lineJoin='round';g.stroke();}
function line(g,pts,stroke='#f0ddb5',width=3,dash=[]){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.strokeStyle=stroke;g.lineWidth=width;g.setLineDash(dash);g.lineCap='round';g.stroke();g.setLineDash([]);}
function circle(g,x,y,r,fill,stroke='#263940',w=2){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=fill;g.fill();g.strokeStyle=stroke;g.lineWidth=w;g.stroke();}
function label(g,s,y,n=24,c='#f6e5c5'){g.font=`bold ${n}px sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillStyle=c;g.fillText(s,240,y);}
function paperText(g,s,x,y,n=20,c='#243a42',align='left'){g.font=`bold ${n}px sans-serif`;g.textAlign=align;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y);}
function person(g,x,y,scale=1,coat='#315f70',glasses=true){
  g.save();g.translate(x,y);g.scale(scale,scale);
  poly(g,[[-43,91],[-34,25],[-20,2],[20,2],[34,25],[43,91]],coat);
  circle(g,0,-24,31,'#d8b18b');
  poly(g,[[-27,-44],[-17,-59],[8,-63],[27,-48],[24,-38],[-21,-39]],'#d7d1c0');
  if(glasses){line(g,[[-27,-27],[-5,-27]],'#172b34',4);line(g,[[5,-27],[27,-27]],'#172b34',4);line(g,[[-5,-27],[5,-27]],'#172b34',2);}
  line(g,[[-8,-10],[8,-10]],'#8d5f4e',2);g.restore();
}
function passport(g,x,y,name,red=false){
  g.save();g.translate(x,y);g.rotate(red?-.05:.04);poly(g,[[-91,-58],[91,-58],[91,58],[-91,58]],red?'#9f3f38':'#eadbbd');
  circle(g,-58,-4,21,red?'#e1be68':'#6c8790');
  paperText(g,name,-25,-19,14,red?'#f7e7c8':'#233841');paperText(g,'PASSPORT',-25,8,11,red?'#f7e7c8':'#233841');
  line(g,[[-25,27],[67,27]],red?'#eacb82':'#7b8c8f',2);g.restore();
}
function phoneBox(g,x,y,s=1){
  g.save();g.translate(x,y);g.scale(s,s);poly(g,[[-55,102],[-55,-91],[-42,-112],[42,-112],[55,-91],[55,102]],'#b7443e');
  poly(g,[[-43,86],[43,86],[43,-76],[-43,-76]],'#d9e7df');line(g,[[0,-76],[0,86]],'#8f342f',5);line(g,[[-43,0],[43,0]],'#8f342f',5);paperText(g,'TELEPHONE',0,-94,12,'#f7e8c9','center');g.restore();
}
function clap(g,x,y,angle=0){g.save();g.translate(x,y);g.rotate(angle);poly(g,[[-77,-34],[77,-34],[77,47],[-77,47]],'#efe2c5');poly(g,[[-77,-57],[77,-57],[77,-34],[-77,-34]],'#1b3038');for(let i=-65;i<70;i+=28)poly(g,[[i,-56],[i+14,-56],[i+27,-35],[i+13,-35]],'#eee0c1','#1b3038',1);paperText(g,'TAKE 1',0,7,24,'#233943','center');g.restore();}
function reel(g,x,y,r=54){circle(g,x,y,r,'#d9b45e');for(let a=0;a<Math.PI*2;a+=Math.PI/2)circle(g,x+Math.cos(a)*r*.48,y+Math.sin(a)*r*.48,r*.17,'#18343f');circle(g,x,y,r*.1,'#18343f');}

export function cutaway(g,t,T,cue){
  let k=t<T[0]?0:T.length-1;for(let i=0;i<T.length-1;i++){if(t>=T[i]&&t<T[i+1]){k=i;break;}}
  const local=t-T[k],end=(k+1<T.length?T[k+1]:Infinity)-T[k];
  const visible=k%2===0 || (k%2===1 && local>Math.min(4,end*.14) && local<end-Math.min(2,end*.08));
  if(!visible)return false;
  const pair=Math.floor(k/2),wob=Math.sin(t*1.7),pulse=.5+.5*Math.sin(t*2.2);
  background(g);
  if(pair===0){
    label(g,'ONE MAN. TWO NAMES.',62,25,'#ecc773');
    passport(g,105,280,'M. MICKLEWHITE');passport(g,370,415,'MICHAEL CAINE',true);
    person(g,240,225+3*wob,1.18,'#315e6e');
    line(g,[[107,351],[177,319],[224,296]],'#ecc773',4,[8,7]);line(g,[[368,350],[303,320],[264,298]],'#ecc773',4,[8,7]);
    paperText(g,'LEGAL NAME',105,367,16,'#f3e3c1','center');paperText(g,'SCREEN NAME',370,495,16,'#f3e3c1','center');
  }else if(pair===1){
    label(g,'FROM SOUTH LONDON',62,25,'#ecc773');
    poly(g,[[0,530],[0,315],[78,278],[146,329],[222,250],[310,302],[388,246],[480,300],[480,530]],'#244854','#1a3440');
    for(let i=0;i<9;i++){const x=18+i*55,h=65+(i%3)*30;poly(g,[[x,530],[x,530-h],[x+38,530-h],[x+38,530]],i%2?'#c36d54':'#d0b06b');}
    line(g,[[30,200],[122,163],[212,188],[320,148],[448,182]],'#f1dfbd',3,[11,8]);
    poly(g,[[60,177],[77,147],[94,177]],'#b8453f');poly(g,[[390,178],[409,147],[428,178]],'#b8453f');
    person(g,240,390,1.1,'#304f5e',false);paperText(g,'1933',240,604,54,'#ecc773','center');
  }else if(pair===2){
    label(g,'A NAME IN SECONDS',62,25,'#ecc773');
    phoneBox(g,118,360+2*wob,.9);
    poly(g,[[220,183],[454,183],[454,420],[220,420]],'#e8d6b3');poly(g,[[236,203],[438,203],[438,399],[236,399]],'#273e49');
    paperText(g,'THE',337,244,24,'#f0dfbd','center');paperText(g,'CAINE',337,298,42,'#e6bd61','center');paperText(g,'MUTINY',337,346,42,'#e6bd61','center');
    const a=.7+pulse*.3;g.globalAlpha=a;line(g,[[178,332],[215,297]],'#e6bd61',5);g.globalAlpha=1;
  }else if(pair===3){
    label(g,'THE BREAKTHROUGH',62,25,'#ecc773');
    clap(g,240,212,-.05+.02*wob);person(g,240,413,1.25,'#8b3d36');
    poly(g,[[136,512],[344,512],[321,586],[159,586]],'#cfb06b');paperText(g,'ZULU  ·  1964',240,551,25,'#213842','center');
    for(let i=0;i<5;i++)line(g,[[90+i*75,635],[106+i*75,611]],'#e9d5a6',3);
  }else if(pair===4){
    label(g,'THE ANTI-BOND SPY',62,25,'#ecc773');
    person(g,178,295,1.2,'#425f6d',true);poly(g,[[300,345],[432,345],[432,545],[300,545]],'#d6c19d');
    poly(g,[[320,481],[414,481],[398,526],[337,526]],'#b64d42');circle(g,353,447,19,'#e2c06d');circle(g,387,447,19,'#e2c06d');
    line(g,[[317,393],[415,393]],'#263941',5);paperText(g,'HARRY PALMER',240,624,27,'#ecc773','center');
  }else if(pair===5){
    label(g,'ONE VOICE. MANY ROLES.',62,24,'#ecc773');reel(g,91,168,52);reel(g,389,168,52);
    line(g,[[91,220],[91,538],[389,538],[389,220]],'#d7b65f',18);for(let y=245;y<530;y+=48){g.fillStyle='#18343f';g.fillRect(82,y,18,26);g.fillRect(380,y,18,26);}
    const roles=[['ALFIE','#bd6650'],['CARTER','#314f5f'],['SCROOGE','#3f765f'],['ALFRED','#746846']];
    roles.forEach(([s,c],i)=>{const x=143+(i%2)*194,y=285+Math.floor(i/2)*174;poly(g,[[x-64,y-48],[x+64,y-48],[x+64,y+48],[x-64,y+48]],c);paperText(g,s,x,y,20,'#f5e3c2','center');});
  }else if(pair===6){
    label(g,'SIX NOMINATIONS',62,27,'#ecc773');
    for(let i=0;i<6;i++){const x=68+i*69,y=305+8*Math.sin(t*1.4+i);circle(g,x,y-78,15,i===1||i===4?'#ecc773':'#b9c8be');poly(g,[[x-10,y-61],[x+10,y-61],[x+19,y+6],[x-19,y+6]],i===1||i===4?'#ecc773':'#b9c8be');poly(g,[[x-27,y+6],[x+27,y+6],[x+33,y+22],[x-33,y+22]],'#25414b');}
    paperText(g,'2 OSCARS',240,430,44,'#f2dfbb','center');poly(g,[[110,493],[370,493],[350,591],[130,591]],'#b5483e');paperText(g,'BAFTA FELLOWSHIP',240,542,22,'#f5e5c7','center');
  }else{
    label(g,'THE NAMES FINALLY MATCH',62,23,'#ecc773');
    passport(g,240,240,'MICHAEL CAINE',true);person(g,240,430,1.18,'#304f5f');
    line(g,[[93,603],[387,603]],'#ecc773',4);paperText(g,'1933 — 2026',240,642,34,'#f2dfbb','center');
    for(let i=0;i<8;i++){const x=80+i*46;circle(g,x,565+5*Math.sin(t+i),3,'#ecc773','#ecc773');}
  }
  return true;
}
