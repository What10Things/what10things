// Original screen-print and physical-model pieces. Coordinate space for plates is 480 × 854.
// Small objects are drawn at their own origin and may be placed with save/translate/scale.
export const colours = Object.freeze({
  ink: '#202b2c', ivory: '#f6ecd2', muted: '#aea98d', brass: '#e0aa60',
  coral: '#ec785a', turf: '#86ae6c', steel: '#98a6a1',
});

export function line(g, points, colour, width = 1) {
  g.beginPath(); g.moveTo(...points[0]);
  for (const point of points.slice(1)) g.lineTo(...point);
  g.strokeStyle = colour; g.lineWidth = width; g.stroke();
}

export function shape(g, points, colour, edge, width = 1) {
  g.beginPath(); g.moveTo(...points[0]);
  for (const point of points.slice(1)) g.lineTo(...point);
  g.closePath();
  if (colour) { g.fillStyle = colour; g.fill(); }
  if (edge) { g.strokeStyle = edge; g.lineWidth = width; g.stroke(); }
}

export function disc(g, x, y, radius, colour, edge, width = 1) {
  g.beginPath(); g.arc(x, y, radius, 0, Math.PI * 2);
  if (colour) { g.fillStyle = colour; g.fill(); }
  if (edge) { g.strokeStyle = edge; g.lineWidth = width; g.stroke(); }
}

function random(seed) {
  let state = seed >>> 0;
  return () => { state = (Math.imul(state, 1664525) + 1013904223) >>> 0; return state / 4294967296; };
}

const papers = {
  midnight: ['#273b3b', '#152a2e', '#0d2027', '#617770'],
  parchment: ['#f3e5be', '#e2cfa5', '#c7ad83', '#806c51'],
  indigo: ['#344347', '#1d2d38', '#142430', '#61757c'],
};
const paperCache = new Map();

function paintPaper(g, scheme) {
  const [bright, middle, shadow, grid] = papers[scheme];
  const wash = g.createRadialGradient(135, 268, 12, 280, 425, 550);
  wash.addColorStop(0, bright); wash.addColorStop(.62, middle); wash.addColorStop(1, shadow);
  g.fillStyle = wash; g.fillRect(0, 0, 480, 854);
  const noise = random(198407);
  for (let i = 0; i < 43000; i++) {
    g.fillStyle = i % 2 ? 'rgba(255,245,212,.085)' : 'rgba(0,12,18,.10)';
    g.fillRect(noise() * 480, noise() * 854, .36 + noise() * .8, .32 + noise() * .65);
  }
  // The same fibres and guide marks stay fixed while the subject moves.
  g.strokeStyle = grid; g.lineWidth = .42; g.globalAlpha = .34; g.beginPath();
  for (let i = 0; i < 1450; i++) {
    const x = noise() * 480, y = noise() * 854;
    g.moveTo(x, y); g.lineTo(x + 1 + noise() * 3, y - noise() * 1.5);
  }
  g.stroke(); g.globalAlpha = 1;
}

// OffscreenCanvas is supplied by book.mjs. Cache each paper at native resolution.
export function studioPaper(g, scheme = 'midnight') {
  if (!Object.hasOwn(papers, scheme)) throw Error('Unknown paper stock: ' + scheme);
  // Animated camera zoom produces many fractional scales; bound cache cardinality.
  const matrix = g.getTransform();
  const needed = Math.min(3, Math.hypot(matrix.a, matrix.b));
  const ratio = [1, 1.5, 2.25, 3].find(value => value + 1e-6 >= needed);
  const key = scheme + ':' + ratio;
  if (typeof globalThis.OffscreenCanvas !== 'function') {
    g.save(); paintPaper(g, scheme); g.restore(); return;
  }
  if (!paperCache.has(key)) {
    const paper = new globalThis.OffscreenCanvas(Math.ceil(480 * ratio), Math.ceil(854 * ratio));
    const context = paper.getContext('2d');
    context.scale(ratio, ratio); paintPaper(context, scheme); paperCache.set(key, paper);
  }
  g.drawImage(paperCache.get(key), 0, 0, 480, 854);
}

export function lettering(g, value, x, y, size, colour, family = 'sans-serif', weight = 'normal') {
  g.fillStyle = colour; g.textAlign = 'left'; g.font = weight + ' ' + size + 'px ' + family;
  g.fillText(value, x, y);
}

export function tracking(g, value, x, y, size, colour, spacing = 1.5) {
  g.fillStyle = colour; g.textAlign = 'left'; g.font = 'bold ' + size + 'px sans-serif';
  for (const letter of value) {
    g.fillText(letter, x, y); x += g.measureText(letter).width + spacing;
  }
}

// Use the leader only to identify a visible object. Position the free end inside the safe area.
export function leader(g, points, colour = colours.ivory) {
  g.save(); g.lineJoin = 'round'; line(g, points, '#16292abb', 3); line(g, points, colour, 1);
  const [x, y] = points[0]; disc(g, x, y, 3, colour, '#182a2a', 1); g.restore();
}

