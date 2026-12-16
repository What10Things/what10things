// Self-contained cover art: one affected drawer beside three separate services.
export function illustrate(api) {
  const {P,L,pp,ellipse}=api;
  const marks=[
    P(pp(-108,-78,108,-78,108,78,-108,78),'#13233f'),
    P(pp(-98,-64,98,-64,98,-15,-98,-15),'#ef5c67'),
    P(pp(-98,-5,-8,-5,-8,48,-98,48),'#39c69b'),
    P(pp(8,-5,98,-5,98,48,8,48),'#62a8ff'),
    P(pp(-98,58,98,58,98,71,-98,71),'#65d27c'),
    L(pp(-78,-38,50,-38,75,-18),5,'#ffd452'),
    P(pp(38,-46,92,-30,74,5,20,-11),'#fff5d8'),
    P(ellipse(-72,22,9,9),'#f7e7bd'),P(ellipse(48,22,9,9),'#f7e7bd')
  ];
  const dials=[
    P(pp(-112,-78,112,-78,112,78,-112,78),'#13233f'),
    P(ellipse(-55,-4,43,43),'#fff4d6'),P(ellipse(55,-4,43,43),'#fff4d6'),
    L(pp(-55,-4,-84,-27),7,'#ef5c67'),L(pp(55,-4,77,-31),7,'#39c69b'),
    P(ellipse(-55,-4,7,7),'#ba3f55'),P(ellipse(55,-4,7,7),'#218a70'),
    L(pp(-94,60,-17,60),5,'#ef5c67'),L(pp(17,60,94,60),5,'#39c69b')
  ];
  api.obj(0,0,7,-1,.88,marks);
  api.obj(1,0,7,(api.T[6]||0)-1.5,.82,dials);
  return marks;
}
export function camera(){ return {zoom:1.08,x:0,y:-14}; }
