#!/usr/bin/env node
/**
 * Render a standalone What10Things cover from an episode's existing vector art.
 * Does not alter, render or upload the video. No model, paid API or network call.
 *
 * node cover.mjs --episode-dir episodes/planet-x2 --output-dir /path/to/cover
 *               [--spec /path/to/cover-spec.json] [--art-module /path/to/art.mjs]
 *
 * Spec: {"headline_lines":["A HIDDEN","PLANET?"],"label":"SCIENCE"}
 * Without --spec, reads episode.youtube_short.cover, then a short episode.title.
 * W10_COVER_FONT can select a local bold font; font binaries are never embedded.
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {createRequire} from 'node:module';
import {fileURLToPath, pathToFileURL} from 'node:url';

const require = createRequire(import.meta.url);
let canvasAPI;
try {
  canvasAPI = require('@napi-rs/canvas');
} catch (error) {
  const runtimeModules = process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
  if (!runtimeModules) throw new Error('Install the existing popup_books dependencies with npm ci', {cause: error});
  canvasAPI = require(path.join(runtimeModules, '@napi-rs/canvas'));
}
const {createCanvas, GlobalFonts, SvgExportFlag} = canvasAPI;

const WIDTH = 1080, HEIGHT = 1920, VERSION = 'what10things-paper-cover-v1';
const FONT_FAMILY = 'What10Things Cover Bold';
const COLOUR = {
  ink: '#17383e', night: '#0a272e', teal: '#16474c', cream: '#f5e7c8',
  gold: '#efc76e', rust: '#c87350', mint: '#b6d8cc', paperEdge: '#e4d0a7'
};

function digest(value) { return crypto.createHash('sha256').update(value).digest('hex'); }
function random(seed) {
  let n = seed >>> 0;
  return () => { n = (Math.imul(n, 1664525) + 1013904223) >>> 0; return n / 4294967296; };
}
function roundRect(g, x, y, w, h, radius) {
  g.beginPath(); g.roundRect(x, y, w, h, radius);
}
function shapePath(g, points, closed = true) {
  g.beginPath();
  points.forEach(([x, y], index) => index ? g.lineTo(x, y) : g.moveTo(x, y));
  if (closed) g.closePath();
}
function text(g, value, x, y, size, colour, align = 'center') {
  g.font = `bold ${size}px "${FONT_FAMILY}"`;
  g.textAlign = align;
  g.textBaseline = 'alphabetic';
  g.fillStyle = colour;
  g.fillText(value, x, y);
}

function registerFont() {
  const candidates = process.env.W10_COVER_FONT ? [process.env.W10_COVER_FONT] : [
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    '/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf'
  ];
  const filename = candidates.find(candidate => fs.existsSync(candidate) && fs.statSync(candidate).isFile());
  if (!filename || !GlobalFonts.registerFromPath(filename, FONT_FAMILY)) {
    throw new Error('A local bold font is required; set W10_COVER_FONT to a DejaVu Sans Bold or Liberation Sans Bold .ttf');
  }
  return {family: FONT_FAMILY, file: path.resolve(filename), sha256: digest(fs.readFileSync(filename))};
}

function normaliseSpec(episode, supplied) {
  let spec = supplied ?? episode.youtube_short?.cover;
  if (spec?.youtube_short?.cover) spec = spec.youtube_short.cover;
  else if (spec?.cover) spec = spec.cover;
  if (spec == null) {
    const title = Array.isArray(episode.title) ? episode.title : [episode.title];
    spec = {headline_lines: title};
  }
  if (typeof spec !== 'object' || Array.isArray(spec)) throw new Error('Cover spec must be an object');
  let lines = spec.headline_lines;
  if (!Array.isArray(lines) || lines.length < 1 || lines.length > 2 || lines.some(line => typeof line !== 'string')) {
    throw new Error('Provide headline_lines containing one or two short text lines');
  }
  lines = lines.map(line => line.trim().replace(/\s+/gu, ' ').toLocaleUpperCase('en-GB'));
  if (lines.some(line => !line || /[\r\n]/u.test(line))) throw new Error('Headline lines must not be empty');
  const words = lines.join(' ').split(/\s+/u);
  if (words.length < 3 || words.length > 5) {
    throw new Error('Write an accurate three-to-five-word cover headline; do not silently shorten the episode title');
  }
  // A one-line fallback can be wrapped at an existing word boundary without
  // changing its meaning. Explicit two-line editorial choices stay intact.
  if (lines.length === 1) {
    const middle = Math.ceil(words.length / 2);
    lines = [words.slice(0, middle).join(' '), words.slice(middle).join(' ')];
  }
  if (lines.some(line => line.length > 25) || lines.join(' ').length > 45) {
    throw new Error('Cover headline is too long for a legible portrait layout');
  }
  const label = spec.label == null ? '' : spec.label;
  if (typeof label !== 'string' || label.length > 32 || /[\r\n]/u.test(label)) {
    throw new Error('Optional cover label must be a single line of at most 32 characters');
  }
  const motif = spec.motif;
  if (motif != null && (typeof motif !== 'string' || !/^[a-z][a-z0-9-]{0,40}$/u.test(motif))) {
    throw new Error('Optional cover motif must be a short lowercase identifier');
  }
  return {headline_lines: lines, label: label.trim().toLocaleUpperCase('en-GB'), ...(motif ? {motif} : {})};
}

async function collectArtwork(artFile, cover) {
  const {illustrate} = await import(pathToFileURL(artFile).href);
  if (typeof illustrate !== 'function') throw new Error('Episode art.mjs must export illustrate()');
  const pp = (...v) => Array.from({length: v.length / 2}, (_, i) => [v[2 * i], v[2 * i + 1]]);
  const P = (points, colour, width = 2) => ({points, fill: colour, stroke: COLOUR.ink, width, closed: true});
  const L = (points, width = 1.5, colour = COLOUR.ink) => ({points, fill: null, stroke: colour, width, closed: false});
  const R = (x, y, w, h, colour) => P(pp(x, y, x + w, y, x + w, y + h, x, y + h), colour);
  const ellipse = (x, y, rx, ry) => Array.from({length: 40}, (_, i) => [
    x + rx * Math.cos(i * Math.PI / 20), y + ry * Math.sin(i * Math.PI / 20)
  ]);
  // Scene objects are intentionally discarded. The return value is the native
  // standalone cover hero used on the existing illustrated book.
  const marks = illustrate({P, L, R, pp, ellipse, obj: () => ({}), T: Array(32).fill(0),
    cue: () => 0, txt: () => {}, fill: () => {}, dark: COLOUR.ink,
    cream: COLOUR.cream, gold: COLOUR.gold, cover});
  if (!Array.isArray(marks) || marks.length < 1 || marks.length > 2000) {
    throw new Error('Episode illustrate() did not return a usable cover illustration');
  }
  for (const mark of marks) {
    if (!Array.isArray(mark.points) || mark.points.length < 2
        || mark.points.some(p => !Array.isArray(p) || p.length !== 2 || p.some(n => !Number.isFinite(n)))
        || !Number.isFinite(mark.width) || mark.width <= 0) {
      throw new Error('Cover artwork contains an invalid vector path');
    }
  }
  const points = marks.flatMap(mark => mark.points);
  const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
  const bounds = {left: Math.min(...xs), top: Math.min(...ys), right: Math.max(...xs), bottom: Math.max(...ys)};
  if (bounds.right <= bounds.left || bounds.bottom <= bounds.top) throw new Error('Cover artwork has empty bounds');
  return {marks, bounds};
}

function fittedHeadline(g, lines) {
  const sizes = [];
  for (const line of lines) {
    let size = 150;
    g.font = `bold ${size}px "${FONT_FAMILY}"`;
    const width = g.measureText(line).width;
    if (width > 880) size = Math.floor(size * 880 / width);
    if (size < 96) throw new Error(`Headline line is too long to render boldly: ${line}`);
    sizes.push(size);
  }
  return sizes;
}

function background(g) {
  const gradient = g.createLinearGradient(0, 0, WIDTH, HEIGHT);
  gradient.addColorStop(0, '#071f27'); gradient.addColorStop(.56, '#10373e'); gradient.addColorStop(1, '#18494c');
  g.fillStyle = gradient; g.fillRect(0, 0, WIDTH, HEIGHT);
  const glow = g.createRadialGradient(540, 1090, 10, 540, 1090, 800);
  glow.addColorStop(0, 'rgba(204,227,211,.10)'); glow.addColorStop(1, 'rgba(204,227,211,0)');
  g.fillStyle = glow; g.fillRect(0, 0, WIDTH, HEIGHT);
  const rng = random(9371);
  // A quiet, deterministic paper grain: enough texture to match the artwork
  // without mottling the large headline or wasting PNG size.
  for (let i = 0; i < 1200; i++) {
    g.fillStyle = i % 3 ? 'rgba(245,231,200,.025)' : 'rgba(0,0,0,.025)';
    const x = rng() * WIDTH, y = rng() * HEIGHT;
    g.fillRect(x, y, .8 + rng() * 1.8, .8 + rng() * 1.8);
  }
  g.strokeStyle = 'rgba(239,199,110,.34)'; g.lineWidth = 2;
  for (const [x, y, dx, dy] of [[60,72,1,1],[1020,72,-1,1],[60,1848,1,-1],[1020,1848,-1,-1]]) {
    g.beginPath(); g.moveTo(x, y + dy * 56); g.lineTo(x, y); g.lineTo(x + dx * 56, y); g.stroke();
  }
}

function brand(g) {
  const x = 316, y = 288, w = 448, h = 65;
  roundRect(g, x, y, w, h, 32);
  g.fillStyle = 'rgba(239,199,110,.10)'; g.fill();
  g.strokeStyle = 'rgba(239,199,110,.38)'; g.lineWidth = 1.4; g.stroke();
  // Small book emblem, made from the same simple paper geometry as the show.
  g.strokeStyle = COLOUR.gold; g.lineWidth = 2;
  for (const dir of [-1, 1]) {
    g.beginPath(); g.moveTo(365, 311); g.quadraticCurveTo(365 + dir * 13, 304, 365 + dir * 24, 310);
    g.lineTo(365 + dir * 24, 333); g.quadraticCurveTo(365 + dir * 13, 327, 365, 334); g.closePath(); g.stroke();
  }
  text(g, 'WHAT10THINGS', 568, 332, 27, COLOUR.cream);
}

function hero(g, art) {
  // Layered paper boards echo the book, but the subject remains large and flat
  // instead of becoming a tiny perspective shot of the entire book.
  g.save(); g.translate(540, 1165); g.rotate(-.045);
  roundRect(g, -458, -350, 916, 700, 24);
  g.fillStyle = 'rgba(4,17,23,.55)'; g.fill();
  g.translate(0, -9);
  roundRect(g, -448, -340, 896, 680, 22);
  g.fillStyle = '#143c43'; g.fill();
  g.strokeStyle = 'rgba(228,208,167,.65)'; g.lineWidth = 2.4; g.stroke();
  roundRect(g, -434, -326, 868, 652, 16);
  g.strokeStyle = 'rgba(239,199,110,.23)'; g.lineWidth = 1; g.stroke();
  g.restore();
  const {bounds, marks} = art;
  const scale = Math.min(800 / (bounds.right - bounds.left), 575 / (bounds.bottom - bounds.top));
  g.save();
  g.translate(540, 1165); g.scale(scale, scale);
  g.translate(-(bounds.left + bounds.right) / 2, -(bounds.top + bounds.bottom) / 2);
  for (const mark of marks) {
    g.lineJoin = 'round'; g.lineCap = 'round';
    const xs = mark.points.map(p => p[0]), ys = mark.points.map(p => p[1]);
    const area = (Math.max(...xs) - Math.min(...xs)) * (Math.max(...ys) - Math.min(...ys));
    // Larger filled forms get the cream cut-paper edge already used by the
    // animated book. Tiny stars/lights retain their original fine outlines.
    if (mark.fill && area > 180) {
      g.save(); g.translate(1.1, 1.7);
      shapePath(g, mark.points, true); g.fillStyle = 'rgba(0,0,0,.27)'; g.fill();
      g.restore();
      shapePath(g, mark.points, true); g.strokeStyle = COLOUR.paperEdge;
      g.lineWidth = mark.width + 2.1; g.stroke();
    }
    shapePath(g, mark.points, mark.closed);
    if (mark.fill) {g.fillStyle = mark.fill; g.fill();}
    g.strokeStyle = mark.stroke; g.lineWidth = mark.width; g.stroke();
  }
  g.restore();
}

function paint(g, spec, art, sizes) {
  background(g);
  brand(g);
  if (spec.label) text(g, spec.label, 540, 420, 26, COLOUR.mint);
  // All essential headline ink and hero detail sit near the centre; the small
  // brand and border can fall outside a narrower platform crop harmlessly.
  text(g, spec.headline_lines[0], 540, 581, sizes[0], COLOUR.cream);
  text(g, spec.headline_lines[1], 540, 750, sizes[1], COLOUR.gold);
  hero(g, art);
  g.strokeStyle = 'rgba(239,199,110,.48)'; g.lineWidth = 2;
  g.beginPath(); g.moveTo(444, 1656); g.lineTo(512, 1656); g.moveTo(568, 1656); g.lineTo(636, 1656); g.stroke();
  shapePath(g, [[540,1647],[549,1656],[540,1665],[531,1656]]);
  g.fillStyle = COLOUR.gold; g.fill();
}

function atomicWrite(filename, data) {
  const temporary = filename + `.tmp-${process.pid}`;
  try {fs.writeFileSync(temporary, data); fs.renameSync(temporary, filename);}
  finally {fs.rmSync(temporary, {force: true});}
}

export async function generateCover({episodeDir, outputDir, specPath = null, artModule = null}) {
  if (!episodeDir || !outputDir) throw new Error('Both episodeDir and outputDir are required');
  episodeDir = path.resolve(episodeDir); outputDir = path.resolve(outputDir);
  const episodeFile = path.join(episodeDir, 'episode.json');
  // An alternate module can be supplied only by the trusted caller/CLI. Never
  // load executable paths from episode data or its cover metadata.
  const artFile = artModule ? path.resolve(artModule) : path.join(episodeDir, 'art.mjs');
  const episodeBytes = fs.readFileSync(episodeFile), artBytes = fs.readFileSync(artFile);
  const episode = JSON.parse(episodeBytes);
  const supplied = specPath ? JSON.parse(fs.readFileSync(specPath, 'utf8')) : null;
  const spec = normaliseSpec(episode, supplied);
  const font = registerFont(), art = await collectArtwork(artFile, spec);
  const bitmap = createCanvas(WIDTH, HEIGHT);
  const sizes = fittedHeadline(bitmap.getContext('2d'), spec.headline_lines);
  paint(bitmap.getContext('2d'), spec, art, sizes);
  const png = bitmap.toBuffer('image/png');
  // Font outlines keep the SVG portable without embedding or distributing a
  // font file. The companion PNG uses the same paint routine and exact font.
  const vector = createCanvas(WIDTH, HEIGHT, SvgExportFlag.ConvertTextToPaths);
  paint(vector.getContext('2d'), spec, art, sizes);
  const svg = vector.getContent();
  fs.mkdirSync(outputDir, {recursive: true});
  const pngFile = path.join(outputDir, 'cover.png'), svgFile = path.join(outputDir, 'cover.svg');
  atomicWrite(pngFile, png); atomicWrite(svgFile, svg);
  const receipt = {
    schema_version: 1, generator: VERSION, generated_at: new Date().toISOString(), status: 'generated',
    episode_slug: path.basename(episodeDir), episode_title: episode.title,
    headline_lines: spec.headline_lines, label: spec.label, motif: spec.motif ?? null, width: WIDTH, height: HEIGHT,
    source: {episode_file: episodeFile, episode_sha256: digest(episodeBytes), art_file: artFile,
      art_sha256: digest(artBytes), vector_path_count: art.marks.length},
    font: {...font, headline_sizes: sizes, svg_text: 'outlined_paths', font_binary_embedded: false},
    files: {png: {path: pngFile, bytes: png.length, sha256: digest(png)},
      svg: {path: svgFile, bytes: svg.length, sha256: digest(svg)}},
    video_modified: false, uploaded: false
  };
  atomicWrite(path.join(outputDir, 'cover.json'), JSON.stringify(receipt, null, 2) + '\n');
  return receipt;
}

function argumentsFromCLI(values) {
  const options = {};
  for (let index = 0; index < values.length; index++) {
    const key = values[index];
    if (key === '--help' || key === '-h') return {help: true};
    if (!['--episode-dir', '--output-dir', '--spec', '--art-module'].includes(key) || !values[index + 1] || values[index + 1].startsWith('--')) {
      throw new Error(`Unknown or incomplete option: ${key}`);
    }
    if (Object.hasOwn(options, key)) throw new Error(`Duplicate option: ${key}`);
    options[key] = values[++index];
  }
  return {episodeDir: options['--episode-dir'], outputDir: options['--output-dir'], specPath: options['--spec'], artModule: options['--art-module']};
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const options = argumentsFromCLI(process.argv.slice(2));
    if (options.help) console.log('node cover.mjs --episode-dir PATH --output-dir PATH [--spec cover-spec.json] [--art-module PATH]');
    else console.log(JSON.stringify(await generateCover(options)));
  } catch (error) {
    console.error(`Cover generation failed: ${error.message}`);
    process.exitCode = 1;
  }
}
