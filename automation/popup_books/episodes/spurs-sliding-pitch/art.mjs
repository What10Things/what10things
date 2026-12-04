// Paper engineering model. Distances are exaggerated to make the clearances visible.
const ink='#192c39', night='#102332', cream='#fff1ce', gold='#efb553', iron='#7a969f';
const grass='#4b9666', shade='#377f55', lower='#306f79', clay='#a36949';
const limit=x=>Math.min(1,Math.max(0,x));
function ease(x){x=limit(x);return x*x*(3-2*x)}
function box(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function stroke(g,xy,c,w){
  g.beginPath();g.moveTo(...xy[0]);for(const point of xy.slice(1))g.lineTo(...point);
  g.strokeStyle=c;g.lineWidth=w;g.stroke();
}
function disc(g,x,y,r,c){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=c;g.fill()}
function words(g,s,x,y,size,c=cream){
  g.font='bold '+size+'px sans-serif';g.textAlign='center';g.fillStyle=c;g.fillText(s,x,y);
}
function pitch(g){
  box(g,0,0,240,330,grass);
  for(let j=0;j<10;j+=2)box(g,0,j*33,240,33,shade);
  g.strokeStyle=cream;g.lineWidth=2;g.strokeRect(7,6,226,318);
  g.strokeRect(64,6,112,53);g.strokeRect(64,271,112,53);
  g.strokeRect(93,6,54,20);g.strokeRect(93,304,54,20);
  stroke(g,[[7,165],[233,165]],cream,2);
  g.beginPath();g.arc(120,165,38,0,Math.PI*2);g.stroke();disc(g,120,165,3,cream);
}
function plan(g,split,travel){
  // Three rigid slices of a single marked pitch move past two fixed supports.
  g.save();g.translate(120,280);
  box(g,-55,-140,350,140,'#374955');
  for(let y=-134;y<0;y+=15)box(g,-55,y,350,3,'#5b6c74');
  box(g,0,0,240,330,lower);
  for(let y=10;y<330;y+=28)box(g,8,y,224,1.7,'#cedccf');
  g.save();g.beginPath();g.rect(-52,-55,344,390);g.clip();
  for(let i=0;i<3;i++){
    g.save();g.translate((i-1)*split*25,-travel*393);
    box(g,80*i,4,80,332,'#775840');
    g.beginPath();g.rect(80*i,0,80,330);g.clip();pitch(g);g.restore();
  }
  g.restore();
  for(const x of [80,160]){
    box(g,x-5,-40,10,28,gold);stroke(g,[[x-13,-48],[x,-32],[x+13,-48]],gold,5);
  }
  words(g,'SOUTH STAND',120,-91,16);
  g.restore();
}
function section(g,exposed,edge){
  const y=342, dy=70; box(g,50,y+dy,380,16,lower);
  g.save();g.beginPath();g.rect(48,190,384,270);g.clip();g.translate(-exposed*365,0);
  box(g,57,y,360,15,grass);box(g,57,y+15,360,25,clay);box(g,57,y+40,360,8,iron);
  for(let i=0;i<7;i++)disc(g,75+i*53,y+55,8,ink);
  g.restore();box(g,37,342+edge*70,17,10,gold);
  words(g,'LIVING GRASS',240,263,23);words(g,'SYNTHETIC FIELD',240,498,23);
}
function wheel(g,x,y,r,t){
  disc(g,x+4,y+5,r,night);disc(g,x,y,r,iron);disc(g,x,y,r*.74,ink);
  for(let i=0;i<6;i++){let a=i*Math.PI/3+t;stroke(g,[[x,y],[x+r*.65*Math.cos(a),y+r*.65*Math.sin(a)]],iron,5)}
  disc(g,x,y,r*.20,gold);
}
function gear(g,t){
  box(g,25,248,430,22,grass);box(g,25,270,430,48,clay);box(g,25,318,430,13,iron);
  for(let i=0;i<3;i++){wheel(g,82+i*157,391,55,-t*.55);box(g,69+i*157,330,26,56,'#445965')}
  box(g,0,446,480,11,iron);box(g,0,459,480,6,ink);
  for(let i=-1;i<10;i++)box(g,i*63+(t*24)%63,468,39,12,clay);
  words(g,'WHEELS ON RAILS',240,540,24);
}
function seams(g,u){
  g.save();g.translate(240,380);g.scale(1.45,1.45);g.translate(-120,-165);
  for(let i=0;i<3;i++){
    g.save();g.translate((i-1)*(1-u)*16,0);g.beginPath();g.rect(i*80,90,80,150);g.clip();pitch(g);g.restore();
  }
  g.restore();words(g,'WATCH THE WHITE LINE',240,558,20);
}
export function cutaway(g,t,T,cue){
  let turn=0;while(turn+1<T.length&&T[turn+1]<=t)turn++;
  const pair=Math.floor(turn/2), a=T[2*pair], end=T[2*pair+2]??(T.at(-1)+29);
  const u=limit((t-a)/(end-a)), local=t-T[turn];
  if(turn%2===1 && local>2 && local<6.5)return false;
  const bg=g.createLinearGradient(0,0,480,854);bg.addColorStop(0,night);bg.addColorStop(1,'#375966');
  box(g,0,0,480,854,bg);
  for(let x=8;x<480;x+=24)for(let y=12;y<655;y+=24)box(g,x,y,1,1,'#69818a');
  const labels=['THE VANISHING PITCH','INSIDE THE TRAY','TWO FIXED COLUMNS','MAKE SOME ROOM','UNDER THE GRASS','ONE FIELD BELOW','THE MOVING EDGE','THE RETURN JOURNEY','REJOIN THE LINE'];
  words(g,labels[pair],240,78,26);box(g,192,98,96,3,gold);
  if(pair===0)plan(g,ease(.55+u*3),.07+.84*ease(u));
  if(pair===1)section(g,.12+.32*u,0);
  if(pair===2)plan(g,ease((u-.58)*3),.024*ease(u*5));
  if(pair===3)plan(g,ease(u*3.3),ease((u-.35)*1.5)*.93);
  if(pair===4)gear(g,t);
  if(pair===5)plan(g,1,.48+.52*ease(u*1.8));
  if(pair===6)section(g,.97,ease(u*1.8));
  if(pair===7)plan(g,1,1-ease(u));
  if(pair===8)seams(g,ease(u*1.9));
  return true;
}
export function illustrate({P,L,pp,ellipse,obj,T}){
  // Axonometric grass decks project over a lower blue field.
  const hero=[P(pp(-179,35,70,-44,183,5,-65,89),lower)];
  for(let i=0;i<3;i++){
    const x=-180+i*42, y=-8+i*20, dx=202-i*17,dy=-65+i*5;
    hero.push(P(pp(x,y,x+dx,y+dy,x+dx+30,y+dy+14,x+30,y+14),i===1?grass:shade),
      P(pp(x+30,y+14,x+dx+30,y+dy+14,x+dx+30,y+dy+21,x+30,y+21),clay),
      L(pp(x+dx*.48,y+dy*.48,x+dx*.48+30,y+dy*.48+14),3,cream));
  }
  // Foreground match ball, with pentagonal panels and fine stitched seams.
  hero.push(P(ellipse(-105,-43,48,48),cream));
  const panel=(cx,cy,r,angle)=>Array.from({length:5},(_,i)=>{
    const a=angle+2*Math.PI*i/5;return [cx+r*Math.cos(a),cy+r*Math.sin(a)];
  });
  const centre=panel(-105,-43,14,-Math.PI/2);
  hero.push(P(centre,ink));
  for(let i=0;i<5;i++){
    const a=-Math.PI/2+i*Math.PI*2/5;
    const x=-105+37*Math.cos(a),y=-43+37*Math.sin(a);
    hero.push(L([centre[i],[x,y]],1.8,ink),P(panel(x,y,8,a),ink));
  }
  const tree=[P(pp(-6,4,-6,-37,-28,-63,-22,-68,0,-47,22,-68,28,-63,6,-37,6,4),gold)];
  obj(0,0,30,-1,.7,hero);obj(0,54,-28,.4,.7,tree);obj(0,104,-14,.6,.7,tree);
  const side=[P(pp(-151,-28,151,-28,151,-12,-151,-12),grass),P(pp(-151,-12,151,-12,151,13,-151,13),clay)];
  for(const x of [-115,-40,40,115])side.push(P(ellipse(x,23,14,14),iron),P(ellipse(x,23,5,5),ink));
  side.push(L(pp(-162,39,162,39),5,iron));obj(1,0,5,T[5],.8,side);
  return hero;
}
export function camera(t,T){return {zoom:1.35+.06*Math.sin(t*.25),x:t<T[5]?6:-4,y:8}}
