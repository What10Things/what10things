export function illustrate({P,L,pp,ellipse,obj,T}) {
  const steel='#7b9d9f', shadow='#22494f', water='#59b6bc', gold='#eac181';
  const wheel=[P(ellipse(0,-55,81,81),steel),P(ellipse(0,-55,69,69),'#f2dfbb')];
  for(const y of [-125,15]){
    wheel.push(L(pp(0,-55,0,y),13,shadow),P(ellipse(0,y,36,36),steel),
      P(ellipse(0,y,27,27),'#f4e5ca'),P(pp(-26,y,26,y,18,y+15,-18,y+15),water));
  }
  wheel.push(P(ellipse(0,-55,13,13),gold),L(pp(-90,36,90,36),4,shadow));
  const bridge=[L(pp(-94,-13,96,-13),9,steel),L(pp(-94,-20,96,-20),3,water)];
  for(const x of [-76,-35,6,47,86])bridge.push(L(pp(x,-11,x,51),7,steel));
  obj(0,-52,17,.3,.8,wheel);obj(1,-64,28,T[5],.8,wheel);obj(1,79,8,T[5]+.3,.7,bridge);
  return wheel;
}
export function camera(){return {zoom:1.12,x:-4,y:6}}
