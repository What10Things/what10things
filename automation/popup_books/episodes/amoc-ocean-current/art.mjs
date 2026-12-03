export function illustrate({P,L,R,pp,ellipse,obj,T,cue,dark,cream,gold}) {
  const ocean='#173f55',deep='#102c3c',blue='#4d93b6',ice='#d8edf0',red='#d85d45',ink='#203744',mint='#8cc7b5';
  const basin=[P(pp(-204,38,-204,-32,-145,-57,-76,-40,0,-68,78,-41,150,-60,204,-30,204,38),ocean)];
  const warm=[L(pp(-178,-2,-95,-22,-12,-19,71,-33,151,-22),10,red),P(ellipse(158,-22,12,12),red)];
  const cold=[L(pp(156,3,118,24,44,30,-35,34,-110,26,-176,15),10,blue),P(ellipse(-181,15,12,12),blue)];
  const sink=[L(pp(158,-20,164,0,157,22),8,blue)];
  const cover=[...basin,...warm,...cold,...sink,P(pp(112,-62,151,-88,192,-63),ice),P(pp(128,-62,158,-77,180,-62),cream)];

  const loop=[P(pp(-207,18,-207,-110,207,-110,207,18),ocean),L(pp(-175,-56,-77,-78,30,-74,132,-91,174,-65),12,red),L(pp(174,-60,170,-25,126,-5,31,3,-70,0,-173,-18),12,blue)];
  const ground0=obj(0,0,6,-1,.84,loop);ground0.ground=true;
  obj(0,134,-63,-.6,1,[P(pp(-56,20,-28,-23,0,-42,28,-22,56,20),ice)]);
  for(let i=0;i<10;i++)obj(0,-125+(i*53)%255,-12-(i%3)*17,T[3]+.15+i*.03,.4,[P(ellipse(0,0,5,5),i<6?gold:ice)]);
  obj(0,102,-55,cue('lighter than salty seawater')-.25,1,[P(pp(-63,-25,63,-25,47,29,-47,29),ice),L(pp(-47,6,47,6),3,blue)]);

  const graph=[P(pp(-185,76,-185,-96,185,-96,185,76),cream),L(pp(-156,53,-156,-67),3,ink),L(pp(-156,53,158,53),3,ink),L(pp(-148,39,-96,30,-38,17,20,-7,78,-37,145,-64),6,red),L(pp(-148,40,-87,38,-28,31,34,23,94,15,145,7),6,mint)];
  const ground1=obj(1,0,0,T[5],.86,graph);ground1.ground=true;
  obj(1,-100,-68,T[5]+.2,.9,[P(pp(-70,-18,70,-18,70,18,-70,18),red),L(pp(-57,0,57,0),3,cream)]);
  obj(1,103,-68,cue('not a countdown clock')-.25,.9,[P(pp(-70,-18,70,-18,70,18,-70,18),mint),L(pp(-57,0,57,0),3,deep)]);

  const array=[L(pp(-168,-20,168,-20),3,gold)];
  for(let x=-150;x<=150;x+=60)array.push(L(pp(x,-20,x,54),2,blue),P(ellipse(x,54,7,7),gold));
  obj(1,0,-1,T[7],1,[...array]);
  obj(1,0,55,cue('one certain collapse date')-.35,.95,[...cover]);
  return cover;
}

export function camera(t,T,cue){
  const shots=[
    [0,1.40,0,2],[T[1],1.56,28,0],[T[3],1.48,-18,8],
    [cue('lighter than salty seawater'),1.72,72,15],[T[5],1.46,0,8],
    [cue('not a countdown clock'),1.62,65,20],[T[7],1.48,0,4],
    [cue('one certain collapse date'),1.60,0,35]
  ];
  let out=[1.35,0,0];
  for(const [at,z,x,y] of shots){if(t<at)break;let u=Math.min(1,(t-at)/1.15);u=u*u*(3-2*u);out=out.map((v,i)=>v+([z,x,y][i]-v)*u);}
  return {zoom:out[0],x:out[1],y:out[2]};
}

