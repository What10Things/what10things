// Cut paper on an ivory chart board. The paths and instrument are illustrative.
const night = '#173b48', shadow = '#142e3b', teal = '#28636b', gold = '#f4c16a';
const paper = '#ffefd1', white = '#fff7e5', blue = '#4fadd2', warm = '#e77a4e';

function dial({P,L,ellipse}, x,y,r,angle){
  const parts = [
    P(ellipse(x+3,y+6,r,r),shadow), P(ellipse(x,y,r,r),gold),
    P(ellipse(x,y,r*.86,r*.86),night), P(ellipse(x,y,r*.76,r*.76),paper)
  ];
  for(let j=0;j<=14;j++){
    const a=2.38+j*(4.7/14), v=j%2===0?.52:.61;
    parts.push(L([[x+r*v*Math.cos(a),y+r*v*Math.sin(a)],
                  [x+r*.69*Math.cos(a),y+r*.69*Math.sin(a)]],j%2===0?2.2:1,teal));
  }
  parts.push(P([[x+5*Math.cos(angle+1.57),y+5*Math.sin(angle+1.57)],
    [x+r*.64*Math.cos(angle),y+r*.64*Math.sin(angle)],
    [x-5*Math.cos(angle+1.57),y-5*Math.sin(angle+1.57)]],warm),
    P(ellipse(x,y,r*.10,r*.10),night));
  return parts;
}
export function illustrate(api){
  const {P,L,pp,ellipse,obj,T}=api;
  const board=[P(pp(-145,-88,130,-81,137,82,-137,75),shadow),
    P(pp(-150,-93,126,-88,129,75,-145,70),teal),
    P(pp(-135,-79,113,-75,116,62,-132,59),paper)];
  for(let x=-108;x<111;x+=30)board.push(L([[x,-69],[x+3,49]],1,'#c8c3a7'));
  for(let y=-56;y<59;y+=22)board.push(L([[-128,y],[111,y+3]],1,'#c8c3a7'));
  board.push(L([[-127,10],[111,13]],3,night));
  // Ten paper traces from a common patch: two cool runs below the rule, eight mild runs above.
  for(const [i,y] of [-65,-61,-54,-50,-42,-38,-29,-25,29,45].entries()){
    const c=i>=8?(i===9?blue:'#67a0ad'):['#d55f40','#e9814e','#db9850','#bd7849'][i%4];
    const p=[[-117,-22],[-68,-25+i*.8],[-21,-12+i*1.3],[23,-27+(y+25)*.32],[64,-18+(y+20)*.5],[102,y]];
    board.push(L(p,3.9,shadow),L(p.map(([a,b])=>[a,b-1]),2.65,c),P(ellipse(103,y-1,2.3,2.3),c));
  }
  board.push(...dial(api,-105,42,43,2.8));
  for(const x of [-113,89])board.push(P(pp(x-8,-99,x+8,-99,x+10,-83,x-6,-83),gold));
  obj(0,0,12,-1,.8,board);
  const strip=[P(pp(-102,-40,101,-40,101,40,-102,40),paper)];
  for(let i=0;i<10;i++)strip.push(P(ellipse(-76+i%5*37,-15+Math.floor(i/5)*33,11,11),i<2?blue:warm));
  // The shared book turns only once. Print its reverse before that turn
  // finishes so the next exchange opens onto a working instrument.
  obj(1,0,5,(T[4]??0)-2,.9,board);
  obj(1,0,119,(T[6]??0)-1.6,.85,strip);
  const slips=[P(pp(-103,-43,103,-43,103,43,-103,43),paper),P(pp(-82,-20,-10,-20,-10,18,-82,18),blue),
    P(pp(10,-20,82,-20,82,18,10,18),warm),
    L(pp(-59,-1,-38,-1),3,paper),L(pp(37,-1,58,-1),3,paper),L(pp(47,-12,47,10),3,paper)];
  obj(1,0,126,(T[12]??0)-1.8,.85,slips);
  return board;
}
export function camera(t,T){
  // Come closer to the ledger on the second page, then settle on the two objects.
  const shelf=t<(T[7]??75);
  return {zoom:shelf?1.24:1.30,x:shelf?-5:5,y:-35};
}
