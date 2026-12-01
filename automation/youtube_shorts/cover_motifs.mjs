/** Reusable paper-cut cover heroes. Geometry is illustrative, never a claimed photograph. */
export const MOTIFS = Object.freeze([
  'planet', 'moon', 'canal', 'transit', 'economy', 'cup', 'aggregate',
  'owngoal', 'wrestling', 'stadium', 'voice', 'runway', 'tree',
]);

export function illustrate({P, L, pp, ellipse, cover} = {}) {
  const motif = cover?.motif;
  if (!MOTIFS.includes(motif)) throw new RangeError('Unknown cover motif: ' + motif);
  if (![P, L, pp, ellipse].every(fn => typeof fn === 'function')) {
    throw new TypeError('Cover motifs require P, L, pp and ellipse primitives');
  }
  const C = {
    ink: '#223c49', shadow: '#152d38', cream: '#fff0cc', paper: '#e9d5ac',
    gold: '#efbc60', light: '#ffe3a0', teal: '#438d83', mint: '#9bc6ac',
    sky: '#83c6dc', blue: '#477c99', rust: '#c66b54', red: '#ae5448',
    wood: '#967052', green: '#3e7156', pale: '#d3ddd1',
  };
  const marks = [];
  const poly = (points, colour = C.cream, width = 1.5) => marks.push(P(points, colour, width));
  const line = (points, width = 2.5, colour = C.ink) => marks.push(L(points, width, colour));
  const disk = (x, y, rx, ry = rx, colour = C.cream, width = 1.5) => poly(ellipse(x, y, rx, ry), colour, width);
  const rect = (x, y, w, h, colour, width = 1.5) => poly(pp(x,y,x+w,y,x+w,y+h,x,y+h), colour, width);
  const arc = (x, y, rx, ry, start, end, steps = 28) => Array.from({length: steps+1}, (_, i) => {
    const a = start + (end-start)*i/steps;
    return [x+Math.cos(a)*rx, y+Math.sin(a)*ry];
  });
  const ring = (x, y, rx, ry, width = 2, colour = C.cream) => line(arc(x,y,rx,ry,0,Math.PI*2,40), width, colour);
  const star = (x, y, radius, inner = .43, count = 5) => Array.from({length: count*2}, (_, i) => {
    const a = i*Math.PI/count-Math.PI/2, r = radius*(i%2 ? inner : 1);
    return [x+Math.cos(a)*r,y+Math.sin(a)*r];
  });
  const arrow = (points, colour = C.gold, width = 5, size = 11) => {
    line(points, width, colour);
    const [x,y] = points.at(-1), [px,py] = points.at(-2);
    const a = Math.atan2(y-py,x-px);
    poly([[x,y],[x-size*Math.cos(a-.55),y-size*Math.sin(a-.55)],
      [x-size*Math.cos(a+.55),y-size*Math.sin(a+.55)]], colour, .7);
  };
  const ball = (x,y,r) => {
    disk(x+2,y+3,r,r,C.shadow,.8);
    disk(x,y,r,r,C.cream,1.8);
    poly(star(x,y,r*.39,.82),C.ink,.8);
    for (let i=0;i<5;i++) {
      const a = -Math.PI/2+i*Math.PI*2/5;
      const sx=x+Math.cos(a)*r*.35, sy=y+Math.sin(a)*r*.35;
      const ex=x+Math.cos(a)*r*.85, ey=y+Math.sin(a)*r*.85;
      line([[sx,sy],[ex,ey]],1.5,C.ink);
      poly([[ex,ey],[x+Math.cos(a-.22)*r*.98,y+Math.sin(a-.22)*r*.98],
        [x+Math.cos(a+.22)*r*.98,y+Math.sin(a+.22)*r*.98]],C.ink,.5);
    }
  };
  const trophy = (offsetY = 0, scale = 1) => {
    const t = points => points.map(([x,y])=>[x*scale,y*scale+offsetY]);
    const p = (points, colour, width = 1.5) => poly(t(points),colour,width);
    const l = (points, width, colour) => line(t(points),width*scale,colour);
    p(pp(-57,-61,-87,-61,-84,-24,-65,-5,-41,-5,-37,-21,-57,-23,-67,-34,-70,-46,-53,-46),C.gold);
    p(pp(57,-61,87,-61,84,-24,65,-5,41,-5,37,-21,57,-23,67,-34,70,-46,53,-46),C.gold);
    p(pp(-34,-9,-61,55,-44,48,-34,65,-9,3),C.sky);
    p(pp(34,-9,62,51,44,47,33,65,9,3),C.blue);
    p(pp(-49,-79,52,-79,47,-33,30,-8,10,5,10,45,-11,45,-11,5,-31,-8,-47,-33),C.gold,2);
    p(pp(-43,-72,-18,-72,-20,-33,-13,-8,-31,-18,-40,-37),C.light,.5);
    p(pp(11,7,21,10,20,49,-19,49,-19,41,11,41),C.wood,.6);
    p(pp(-26,44,26,44,35,64,-35,64),C.gold);
    p(pp(-45,63,45,63,49,83,-49,83),C.cream);
    p(pp(-49,82,49,82,53,91,-53,91),C.wood);
    l(pp(-42,-69,44,-69),3,C.cream);
    l(pp(-19,72,22,72),3,C.gold);
  };

  switch (motif) {
    case 'planet': {
      // The dashed orbit and drawn question mark signal an unknown candidate world.
      for (let i=0;i<13;i++) line(arc(0,0,95,111,i*.47,i*.47+.24),2,C.gold);
      disk(2,3,76,77,C.shadow,1);
      disk(-3,-4,75,76,C.teal,2);
      poly(pp(-65,-43,-49,-62,-25,-75,-2,-79,19,-76,41,-64,57,-47,33,-39,1,-44,-27,-35),C.mint,.6);
      poly(pp(-73,-2,-61,17,-33,24,0,16,36,23,69,8,65,35,43,54,15,65,-12,65,-46,49,-65,29),C.blue,.5);
      line(arc(-8,-28,21,21,Math.PI*1.06,Math.PI*2.36),7,C.cream);
      line(pp(7,-13,-6,1,-6,13),7,C.cream);
      disk(-6,31,5.5,5.5,C.cream,.7);
      poly(star(77,-91,9),C.cream,.6);
      poly(star(-74,89,7),C.gold,.5);
      break;
    }
    case 'moon': {
      line(arc(-2,8,93,106,Math.PI*.11,Math.PI*1.75),2.4,C.gold);
      disk(-5,-9,78,78,C.shadow,1);
      disk(-9,-15,77,77,C.cream,2);
      poly(arc(-9,-15,74,74,-Math.PI*.46,Math.PI*.55).concat([[-7,45],[12,10],[20,-29]]),C.paper,.5);
      for (const [x,y,r] of [[-41,-49,18],[18,-47,13],[-46,8,11],[3,25,22],[36,-4,10],[-17,-6,8]]) {
        disk(x,y,r,r,C.wood,.8);
        disk(x+3,y+3,r*.75,r*.75,C.paper,.6);
        line(arc(x,y,r,r,Math.PI*1.1,Math.PI*1.9),1.4,C.cream);
      }
      disk(59,87,30,30,C.cream,1);
      disk(59,87,26,26,C.blue,.6);
      poly(pp(38,77,48,66,55,69,55,77,64,80,58,91,46,87,43,96,36,91),C.mint,.6);
      poly(pp(66,91,79,85,82,94,71,108,64,106,65,100),C.mint,.6);
      poly(star(-72,95,8),C.gold,.6);
      break;
    }
    case 'canal': {
      poly(pp(-96,31,28,31,28,79,94,79,94,116,-96,116),C.shadow,1.8);
      poly(pp(-94,25,29,25,29,74,94,74,94,109,-94,109),C.sky,1.8);
      for (const y of [49,72,94]) line(pp(-91,y,-76,y,-66,y-3,-53,y,-41,y,-31,y-3,-16,y,16,y),2,C.cream);
      for (const y of [88,102]) line(pp(46,y,59,y-2,73,y+1,90,y),2,C.cream);
      rect(27,-8,14,121,C.wood,1.7);
      rect(32,-12,4,126,C.gold,.6);
      line(pp(28,16,40,16),3,C.ink);line(pp(28,64,40,64),3,C.ink);
      poly(pp(-88,8,21,8,11,32,-65,32,-80,23),C.rust,2);
      rect(-70,-31,68,39,C.cream,1.7);
      poly(pp(-76,-32,-64,-43,-8,-43,7,-32),C.ink,1.5);
      for (const x of [-61,-40,-19]) rect(x,-23,14,18,C.teal,1);
      line(pp(-78,13,14,13),3,C.gold);
      arrow(pp(72,45,72,-36),C.gold,8,17);
      line(pp(51,74,90,74),3,C.cream);
      line(pp(-92,25,-83,25),3,C.cream);
      break;
    }
    case 'transit': {
      for (let i=0;i<12;i++) {
        const a=i*Math.PI/6;
        line([[Math.cos(a)*80-8,Math.sin(a)*80-22],
          [Math.cos(a)*91-8,Math.sin(a)*91-22]],3.4,C.gold);
      }
      disk(-8,-22,74,74,C.gold,2);
      disk(-18,-31,55,55,C.light,.5);
      line(pp(-83,5,85,5),1.4,C.cream);
      disk(31,5,31,31,C.cream,1);
      disk(33,5,28,28,C.ink,1);
      line(pp(-90,82,-90,119,92,119),2,C.sky);
      line(pp(-86,92,-43,92,-31,94,-20,110,19,110,31,94,45,92,89,92),5.5,C.gold);
      disk(-84,92,3,3,C.cream,.5);disk(88,92,3,3,C.cream,.5);
      break;
    }
    case 'economy': {
      poly(pp(-93,36,-78,25,-30,25,-23,36,-23,90,-93,90),C.wood,2);
      rect(-89,42,62,12,C.paper,1);rect(-89,65,62,12,C.paper,1);
      line(pp(-80,38,-80,86),3,C.ink);line(pp(-41,38,-41,86),3,C.ink);
      line(pp(-64,34,-64,-48),3,C.gold);
      for (let i=0;i<4;i++) {
        const y=-37+i*16;
        poly(pp(-64,y,-78,y-12,-80,y-22,-69,y-16,-64,y-6),C.gold,.8);
        poly(pp(-64,y,-50,y-12,-48,y-22,-59,y-16,-64,y-6),C.gold,.8);
      }
      disk(-4,7,41,41,C.wood,1.7);disk(-7,3,41,41,C.gold,1.7);
      ring(-7,3,31,31,2,C.cream);
      poly(star(-7,3,20),C.cream,1);
      rect(32,-72,61,137,C.ink,2.1);
      rect(38,-63,49,111,C.cream,1);
      rect(52,-61,22,5,C.ink,.6);
      disk(63,-9,18,18,C.teal,1);
      arrow(pp(52,-12,71,-12),C.cream,2.8,7);
      arrow(pp(72,-5,53,-5),C.gold,2.8,7);
      disk(62,56,3.3,3.3,C.cream,.5);
      arrow(pp(-77,109,-13,109,25,109,75,109),C.sky,4.5,12);
      break;
    }
    case 'cup': {
      trophy(-14,1);
      ball(63,87,29);
      poly(star(-74,-101,10),C.sky,.8);
      poly(star(69,-104,7),C.gold,.6);
      break;
    }
    case 'aggregate': {
      trophy(-32,.84);
      // Blank score displays deliberately contain no invented match scores.
      for (const x of [-94,12]) {
        rect(x+3,63,82,54,C.shadow,1.1);
        rect(x,59,82,54,C.cream,1.5);
        rect(x+5,64,72,10,C.blue,.6);
        line(pp(x+12,91,x+29,91),4,C.ink);
        line(pp(x+53,91,x+70,91),4,C.ink);
        disk(x+41,86,2.2,2.2,C.ink,.5);disk(x+41,97,2.2,2.2,C.ink,.5);
      }
      line(pp(-5,85,7,85),4.5,C.gold);line(pp(1,79,1,91),4.5,C.gold);
      break;
    }
    case 'owngoal': {
      poly(pp(-82,-47,59,-47,89,-21,89,87,-82,87),C.teal,1.6);
      poly(pp(-82,-47,-54,-70,88,-70,88,88,59,63,59,-47),C.blue,1.5);
      for (let x=-64;x<60;x+=24) line(pp(x,-45,x,83),1.2,C.mint);
      for (let y=-28;y<85;y+=23) line(pp(-80,y,59,y),1.2,C.mint);
      line(pp(-82,86,-82,-47,59,-47,59,87),7,C.cream);
      line(pp(-82,-47,-54,-70,88,-70,88,88),5,C.paper);
      line(pp(59,-47,88,-70),5,C.cream);
      arrow(arc(-35,38,59,50,Math.PI*1.05,Math.PI*1.96),C.gold,6.5,15);
      ball(33,76,33);
      disk(62,-91,30,30,C.shadow,1.4);disk(59,-95,29,29,C.cream,1.7);
      ring(59,-95,23,23,1.5,C.gold);
      line(pp(59,-113,59,-95,74,-95),3.2,C.ink);
      disk(59,-95,3.3,3.3,C.ink,.4);
      break;
    }
    case 'wrestling': {
      for (const [i,x] of [-91,-28,35].entries()) {
        rect(x+3,-115,57,51,C.shadow,.8);
        rect(x,-119,57,51,C.cream,1.5);
        rect(x+5,-113,47,10,[C.rust,C.teal,C.sky][i],.6);
        line(pp(x+9,-92,x+46,-92),3,C.ink);
        line(pp(x+9,-81,x+34,-81),2.4,C.wood);
      }
      poly(pp(-90,53,3,83,94,48,94,78,4,114,-90,82),C.shadow,1.8);
      poly(pp(-91,46,0,13,94,46,4,82),C.sky,2);
      poly(pp(-90,47,4,83,4,109,-90,76),C.blue,1.4);
      poly(pp(4,83,94,47,94,73,4,109),C.teal,1.4);
      for (const [x,y] of [[-89,46],[0,13],[92,46],[4,82]]) {
        line([[x,y],[x,y-59]],6,C.ink);
        disk(x,y-59,4,4,C.gold,.7);
      }
      for (const z of [18,33,48]) {
        line([[-89,46-z],[0,13-z],[92,46-z],[4,82-z],[-89,46-z]],2.8,z===33?C.gold:C.cream);
      }
      break;
    }
    case 'stadium': {
      disk(1,20,95,76,C.shadow,2);
      poly(arc(0,5,94,76,Math.PI/2,Math.PI*1.5).concat([[0,5]]),C.rust,1.8);
      poly(arc(0,5,94,76,-Math.PI/2,Math.PI/2).concat([[0,5]]),C.sky,1.8);
      disk(0,-8,71,45,C.ink,1.7);
      for (const ry of [53,64]) {
        line(arc(0,1,82,ry,Math.PI*.08,Math.PI*.92),1.8,C.cream);
        line(arc(0,1,82,ry,Math.PI*1.08,Math.PI*1.92),1.8,C.paper);
      }
      for (let i=0;i<9;i++) {
        const a=i*Math.PI/4;
        line([[Math.cos(a)*73,Math.sin(a)*47-4],[Math.cos(a)*92,Math.sin(a)*73+5]],1.4,C.cream);
      }
      poly(pp(-42,-25,42,-25,59,21,-59,21),C.teal,1.6);
      line(pp(-37,-20,37,-20,51,16,-51,16,-37,-20),1.4,C.cream);
      line(pp(0,-20,0,16),1.4,C.cream);ring(0,-3,10,7,1.3,C.cream);
      rect(-30,60,60,15,C.cream,1.2);
      arrow(pp(-74,-92,73,-92),C.gold,5,13);
      break;
    }
    case 'voice': {
      disk(-26,-55,30,30,C.gold,1.7);
      rect(-56,-56,60,70,C.gold,1.6);
      disk(-26,13,30,30,C.gold,1.7);
      rect(-49,-51,46,59,C.ink,.8);
      for (let y=-44;y<=1;y+=9) line(pp(-45,y,-7,y),2.5,C.paper);
      line(arc(-26,12,42,44,0,Math.PI,28),6,C.cream);
      line(pp(-68,-4,-68,13),6,C.cream);line(pp(16,-4,16,13),6,C.cream);
      line(pp(-26,56,-26,100),8,C.cream);
      disk(-26,105,43,7,C.gold,1.4);
      for (const radius of [22,37]) line(arc(21,-42,radius,radius,-.8,.8),3,C.sky);
      line(pp(45,22,35,6),3,C.gold);line(pp(63,22,75,7),3,C.gold);
      rect(20,24,77,65,C.cream,1.8);
      rect(28,32,53,46,C.teal,1);
      poly(pp(47,42,47,67,66,54),C.cream,.8);
      disk(89,44,3,3,C.ink,.5);disk(89,58,3,3,C.gold,.5);
      break;
    }
    case 'runway': {
      poly(pp(29,-79,62,-79,97,112,-11,112),C.shadow,1.6);
      poly(pp(30,-85,60,-85,92,106,-14,106),C.teal,1.6);
      line(pp(31,-80,-8,100),3,C.cream);line(pp(59,-80,86,100),3,C.cream);
      for (const y of [-51,-13,30,73]) {
        const spread=(y+85)*.17;
        disk(28-spread,y,3.5,3.5,C.gold,.7);
        disk(62+spread,y,3.5,3.5,C.gold,.7);
      }
      // A shoe and empty runway evoke fashion without inventing a celebrity likeness.
      poly(pp(14,46,27,24,35,10,45,20,49,42,72,55,75,68,26,68,13,58),C.rust,1.8);
      poly(pp(65,66,72,66,68,92,62,92),C.gold,1);
      line(pp(25,63,70,63),2.2,C.cream);
      rect(-93,-5,61,95,C.cream,1.8);
      rect(-87,2,48,14,C.sky,.7);
      for (const y of [30,43,56,69]) line(pp(-80,y,-44,y),2.5,C.ink);
      line(pp(-86,-2,-86,86),2,C.rust);
      poly(pp(-30,25,-23,27,-41,84,-48,90,-47,80),C.gold,1.2);
      disk(-61,-64,19,21,C.gold,1.5);
      rect(-80,-64,38,28,C.gold,1.3);
      line(pp(-75,-62,-47,-62),2,C.ink);line(pp(-75,-53,-47,-53),2,C.ink);
      line(pp(-61,-35,-61,-12),8,C.ink);
      break;
    }
    case 'tree': {
      line(arc(0,92,94,29,Math.PI*1.02,Math.PI*1.9),3.5,C.paper);
      rect(-10,77,20,32,C.wood,1.5);
      poly(pp(0,-105,-32,-58,-20,-59,-53,-13,-36,-17,-76,37,-55,31,-94,85,94,85,55,31,76,37,36,-17,53,-13,20,-59,32,-58),C.green,1.9);
      poly(pp(0,-102,-9,-55,-22,-56,-11,-22,-35,-17,-20,17,-48,28,-31,58,-65,80,1,80,1,-101),C.teal,.5);
      poly(star(0,-115,14),C.gold,1);
      for (const [y,w] of [[-50,21],[-9,42],[35,62],[73,78]]) {
        line([[-w,y],[-w*.55,y+6],[0,y+10],[w*.55,y+6],[w,y]],2.2,C.gold);
        for (const [i,x] of [-w*.68,0,w*.68].entries()) disk(x,y+7,4,5,i===1?C.cream:C.rust,.8);
      }
      arrow(arc(0,93,94,30,Math.PI*.05,Math.PI*.94),C.gold,5,12);
      break;
    }
  }
  return marks;
}