function background(g,a='#082839',b='#286074'){
  const grad=g.createLinearGradient(0,0,0,854);grad.addColorStop(0,a);grad.addColorStop(1,b);g.fillStyle=grad;g.fillRect(0,0,480,854);
  g.globalAlpha=.12;for(let i=0;i<80;i++){g.fillStyle=i%4?'#d9edf0':'#ecc46c';g.fillRect((i*71)%480,(i*53)%670,2,2);}g.globalAlpha=1;
}
function poly(g,pts,fill,stroke='#183544',width=2){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=fill;g.fill();g.strokeStyle=stroke;g.lineWidth=width;g.lineJoin='round';g.stroke();}
function line(g,pts,stroke='#eef0df',width=4,dash=[]){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.strokeStyle=stroke;g.lineWidth=width;g.setLineDash(dash);g.lineCap='round';g.lineJoin='round';g.stroke();g.setLineDash([]);}
function circle(g,x,y,r,fill,stroke='#183544',w=2){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=fill;g.fill();g.strokeStyle=stroke;g.lineWidth=w;g.stroke();}
function label(g,s,y,n=25,c='#f2d47a'){g.font=`bold ${n}px sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillStyle=c;g.fillText(s,240,y);}
function text(g,s,x,y,n=20,c='#f1e7c9',align='center'){g.font=`bold ${n}px sans-serif`;g.textAlign=align;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y);}
function arrow(g,pts,c,w=10){line(g,pts,c,w);const [a,b]=pts.slice(-2),ang=Math.atan2(b[1]-a[1],b[0]-a[0]);poly(g,[[b[0],b[1]],[b[0]-22*Math.cos(ang-.55),b[1]-22*Math.sin(ang-.55)],[b[0]-22*Math.cos(ang+.55),b[1]-22*Math.sin(ang+.55)]],c,c,1);}
function oceanBands(g,t){
  const grad=g.createLinearGradient(0,170,0,650);grad.addColorStop(0,'#3f8da9');grad.addColorStop(.36,'#1b5c78');grad.addColorStop(1,'#092b3c');g.fillStyle=grad;g.fillRect(0,150,480,510);
  g.globalAlpha=.2;for(let i=0;i<8;i++){const y=190+i*56+5*Math.sin(t*1.2+i);line(g,[[-20,y],[100,y-8],[230,y+6],[360,y-5],[500,y]],'#d4edf0',2);}g.globalAlpha=1;
}
function globe(g,x,y,r){circle(g,x,y,r,'#326e82','#d8e7dc',3);poly(g,[[x-r*.55,y-r*.5],[x-r*.12,y-r*.72],[x+r*.1,y-r*.35],[x+r*.02,y],[x-r*.25,y+r*.17],[x-r*.5,y-r*.05]],'#9bbc83');poly(g,[[x+r*.18,y-r*.62],[x+r*.58,y-r*.32],[x+r*.45,y+r*.18],[x+r*.1,y+r*.53],[x-r*.02,y+r*.06]],'#9bbc83');}
function sensor(g,x,y,s=1){g.save();g.translate(x,y);g.scale(s,s);line(g,[[0,-58],[0,55]],'#f2e7c8',3);poly(g,[[-15,-57],[15,-57],[12,-28],[-12,-28]],'#d75e46');circle(g,0,2,13,'#e8c66e');poly(g,[[-18,33],[18,33],[12,55],[-12,55]],'#6aa5b7');g.restore();}
function ice(g,x,y,s=1){g.save();g.translate(x,y);g.scale(s,s);poly(g,[[-72,22],[-48,-8],[-20,-18],[4,-58],[26,-20],[55,-7],[72,22]],'#d9edf0','#a9ced8',2);g.restore();}

export function cutaway(g,t,T,cue){
  let k=t<T[0]?0:T.length-1;for(let i=0;i<T.length-1;i++){if(t>=T[i]&&t<T[i+1]){k=i;break;}}
  const local=t-T[k],end=(k+1<T.length?T[k+1]:Infinity)-T[k];
  const visible=k%2===0 || (k%2===1 && local>Math.min(3.5,end*.12) && local<end-Math.min(2,end*.07));
  if(!visible)return false;
  const pair=Math.floor(k/2),wave=Math.sin(t*1.4),pulse=.5+.5*Math.sin(t*2.1);
  background(g);
  if(pair===0){
    label(g,'CAN THE CURRENT STALL?',62,25);oceanBands(g,t);ice(g,365,166,.9);
    arrow(g,[[28,290],[115,260],[220,250],[325,225],[386,245]],'#e16045',12);
    arrow(g,[[385,270],[378,380],[302,480],[185,525],[66,500]],'#5aa6c7',12);
    text(g,'WARM SURFACE FLOW',142,214,16);text(g,'COLD DEEP RETURN',250,575,16);
    g.globalAlpha=.55+.45*pulse;circle(g,384,292,10,'#f0d071','#f0d071');g.globalAlpha=1;
  }else if(pair===1){
    label(g,'A LOOP, NOT A RIVER',62,25);globe(g,240,330,150);
    arrow(g,[[167,385],[146,330],[160,263],[218,211],[286,219],[325,269]],'#df654a',11);
    arrow(g,[[330,283],[307,353],[255,410],[190,416],[152,378]],'#5ea7c6',11);
    text(g,'HEAT NORTH',240,540,25,'#f1d177');text(g,'DEPTH SOUTH',240,582,20,'#c9e7e9');
  }else if(pair===2){
    label(g,'DENSITY IS THE ENGINE',62,24);oceanBands(g,t);ice(g,350,165,.75);
    for(let i=0;i<18;i++){const x=60+(i*43)%350,y=250+(i%5)*28;circle(g,x,y,4,i%3?'#f1ce72':'#d8edf0',i%3?'#f1ce72':'#d8edf0',1);}
    arrow(g,[[346,255],[350,335],[338,430],[300,510]],'#64afd0',13);
    text(g,'COLD + SALTY = DENSE',240,586,24);
  }else if(pair===3){
    label(g,'FRESH WATER LIGHTENS IT',62,23);oceanBands(g,t);ice(g,350,175,.9);
    for(let i=0;i<11;i++){const x=280+(i%4)*38,y=225+Math.floor(i/4)*45+10*Math.sin(t*1.8+i);circle(g,x,y,7,'#e2f2ef','#e2f2ef',1);}
    const strength=92-35*pulse;arrow(g,[[40,346],[125,315],[225,304],[40+strength+260,280]],'#db6048',9);
    text(g,'LESS SINKING',240,530,32,'#f1d177');text(g,'A WEAKER LOOP',240,574,21);
  }else if(pair===4){
    label(g,'SPEED CHANGES THE RESULT',62,22);poly(g,[[45,190],[435,190],[435,560],[45,560]],'#efe5c6');
    line(g,[[82,520],[82,230]],'#173847',3);line(g,[[82,520],[407,520]],'#173847',3);
    line(g,[[92,493],[155,475],[220,435],[285,362],[358,260]],'#d65e45',7);line(g,[[92,493],[160,486],[230,476],[300,459],[372,433]],'#79b7a4',7);
    text(g,'FAST CHANGE',328,284,17,'#ad4438');text(g,'SLOW CHANGE',330,454,17,'#397966');text(g,'MODEL AMOC STRENGTH',240,605,19);
  }else if(pair===5){
    label(g,'RISK IS NOT CERTAINTY',62,25);poly(g,[[78,205],[402,205],[402,530],[78,530]],'#efe4c5');
    circle(g,240,365,112,'#244f60');line(g,[[240,365],[194,290]],'#f2cf70',8);circle(g,240,365,11,'#db6048');
    text(g,'WEAKENING',240,247,20,'#244150');text(g,'COLLAPSE',334,438,18,'#ad4438');text(g,'ACTIVE RESEARCH',240,588,25);
  }else if(pair===6){
    label(g,'LESS HEAT MOVES NORTH',62,24);globe(g,240,330,147);g.globalAlpha=.25+.3*pulse;circle(g,185,255,88,'#a9def0','#a9def0',1);g.globalAlpha=1;
    arrow(g,[[159,393],[148,325],[172,258],[229,217]],'#dc6148',10);
    const icons=[['RAIN',75],['STORMS',180],['SEAS',290],['OCEANS',405]];icons.forEach(([s,x],i)=>{circle(g,x,560,32,i%2?'#4c8fa8':'#d7bd70');text(g,s,x,612,13);});
  }else if(pair===7){
    label(g,'WATCHING SINCE 2004',62,25);oceanBands(g,t);line(g,[[30,180],[450,180]],'#f0d173',3);
    for(let i=0;i<6;i++)sensor(g,55+i*74,340+7*Math.sin(t+i),.78);
    text(g,'RAPID ARRAY · 26°N',240,555,25);line(g,[[80,603],[145,590],[210,612],[275,583],[340,602],[400,575]],'#f0d173',4);
  }else{
    label(g,'THE HINGE IS SINKING WATER',62,20);oceanBands(g,t);ice(g,365,168,.82);
    arrow(g,[[25,288],[120,260],[215,250],[310,228],[384,245]],'#dd6148',12);
    arrow(g,[[385,270],[381,365],[340,440],[255,505],[135,528],[45,493]],'#5da8c8',12);
    circle(g,383,283,10,'#f0cf70','#f0cf70');g.globalAlpha=.25+.35*pulse;circle(g,383,283,26,'#f0cf70','#f0cf70',1);g.globalAlpha=1;
    text(g,'MEASURE THE LOOP',240,594,28);text(g,'DON’T INVENT A COUNTDOWN',240,634,16,'#f2d47a');
  }
  return true;
}
