// Hand-built paper relief. The space below the rain is part of the illustration.
// Rain geometry is qualitative. No historical observation or measured distance.
const slate = '#334b60', blue = '#54849a', light = '#afd5d1';
const cream = '#f3dfb1', russet = '#bf805a', iron = '#334c50';

function cloud(api) {
  const {P, pp} = api;
  const top = pp(-104,-34,-100,-44,-94,-49,-85,-50,-82,-59,-73,-66,-61,-67,
    -51,-63,-45,-76,-34,-84,-18,-87,-5,-84,6,-77,16,-75,26,-82,39,-83,
    51,-79,61,-70,68,-58,80,-57,90,-51,95,-44,105,-43,111,-37,109,-30,
    102,-25,86,-23,68,-25,51,-23,34,-26,17,-23,0,-27,-20,-25,
    -38,-28,-59,-24,-78,-27,-91,-24,-103,-28);
  const lower = pp(-99,-34,-85,-39,-68,-38,-54,-45,-39,-45,-25,-40,
    -10,-47,1,-48,17,-44,30,-51,47,-50,62,-40,73,-44,86,-42,101,-35,
    106,-31,99,-26,85,-25,68,-27,51,-25,34,-28,16,-25,0,-29,-20,-27,
    -38,-30,-58,-26,-77,-29,-92,-26);
  return [P(top,blue,1.7),P(lower,slate,1.2)];
}

function rain(api) {
  const {L,pp} = api, marks = [];
  for (let col=0;col<14;col++) {
    const x=-69+col*11;
    const h=20+18*Math.sin((col+1)*Math.PI/15)+(col%3)*3;
    marks.push(L(pp(x,-22,x-3,-12),3.9,blue),
      L(pp(x-4,-7,x-6,-2+h*.21),2.7,blue),
      L(pp(x-8,4+h*.21,x-10,4+h*.48),1.8,'#719ba3'));
  }
  return marks;
}

function stop(api) {
  const {P,L,R,pp}=api;
  return [P(pp(-96,85,90,85,112,91,-110,91),russet,1.4),
    P(pp(-65,53,24,53,37,60,-77,60),'#e6b474',1.8),
    P(pp(-66,61,25,61,25,83,-66,83),light,1.5),
    L(pp(-65,60,-65,85),3,iron),L(pp(-25,60,-25,82),2,iron),
    L(pp(25,60,25,85),3,iron),L(pp(-50,75,9,75),3.8,russet),
    L(pp(-46,77,-46,84),2,iron),L(pp(6,77,6,84),2,iron),
    L(pp(51,52,51,85),3,iron),R(43,47,17,8,cream),
    P(pp(67,69,86,69,82,74,82,85,71,85,71,74),light,1.3),
    L(pp(68,69,85,69),2.6,iron)];
}

function radarSection(api) {
  const {P,L,R,pp,ellipse}=api;
  return [
    P(pp(-135,44,-134,10,-116,-2,-103,3,-77,39,-60,45), '#8e9d86', 1),
    R(-119,-7,15,9,light),P(ellipse(-111,-8,8,6),cream,1),
    P(pp(-105,-7,34,-20,34,-16), '#deaa64', .8),
    L(pp(-105,-7,28,-18),1.8,'#ca8a42')
  ];
}

export function illustrate(api) {
  const {obj,T,P,pp}=api;
  const hero=[...cloud(api),...rain(api),...stop(api)];
  obj(0,0,8,-1,.82,hero);
  // Keep the curtain above the roof when the question returns to the book.
  obj(1,0,5,(T[4]??0)-2,.84,[...hero,...radarSection(api)]);
  // A paper pointer appears beside the *end* of the streaks on the naming question.
  obj(1,0,5,T[10]??150,.38,[P(pp(92,27,77,22,89,17,87,20,108,15,110,20,88,24),cream,1)]);
  return hero;
}

export function camera(t,T) {
  const tailDetail=t>=(T[10]??150);
  return {zoom:tailDetail?1.38:1.21,x:tailDetail?-4:0,y:tailDetail?-30:-24};
}
