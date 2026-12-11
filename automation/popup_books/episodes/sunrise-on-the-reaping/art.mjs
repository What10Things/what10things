// Original folded district register. Two differently cut slips per bank,
// with twelve printed rows on both panels. No franchise insignia or cover art.
const ink = '#202b33';
const stock = '#f5e6c4';
const copper = '#a34733';
const teal = '#275e62';
const brass = '#dbaf62';

function ledger(api, expanded) {
  const {P, L, pp} = api;
  const left = -96, fold = 0, right = expanded ? 96 : 0;
  const pieces = [
    P(pp(left+4,-86,right+8,-83,right+8,92,left+4,90),ink),
    P(pp(left,-90,fold,-86,fold,86,left,82),stock)
  ];
  if (expanded) {
    pieces.push(P(pp(fold,-86,right,-91,right,81,fold,86),'#ecd2a4'));
  }
  for (let row = 0; row < 12; row++) {
    const y = -76+row*13;
    for (let col = 0; col < (expanded ? 4 : 2); col++) {
      const x = -80+col*44;
      const colour = col < 2 ? teal : copper;
      pieces.push(P(pp(x,y,x+24,y,x+27,y+3,x+27,y+8,x,y+8),colour,0.65));
      pieces.push(L(pp(x+5,y+4,x+17,y+4),1.15,stock));
    }
  }
  pieces.push(L(pp(fold,-86,fold,85),2.5,ink));
  for (const y of [-55,55]) {
    pieces.push(P(pp(fold-7,y-3,fold+7,y-3,fold+7,y+3,fold-7,y+3),brass,0.65));
  }
  return pieces;
}

export function illustrate(api) {
  const full = ledger(api,true);
  api.obj(0,0,0,-1,0.8,ledger(api,false));
  api.obj(1,0,0,(api.T[2] || 0)-2,0.8,full);
  return full;
}

export function camera(t,turns) {
  return {zoom: t < (turns[2] || 30) ? 1.19 : 1.25, x:0, y:-15};
}
