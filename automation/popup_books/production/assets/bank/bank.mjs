/**
 * Resolve original/cleared assets on disk and prepare a complete episode working set.
 * Search reads the base index and published commissioned manifests. Preload once before the frame loop. A successful
 * preload atomically replaces the active set and reuses matching renditions.
 * A set may contain 96 images and 160 MiB of decoded RGBA pixels. Replacement
 * can temporarily hold both sets. Decoder overhead is in addition to these limits.
 */
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { chmod, mkdir, mkdtemp, readFile, rename, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname, extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const directory = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const commissionedDir = join(directory, 'commissioned');
const commissionedId = /^commissioned-([a-f0-9]{64})$/;
const maxAssets = 96;
const maxBytes = 160 * 1024 * 1024;
const maxRasterEdge = 4096;
let catalogue;
let active = new Map();
let pending = Promise.resolve();

function normalise(value) {
  return String(value).normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
}

const synonyms = [
  ['car', 'cars', 'auto', 'autos', 'automobile', 'automobiles', 'motorcar', 'motorcars'],
  ['bicycle', 'bicycles', 'cycle', 'cycles', 'bike', 'bikes', 'pushbike', 'pushbikes'],
  ['motorbike', 'motorbikes', 'motorcycle', 'motorcycles'],
  ['lorry', 'lorries', 'truck', 'trucks'],
  ['aeroplane', 'aeroplanes', 'airplane', 'airplanes', 'aircraft', 'plane', 'planes'],
  ['train', 'trains'],
  ['railway', 'railways', 'railroad', 'railroads', 'rail'],
  ['bus', 'buses', 'busses'],
  ['boat', 'boats', 'watercraft'],
  ['pavement', 'sidewalk'],
  ['colour', 'color'],
  ['centre', 'center'],
];
// Only fold registered nouns. A generic trailing-s stemmer would conflate
// unrelated subjects such as spectacles ('glasses') and the material 'glass'.
const regularNouns = `
  house tree flower ruler ball hand crowd cloud road street building room vehicle
  station shop town village bridge garden plant seed planet star moon rocket
  phone camera desk chair table book door window tool wheel railcar
  platform tunnel track pillar tray ramp field stand arena football
  park figure prop scene setting plate landscape backdrop cutout portrait
  bird animal insect kitchen market meal ingredient utensil stall sign signal
  uniform helmet ticket passenger farmer engineer worker driver boat harbour
  carrier ship balloon tablet computer keyboard key pen
  pencil cup bowl leaflet umbrella fountain shed
`.trim().split(/\s+/);
const irregularNouns = [
  ['bush', 'bushes'], ['stadium', 'stadiums', 'stadia'], ['bench', 'benches'],
  ['box', 'boxes'], ['branch', 'branches'], ['beach', 'beaches'],
  ['pitch', 'pitches'], ['dish', 'dishes'], ['church', 'churches'],
  ['shelf', 'shelves'], ['knife', 'knives'], ['leaf', 'leaves'],
  ['factory', 'factories'], ['family', 'families'], ['city', 'cities'],
  ['body', 'bodies'], ['child', 'children'], ['woman', 'women'], ['man', 'men'],
  ['closeup', 'closeups'], ['telephone', 'telephones', 'phone', 'phones'],
  ['pavement', 'pavements', 'sidewalk', 'sidewalks'],
];
const groups = [...new Set(regularNouns)].map(noun => [noun, noun + 's']);
const aliases = new Map([...groups, ...synonyms, ...irregularNouns]
  .flatMap(group => group.map(word => [word, group[0]])));

function tokens(value) {
  return normalise(value).replace(/\bpush bikes?\b/g, 'pushbike')
    .replace(/\bclose ups?\b/g, 'closeup').split(' ')
    .filter(Boolean).map(word => aliases.get(word) ?? word);
}

function filePath(row, commissioned = false) {
  if (commissioned) {
    const digest = commissionedId.exec(row.id)?.[1];
    if (!digest || row.sha256 !== digest ||
        !['svg', 'png', 'webp'].some(ext => row.path === `commissioned/${row.id}/art.${ext}`)) {
      throw new Error(`Invalid commissioned asset path or digest: ${row.id}`);
    }
    return join(directory, row.path);
  }
  const path = row.path;
  if (typeof path !== 'string' || !path.startsWith('art/') || path.includes('\\') ||
      path.split('/').some(part => part === '..' || part === '.' || !part)) {
    throw new Error(`Invalid local asset path for ${row.id}`);
  }
  const location = resolve(directory, path);
  if (!location.startsWith(join(directory, 'art') + sep)) throw new Error(`Invalid path: ${path}`);
  return location;
}

function addRow(index, row, commissioned = false) {
  if (typeof row.id !== 'string' || !row.id || index.byId.has(row.id) ||
      typeof row.title !== 'string' || typeof row.kind !== 'string' ||
      typeof row.category !== 'string' || !Array.isArray(row.tags) ||
      !Number.isSafeInteger(row.width) || row.width < 1 ||
      !Number.isSafeInteger(row.height) || row.height < 1) {
    throw new Error(`Invalid or duplicate asset: ${row.id}`);
  }
  const asset = Object.freeze({ ...row, tags: Object.freeze([...row.tags]) });
  const titleWords = tokens(asset.title);
  const entry = {
    asset, location: filePath(asset, commissioned), title: normalise(asset.title), id: normalise(asset.id),
    titleKey: titleWords.join(' '), titleWordCount: titleWords.length,
    titleTokens: new Set(titleWords), categoryKey: tokens(asset.category).join(' '),
    terms: new Set(tokens([asset.id, asset.title, asset.category, asset.kind, asset.family, asset.view,
      asset.source, asset.artist, asset.accession, asset.date, asset.medium, asset.sequence, asset.state,
      ...asset.tags].filter(Boolean).join(' '))),
  };
  index.byId.set(asset.id, entry);
  if (asset.sha256 && !index.byDigest.has(asset.sha256)) index.byDigest.set(asset.sha256, entry);
  index.entries.push(entry);
}

function getCatalogue() {
  if (!catalogue) {
    const doc = JSON.parse(readFileSync(join(directory, 'index.json'), 'utf8'));
    if (doc.version !== 1 || !Array.isArray(doc.assets)) throw new Error('Unsupported asset catalogue');
    const index = {entries: [], byId: new Map(), byDigest: new Map(), commissioned: new Set()};
    for (const row of doc.assets) addRow(index, row);
    catalogue = index;
  }
  // Only complete, renamed directories are visible. Another worker may approve
  // an asset after this process loads the base catalogue.
  let directories;
  try { directories = readdirSync(commissionedDir, {withFileTypes: true}); }
  catch (error) { if (error.code === 'ENOENT') return catalogue; throw error; }
  for (const dir of directories) {
    if (!dir.isDirectory() || !commissionedId.test(dir.name) || catalogue.commissioned.has(dir.name)) continue;
    let row;
    try { row = JSON.parse(readFileSync(join(commissionedDir, dir.name, 'entry.json'), 'utf8')); }
    catch (error) { if (error.code === 'ENOENT') continue; throw error; }
    if (row.id !== dir.name || row.origin !== 'director-commission' ||
        !row.source || !row.license || !row.source_url) throw new Error(`Invalid commissioned entry: ${dir.name}`);
    addRow(catalogue, row, true);
    catalogue.commissioned.add(row.id);
  }
  return catalogue;
}

/** Read a published asset with its exact verified bytes and original rights record. */
export async function readBankAsset(id) {
  const entry = getCatalogue().byId.get(id);
  if (!entry) throw new Error(`Unknown asset ID: ${id}`);
  const bytes = await readFile(entry.location);
  if (createHash('sha256').update(bytes).digest('hex') !== entry.asset.sha256) {
    throw Object.assign(new Error(`Asset digest mismatch: ${id}`), {code: 'ERR_ASSET_INTEGRITY'});
  }
  return {asset: entry.asset, bytes, ext: extname(entry.location).slice(1)};
}

function compatible(existing, proposed) {
  const keys = ['kind', 'width', 'height', 'source', 'license', 'credit', 'credit_line', 'artist', 'changes', 'source_revision'];
  if (keys.some(key => (existing[key] ?? '') !== (proposed[key] ?? ''))) return false;
  const url = value => value ? new URL(value).href : '';
  return url(existing.source_url) === url(proposed.source_url) && url(existing.license_url) === url(proposed.license_url);
}

/** Publish one approved file and its metadata as an indivisible, immutable directory. */
export async function saveApprovedAsset(metadata, ext, content) {
  // Keep the published bytes immutable across the asynchronous writes.
  const bytes = Buffer.from(content);
  const sha256 = createHash('sha256').update(bytes).digest('hex');
  const id = 'commissioned-' + sha256;
  const row = {...metadata, id, sha256, origin: 'director-commission', path: `commissioned/${id}/art.${ext}`};
  // Validate the complete record before exposing it to the shared index.
  if (!row.source || !row.license || !row.source_url) throw new Error('Missing approved asset rights');
  addRow({entries: [], byId: new Map(), byDigest: new Map()}, row, true);
  const index = getCatalogue();
  const existing = index.byDigest.get(sha256);
  if (index.byId.has(id) && index.byId.get(id).asset.sha256 !== sha256) throw new Error(`Asset ID already exists: ${id}`);
  async function validateWinner(existingId) {
    const winner = await readBankAsset(existingId);
    if (winner.ext !== ext || !compatible(winner.asset, row)) {
      throw new Error(`Artwork already exists with conflicting format, dimensions or attribution: ${existingId}`);
    }
    return existingId;
  }
  if (existing) return validateWinner(existing.asset.id);
  await mkdir(commissionedDir, {recursive: true});
  const staging = await mkdtemp(join(commissionedDir, '.pending-'));
  try {
    await writeFile(join(staging, `art.${ext}`), bytes, {flag: 'wx'});
    await writeFile(join(staging, 'entry.json'), JSON.stringify(row, null, 2) + '\n', {flag: 'wx'});
    await chmod(staging, 0o755 & ~process.umask());
    try { await rename(staging, join(commissionedDir, id)); }
    catch (error) {
      if (!['EEXIST', 'ENOTEMPTY'].includes(error.code)) throw error;
    }
    return await validateWinner(id);
  } finally {
    await rm(staging, {recursive: true, force: true});
  }
}

/** Require all search terms; exact titles, then exact IDs, rank before tag matches. */
export function searchAssets(query = '', { kind, category, limit = 24 } = {}) {
  if (!Number.isSafeInteger(limit) || limit < 0) throw new RangeError('limit must be a nonnegative integer');
  const phrase = normalise(query);
  const queryTokens = tokens(query);
  const queryKey = queryTokens.join(' ');
  const wanted = [...new Set(queryTokens)];
  const matches = [];
  for (const entry of getCatalogue().entries) {
    const { asset } = entry;
    if ((kind && kind !== asset.kind) || (category && category !== asset.category)) continue;
    if (!wanted.every(term => entry.terms.has(term))) continue;
    let rank = 0;
    if (phrase && phrase === entry.title) rank = 10000;
    else if (phrase && phrase === entry.id) rank = 9000;
    else if (queryKey && queryKey === entry.titleKey) rank = 8000;
    else {
      if (queryKey && queryKey === entry.categoryKey) rank += 200;
      if (queryKey && (' ' + entry.titleKey + ' ').includes(' ' + queryKey + ' ')) rank += 100;
      for (const term of wanted) if (entry.titleTokens.has(term)) rank += 8;
    }
    matches.push({ rank, asset, titleLength: entry.titleWordCount });
  }
  return matches.sort((a, b) => b.rank - a.rank || (phrase ? a.titleLength - b.titleLength : 0) ||
    a.asset.title.localeCompare(b.asset.title, 'en-GB') || a.asset.id.localeCompare(b.asset.id))
    .slice(0, limit).map(item => item.asset);
}

/** Return the drawings for an editorial sequence in the order they were directed. */
export function sequenceAssets(sequence) {
  if (typeof sequence !== 'string' || !sequence.trim()) return [];
  return getCatalogue().entries.map(entry => entry.asset)
    .filter(asset => asset.sequence === sequence)
    .sort((a, b) => a.sequence_order - b.sequence_order);
}

function rasterSize(asset, edge, isVector) {
  const longest = Math.max(asset.width, asset.height);
  const ratio = isVector ? edge / longest : Math.min(1, edge / longest);
  return [Math.max(1, Math.round(asset.width * ratio)), Math.max(1, Math.round(asset.height * ratio))];
}

function resizeSvg(content, asset, width, height) {
  const svg = content.toString('utf8');
  if (!/<svg\b/i.test(svg)) throw new Error(`Invalid SVG: ${asset.id}`);
  return Buffer.from(svg.replace(/<svg\b([^>]*?)>/i, (_, attributes) => {
    const clean = attributes.replace(/\s+(?:width|height)\s*=\s*(?:"[^"]*"|'[^']*')/gi, '');
    const viewBox = /\sviewBox\s*=/.test(clean) ? '' : ` viewBox="0 0 ${asset.width} ${asset.height}"`;
    return `<svg${clean}${viewBox} width="${width}" height="${height}">`;
  }));
}

async function prepare(ids, edge) {
  const { byId } = getCatalogue();
  const plans = [];
  let decodedBytes = 0;
  for (const id of ids) {
    const entry = byId.get(id);
    if (!entry) throw new Error(`Unknown asset ID: ${id}`);
    const isVector = entry.location.toLowerCase().endsWith('.svg');
    const [width, height] = rasterSize(entry.asset, edge, isVector);
    decodedBytes += width * height * 4;
    plans.push({ ...entry, isVector, width, height });
  }
  if (decodedBytes > maxBytes) throw new RangeError('Asset set exceeds 160 MiB. Reduce maxEdge or preload fewer assets.');

  const { createCanvas, loadImage } = require('@napi-rs/canvas');
  const next = new Map();
  for (const { asset, location, isVector, width, height } of plans) {
    const previous = active.get(asset.id);
    if (previous && previous.width === width && previous.height === height) {
      next.set(asset.id, previous);
      continue;
    }
    const bytes = asset.origin === 'director-commission' ? (await readBankAsset(asset.id)).bytes : await readFile(location);
    let image = await loadImage(isVector ? resizeSvg(bytes, asset, width, height) : bytes);
    if (isVector && (image.width !== width || image.height !== height)) {
      throw new Error(`Vector raster dimensions do not match the requested rendition: ${asset.id}`);
    }
    if (!isVector && (image.width !== asset.width || image.height !== asset.height)) {
      throw new Error(`Encoded dimensions differ from the catalogue: ${asset.id}`);
    }
    // Retain a raster surface for SVGs. Every animation frame then blits pixels
    // even on canvas versions which keep native SVG Image objects as vectors.
    if (isVector || image.width !== width || image.height !== height) {
      const surface = createCanvas(width, height);
      surface.getContext('2d').drawImage(image, 0, 0, width, height);
      image = surface;
    }
    next.set(asset.id, { image, width, height });
  }
  active = next;
  return { decodedBytes, assets: plans.map(({ asset, width, height }) => ({ id: asset.id, width, height })) };
}

/** IDs are the complete active list, including assets used by later shots. */
export function preloadAssets(ids, { maxEdge = 1280 } = {}) {
  if (!Array.isArray(ids) || !ids.every(id => typeof id === 'string')) {
    throw new TypeError('ids must be an array of catalogue IDs');
  }
  if (!Number.isSafeInteger(maxEdge) || maxEdge < 1 || maxEdge > maxRasterEdge) {
    throw new RangeError('maxEdge must be an integer from 1 through 4096');
  }
  const unique = [...new Set(ids)];
  if (unique.length > maxAssets) throw new RangeError('Use at most 96 distinct assets per set');
  const task = pending.then(() => prepare(unique, maxEdge));
  pending = task.catch(() => {});
  return task;
}

/** Draw a centred contain fit, or crop to the viewport with { fit: 'cover' }. */
export function draw(ctx, id, x, y, width, height, { fit = 'contain' } = {}) {
  const asset = active.get(id);
  if (!asset) throw new Error(`Preload the asset before drawing: ${id}`);
  if (![x, y, width, height].every(Number.isFinite) || width <= 0 || height <= 0) {
    throw new RangeError('Draw bounds must be finite with positive width and height');
  }
  if (fit === 'contain') {
    const scale = Math.min(width / asset.width, height / asset.height);
    const w = asset.width * scale, h = asset.height * scale;
    ctx.drawImage(asset.image, x + (width - w) / 2, y + (height - h) / 2, w, h);
  } else if (fit === 'cover') {
    const scale = Math.max(width / asset.width, height / asset.height);
    const sw = width / scale, sh = height / scale;
    ctx.drawImage(asset.image, (asset.width - sw) / 2, (asset.height - sh) / 2,
      sw, sh, x, y, width, height);
  } else {
    throw new Error(`Unknown asset fit: ${fit}`);
  }
}

const cc0Url = 'https://creativecommons.org/publicdomain/zero/1.0/';

function assetCredit(row) {
  if (!row.source || !row.license || !row.source_url) {
    throw new Error(`Missing source, licence or link for asset: ${row.id}`);
  }
  let words;
  let group;
  let licenseUrl = row.license_url || (row.license === 'CC0-1.0' ? cc0Url : '');
  if (row.origin === 'director-commission') {
    words = row.credit || row.credit_line ? [row.credit || row.credit_line] : row.license === 'Project artwork'
      ? [row.source, 'Commissioned editorial illustrations'] : [row.title, row.source];
    if (row.artist && !words.some(part => normalise(part).includes(normalise(row.artist)))) words.push(row.artist);
    if (!words.some(part => normalise(part).includes(normalise(row.source)))) words.push(row.source);
    if (row.changes && !words.includes(row.changes)) words.push(row.changes);
  } else if (row.origin === 'museum-mount') {
    words = [row.title, row.artist, row.date, row.source, row.accession, row.credit_line];
    group = row.id;
  } else if (row.credit) {
    // The selected specimen and its transformations belong with its exact plate.
    words = [row.title, row.credit, row.changes];
    group = row.id;
  } else if (row.origin === 'cartographic-plate') {
    words = [row.credit_line || row.source];
    if (!licenseUrl) licenseUrl = 'https://www.naturalearthdata.com/about/terms-of-use/';
  } else if (row.origin === 'model-render') {
    words = [`3D models by ${row.source}`, row.pack?.replaceAll('-', ' '), 'Rendered by What10Things studio'];
  } else if (row.license === 'Project artwork') {
    words = [row.source, row.origin === 'generated-painting' ? 'AI-generated editorial illustrations' : 'Original editorial illustrations'];
  } else {
    words = [row.title, row.source, row.credit_line, row.changes];
    group = row.id;
  }
  const parts = words.filter(Boolean);
  const includesLicense = parts.some(part => row.origin === 'director-commission'
    ? (' ' + normalise(part) + ' ').includes(' ' + normalise(row.license) + ' ')
    : part.split(' · ').includes(row.license));
  if (!includesLicense) parts.push(row.license);
  const credit = parts.join(' · ');
  const record = {assetIds: [row.id], credit, sourceUrl: row.source_url, license: row.license, licenseUrl};
  // Group shared pack and map notices only if source, terms and wording also match.
  return {key: JSON.stringify([group, credit, row.source_url, licenseUrl]), record};
}

/** Credit exactly the IDs appearing in one edition, in order of first use. */
export function creditsForAssets(ids) {
  if (!Array.isArray(ids) || !ids.every(id => typeof id === 'string' && id.length > 0)) {
    throw new TypeError('ids must be an array of catalogue IDs');
  }
  const groups = new Map();
  const {byId} = getCatalogue();
  for (const id of new Set(ids)) {
    const entry = byId.get(id);
    if (!entry) throw new Error(`Unknown asset ID: ${id}`);
    const {key, record} = assetCredit(entry.asset);
    if (groups.has(key)) groups.get(key).assetIds.push(id);
    else groups.set(key, record);
  }
  return [...groups.values()];
}
