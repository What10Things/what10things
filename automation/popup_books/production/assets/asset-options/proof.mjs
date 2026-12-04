import {createRequire} from 'node:module';
import {crc32, inflateSync} from 'node:zlib';

const {createCanvas, loadImage} = createRequire(import.meta.url)('@napi-rs/canvas');
const MAX_BYTES = 8 * 1024 * 1024;
const MAX_PIXELS = 8 * 1024 * 1024;
const SAMPLE = 128;
const PNG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
const numeric = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
const idName = /^[a-zA-Z_][\w.-]{0,100}$/;
const paintRef = /^url\(\s*#([a-zA-Z_][\w.-]{0,100})\s*\)$/;
const simpleColor = /^(?:#[a-f\d]{3,8}|[a-z]+|(?:rgb|rgba|hsl|hsla)\([\d%.+\-\s,/]+\))$/i;
const paint = new Set(['fill', 'stroke', 'color', 'stop-color']);
const presentation = new Set([
  ...paint, 'stroke-width', 'stroke-linejoin', 'stroke-linecap', 'stroke-miterlimit', 'stroke-dasharray',
  'stroke-dashoffset', 'fill-rule', 'clip-rule', 'opacity', 'fill-opacity', 'stroke-opacity', 'stop-opacity',
  'clip-path', 'vector-effect', 'paint-order', 'shape-rendering',
]);
const elementAttributes = {
  svg: 'viewBox width height xmlns xmlns:xlink version preserveAspectRatio role aria-label aria-labelledby',
  g: '', defs: '', path: 'd pathLength', rect: 'x y width height rx ry', line: 'x1 y1 x2 y2',
  circle: 'cx cy r', ellipse: 'cx cy rx ry', polyline: 'points', polygon: 'points',
  linearGradient: 'x1 y1 x2 y2 gradientUnits gradientTransform spreadMethod',
  radialGradient: 'cx cy r fx fy fr gradientUnits gradientTransform spreadMethod',
  stop: 'offset', clipPath: 'clipPathUnits',
  title: '', desc: '',
};
const tags = new Map(Object.entries(elementAttributes).map(([name, attrs]) => [name, new Set(attrs.split(' ').filter(Boolean))]));
const containers = new Set(['svg', 'g', 'defs', 'clipPath']);
const gradient = new Set(['linearGradient', 'radialGradient']);
const transformCall = /(?:matrix|translate|scale|rotate|skewX|skewY)\(\s*[-+.\deE,\s]+\s*\)/gy;

function invalid(message) { throw new Error(message); }
function checkDimensions(width, height) {
  if (![width, height].every(v => Number.isInteger(v) && v >= 1 && v <= 4096) || width * height > MAX_PIXELS) {
    invalid('unsupported image dimensions (maximum 4096 pixels per side and 8 megapixels)');
  }
  return {width, height};
}

function pngDimensions(buffer) {
  if (!buffer.subarray(0, 8).equals(PNG)) invalid('expected a PNG image');
  let pos = 8, dims, ended = false, imageData = false, chunks = 0, metadataBytes = 0;
  while (pos + 12 <= buffer.length) {
    if (++chunks > 4096) invalid('excessive PNG chunk count');
    const n = buffer.readUInt32BE(pos), type = buffer.toString('latin1', pos + 4, pos + 8);
    if (pos + 12 + n > buffer.length || !/^[a-zA-Z]{4}$/.test(type)) invalid('malformed PNG chunk');
    if (crc32(buffer.subarray(pos+4,pos+8+n)) !== buffer.readUInt32BE(pos+8+n)) invalid('PNG chunk checksum mismatch');
    if (pos === 8 && type !== 'IHDR') invalid('PNG header missing');
    if (type === 'IHDR') {
      if (dims || n !== 13) invalid('malformed PNG header');
      dims = checkDimensions(buffer.readUInt32BE(pos + 8), buffer.readUInt32BE(pos + 12));
      const depth=buffer[pos+16], type=buffer[pos+17];
      const allowed={0:[1,2,4,8,16],2:[8,16],3:[1,2,4,8],4:[8,16],6:[8,16]};
      if (!allowed[type]?.includes(depth) || buffer[pos+18]!==0 || buffer[pos+19]!==0 || buffer[pos+20]>1) invalid('unsupported PNG header');

    }
    if (['acTL', 'fcTL', 'fdAT'].includes(type)) invalid('animated PNG is unsupported');
    if (['zTXt','iTXt','iCCP'].includes(type)) {
      const chunk=buffer.subarray(pos+8,pos+8+n);
      const key=chunk.indexOf(0);
      if (key<1 || key>79 || key+1>=chunk.length) invalid('invalid PNG metadata');
      let at=key+2;
      if (type==='iTXt') {
        if (at>=chunk.length || chunk[key+1]>1 || chunk[at]!==0) invalid('invalid PNG text metadata');
        const langEnd=chunk.indexOf(0,at+1);
        const nameEnd=langEnd<0 ? -1 : chunk.indexOf(0,langEnd+1);
        if (nameEnd<0) invalid('invalid PNG text metadata');
        at=nameEnd+1;
      } else if (chunk[key+1]!==0) invalid('invalid PNG metadata encoding');
      if (type!=='iTXt' || chunk[key+1]===1) {
        if (chunk.length-at>1024*1024) invalid('PNG metadata exceeds review limit');
        const remaining=2*1024*1024-metadataBytes;
        if (remaining<=0) invalid('PNG metadata exceeds review limit');
        metadataBytes+=inflateSync(chunk.subarray(at),{maxOutputLength:Math.min(remaining,1024*1024)}).length;
      }
    }
    if (type === 'IDAT') imageData = true;
    pos += n + 12;
    if (type === 'IEND') { ended = n === 0; break; }
  }
  if (!dims || !ended || !imageData || pos !== buffer.length) invalid('incomplete PNG');
  return dims;
}

function webpDimensions(b) {
  if (b.length < 20 || b.toString('latin1',0,4) !== 'RIFF' || b.toString('latin1',8,12) !== 'WEBP'
      || b.readUInt32LE(4) + 8 !== b.length) invalid('expected a complete WebP image');
  let pos = 12, dims, header;
  while (pos + 8 <= b.length) {
    const type = b.toString('latin1', pos, pos + 4), n = b.readUInt32LE(pos + 4), at = pos + 8;
    pos = at + n + (n & 1);
    if (pos > b.length) invalid('malformed WebP chunk');
    if (type === 'ANIM' || type === 'ANMF') invalid('animated WebP is unsupported');
    if (type === 'VP8X') {
      if (header || n !== 10 || (b[at] & 2)) invalid('malformed or animated WebP header');
      header = checkDimensions(1 + b.readUIntLE(at + 4,3), 1 + b.readUIntLE(at + 7,3));
    }
    if (type === 'VP8L') {
      if (dims || n < 5 || b[at] !== 0x2f) invalid('malformed lossless WebP header');
      const bits = b.readUInt32LE(at + 1);
      dims = checkDimensions(1 + (bits & 0x3fff), 1 + ((bits >>> 14) & 0x3fff));
    }
    if (type === 'VP8 ') {
      if (dims || n < 10 || b.readUIntBE(at + 3,3) !== 0x9d012a) invalid('malformed WebP frame');
      dims = checkDimensions(b.readUInt16LE(at + 6) & 0x3fff, b.readUInt16LE(at + 8) & 0x3fff);
    }
  }
  if (pos !== b.length || !dims || (header && (header.width !== dims.width || header.height !== dims.height))) {
    invalid('incomplete or inconsistent WebP');
  }
  return dims;
}

function numbersWithinRange(value) {
  return (value.match(/[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?/g) || [])
    .every(n => Math.abs(Number(n)) <= 1000000);
}

function checkTransform(value) {
  let pos = 0, count = 0;
  while (pos < value.length) {
    if (++count > 16) invalid('excessive SVG transforms');
    transformCall.lastIndex = pos;
    if (!transformCall.exec(value)) invalid('unsupported SVG transform');
    pos = transformCall.lastIndex;
    while (pos < value.length && /[\s,]/.test(value[pos])) pos++;
  }
}

function svgDimensions(bytes) {
  if (bytes.length > 512 * 1024) invalid('SVG exceeds 512 KiB');
  let source = new TextDecoder('utf-8', {fatal:true}).decode(bytes).trim();
  source = source.replace(/^<\?xml\s+version\s*=\s*(['"])1\.0\1(?:\s+encoding\s*=\s*(['"])utf-8\2)?(?:\s+standalone\s*=\s*(['"])(?:yes|no)\3)?\s*\?>/i, '');
  if (/[\x00-\x08\x0b\x0c\x0e-\x1f]/.test(source)) invalid('invalid SVG control character');
  const stack = [], ids = new Map(), refs = [];
  let root, pos = 0, nodes = 0, commands = 0;
  const tagName = /[a-zA-Z][\w.-]*/y;
  const attribute = /\s+([a-zA-Z][\w:.-]*)\s*=\s*(?:"([^"<&]*)"|'([^'<&]*)')/y;

  function checkAttr(tag, name, value, inClip) {
    if (name === 'style') {
      for (const part of value.split(';').filter(s => s.trim())) {
        const match = /^\s*([a-z-]+)\s*:\s*([^:]+?)\s*$/.exec(part);
        if (!match || !presentation.has(match[1])) invalid('unsupported SVG inline style');
        checkAttr(tag, match[1], match[2], inClip);
      }
      return;
    }
    if (!tags.get(tag).has(name) && !presentation.has(name) && !['id','transform'].includes(name)) {
      invalid('unsupported SVG attribute '+name);
    }
    if (name === 'xmlns' || name === 'xmlns:xlink') {
      const expected = name === 'xmlns' ? 'http://www.w3.org/2000/svg' : 'http://www.w3.org/1999/xlink';
      if (value !== expected) invalid('unsupported SVG namespace');
      return;
    }
    if (name === 'id') {
      if (!idName.test(value) || ids.has(value)) invalid('invalid or repeated SVG ID');
      ids.set(value, tag); return;
    }
    if (paint.has(name) || name === 'clip-path') {
      const ref = paintRef.exec(value);
      if (ref && (paint.has(name) || !inClip)) refs.push([ref[1], name]);
      else if (name === 'clip-path' ? value !== 'none' : !simpleColor.test(value)) invalid('unsupported or external SVG paint or clipping reference');
      return;
    }
    if (name === 'transform' || name === 'gradientTransform') { checkTransform(value); }
    else if (name === 'd') {
      if (!/^[MmLlHhVvCcSsQqTtAaZzEe\s,.+\-\d]*$/.test(value)) invalid('invalid SVG path data');
      commands += (value.match(/[MmLlHhVvCcSsQqTtAaZz]|[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?/g) || []).length;
    } else if (name==='points') {
      if (!/^[-+.\deE,\s]*$/.test(value)) invalid('invalid SVG polygon points');
      commands+=(value.match(/[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?/g) || []).length;
    } else if (!/^[a-zA-Z0-9\s.,+%_-]*$/.test(value)) invalid('unsupported SVG attribute value');
    if (!numbersWithinRange(value) || commands > 55000) invalid('SVG geometry exceeds the review limit');
  }

  while (pos < source.length) {
    if (source[pos] !== '<') {
      let end = source.indexOf('<', pos);
      if (end < 0) end = source.length;
      const content = source.slice(pos, end);
      if (!/^\s*$/.test(content)) {
        if (!['title','desc'].includes(stack.at(-1)) || content.length > 512 || /&(?!amp;|lt;|gt;|quot;|apos;)/.test(content)) {
          invalid('SVG contains hidden or unsupported text');
        }
      }
      pos = end; continue;
    }
    if (source.startsWith('<!--', pos)) {
      const end = source.indexOf('-->', pos + 4);
      if (end < 0 || source.slice(pos + 4, end).includes('--')) invalid('invalid SVG comment');
      pos = end + 3; continue;
    }
    if (source.startsWith('</',pos)) {
      const close = /^<\/([a-zA-Z][\w.-]*)\s*>/.exec(source.slice(pos, pos + 200));
      if (!close || close[1] !== stack.pop()) invalid('mismatched SVG closing element');
      pos += close[0].length; continue;
    }
    tagName.lastIndex = pos + 1;
    const found = tagName.exec(source);
    if (!found || !tags.has(found[0])) invalid('unsafe or unsupported SVG element or declaration');
    const tag = found[0], parent = stack.at(-1);
    if (++nodes > 4500 || stack.length > 40) invalid('SVG structure exceeds the review limit');
    if (!parent ? (root || tag !== 'svg') : (tag === 'svg' || !(containers.has(parent) || gradient.has(parent)))) invalid('invalid SVG nesting');
    if (gradient.has(parent) !== (tag === 'stop')) invalid('invalid SVG gradient structure');
    if (tag === 'clipPath' && stack.includes('clipPath')) invalid('nested clipping is unsupported');
    pos = tagName.lastIndex;
    const attrs = new Map();
    while (pos < source.length) {
      attribute.lastIndex = pos;
      const att = attribute.exec(source);
      if (!att) break;
      const [, name, double, single] = att, value = (double ?? single).trim();
      if (attrs.has(name)) invalid('repeated SVG attribute '+name);
      checkAttr(tag, name, value, stack.includes('clipPath') || tag === 'clipPath');
      attrs.set(name, value); pos = attribute.lastIndex;
    }
    while (/\s/.test(source[pos] || 'x')) pos++;
    if (!root) root = attrs;
    if (source.startsWith('/>', pos)) pos += 2;
    else if (source[pos] === '>') { stack.push(tag); pos++; }
    else invalid('malformed SVG element or attribute');
  }
  if (!root || stack.length) invalid('incomplete SVG');
  for (const [key, name] of refs) {
    if (name === 'clip-path' ? ids.get(key) !== 'clipPath' : !gradient.has(ids.get(key))) invalid('unresolved SVG local reference '+key);
  }
  let w, h;
  if (root.has('viewBox')) {
    const values = root.get('viewBox').split(/[\s,]+/);
    if (values.length !== 4 || !values.every(v => numeric.test(v))) invalid('invalid SVG viewBox');
    [, , w, h] = values.map(Number);
    if (w <= 0 || h <= 0) invalid('empty SVG viewBox');
  }
  if (root.has('width') || root.has('height')) {
    const sizes = [root.get('width'), root.get('height')].map(v => /^(\d+(?:\.\d+)?)(?:px)?$/.exec(v || ''));
    if (sizes.some(v => !v)) invalid('SVG intrinsic size must use explicit pixel dimensions or a viewBox');
    [w,h] = sizes.map(v => Number(v[1]));
  }
  return checkDimensions(Math.round(w), Math.round(h));
}

/**
 * Validate the container and bound decoded size before passing new/approved bytes to a decoder.
 * The trusted bank may also contain indexed artwork using richer SVG features.
 */
export function inspectCandidateFile(ext,bytes) {
  if (!Buffer.isBuffer(bytes) || bytes.length<12 || bytes.length>MAX_BYTES) invalid('invalid or oversized image buffer');
  if (ext==='svg') return svgDimensions(bytes);
  if (ext==='png') return pngDimensions(bytes);
  if (ext==='webp') return webpDimensions(bytes);
  invalid('expected SVG, PNG or WebP');
}

function declaredRatio(brief) {
  const aspect = brief.aspectRatio ?? brief.aspect;
  if (aspect == null || aspect === 'portrait') return;
  if (typeof aspect === 'number' && Number.isFinite(aspect) && aspect > 0) return aspect;
  if (aspect === 'square') return 1;
  const pair = /^(\d+(?:\.\d+)?)\s*[:/]\s*(\d+(?:\.\d+)?)$/.exec(String(aspect));
  if (!pair || Number(pair[1]) <= 0 || Number(pair[2]) <= 0) invalid('invalid declared aspect ratio');
  return Number(pair[1]) / Number(pair[2]);
}

function analysisCanvas(width, height) {
  return createCanvas(Math.max(1,Math.round(width)),Math.max(1,Math.round(height)));
}

function inspectPixels(brief, preview) {
  const ratio = preview.width / preview.height;
  const size = SAMPLE * 2, grid = analysisCanvas(size * Math.min(1,ratio),size * Math.min(1,1/ratio));
  const g = grid.getContext('2d');
  g.drawImage(preview,0,0,grid.width,grid.height);
  const {data} = g.getImageData(0,0,grid.width,grid.height);
  let solid = 0, clear = 0, perimeter = 0, clearEdge = 0;
  let left = grid.width, right = -1, top = grid.height, bottom = -1;
  for (let y = 0; y < grid.height; y++) {
    for (let x = 0; x < grid.width; x++) {
      const alpha = data[(y * grid.width + x) * 4 + 3];
      if (alpha >= 48) {
        solid++;
        left = Math.min(left,x); right = Math.max(right,x);
        top = Math.min(top,y); bottom = Math.max(bottom,y);
      }
      if (alpha <= 12) clear++;
      if (x === 0 || y === 0 || x === grid.width-1 || y === grid.height-1) {
        perimeter++;
        if (alpha <= 12) clearEdge++;
      }
    }
  }
  const pixels = grid.width * grid.height;
  if (solid < pixels * .008) invalid('blank artwork or no visible subject');
  if (brief.kind === 'cutout' && (clear < pixels * .05 || clearEdge < perimeter * .32)) {
    invalid('cutout needs a transparent background and clear edges');
  }
  if (brief.kind === 'scene') {
    if (solid < pixels * .92) invalid('scene needs a substantially filled portrait frame');
    left = 0; top = 0; right = grid.width-1; bottom = grid.height-1;
  }

  // Normalise framing as well as encoded size. Moving the identical cutout across an
  // otherwise transparent canvas should not qualify as a second drawing.
  const norm = analysisCanvas(SAMPLE,SAMPLE), ctx = norm.getContext('2d');
  const w = right-left+1, h = bottom-top+1, scale = (SAMPLE-8)/Math.max(w,h);
  const outW = Math.round(scale*w), outH = Math.round(scale*h);
  ctx.drawImage(grid,left,top,w,h,Math.floor((SAMPLE-outW)/2),Math.floor((SAMPLE-outH)/2),outW,outH);
  const values = ctx.getImageData(0,0,SAMPLE,SAMPLE).data;
  const edges = new Uint8Array(SAMPLE * SAMPLE), alpha = new Uint8Array(edges.length);
  let edgeCount = 0, interiorEdges = 0;
  for (let y=0; y<SAMPLE-1; y++) {
    for (let x=0; x<SAMPLE-1; x++) {
      const k = y*SAMPLE+x, i = 4*k;
      alpha[k] = values[i+3] >= 120 ? 1 : 0;
      const a = values[i+3]/255;
      for (const n of [i+4, i+SAMPLE*4]) {
        const b = values[n+3]/255;
        const contrast = Math.max(Math.abs(a-b)*255, ...[0,1,2].map(c=>Math.abs(values[i+c]*a - values[n+c]*b)));
        if (contrast >= 24) {
          if (!edges[k]) edgeCount++;
          edges[k] = 1;
          if (a > .9 && b > .9) interiorEdges++;
        }
      }
    }
  }
  if (brief.kind === 'scene' && interiorEdges < 22) invalid('blank scene lacks visible detail');
  return {alpha, edges, edgeCount};
}

function neighbours(edges) {
  const dilated = new Uint8Array(edges.length);
  for (let k = 0; k < edges.length; k++) {
    if (!edges[k]) continue;
    for (let y = Math.max(0, Math.floor(k/SAMPLE)-1); y <= Math.min(SAMPLE-1, Math.floor(k/SAMPLE)+1); y++) {
      for (let x = Math.max(0, k%SAMPLE-1); x <= Math.min(SAMPLE-1, k%SAMPLE+1); x++) dilated[y*SAMPLE+x] = 1;
    }
  }
  return dilated;
}

function visuallyDistinct(a, b) {
  const nearA = neighbours(a.edges), nearB = neighbours(b.edges);
  let occupancy = 0, silhouetteChange = 0, edgeChange = 0;
  const local = new Uint16Array(64);
  for (let k=0; k<a.edges.length; k++) {
    if (a.alpha[k] || b.alpha[k]) occupancy++;
    if (a.alpha[k] !== b.alpha[k]) silhouetteChange++;
    if ((a.edges[k] && !nearB[k]) || (b.edges[k] && !nearA[k])) {
      edgeChange++;
      local[Math.floor(Math.floor(k/SAMPLE)/16)*8 + Math.floor((k%SAMPLE)/16)]++;
    }
  }
  const contours = Math.max(a.edgeCount,b.edgeCount);
  return silhouetteChange >= Math.max(20, occupancy * .035)
    || edgeChange >= Math.max(35, contours * .09)
    || (Math.max(...local) >= 16 && edgeChange >= 25);
}

function textField(value, name, fallback) {
  const text = value ?? fallback;
  if (typeof text !== 'string' || text.trim().length === 0 || text.length > 240 || /[\x00-\x1f\x7f]/.test(text)) invalid('invalid candidate '+name);
  return text.trim();
}

/** Decode an inspected candidate or verified bank entry. Raster assets keep their native size. */
export async function decodeAtDimensions(bytes,ext,width,height,rasterWidth=width,rasterHeight=height) {
  checkDimensions(width,height);
  checkDimensions(rasterWidth,rasterHeight);
  if (!Buffer.isBuffer(bytes) || bytes.length<12 || bytes.length>MAX_BYTES) invalid('invalid or oversized image buffer');
  if (!['svg','png','webp'].includes(ext)) invalid('expected SVG, PNG or WebP');
  if (ext!=='svg') {
    const image=await loadImage(bytes);
    if (image.width!==width || image.height!==height) invalid('decoded dimensions differ from raster header');
    return image;
  }
  // Skia gives a viewBox-only SVG a 150px natural edge. Supply the dimensions on
  // the SVG itself so fine detail is rasterised at the intended output resolution.
  const source=bytes.toString('utf8').replace(/<!--[\s\S]*?-->/g,'');
  const opening=/<svg\b([^>]*?)(\/?)>/;
  if (!opening.test(source)) invalid('SVG root missing');
  const sized=source.replace(opening,(_,attributes,slash)=>{
    const clean=attributes.replace(/\s+(?:width|height)\s*=\s*(?:"[^"]*"|'[^']*')/g,'');
    const viewBox=/\sviewBox\s*=/.test(clean) ? '' : ` viewBox="0 0 ${width} ${height}"`;
    return `<svg${clean}${viewBox} width="${rasterWidth}" height="${rasterHeight}"${slash}>`;
  });
  const image=await loadImage(Buffer.from(sized));
  if (image.width!==rasterWidth || image.height!==rasterHeight) invalid('decoded dimensions differ from SVG viewport');
  return image;
}

function scaledPreview(image) {
  const scale = Math.min(1, 540/Math.max(image.width,image.height));
  const thumb = analysisCanvas(image.width*scale,image.height*scale);
  thumb.getContext('2d').drawImage(image,0,0,thumb.width,thumb.height);
  return thumb;
}

function captionLines(ctx, value, width, maxLines) {
  const lines = [];
  let remaining = value;
  while (remaining && lines.length < maxLines) {
    if (ctx.measureText(remaining).width <= width) { lines.push(remaining); break; }
    let len = remaining.length;
    const more = lines.length === maxLines-1 ? '…' : '';
    while (len > 1 && ctx.measureText(remaining.slice(0,len)+more).width > width) len--;
    const lastSpace = remaining.lastIndexOf(' ',len);
    if (lastSpace > len*.55) len = lastSpace;
    lines.push(remaining.slice(0,len).trimEnd()+more);
    remaining = remaining.slice(len).trimStart();
  }
  return lines;
}

function contactSheet(brief, items) {
  const columns = Math.min(items.length,3), rows = Math.ceil(items.length/columns);
  const tileW = 326, tileH = 406, gap = 14, pad = 22, header = 72, artH = 272;
  const page = createCanvas(2*pad + columns*tileW+(columns-1)*gap, header+rows*tileH+(rows-1)*gap+pad);
  const g = page.getContext('2d');
  g.fillStyle = '#192d2e'; g.fillRect(0,0,page.width,page.height);
  g.fillStyle = '#fbf2df'; g.font='bold 27px sans-serif';
  const heading = typeof brief.subject==='string' && brief.subject.trim() ? brief.subject.trim().slice(0,180) : 'Director’s asset options';
  g.fillText(captionLines(g,heading,page.width-2*pad,1)[0],pad,46);
  for (const [i,item] of items.entries()) {
    const x=pad+(i%columns)*(tileW+gap), y=header+Math.floor(i/columns)*(tileH+gap);
    g.fillStyle='#263d3d';g.fillRect(x,y,tileW,tileH);
    g.fillStyle='#dfd9c9';g.fillRect(x,y,tileW,artH);
    // The subtle checker makes transparent edges visible against both light and dark strokes.
    g.fillStyle='#d3cdbd';
    for (let yy=0; yy<artH; yy+=18) for (let xx=0; xx<tileW; xx+=18) {
      if ((Math.floor(xx/18)+Math.floor(yy/18))%2) g.fillRect(x+xx,y+yy,Math.min(18,tileW-xx),Math.min(18,artH-yy));
    }
    const scale=Math.min((tileW-14)/item.preview.width,(artH-12)/item.preview.height);
    const w=item.preview.width*scale,h=item.preview.height*scale;
    g.drawImage(item.preview,x+(tileW-w)/2,y+(artH-h)/2,w,h);
    g.fillStyle='#fff2d8'; g.font='bold 20px sans-serif';
    const labels=captionLines(g,item.label,tileW-24,2);
    labels.forEach((line,j)=>g.fillText(line,x+12,y+artH+28+24*j));
    g.fillStyle='#c8e1d4';g.font='16px sans-serif';
    const views=captionLines(g,item.view,tileW-24,2);
    views.forEach((line,j)=>g.fillText(line,x+12,y+artH+28+24*labels.length+21*j));
    g.fillStyle='#b6c6bf';g.font='13px monospace';
    g.fillText(item.width+' × '+item.height,x+12,y+tileH-11);
  }
  return page.toBuffer('image/png');
}

async function renderCandidates(brief, candidates, trusted) {
  if (!brief || typeof brief !== 'object' || (!trusted && !['cutout','scene'].includes(brief.kind))) invalid('expected a cutout or scene brief');
  const minimum = trusted ? 1 : 2;
  if (!Array.isArray(candidates) || candidates.length < minimum || candidates.length > 6) invalid('expected '+minimum+' to 6 image candidates');
  const aspect = trusted ? undefined : declaredRatio(brief);
  const items=[];
  for (const [i,c] of candidates.entries()) {
    let label = 'Option '+(i+1);
    try {
      if (!c || typeof c !== 'object') invalid('missing candidate');
      label = textField(c.label,'label',label);
      const view = textField(c.view,'view',trusted ? 'Indexed artwork' : undefined);
      if (!Buffer.isBuffer(c.bytes) || c.bytes.length<12 || c.bytes.length>MAX_BYTES) invalid('invalid or oversized image buffer');
      if (!['svg','webp','png'].includes(c.ext)) invalid('expected SVG, PNG or WebP');
      let dims;
      if (!trusted) {
        dims = inspectCandidateFile(c.ext,c.bytes);
        const ratio = dims.width/dims.height;
        if (brief.kind === 'scene' && (ratio < .40 || ratio > .82)) invalid('scene must use a portrait frame');
        if (aspect && Math.abs(Math.log(ratio/aspect)) > Math.log(1.075)) invalid('image does not match the declared aspect ratio');
      }
      if (trusted && Number.isInteger(c.width) && Number.isInteger(c.height)) dims=checkDimensions(c.width,c.height);
      const scale=dims ? 540/Math.max(dims.width,dims.height) : 1;
      const image=dims
        ? await decodeAtDimensions(c.bytes,c.ext,dims.width,dims.height,Math.max(1,Math.round(dims.width*scale)),Math.max(1,Math.round(dims.height*scale)))
        : await loadImage(c.bytes);
      const {width,height}=dims || checkDimensions(image.width,image.height);
      const preview=scaledPreview(image);
      const signature = trusted ? undefined : inspectPixels(brief,preview);
      if (!trusted) {
        const other = items.find(item=>!visuallyDistinct(item.signature,signature));
        if (other) invalid('too visually similar to "'+other.label+'"; change the view, geometry or visible detail');
      }
      items.push({label,view,preview,width,height,signature});
    } catch (e) {
      throw new Error(label+': '+e.message,{cause:e});
    }
  }
  return items;
}

/** Review newly supplied artwork before presenting any of it as a director's choice. */
export async function reviewCandidates(brief,candidates) {
  const items=await renderCandidates(brief,candidates,false);
  return {sheet:contactSheet(brief,items),dimensions:items.map(({width,height})=>({width,height}))};
}

/** Only pass bytes already verified against the production bank's trusted index here. */
export async function makeBankSheet(brief,candidates) {
  return contactSheet(brief,await renderCandidates(brief,candidates,true));
}
