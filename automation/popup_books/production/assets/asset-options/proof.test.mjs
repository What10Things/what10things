import {strict as assert} from 'node:assert';
import {createRequire} from 'node:module';
import {test} from 'node:test';
import {crc32} from 'node:zlib';

import {decodeAtDimensions, inspectCandidateFile, makeBankSheet, reviewCandidates} from './proof.mjs';

const {createCanvas,loadImage} = createRequire(import.meta.url)('@napi-rs/canvas');
const svg = (body,w=256,h=256) => Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'">'+body+'</svg>');
const tag = '<circle cx="128" cy="125" r="77" fill="#24595b"/>';
const arm = '<path d="M75 178L97 82L194 101L170 120L119 110L103 183Z" fill="#b95343"/>';
const broken = '<g transform="translate(6 15)"><rect x="20" y="64" width="66" height="120" fill="#ebb57b"/><circle cx="151" cy="129" r="36" fill="#44716d"/></g>';
const option = (label,bytes,ext='svg') => ({label,view:'Three-quarter view',bytes,ext});
const cutout = {subject:'Movable joint',kind:'cutout'};

test('constructs labelled proof from SVG, transparent PNG and WebP on their own registration canvases',async()=>{
  const raster = async (body, mime) => {
    const c=createCanvas(256,256);
    c.getContext('2d').drawImage(await loadImage(svg(body)),0,0);
    return c.toBuffer(mime);
  };
  const rows=[option('Disc',svg(tag)),option('Lever',await raster(arm,'image/png'),'png'),option('Separated',await raster(broken,'image/webp'),'webp')];
  const {sheet,dimensions}=await reviewCandidates(cutout,rows);
  assert.deepEqual(dimensions,Array(3).fill({width:256,height:256}));
  const image=await loadImage(sheet);assert(image.width>image.height);
  assert.deepEqual(inspectCandidateFile('webp',rows[2].bytes),dimensions[2]);
  const differentLabel=await reviewCandidates(cutout,rows.map((r,i)=>i ? r : {...r,label:'First disc'}));
  assert(!sheet.equals(differentLabel.sheet));
});

test('viewBox-only vector decodes at the requested size while preserving verified source dimensions',async()=>{
  const bytes=Buffer.from('<!-- internal note <svg> --><svg viewBox="0 0 80 140" xmlns="http://www.w3.org/2000/svg"><path d="M10 10L70 125" stroke="navy" stroke-width="3"/></svg>');
  const image=await decodeAtDimensions(bytes,'svg',80,140,400,700);
  assert.deepEqual([image.width,image.height],[400,700]);
  const proof=await makeBankSheet({},[{...option('Engraving',bytes),width:80,height:140}]);
  assert((await loadImage(proof)).height>350);
});

test('common static drawing features, local gradients, clip paths and accessibility titles work',async()=>{
  const a=Buffer.from('<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="256px" height="256"><title>Side &amp; top</title><defs><linearGradient id="paint"><stop offset="0%" stop-color="#c48b43"/><stop offset="100%" stop-color="#f0cfba"/></linearGradient><clipPath id="mask"><circle cx="100" cy="110" r="60"/></clipPath></defs><g clip-path="url(#mask)" transform="translate(8 0) rotate(4 110 110)"><rect x="50" y="55" width="100" height="125" style="fill:url(#paint);stroke:#233342;stroke-width:2"/></g></svg>');
  assert.deepEqual(inspectCandidateFile('svg',a),{width:256,height:256});
  assert((await reviewCandidates(cutout,[option('Profile',a),option('Linkage',svg(arm))])).sheet.length>100);
});

test('byte changes, recolouring, translation and a new file format do not count as a different drawing',async()=>{
  const encoded=createCanvas(256,256);
  encoded.getContext('2d').drawImage(await loadImage(svg(tag)),0,0);
  for (const changed of [
    option('Palette swap',svg(tag.replace('#24595b','#a84b89'))),
    option('Metadata only',svg('<!-- artist note -->'+tag)),
    option('Translated disc',svg('<g transform="translate(-13 9)">'+tag+'</g>')),
    option('Raster export',encoded.toBuffer('image/png'),'png'),
  ]) await assert.rejects(reviewCandidates(cutout,[option('Disc',svg(tag)),changed]),/too visually similar/);
});

test('accepts a meaningful local change inside an unchanged silhouette',async()=>{
  const exit='<rect x="45" y="55" width="165" height="155" rx="10" fill="#38576d"/>';
  const opening='<rect x="120" y="93" width="50" height="77" rx="5" fill="#f5bb75"/>';
  const r=await reviewCandidates(cutout,[option('Door closed',svg(exit)),option('Panel opened',svg(exit+opening))]);
  assert.equal(r.dimensions.length,2);
});

