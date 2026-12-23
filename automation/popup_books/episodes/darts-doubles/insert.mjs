// Reusable section through a conventional wired double, dimensioned in millimetres.
export function section(g,h,depth,tilt,show){
 const C='#172f39',metal='#a9babc',wood='#ddb178',red='#ca382a'
 const P=h.camera(215,355,17,tilt,.19)
 function bar(lo,hi,a,b,c){
  h.poly(c,[P(a,hi,0),P(a,lo,0),P(b,lo,0),P(b,hi,0)])
  h.poly(c,[P(b,hi,0),P(b,lo,0),P(b,lo,-16),P(b,hi,-16)])
 }
 for(let [lo,hi,c] of [[-22,-4,C],[4,22,C],[-4,4,red]]){
  bar(lo,hi,-17,0,c)
  h.poly(lo==-4?'#c56648':wood,[P(0,hi,0),P(0,lo,0),P(0,lo,-16),P(0,hi,-16)])
  for(let y=lo+.09;y<hi;y+=.24)h.line(y%1>.35?'#743b284f':'#f8ddaf88',1,P(0,y,0),P(0,y+Math.sin(y*13)*.2,-15.7))
 }
 for(let dy of [4.75,-4.75]){
  h.line('#768697',25,P(-16,dy,.75),P(0,dy,.75));h.line('#d9e0dc',6,P(-16,dy+.3,.75),P(0,dy+.3,.75))
  h.dot(...P(0,dy,.75),13,C);h.dot(...P(0,dy,.75),11,metal)
 }
 h.dart(P,0,0,depth,.33)
 if(show===1){h.arrow(...P(0,4,0),...P(0,.2,0));h.label('4 mm',210,194)}
 if(show===2){h.arrow(355,465,...P(0,0,depth));h.label('Point in red',295,505)}
 if(show===3){h.arrow(298,178,...P(0,4.75,.75));h.label('1.5 mm wire',285,146)}
}
