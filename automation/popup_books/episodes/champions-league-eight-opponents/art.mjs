// Original paper coupons and draw bowls. The markings are neutral print symbols.
const navy='#162944', white='#fff2d2', red='#c74339', blue='#286588', amber='#e5ae50';
export function illustrate(api) {
  const {obj,T,P,L,R,pp,ellipse}=api;
  // Original monoline lettering shared by the native book and vector cover.
  const letters={
    P:[[0,5,0,0,2,0,3,1,3,2,2,2.5,0,2.5]],
    O:[[1,0,2,0,3,1,3,4,2,5,1,5,0,4,0,1,1,0]],
    R:[[0,5,0,0,2,0,3,1,3,2,2,2.5,0,2.5],[1.5,2.5,3.2,5]],
    T:[[0,0,3,0],[1.5,0,1.5,5]], C:[[3,0.5,2,0,1,0,0,1,0,4,1,5,2,5,3,4.5]],
    L:[[0,0,0,5,3,5]], U:[[0,0,0,4,1,5,2,5,3,4,3,0]],
    B:[[0,5,0,0,2,0,3,1,3,1.7,2,2.5,0,2.5],[2,2.5,3.2,3.3,3.2,4.2,2,5,0,5]],
    G:[[3,.5,2,0,1,0,0,1,0,4,1,5,2,5,3.1,4.5,3.1,2.8,1.8,2.8]],
    E:[[3,0,0,0,0,5,3,5],[0,2.5,2.5,2.5]]
  };
  function stencil(pieces,word,x,y,cell) {
    for (const [index,letter] of [...word].entries()) {
      for (const stroke of letters[letter]) {
        const points=stroke.map((v,k)=>k%2===0 ? x+(index*4.4+v)*cell : y+v*cell);
        pieces.push(L(pp(...points),1.65,navy));
      }
    }
  }
  function ticket(x,y,colour,away) {
    const pieces=[P(pp(x-83,y-24,x+83,y-24,x+83,y-8,x+75,y,x+83,y+8,x+83,y+24,x-83,y+24,x-83,y+8,x-75,y,x-83,y-8),white,1.6),
      R(x-70,y-18,38,36,colour),L(pp(x-23,y-17,x-23,y+17),1.4,navy)];
    if(away) {
      pieces.push(L(pp(x-65,y,x-40,y),3.5,white),L(pp(x-49,y-9,x-39,y,x-49,y+9),3.5,white));
    } else {
      pieces.push(P(pp(x-66,y-1,x-52,y-14,x-37,y-1,x-41,y-1,x-41,y+11,x-61,y+11,x-61,y-1),white,1));
    }
    if (away) {
      stencil(pieces,'CLUB',x-12,y-18,3.3);
      stencil(pieces,'BRUGGE',x-12,y+2,3.3);
    } else {
      stencil(pieces,'PORTO',x-12,y-10,3.9);
    }
    return pieces;
  }
  const hero=[...ticket(-4,-32,red,false),...ticket(5,30,blue,true)];
  obj(0,0,0,-4,.96,hero);
  const pots=[];
  for(let i=0;i<4;i++){
    const x=(i%2)*93-46, y=Math.floor(i/2)*67-37;
    pots.push(P(ellipse(x,y,34,8),amber,1.3),
      P(pp(x-35,y,x-28,y+20,x-18,y+29,x+18,y+29,x+28,y+20,x+35,y),navy,1.5),
      L(pp(x-28,y+3,x+28,y+3),2,amber));
    for(let j=0;j<=i;j++) pots.push(P(ellipse(x+(j-i/2)*8,y+15,2.5,2.5),white,.5));
  }
  obj(1,0,2,(T[2]??0)-2,.92,pots);
  return hero;
}
export function camera(t,T) {return {zoom:t<(T[4]??20)?1.24:1.32,x:0,y:-16};}
