/** Resolve the approved, offline production bank for an artwork decision. */
import {createHash} from 'node:crypto';
import {creditsForAssets, readBankAsset, saveApprovedAsset, searchAssets} from '../bank/bank.mjs';
import {inspectCandidateFile} from './proof.mjs';

const projectSource = 'https://github.com/What10Things/what10things';
const kinds = new Set(['scene', 'cutout']);
const formats = new Set(['svg', 'png', 'webp']);

function required(value, name) {
  if (typeof value !== 'string' || !value.trim()) throw new TypeError(`Missing ${name}`);
  return value.trim();
}

function webUrl(value, name) {
  const url = new URL(required(value, name));
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password) {
    throw new TypeError(`Invalid ${name}`);
  }
  return url.href;
}

function checkedBrief(brief) {
  if (!brief || !kinds.has(brief.kind)) throw new TypeError('Specify the requested scene or cutout');
  required(brief.query, 'asset query');
  for (const key of ['queries', 'mustShow']) {
    if (brief[key] !== undefined && (!Array.isArray(brief[key]) || brief[key].some(q => typeof q !== 'string' || !q.trim()))) {
      throw new TypeError(`Invalid asset brief ${key}`);
    }
  }
  for (const key of ['minWidth', 'minHeight']) {
    if (brief[key] !== undefined && (!Number.isSafeInteger(brief[key]) || brief[key] < 1)) {
      throw new TypeError(`Invalid ${key}`);
    }
  }
}

function fits(brief, asset, ext) {
  return asset.kind === brief.kind && (ext === 'svg' ||
    (asset.width >= (brief.minWidth ?? 1) && asset.height >= (brief.minHeight ?? 1)));
}

/** Return the exact credit used by the renderer and keep its individual source fields. */
export async function readReusable(id) {
  const {asset, bytes, ext} = await readBankAsset(id);
  if (!formats.has(ext)) throw new Error(`Unsupported bank artwork format: ${id}`);
  const rights = creditsForAssets([id])[0];
  const result = {
    id: asset.id, label: asset.title, view: asset.view || String(asset.state || asset.family || asset.category).replaceAll('-', ' '),
    kind: asset.kind, source: asset.source, license: asset.license, source_url: rights.sourceUrl, credit: rights.credit,
    width: asset.width, height: asset.height, sha256: asset.sha256, ext, bytes,
  };
  if (rights.licenseUrl) result.license_url = rights.licenseUrl;
  // credit is display-ready. source_credit remains exactly as supplied by the rights holder.
  if (asset.credit) result.source_credit = asset.credit;
  for (const key of ['origin','artist','date','accession','credit_line','changes','pack','source_revision','source_image','medium']) {
    if (asset[key]) result[key] = asset[key];
  }
  return result;
}

/** Run each complete search phrase in order, retaining six distinct verified, eligible files. */
export async function findReusable(brief) {
  checkedBrief(brief);
  const found = [];
  const seenIds = new Set();
  const seenDigests = new Set();
  const queries = new Set([brief.query, ...(brief.queries ?? [])].map(q => q.trim()));
  for (const query of queries) {
    for (const row of searchAssets(query, {kind: brief.kind, limit: Number.MAX_SAFE_INTEGER})) {
      if (seenIds.has(row.id) || seenDigests.has(row.sha256)) continue;
      seenIds.add(row.id);
      const ext = row.path.split('.').pop();
      if (!formats.has(ext) || !fits(brief,row,ext) || !row.source || !row.license || !row.source_url ||
          !/^[a-f0-9]{64}$/.test(row.sha256)) continue;
      try {
        found.push(await readReusable(row.id));
      } catch (error) {
        // A stale or damaged published file cannot qualify for a director's sheet.
        if (error.code === 'ENOENT' || error.code === 'ERR_ASSET_INTEGRITY') continue;
        throw error;
      }
      seenDigests.add(row.sha256);
      if (found.length === 6) return found;
    }
  }
  return found;
}

/** Called only for the candidate explicitly selected by the director. */
export async function approveArtwork(brief, candidate) {
  checkedBrief(brief);
  if (!candidate || !Buffer.isBuffer(candidate.bytes) || !candidate.bytes.length || !formats.has(candidate.ext)) {
    throw new TypeError('A complete SVG, PNG or WebP candidate is required');
  }
  const {bytes, ext, width, height} = candidate;
  if (![width,height].every(n => Number.isSafeInteger(n) && n > 0) || !fits(brief,candidate,ext)) {
    throw new Error('Selected artwork does not fit the requested kind or dimensions');
  }
  if (candidate.sha256 && createHash('sha256').update(bytes).digest('hex') !== candidate.sha256) {
    throw new Error('Selected artwork no longer matches its reviewed digest');
  }
  const actual = inspectCandidateFile(ext, bytes);
  if (width !== actual.width || height !== actual.height) throw new Error('Encoded dimensions differ from the reviewed candidate');
  const title = required(candidate.label, 'candidate label');
  const view = required(candidate.view, 'candidate view');
  const source = required(candidate.source, 'artwork source');
  const license = required(candidate.license, 'artwork licence');
  const source_url = webUrl(candidate.source_url || (license === 'Project artwork' ? projectSource : ''), 'artwork source URL');
  const tags = [...new Set([brief.query, ...(brief.queries ?? []), view, brief.action, ...(brief.mustShow ?? [])]
    .filter(t => typeof t === 'string' && t.trim()).map(t => t.trim()))];
  const row = {title, view, kind: candidate.kind, width, height, category: 'commissioned-art',
    family: 'Director-approved artwork', tags, source, license, source_url};
  for (const key of ['credit','credit_line','artist','changes','source_revision']) {
    if (candidate[key]) row[key] = required(candidate[key], key);
  }
  if (candidate.license_url) row.license_url = webUrl(candidate.license_url, 'artwork licence URL');
  return saveApprovedAsset(row, ext, bytes);
}
