// Original overhead teaching model. Paint is the boundary. Net side is on the right.
// Positions demonstrate IFAB's rule and make no measured reconstruction of the derby save.
const ink='#173444', deep='#174c41', fern='#386e50', green='#398558', pale='#6a9a6a';
const ivory='#fff9e7', grey='#b8c4b9', gold='#f0ac47', leather='#be7141';

function ball(api,x,y,r) {
  const {P,L,ellipse}=api;
  const marks=[P(ellipse(x,y,r,r),ink,1),P(ellipse(x,y,r*.96,r*.96),ivory,1)];
  const polar=(angle,rad,tangent=0)=>[x+r*(Math.cos(angle)*rad-Math.sin(angle)*tangent),
    y+r*(Math.sin(angle)*rad+Math.cos(angle)*tangent)];
  const angles=Array.from({length:5},(_,i)=>-.98+i*2*Math.PI/5);
  marks.push(P(angles.map(a=>polar(a,.34)),ink,1));
  for(const a of angles) {
    marks.push(L([polar(a,.32),polar(a,.67)],1.1,ink),
      P([polar(a,.67),polar(a,.81,-.16),polar(a,.93,-.12),polar(a,.97,0),
        polar(a,.95,.11),polar(a,.81,.15)],ink,1));
  }
  return marks;
}

function glove(api) {
  const {P,L,pp}=api;
  const palm=pp(56,21,51,7,49,-7,48,-28,52,-35,58,-33,62,-10,
    61,-43,65,-48,72,-47,76,-17,78,-49,84,-52,90,-46,89,-15,
    96,-40,102,-41,106,-35,101,-6,100,9,111,28,102,47,78,56,65,42,
    50,35,40,19,40,12,45,9,52,14);
  return [P(palm,ink,2),P(palm.map(([x,y])=>[x-1,y-2]),gold,1),
    P(pp(69,26,72,7,93,3,99,13,103,28,85,40),leather,1),
    L(pp(65,-30,68,-12),2,ivory),L(pp(81,-36,81,-16),2,ivory),L(pp(98,-27,95,-12),2,ivory),
    L(pp(53,-18,55,-9),1.7,ivory),P(pp(78,49,107,29,121,48,92,71),ink,1),
    L(pp(87,49,105,37),3,ivory)];
}

function turf(api,edge) {
  const {P,L,pp}=api;
  const marks=[P(pp(-141,-77,130,-77,135,76,-136,81),deep),
    P(pp(-145,-83,128,-83,130,69,-144,69),green),
    P(pp(-145,-83,-83,-83,-83,69,-144,69),fern),
    P(pp(58,-83,128,-83,130,69,58,69),fern)];
  for (const [x,y] of [[-109,-62],[-83,31],[-109,54],[62,-65],[109,12],[-60,-42],[32,43],[-66,54],[22,-60]]) {
    marks.push(L(pp(x-3,y+2,x,y-2,x+2,y+1,x+4,y-3),1.2,pale));
  }
  marks.push(P(pp(edge-15,-83,edge,-83,edge,69,edge-15,69),ivory,1));
  return marks;
}

export function illustrate(api) {
  const {P,L,pp,obj,T}=api;
  const edge=-37, radius=52;
  // The ink rim's fieldmost point is -47. It crosses the goal-side edge of the paint at -37.
  const hero=[...turf(api,edge),...glove(api),...ball(api,5,-9,radius)];
  obj(0,0,7,-1,.75,hero);
  // The turn exchanges the arrested ball for a completely clear example with a visible strip of turf.
  const clear=[...turf(api,edge),...ball(api,34,-9,radius)];
  obj(1,0,8,(T[4]??0)-2,.80,clear);
  const lens=[P(pp(-66,-20,66,-20,66,20,-66,20),deep),
    P(pp(-32,-20,-20,-20,-20,20,-32,20),ivory),...ball(api,14,0,15),
    L(pp(-18,0,-2,0),2.5,gold)];
  obj(1,0,114,(T[6]??0)-1,.8,lens);
  return hero;
}

export function camera(t,T) {
  const second=t>=(T[6]??55);
  return {zoom:second?1.29:1.25,x:second?3:-2,y:second?-35:-29};
}
