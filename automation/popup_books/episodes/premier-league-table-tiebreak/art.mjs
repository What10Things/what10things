// Native cut-paper marks for the cover and pop-up pages. No club badges or archive images.
const ink = '#173d42', cream = '#fff0ce', blue = '#315e88', red = '#a34132', gold = '#efbd63';

function shirt({P, L, pp}, x, y, c, scale) {
  const pts = [[-24,-37],[-51,-22],[-39,1],[-27,-4],[-28,40],[27,40],[26,-4],[40,1],[51,-22],[23,-37],[10,-41],[0,-32],[-10,-41]];
  const place = (points,dx=0,dy=0) => points.map(([a,b])=>[x+scale*a+dx,y+scale*b+dy]);
  return [P(place(pts,3,5),ink),P(place(pts),c),
    L(place([[-11,-39],[0,-28],[11,-39]]),4,cream),
    L(place([[-44,-14],[-39,-4]]),3,cream),L(place([[43,-15],[38,-5]]),3,cream),
    L(place([[-17,33],[17,33]]),2,gold)];
}
export function illustrate(api) {
  const {P,L,ellipse,obj,T,pp}=api;
  const plate=[P(pp(-142,-77,135,-83,140,74,-136,82),ink),P(pp(-138,-83,131,-89,135,67,-139,75),cream),
    P(pp(-130,-69,122,-74,123,-54,-130,-48),ink),
    ...shirt(api,-67,-5,blue,.73),...shirt(api,-64,43,red,.48),
    L(pp(-15,-28,2,-28,2,43,-15,43),4,ink),
    P(ellipse(63,3,42,42),gold),P(ellipse(63,3,34,34),cream),
    P(pp(46,-9,65,-20,73,-18,73,21,80,21,80,27,50,27,50,21,59,21,59,-6,50,-2),ink)];
  obj(0,0,13,-1,.87,plate);
  obj(1,0,19,(T[2]??0)-1,.93,plate);
  const ball=[P(ellipse(0,0,51,51),ink),P(ellipse(0,-3,48,48),cream),P(pp(-1,-20,17,-7,12,13,-12,13,-19,-7),ink)];
  for(let i=0;i<5;i++){
    const a=-Math.PI/2+i*2*Math.PI/5;
    const co=Math.cos(a),si=Math.sin(a);
    const xy=(r,w)=>[co*r-si*w,si*r+co*w-2];
    ball.push(P([xy(47,-8),xy(39,-12),xy(34,0),xy(38,12),xy(47,7)],ink),
      L([xy(18,0),xy(35,0)],1.8,ink));
  }
  obj(1,0,120,(T[6]??0)-1,.8,ball);
  return plate;
}
export function camera(t,T) {
  const goals=t>=(T[6]??60);
  return {zoom:goals?1.34:1.26,x:goals?4:-4,y:goals?-46:-31};
}
