export function illustrate({P,L,R,pp,ellipse,obj,T,cue,txt,fill,dark,cream,gold}) {
  const spruce='#386854',warm='#e9c879',light='#ffe3a1',brick='#a97767',slate='#435769';
  const star=(x,y,r)=>Array.from({length:10},(_,i)=>{const a=i*Math.PI/5-Math.PI/2,s=i%2?r*.43:r;return [x+s*Math.cos(a),y+s*Math.sin(a)]});
  const tree=[R(-7,-19,14,20,'#85634e'),P(pp(-69,-18,-43,-62,-58,-59,-30,-100,-43,-98,-17,-142,-27,-139,0,-182,27,-139,17,-142,43,-98,30,-100,58,-59,43,-62,69,-18),spruce),P(star(0,-185,11),warm)];
  for(let i=0;i<4;i++){
    const y=-44-i*35,w=48-i*10;
    tree.push(L(pp(-w,y-8,-w*.55,y-2,0,y+3,w*.56,y,w,y-7),2,warm));
    for(let j=0;j<5;j++)tree.push(P(ellipse(-w+j*w/2,y-4+5*Math.sin(j*Math.PI/4),2.5,2.5),j%2?light:'#dd946e',.6));
  }
  function houses(pg,x,y,t,side){
    let a=[P(pp(-39,0,-39,-87,-34,-91,-34,-111,-24,-111,-24,-106,23,-106,23,-116,31,-116,31,-93,39,-85,39,0),side?brick:'#aab1a2'),R(-41,-91,82,7,slate),R(-41,-28,82,5,'#dbc396')];
    for(let j=0;j<2;j++)for(let i=0;i<4;i++)a.push(R(-31+i*17,-76+26*j,9,15,light));
    a.push(R(-30,-20,21,20,'#57656c'),R(8,-20,21,20,'#57656c'));
    obj(pg,x,y,t,2.15,a)
  }
  function sign(pg,x,y,t,label){obj(pg,x,y,t,1.65,[P(pp(-66,0,-66,-23,66,-23,66,0),'#f3ddaa')],(time)=>txt(label,0,-6,11,dark,'sans-serif'))}
  houses(0,-149,-6,T[1],false);houses(0,145,-4,T[1]+.38,true);
  let wing=[];
  for(let dir of [-1,1]){
    const mirror=p=>p.map(([x,y])=>[x*dir,y]);
    wing.push(P(mirror(pp(0,-78,24,-91,54,-118,93,-136,87,-123,67,-109,83,-114,70,-101,51,-91,59,-92,43,-83,17,-75)),warm));
    for(let j=0;j<4;j++)wing.push(L(mirror(pp(7,-78,25+j*5,-85-j*3,59+j*7,-106-j*5)),1.6,'#926a40'));
  }
  wing.push(P(pp(-5,-81,-1,-86,5,-84,9,-78,4,-67,8,-57,-14,-46,-5,-66),cream),P(ellipse(4,-90,6,6),cream));
  obj(0,0,2,T[1]+.35,2.5,[L(pp(-153,-115,-80,-101,0,-95,80,-101,148,-115),1.3,slate),...wing],(time)=>{
    for(let j=0;j<12;j++){const phase=.5+.5*Math.sin(time*2.7-j*.48);if(phase>.52){let x=(j-5.5)*13;fill(ellipse(x,-78-Math.abs(x)*.52,1.3+phase,1.3+phase),light)}}
  });
  const plaque=cue('nineteen fifty-four');
  obj(0,-63,105,plaque,1.85,[P(pp(-80,0,-80,-46,77,-46,80,-41,80,0),'#dec79e')],()=>{txt('REGENT STREET',0,-28,9,dark,'sans-serif');txt('1954',0,-5,23,dark)});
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
  const names=['BIG BEN','BUCKINGHAM PALACE',"ST PAUL’S"];
  const start=[T[6]+.2,T[7]+1,cue('Saint Paul')+1.8];
  for(let i=0;i<3;i++)obj(1,-116+i*116,139,start[i],1.8,ornaments[i],()=>txt(names[i],0,13,i===1?8:10,dark,'sans-serif'));
  return tree;
}
