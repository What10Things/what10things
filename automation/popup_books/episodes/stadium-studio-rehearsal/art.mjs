// Standalone book art reused with permission from the original What10Things episode.
// The separate shot module drives the new documentary cut.
const ink='#192c39', cream='#fff1ce', gold='#efb553', iron='#7a969f';
const grass='#4b9666', shade='#377f55', lower='#306f79', clay='#a36949';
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

export function camera(t,T) {
  const detail = t >= T[5];
  return {zoom: detail ? 1.36 : 1.24, x: detail ? 0 : 8, y: 8};
}
