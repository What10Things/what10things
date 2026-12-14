function garden(a) {
  const {P,L,pp} = a;
  const pieces=[P(pp(-112,-80,112,-80,112,74,-112,74),'#345461'),
    P(pp(-112,44,0,40,0,74,-112,74),'#739258'),
    P(pp(0,40,112,42,112,74,0,74),'#eaf2e6')];
  for (const x of [-83,31]) {
    pieces.push(P(pp(x,9,x+41,9,x+41,44,x,44),'#c99579'),
      P(pp(x-6,10,x+19,-16,x+48,10),x>0?'#efefdf':'#734e50'),
      P(pp(x+7,18,x+16,18,x+16,29,x+7,29),'#f6d794'));
  }
  for (const [x,y] of [[-57,-45],[-39,-26]]) {
    for(let i=0;i<3;i++) {
      const t=Math.PI*i/3,dx=7*Math.cos(t),dy=7*Math.sin(t);
      pieces.push(L(pp(x-dx,y-dy,x+dx,y+dy),2,'#fff8e5'));
    }
  }
  return pieces;
}
export function illustrate(api) {
  const parts=garden(api);
  api.obj(0,0,0,-1,.9,parts);
  return parts;
}
