// Native book and cover mark: a brass-bound observing window. The three
// coloured trails are observations; cream guide-dashes are pencil extensions.
function skyWindow(api, withGuides) {
  const {P, L, pp, ellipse} = api;
  const brass = '#d99741', paper = '#f4e6cb', sky = '#172e50';
  const pieces = [
    P(pp(-119,-82,119,-82,119,82,-119,82), brass),
    P(pp(-111,-74,111,-74,111,74,-111,74), sky)
  ];
  for (const [x,y,r] of [[-88,-49,2],[-60,42,2],[9,-55,2.5],[89,43,2],[-48,-61,1.6],[69,-25,2],[25,49,2]]) {
    pieces.push(P(ellipse(x,y,r,r),paper));
  }
  const radiant = [-15,-9];
  for (const [dx,dy,colour] of [[-70,-43,'#f2a96e'],[87,-44,'#8acfc6'],[60,64,'#f4d776']]) {
    function at(t) { return [radiant[0]+dx*t,radiant[1]+dy*t]; }
    pieces.push(L([at(.58),at(1)],4,colour),P(ellipse(...at(1),3.2,3.2),colour));
    if (withGuides) {
      for (let i=0;i<4;i++) pieces.push(L([at(.06+i*.13),at(.12+i*.13)],1.8,paper));
    }
  }
  if (withGuides) {
    pieces.push(P(ellipse(...radiant,6,6),brass),P(ellipse(...radiant,3.5,3.5),sky));
  }
  for (const x of [-92,79]) {
    pieces.push(P(pp(x,-88,x+14,-88,x+14,-72,x,-72),'#8f5f31'),L(pp(x+3,-80,x+11,-80),1.7,paper));
  }
  return pieces;
}
export function illustrate(api) {
  const front = skyWindow(api,false), reverse = skyWindow(api,true);
  api.obj(0,0,7,-1,.85,front);
  api.obj(1,0,7,(api.T[2] || 0)-2,.85,reverse);
  return reverse;
}
export function camera(t, turns) {
  const focus = Math.max(0,Math.min(1,(t-(turns[2] || 30))/2));
  return {zoom:1.12+.12*focus, x:0, y:-20};
}
