// Original paper relief of the two-handed restart. The pose is generic.
const ink = '#203538', cream = '#f7efda', red = '#df5b51', redShade = '#a84042';
const skin = '#d88f69', shade = '#ab6249';

function throwingPlayer(api) {
  const {P,L,pp,ellipse} = api;
  const arm = pp(-26,22,-66,-6,-74,-22,-70,-38,-34,-72,-28,-83,-20,-78,-25,-62,-52,-23,-16,-3);
  const palm = pp(-33,-63,-36,-69,-35,-77,-29,-88,-26,-89,-28,-77,-23,-88,-20,-87,-22,-73,-17,-81,-15,-80,-19,-65,-25,-59);
  const mirror = poly => poly.map(([x,y]) => [-x,y]);
  const face = [P(ellipse(0,-25,20,23),skin,1.7),
    P(pp(-20,-22,-23,-34,-19,-45,-9,-52,4,-52,15,-48,20,-38,18,-28,12,-34,8,-40,0,-38,-11,-36,-16,-25),ink,1),
    L(pp(-12,-25,-7,-25),2,ink), L(pp(4,-25,9,-25),2,ink),
    L(pp(1,-21,-2,-16,2,-16),1.4,shade),L(pp(-4,-10,5,-11),1.8,ink)];
  const ball = [P(ellipse(0,-80,26,26),cream,1.6),
    P(pp(-9,-86,1,-93,12,-86,9,-75,-3,-72),ink,1),
    P(pp(-23,-91,-17,-98,-12,-99,-11,-94,-16,-87,-23,-85),ink,.8),
    P(pp(16,-93,20,-96,24,-88,25,-84,20,-81,15,-86),ink,.8),
    P(pp(-22,-70,-17,-76,-9,-72,-8,-65,-18,-62),ink,.8),
    P(pp(6,-64,13,-70,19,-65,15,-58,6,-55),ink,.8),
    L(pp(-16,-88,-9,-86),1,ink),L(pp(9,-75,13,-70),1,ink)];
  const neck = P(pp(-10,-7,-10,5,-22,11,0,27,21,9,10,5,9,-9),shade,1);
  const shirt = [P(pp(-15,3,-42,-3,-52,11,-40,26,-32,21,-31,75,-16,80,26,78,32,74,31,22,40,26,52,12,40,-3,15,3,0,12),red,1.8),
    P(pp(19,4,36,0,32,22,30,74,20,78,22,39),redShade,.8),
    L(pp(-14,3,-6,11,0,13,6,11,14,3),3,cream),L(pp(-48,12,-38,23),2.5,cream),
    L(pp(48,12,39,22),2.5,cream)];
  return [P(arm,skin,1.7),P(mirror(arm),skin,1.7),neck,...face,...shirt,...ball,
    P(palm,skin,1),P(mirror(palm),skin,1)];
}

export function illustrate(api) {
  const {obj,T} = api;
  const hero = throwingPlayer(api);
  obj(0,0,5,-2,.88,hero);
  // On the facing page a frozen, explicitly schematic attacking half.
  // Golden paper arc travels from the touchline to the lone forward.
  const {P,L,R,pp,ellipse} = api;
  const grass = '#37694e';
  const board = [R(-106,-65,212,131,grass),
    L(pp(-99,-58,96,-58,96,57,-99,57,-99,-58),2.2,cream),
    L(pp(96,-43,61,-43,61,40,96,40),1.6,cream),
    L(pp(96,-21,74,-21,74,19,96,19),1.3,cream),
    L(pp(96,-13,103,-13,103,13,96,13),2,cream),
    L(pp(-65,62,-46,35,-14,12,23,0,45,-3),2,'#ffcb69')];
  function marker(x,y,c) {
    board.push(P(ellipse(x,y,10,10),ink,.8),P(ellipse(x,y,8,8),c,.8));
  }
  marker(-65,63,red); marker(47,-4,red); marker(17,-24,'#78bfe2'); marker(82,5,'#b8e9fb');
  obj(1,0,4,(T[2]??0)-2,.90,board);
  return hero;
}

export function camera(t,T) {
  return {zoom:t<(T[6]??30)?1.24:1.35,x:0,y:-22};
}