test('checks portrait scenes, optional declared aspect, transparent edges and visible subject',async()=>{
  const width=180,height=320, bg='<rect width="180" height="320" fill="#aedace"/>';
  const scene=option('Night scene',svg(bg+arm,width,height));
  const second=option('Day scene',svg(bg+tag,width,height));
  assert((await reviewCandidates({kind:'scene',aspect:'9:16'},[scene,second])).sheet.length);
  await assert.rejects(reviewCandidates({kind:'scene',aspect:'3:4'},[scene,second]),/declared aspect/);
  await assert.rejects(reviewCandidates({kind:'scene'},[option('Landscape',svg(bg+arm,320,180)),scene]),/portrait/);
  await assert.rejects(reviewCandidates({kind:'scene'},[option('Empty landscape',svg(bg,180,320)),scene]),/blank scene/);
  await assert.rejects(reviewCandidates({kind:'scene'},[option('Floating icon',svg(tag,180,320)),scene]),/filled portrait/);
  await assert.rejects(reviewCandidates(cutout,[scene,second]),/transparent background/);
  await assert.rejects(reviewCandidates(cutout,[option('Invisible',svg('<g opacity="0">'+tag+'</g>')),second]),/blank artwork/);
});

test('refuses active features, external loads and invalid SVG before rendering',()=>{
  for(const markup of [
    '<image href="example.png"/>', '<use href="#shape"/>', '<foreignObject/>','<script/>',
    '<style>.example {fill: red}</style>', '<text opacity="0">unseen</text>',
    '<g onclick="void(0)"/>','<path fill="url(example.svg)"/>','<path style="fill:url(example.svg)"/>',
    '<g xml:base="somewhere"/>','<g fill="url(#missing)"/>', '<path fill="&#x72;ed"/>',
    '<clipPath id="clip" clip-path="url(#clip)"><circle r="2"/></clipPath>', '<g></path>',
    '<svg viewBox="0 0 3 3"/>', '<path d="M0 0 L1000000000 3"/>',
  ]) assert.throws(()=>inspectCandidateFile('svg',svg(markup)),undefined,markup);
  for(const value of [
    '<!DOCTYPE svg>'+svg(tag).toString(), '<?xml-stylesheet href="different.svg"?>'+svg(tag).toString(),
    '<svg width="4096" height="4096"/>','<svg width="9999999" height="3"/>','<svg width="100%" height="100%"/>',
    '<svg viewBox="0 0 0 10"/>','<svg/>','<svg viewBox="0 0 9 9"><g>',
  ]) assert.throws(()=>inspectCandidateFile('svg',Buffer.from(value)));
});

test('checks raster signatures and declared dimensions before decode, and requires valid complete files',()=>{
  const c=createCanvas(100,100);const png=c.toBuffer('image/png'), webp=c.toBuffer('image/webp');
  assert.deepEqual(inspectCandidateFile('png',png),{width:100,height:100});
  for (const [ext,bytes] of [
    ['png',webp],['webp',svg(tag)],['png',png.subarray(0,30)],['webp',webp.subarray(0,webp.length-1)],
    ['png',Buffer.concat([png,Buffer.from('x')])],['jpeg',png],['svg',Buffer.alloc(9*1024*1024)],
  ]) assert.throws(()=>inspectCandidateFile(ext,bytes));
  const oversized=Buffer.from(png);oversized.writeUInt32BE(100000,16);oversized.writeUInt32BE(crc32(oversized.subarray(12,29)),29);
  assert.throws(()=>inspectCandidateFile('png',oversized),/dimensions/);
  const damaged=Buffer.from(png);damaged[22]^=1;assert.throws(()=>inspectCandidateFile('png',damaged),/checksum/);
});

test('bank proof presents mixed trusted sizes and repeated views without applying new-option gates',async()=>{
  const id='Portrait artwork', portrait=svg('<text x="2" y="15">Reference</text>'+tag,180,320);
  const bank=await makeBankSheet({subject:'Reference'},[option(id,portrait),option('Second copy',portrait),option('Landscape',svg(tag,320,180))]);
  assert((await loadImage(bank)).width>800);
  assert((await makeBankSheet({},[option(id,portrait)])).length);
  await assert.rejects(reviewCandidates(cutout,[option(id,portrait)]),/2 to 6/);
  await assert.rejects(makeBankSheet({},[]),/1 to 6/);
  await assert.rejects(reviewCandidates(cutout,[option('Invalid',Buffer.alloc(3)),option(id,portrait)]),/Invalid: invalid/);
});
