export function illustrate({P,L,R,pp,ellipse,obj,T,cue,txt,fill,dark,cream,gold}) {
  const spruce='#386854',warm='#e9c879',light='#ffe3a1',brick='#a97767',slate='#435769';
  const star=(x,y,r)=>Array.from({length:10},(_,i)=>{const a=i*Math.PI/5-Math.PI/2,s=i%2?r*.43:r;return [x+s*Math.cos(a),y+s*Math.sin(a)]});
  const tree=[R(-7,-19,14,20,'#85634e'),P(pp(-69,-18,-43,-62,-58,-59,-30,-100,-43,-98,-17,-142,-27,-139,0,-182,27,-139,17,-142,43,-98,30,-100,58,-59,43,-62,69,-18),spruce),P(star(0,-185,11),warm)];
  for(let i=0;i<4;i++){
    const y=-44-i*35,w=48-i*10;
    tree.push(L(pp(-w,y-8,-w*.55,y-2,0,y+3,w*.56,y,w,y-7),2,warm));
    for(let j=0;j<5;j++)tree.push(P(ellipse(-w+j*w/2,y-4+5*Math.sin(j*Math.PI/4),2.5,2.5),j%2?light:'#dd946e',.6));
  }
  for(let tier=0;tier<8;tier++){
    let cy=-30-tier*17,span=(cy+185)*.365;
    for(let j=-4;j<=4;j++){let xx=j*span/4.5,yy=cy+Math.abs(j)*1.5;
      tree.push(L(pp(xx-4,yy-8,xx,yy-3,xx+6,yy),1.3,tier%2?'#799675':'#a2ae83'));
    }
  }
  for(let j=0;j<21;j++){let yy=-29-j*7,xx=Math.sin(j*2.11)*(yy+180)*.30;tree.push(P(ellipse(xx,yy,2.6,3.2),j%3?'#d9b46d':'#bc6358',.7),L(pp(xx-.8,yy-1.5,xx-.8,yy-.2),1,cream))}
  function street(pg,start){
    const road=[P(pp(-29,-138,37,-138,93,-65,161,19,207,91,202,103,94,61,24,9,-11,-48),'#999b92',1.1),
      L(pp(28,-130,77,-65,126,6,183,72),1.2,'#d8c7a4'),
      L(pp(-21,-128,-4,-69,28,-20,96,43,164,79),2,'#dacead')];
    for(let j=0;j<19;j++){let u=j/18,xx=1+115*u*u,yy=-123+177*u;
      road.push(L(pp(xx-5,yy,xx+7+12*u,yy+2),1,'#bfc1ac'));
    }
    const ground=obj(pg,0,57,start+.48,2.25,road);ground.ground=true;
  }
  street(0,T[1]);street(1,T[5]);
  function backdrop(pg,t){
    const a=[P(pp(-202,0,-202,-143,-196,-150,196,-150,202,-144,202,0),'#325165',1.6),
      L(pp(-194,-3,-194,-142,194,-142,194,-3),1,'#92a7a8')];
    for(let i=0;i<69;i++){let x=-188+(i*73)%377,y=-136+(i*41)%85,r=i%9===0?2.2:.85;a.push(P(star(x,y,r),'#f5d99c',.3))}
    let ridge=[[-200,0],[-200,-34]];
    for(let i=0;i<17;i++){let x=-198+i*23,h=30+(i*23)%27;ridge.push([x,-h],[x+4,-h],[x+4,-h-7],[x+7,-h-7],[x+7,-h],[x+20,-h])}
    ridge.push([198,0]);a.push(P(ridge,'#526671',.8),L(pp(0,-147,0,-4),1,'#83949b'));obj(pg,0,-92,t+.08,2.65,a);
  }
  function houses(pg,x,y,t,side){
    let S=side?-1:1, facade=side?'#ba8874':'#c9b396',trim='#e9d6af';
    const a=[P(pp(-55,0,-55,-100,-52,-107,-47,-107,-45,-117,-33,-117,-31,-108,32,-108,35,-117,47,-117,49,-108,55,-103,55,0),facade,1.8)];
    const face=S*55,beyond=S*70;
    a.push(P(pp(face,0,beyond,-9,beyond,-114,face,-102),side?'#80695d':'#927b65',1),
      R(-52,-102,104,4,trim),R(-54,-91,108,4,'#dbbf94'),R(-53,-41,106,4,trim),R(-55,-33,110,5,'#454f50'));
    for(let row=0;row<2;row++)for(let i=0;i<5;i++){
      let X=-47+i*21,Y=-82+row*24;
      a.push(P(pp(X,Y+15,X,Y+4,X+2,Y+1,X+7,Y-1,X+12,Y+2,X+14,Y+5,X+14,Y+15),'#f1cf8d',1),
      L(pp(X+6,Y+1,X+6,Y+15),1,'#766954'),L(pp(X,Y+8,X+14,Y+8),1,'#766954'),
      R(X-2,Y+16,18,2,trim));
    }
    for(let j=0;j<3;j++){let X=-49+j*34;a.push(R(X,-25,29,25,'#314f52'),R(X+3,-22,23,16,'#d5ac75'),L(pp(X+14,-21,X+14,-6),1.5,'#46585a'),
      P(pp(X-1,-25,X+29,-25,X+33,-19,X-4,-19),'#96594f',1));for(let k=0;k<4;k++)a.push(L(pp(X+2+k*7,-24,X+k*7,-20),2,'#edc5a0'))}
    for(let i=0;i<19;i++)a.push(L(pp(-49+i*5.3,-98,-49+i*5.3,-94),1.5,'#a2866c'));
    for(let i=0;i<5;i++)a.push(L(pp(face,-15-i*17,beyond,-25-i*17),1,'#bda281'));
    obj(pg,x,y,t,2.6,a);
  }
  function lamp(pg,x,y,t){
    let a=[P(pp(-4,0,-3,-5,-2,-72,-7,-77,-8,-88,-11,-90,-1,-98,0,-102,2,-97,11,-90,8,-88,7,-77,2,-72,3,-5,5,0),'#38494b',1.4),
      P(pp(-6,-87,6,-87,4,-79,-4,-79),'#ffe19a',.8),L(pp(0,-88,0,-78),1),R(-6,-3,12,3,'#66716a')];
    obj(pg,x,y,t,1.4,a);
  }
  backdrop(0,T[1]);backdrop(1,T[5]);
  lamp(0,-177,80,T[1]+1.1); lamp(0,178,78,T[1]+1.3);lamp(1,-173,81,T[5]+1.2);
  function sign(pg,x,y,t,label){obj(pg,x,y,t,1.65,[P(pp(-66,0,-66,-23,66,-23,66,0),'#f3ddaa')],(time)=>txt(label,0,-6,11,dark,'sans-serif'))}
  houses(0,-149,-6,T[1],false);houses(0,145,-4,T[1]+.38,true);
  let wing=[];
  for(let dir of [-1,1]){
    const mirror=p=>p.map(([x,y])=>[x*dir,y]);
    wing.push(P(mirror(pp(0,-78,24,-91,54,-118,93,-136,87,-123,67,-109,83,-114,70,-101,51,-91,59,-92,43,-83,17,-75)),warm));
    for(let j=0;j<10;j++){
      let x=11+j*6.6,y=-81-j*4.7;
      wing.push(P(mirror(pp(x-8,y+1,x+1,y-6,x+16,y-16,x+9,y-5,x+2,y)),j%2?'#e1b464':'#f1cf84',.8),
        L(mirror(pp(x-3,y,x+9,y-8)),.8,'#fff0b0'));
    }

  }
  wing.push(P(pp(-5,-81,-1,-86,5,-84,9,-78,4,-67,8,-57,-14,-46,-5,-66),cream),P(ellipse(4,-90,6,6),'#f8d994'),P(pp(-5,-80,2,-84,6,-80,2,-73,-1,-67,-2,-58,-15,-49,-10,-64),'#e2b277',.9),
    L(pp(-1,-79,-10,-75,-21,-76),2.5,'#d8b277'),L(pp(5,-79,13,-76,24,-79),2.2,'#e9c476'),
    L(pp(-4,-66,-11,-51),1.4,'#ffdd9c'),L(pp(0,-65,-3,-55),1.2,'#fff1c1'));
  obj(0,0,2,T[1]+.35,2.5,[L(pp(-153,-115,-80,-101,0,-95,80,-101,148,-115),1.3,slate),...wing],(time)=>{
    for(let j=0;j<12;j++){const phase=.5+.5*Math.sin(time*2.7-j*.48);if(phase>.52){let x=(j-5.5)*13;fill(ellipse(x,-78-Math.abs(x)*.52,1.3+phase,1.3+phase),light)}}
  });
  function walker(pg,x,y,t,coat,dir){
    const m=[P(pp(-4,0,-4,-10,-6,-12,-5,-20,-3,-23,-6,-24,-5,-29,-1,-31,3,-29,3,-25,6,-23,6,-16,8,-12,5,-11,4,-2,6,0,2,0,0,-8,-1,0),coat,1),
      P(ellipse(-.4,-27,3.4,3.7),'#d9af86',.7),P(pp(-5,-28,-4,-31,-2,-33,2,-32,4,-29,5,-28),'#485864',.8),
      L(pp(-4,-22,2,-21,4,-16),1.8,'#dfb66b'),R(5,-11,7,9,'#ba7655')];
    obj(pg,x,y,t,1.1,m)
  }
  walker(0,-127,54,T[1]+2.5,'#9f5d54',1);walker(0,-112,53,T[1]+2.75,'#466e70',-1);
  walker(1,-108,63,T[5]+2.5,'#497a78',1);walker(1,108,62,T[5]+2.75,'#9b625c',-1);
  const bus=[P(pp(-38,-2,-40,-26,-37,-30,31,-30,38,-24,39,-5,36,-2),'#aa4c43',1.2),
    R(-35,-25,63,8,'#dfb77d'),R(-34,-14,49,7,'#c8caba'),
    R(19,-14,12,13,'#48585b'),L(pp(-38,-16,37,-16),1,'#f2d79b')];
  for(let i=0;i<7;i++)bus.push(L(pp(-31+i*9,-25,-31+i*9,-17),1.4,'#586367'));
  for(let x of [-25,25])bus.push(P(ellipse(x,-2,5,5),'#3b4344',1),P(ellipse(x,-2,2,2),'#b6ac92',.7));
  obj(0,48,68,T[1]+3.1,1.7,bus);
  const plaque=cue('nineteen fifty-four');
  obj(0,-43,105,plaque,1.85,[P(pp(-80,0,-80,-46,77,-46,80,-41,80,0),'#dec79e')],()=>{txt('REGENT STREET',0,-28,9,dark,'sans-serif');txt('1954',0,-5,23,dark)});
  obj(0,105,106,cue('playing trumpets')-.95,2,[P(pp(-34,-16,-19,-16,7,-30,23,-44,32,-20,15,-22,-14,-10,-28,-9),warm),L(pp(-20,-13,-16,-4,-3,-3,5,-8,2,-13),3),L(pp(-7,-18,-9,-24),2),L(pp(0,-21,-2,-27),2)]);
  sign(0,27,152,T[3]+2,'SPIRITS OF CHRISTMAS');
  houses(1,-155,-26,T[5]+.35,false);houses(1,143,-32,T[5]+.65,true);
  obj(1,5,36,T[5],3.25,tree,(t)=>{const y=-60+27*Math.sin(t);fill(ellipse(22,y,2,2),light)});
  sign(1,-83,95,cue('Old Cavendish'),'OXFORD STREET');
  const ornaments=[
    [P(pp(-13,0,-13,-41,-17,-44,-12,-48,-12,-61,-8,-65,0,-87,8,-65,12,-61,12,-48,17,-44,13,-41,13,0),warm),P(ellipse(0,-54,8,8),cream),L(pp(0,-59,0,-54,5,-52))],
    [P(pp(-42,0,-42,-25,-33,-25,-33,-31,-14,-31,-14,-35,0,-43,14,-35,14,-30,32,-30,32,-25,41,-25,41,0),'#d99d83'),...[-29,-15,0,15,29].map(x=>R(x-2,-20,5,10,cream))],
    [P(pp(-33,0,-33,-13,-23,-13,-23,-20,-15,-20,-15,-29,-18,-31,-15,-41,-8,-49,-3,-50,-3,-60,2,-60,2,-50,10,-47,16,-40,18,-31,15,-29,15,-21,23,-20,23,-13,33,-13,33,0),'#a8bfbd'),L(pp(-11,-30,12,-30)),L(pp(0,-45,0,-32))]
  ];
  for(let j=0;j<4;j++)ornaments[0].push(L(pp(-9+j*5,-35,-9+j*5,-4),1.2,'#876f52'));
  for(let j=0;j<7;j++)ornaments[1].push(R(-32+j*10,-10,3,6,'#725e58'));
  for(let j=-2;j<3;j++)ornaments[2].push(L(pp(j*2,-47,j*5,-31),1,'#677a78'));
  for(const [j,m] of ornaments.entries()){
    let top=[-86,-43,-61][j];
    m.push(L(pp(0,top,0,top-6),1.4,'#bb9858'),P(ellipse(0,top-7,3,4),'#ebd3a2',1));
  }
  const names=['BIG BEN','BUCKINGHAM PALACE',"ST PAUL’S"];
  const start=[T[6]+.2,T[7]+1,cue('Saint Paul')+1.8];
  for(let i=0;i<3;i++)obj(1,-116+i*116,139,start[i],1.8,ornaments[i],()=>txt(names[i],0,13,i===1?8:10,dark,'sans-serif'));
  return tree;
}

// Each move follows a spoken detail; the camera returns wide before the paper turns.
export function camera(t,T,cue){
  const shots=[[T[1],1.42,0,0],[cue('great golden'),1.86,0,48],
    [cue('nineteen fifty-four')+.8,1.58,-37,-12],[cue('playing trumpets')+2,1.7,36,-12],
    [T[2],1.42,0,0],[cue('new design'),1.67,0,37],[cue('Little lights'),2.03,0,48],
    [T[4]-.9,1.35,0,0],[T[5],1.42,0,5],[cue('Nordmann'),1.70,5,36],
    [cue('star at the top'),1.95,5,51],[T[6],1.70,-68,-10],
    [T[7]+.8,1.56,-22,-14],[cue('Saint Paul')+4,1.56,30,-14],
    [cue('treasure hunt'),1.43,0,3]];
  let current=[1.35,0,0];
  for(const [at,z,x,y] of shots){if(t<at)break;let u=Math.min(1,(t-at)/1.35);u=u*u*(3-2*u);current=current.map((v,i)=>v+([z,x,y][i]-v)*u)}
  return {zoom:current[0],x:current[1],y:current[2]};
}