// A cast wheel and bearing, used in explanatory inserts. Rotation is in radians.
export function flangedWheel(g, x, y, r, rotation = 0) {
  g.save(); g.translate(x, y);
  const metal = g.createLinearGradient(-r, -r, r, r);
  metal.addColorStop(0, '#e6dbb4'); metal.addColorStop(.32, '#819a99');
  metal.addColorStop(.6, '#506c70'); metal.addColorStop(.86, '#223d43'); metal.addColorStop(1, '#b8bdab');
  disc(g, 1, 3, r * 1.04, '#152a30'); disc(g, 0, 0, r, metal, '#d9ddc3', r * .026);
  disc(g, 0, 0, r * .81, '#233c40', '#21393c', r * .065);
  g.rotate(rotation);
  for (let i = 0; i < 8; i++) {
    g.rotate(Math.PI / 4);
    shape(g, [[-r*.09,0],[-r*.11,-r*.64],[-r*.20,-r*.78],[r*.17,-r*.78],[r*.09,-r*.61],[r*.11,0]], metal);
    line(g, [[-r*.11,-r*.61],[-r*.08,-r*.25]], '#c4c3a4', r*.023);
  }
  disc(g, 0, 0, r * .32, metal, '#263c40', r * .055);
  disc(g, 0, 0, r * .17, '#bc9b68', '#e4c788', r * .025);
  for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); disc(g, r * .235, 0, r * .031, '#1d343a'); }
  g.restore();
}

// Clip an already-cleared image at its intrinsic aspect ratio; mat and corner tabs are original.
export function archiveMount(g, image, x, y, width, height) {
  g.save(); g.translate(x, y);
  const border = Math.min(width, height) * .045;
  g.fillStyle = '#101b1f66'; g.fillRect(4, 7, width, height);
  g.fillStyle = '#eee2c5'; g.fillRect(0, 0, width, height);
  const w = width - border * 2, h = height - border * 2;
  const ratio = Math.min(w / image.width, h / image.height);
  g.fillStyle = '#273537'; g.fillRect(border, border, w, h);
  g.drawImage(image, (width - image.width * ratio)/2, (height - image.height * ratio)/2,
              image.width * ratio, image.height * ratio);
  for (const [tx, ty, flipX, flipY] of [[0,0,1,1],[width,0,-1,1],[0,height,1,-1],[width,height,-1,-1]]) {
    g.save(); g.translate(tx,ty); g.scale(flipX,flipY);
    shape(g, [[-2,-2],[border*2.5,-2],[-2,border*2.5]], '#403f36');
    line(g, [[0,border*2],[border*2,0]], '#b6a889', .9); g.restore();
  }
  g.restore();
}

// Lens rim with transparent centre. Draw the magnified subject first, clipped to the aperture.
export function brassLoupe(g, x, y, radius, angle = .55) {
  g.save(); g.translate(x, y); g.rotate(angle);
  const r = radius, metal = g.createLinearGradient(-r,-r,r,r);
  metal.addColorStop(0,'#f4d59a'); metal.addColorStop(.32,'#8e683d');
  metal.addColorStop(.62,'#dfbd7b'); metal.addColorStop(1,'#62482f');
  shape(g,[[-r*.10,r*.93],[r*.11,r*.93],[r*.08,r*1.27],[-r*.08,r*1.27]],metal);
  shape(g,[[-r*.13,r*1.23],[r*.13,r*1.23],[r*.15,r*2.02],[r*.07,r*2.1],[-r*.08,r*2.1],[-r*.15,r*2.02]],'#493c32','#a99473',1);
  for(let i=0;i<7;i++) line(g,[[-r*.11,r*(1.32+i*.09)],[r*.10,r*(1.30+i*.09)]],'#776047',.85);
  disc(g,0,0,r,null,'#152527',r*.13); disc(g,0,0,r*.99,null,metal,r*.095);
  disc(g,0,0,r*.92,null,'#bed7d1aa',r*.022);
  g.beginPath(); g.arc(0,0,r*.84,3.49,4.52); g.strokeStyle='#fff3cb99'; g.lineWidth=r*.034; g.stroke();
  g.restore();
}

// An orientation cue for maps. The caller supplies the true north angle, clockwise from up.
export function compassRose(g, x, y, radius, northAngle = 0) {
  g.save(); g.translate(x,y); g.rotate(northAngle); const r=radius;
  disc(g,0,0,r,null,'#b8c4ae',.9);
  for (let i=0;i<32;i++) {
    const a=i*Math.PI/16, inward=(i%4===0?.79:.92)*r;
    line(g,[[Math.sin(a)*inward,-Math.cos(a)*inward],[Math.sin(a)*r,-Math.cos(a)*r]],'#b8c4ae',i%4===0?1.2:.6);
  }
  shape(g,[[0,-r*.78],[r*.19,r*.16],[0,r*.03],[-r*.19,r*.16]],colours.coral);
  shape(g,[[0,r*.76],[-r*.16,-r*.08],[0,r*.03],[r*.16,-r*.08]],colours.ivory);
  disc(g,0,0,r*.07,colours.brass); g.restore();
}
