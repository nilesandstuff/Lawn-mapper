/**
 * A walk's twin in and out of the scan site's R2 bucket, for workflow "S2. Yard AR splat" (core session). By the
 * Cloudflare API with the deploy's token, the same calls wrangler makes for `r2 object get/put`, but listed and
 * fetched many at a time.
 *
 *   node scan/tools/twin-r2.mjs get <walk> <dir>        every part of twins/<walk>/ into <dir>
 *   node scan/tools/twin-r2.mjs put <walk> <file>...    files to twins/<walk>/<their names>
 *   node scan/tools/twin-r2.mjs parts <walk> <dir> <name|pre*suf>...    only those parts; out of the walk's pack where it has one
 *   node scan/tools/twin-r2.mjs pack <walk> <dir>       the parts the phone sent that are in <dir>, as one file (PACKS, below)
 *
 * Prints counts and sizes only: a twin holds yard pictures and the repository is public.
 */
import { execFileSync } from 'node:child_process';
import { createHash, createHmac } from 'node:crypto';
import { appendFileSync, closeSync, existsSync, mkdirSync, openSync, readFileSync, readSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';

export const BUCKET = 'lawn-scan-twins';
export const API = 'https://api.cloudflare.com/client/v4';

export const walkOk = (w) => /^[0-9a-zA-Z_-]{1,40}$/.test(w || '');
const TYPES = { json: 'application/json', jpg: 'image/jpeg', splat: 'application/octet-stream', bin: 'application/octet-stream', png: 'image/png', npz: 'application/octet-stream' };

export async function account(token) {
  if (process.env.CLOUDFLARE_ACCOUNT_ID) return process.env.CLOUDFLARE_ACCOUNT_ID;
  // ASKED AGAIN WHEN THE SERVICE DOES NOT ANSWER (2026-12-08): a rebuild of four walks ran 3 h 20 min and lost
  // everything because this one question was refused (a rate limit, while two deploys ran) and nothing asked twice.
  for (let n = 0; ; n++) {
    let id = null;
    try {
      const j = await (await fetch(`${API}/accounts?per_page=5`, { headers: { Authorization: `Bearer ${token}` } })).json();
      id = j.result?.[0]?.id;
    } catch { /* asked again below */ }
    if (id) return (process.env.CLOUDFLARE_ACCOUNT_ID = id);
    if (n >= 6) throw new Error('no account for the token');
    await new Promise((r) => setTimeout(r, 20000 * (n + 1)));
  }
}

export async function list(base, token, prefix) {
  const out = [];
  let cursor = '';
  do {
    // the listing is asked again when the API refuses it or answers with nothing: two runs reading one large walk at
    // once met the rate limit, and the second died here on an empty answer (run 475, 2026-11-21)
    let j = null;
    for (let t = 0; t < 8 && !j; t++) {
      if (t) await new Promise((ok) => setTimeout(ok, Math.min(60000, 4000 * 2 ** (t - 1))));
      const r = await fetch(`${base}/objects?prefix=${encodeURIComponent(prefix)}&per_page=1000${cursor ? `&cursor=${encodeURIComponent(cursor)}` : ''}`, { headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
      j = r?.ok ? await r.json().catch(() => null) : null;
    }
    if (!j) throw new Error('the bucket would not list its parts (asked eight times)');
    if (!j.success) throw new Error(`the list failed: ${JSON.stringify(j.errors || '').slice(0, 200)}`);
    out.push(...(j.result || []));
    cursor = j.result_info?.is_truncated ? j.result_info.cursor : '';
  } while (cursor);
  return out;
}

async function pool(items, n, fn) {
  let i = 0;
  await Promise.all(Array.from({ length: n }, async () => { while (i < items.length) { const x = items[i++]; await fn(x); } }));
}

/** One object written to a bucket (the map's reference walk: scan/tools/reference-build.mjs). */
export async function writeObject(bucket, key, bytes, type = 'application/octet-stream', meta = null) {
  const token = process.env.CLOUDFLARE_API_TOKEN;
  if (!token) throw new Error('no CLOUDFLARE_API_TOKEN');
  const base = `${API}/accounts/${await account(token)}/r2/buckets/${bucket}`;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': type };
  if (meta) for (const [k, v] of Object.entries(meta)) headers[`cf-r2-custom-metadata-${k}`] = String(v);
  for (let t = 0; t < 4; t++) {
    const r = await fetch(`${base}/objects/${key.split('/').map(encodeURIComponent).join('/')}`, { method: 'PUT', headers, body: bytes }).catch(() => null);
    if (r?.ok) return true;
    await new Promise((ok) => setTimeout(ok, 2000 * 2 ** t));
  }
  throw new Error(`the object could not be written to ${bucket}`);
}

/** One object taken out of a bucket (gone already is fine). */
export async function deleteObject(bucket, key) {
  const token = process.env.CLOUDFLARE_API_TOKEN;
  if (!token) throw new Error('no CLOUDFLARE_API_TOKEN');
  const base = `${API}/accounts/${await account(token)}/r2/buckets/${bucket}`;
  const r = await fetch(`${base}/objects/${key.split('/').map(encodeURIComponent).join('/')}`, { method: 'DELETE', headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
  return !!(r && (r.ok || r.status === 404));
}

/* THE BUCKET'S OWN DOOR (2026-12-23). The Cloudflare API is for managing things and answers some four requests a second for the whole account; a bucket also speaks S3, made for reading
   objects, and the same token opens it (Cloudflare's own docs, "R2: authentication": the key is the token's id, the secret the SHA-256 of the token). Only for READING, and only
   while it answers: the first refusal closes it for this run and everything goes by the API as before. NO_S3=1 leaves it out. */
let s3 = null, s3Shut = !!process.env.NO_S3;
const s3Is = async (token) => {
  if (s3Shut) return null; if (s3) return s3;
  s3 = (async () => {
    const acct = await account(token), h = { headers: { Authorization: `Bearer ${token}` } };
    for (const u of [`${API}/user/tokens/verify`, `${API}/accounts/${acct}/tokens/verify`]) { const j = await fetch(u, h).then((r) => r.json()).catch(() => null); if (j?.success && j.result?.id) return { id: j.result.id, secret: createHash('sha256').update(token).digest('hex'), host: `${acct}.r2.cloudflarestorage.com` }; }
    return null;
  })().catch(() => null).then((v) => { if (!v) s3Shut = true; return v; });
  return s3;
};
/** An S3 GET signed (AWS signature version 4, as R2 asks it). Exported for its test. */
export function signed(s, bucket, key, now = new Date()) {
  const hm = (k, d) => createHmac('sha256', k).update(d).digest(), t = now.toISOString().replace(/[-:]|\.\d{3}/g, ''), day = t.slice(0, 8), scope = `${day}/auto/s3/aws4_request`, enc = (x) => encodeURIComponent(x).replace(/[!'()*]/g, (c) => `%${c.charCodeAt(0).toString(16).toUpperCase()}`);
  const path = `/${enc(bucket)}/${key.split('/').map(enc).join('/')}`, names = 'host;x-amz-content-sha256;x-amz-date', ask = ['GET', path, '', `host:${s.host}`, 'x-amz-content-sha256:UNSIGNED-PAYLOAD', `x-amz-date:${t}`, '', names, 'UNSIGNED-PAYLOAD'].join('\n');
  const sig = createHmac('sha256', ['auto', 's3', 'aws4_request'].reduce(hm, hm(`AWS4${s.secret}`, day))).update(['AWS4-HMAC-SHA256', t, scope, createHash('sha256').update(ask).digest('hex')].join('\n')).digest('hex');
  return { url: `https://${s.host}${path}`, headers: { 'x-amz-content-sha256': 'UNSIGNED-PAYLOAD', 'x-amz-date': t, Authorization: `AWS4-HMAC-SHA256 Credential=${s.id}/${scope}, SignedHeaders=${names}, Signature=${sig}` } };
}
/** By that door: the bytes, null when the object is not there, undefined when the door is shut or does not answer (then the API is asked) */
async function byS3(token, bucket, key) {
  const s = await s3Is(token); if (!s) return undefined;
  for (let t = 0; t < 3; t++) {
    if (t) await new Promise((ok) => setTimeout(ok, 500 * 4 ** t));
    const q = signed(s, bucket, key), r = await fetch(q.url, { headers: q.headers }).catch(() => null);
    if (r?.status === 404) { const why = await r.text().catch(() => ''); return /NoSuchKey/.test(why) ? null : undefined; }
    if (r?.ok) { const b = await r.arrayBuffer().catch(() => null); if (b && (!r.headers.get('content-length') || b.byteLength === Number(r.headers.get('content-length')))) return Buffer.from(b); }
    if (r && (r.status === 401 || r.status === 403)) { s3Shut = true; return undefined; }
  }
  return undefined;
}
export const s3Open = async () => !!(await s3Is(process.env.CLOUDFLARE_API_TOKEN)) && !s3Shut;

/** One object's bytes from a bucket (the main site's models among them), or null when it is not there. */
export const CORPUS_BUCKET = 'lawn-mapper-corpus';
export async function readObject(bucket, key) {
  const token = process.env.CLOUDFLARE_API_TOKEN;
  if (!token) throw new Error('no CLOUDFLARE_API_TOKEN');
  const quick = await byS3(token, bucket, key); if (quick !== undefined) return quick;
  const base = `${API}/accounts/${await account(token)}/r2/buckets/${bucket}`;
  // (2026-12-23: it asked three times with no wait between, so one spell of the store's rate limit, 429, failed two bench runs at once)
  let last = 'no answer';
  for (let t = 0; t < 6; t++) {
    if (t) await new Promise((ok) => setTimeout(ok, (last === 429 ? Math.min(60000, 8000 * 2 ** (t - 1)) : Math.min(30000, 1000 * 2 ** t)) * (0.75 + Math.random() / 2)));
    const r = await fetch(`${base}/objects/${key.split('/').map(encodeURIComponent).join('/')}`, { headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
    if (r?.status === 404) return null;
    last = r?.status || 'no answer';
    if (r?.ok) { const b = await r.arrayBuffer().catch(() => null); if (b) return Buffer.from(b); last = 'cut short'; }
  }
  throw new Error(`the object could not be read from ${bucket} (${last}, asked six times)`);
}

/* A WALK'S PACK (2026-12-23). A walk is 3,000 to 5,000 small parts, a map's update reads those of every walk of the map, and the Cloudflare API answers about four requests a
   second: 2 h 20 min of the 2 h 37 min of the second lot's update went on asking. What the phone sent never changes once it is sent, so the first reading of a walk leaves it
   packed in the bucket as well (packs/<walk>.tar.pNN, pieces of 90 MB, and packs/<walk>.json: each part's name and size), and every later one asks a listing and a few pieces.
   NEVER TAKEN ON TRUST: a part comes out of the pack only when the listing gives it the very size the pack has and it was not written since; any other is read by itself. What the
   tools or the owner write beside a walk (live.json, onref.json, labels, names) is never packed. The site takes the pack away with its walk (scan/src/twin.js DELETE). */
export const PACKABLE = /^((cloud|labels|track|keys|feet|pts|near|weak|weaklabels)-\d+\.(bin|json)|key-\d+\.(jpg|sem|rdepth|sdepth|depth))$/;
const PIECE = 90e6, packTar = (walk) => join(process.env.RUNNER_TEMP || tmpdir(), `pack-${walk}.tar`);
const packOf = async (walk) => { const b = await readObject(BUCKET, `packs/${walk}.json`).catch(() => null); try { const j = JSON.parse(b.toString()); return j.v === 1 && j.files && j.pieces > 0 ? j : null; } catch { return null; } };
/** Of the parts wanted ([{ n, size, at }] as listed), those the walk's pack holds as they are, put into dir. -> a Set of their names */
export async function fromPack(walk, dir, want) {
  const got = new Set(), some = want.filter((o) => PACKABLE.test(o.n) && o.size > 0); if (some.length < 40) return got;
  const pk = await packOf(walk); if (!pk) return got;
  const take = some.filter((o) => pk.files[o.n] === o.size && Date.parse(o.at) <= Date.parse(pk.at)); if (take.length < 40) return got;
  const f = packTar(walk);
  if (!existsSync(f) || statSync(f).size !== pk.bytes) {
    rmSync(`${f}.part`, { force: true });
    for (let i = 0; i < pk.pieces; i++) { const b = await readObject(BUCKET, `packs/${walk}.tar.p${String(i).padStart(2, '0')}`).catch(() => null); if (!b) return got; appendFileSync(`${f}.part`, b); }
    if (statSync(`${f}.part`).size !== pk.bytes) { rmSync(`${f}.part`, { force: true }); return got; }
    renameSync(`${f}.part`, f);
  }
  const names = join(process.env.RUNNER_TEMP || tmpdir(), `pack-${walk}-${process.pid}.txt`); writeFileSync(names, take.map((o) => o.n).join('\n') + '\n');
  try { execFileSync('tar', ['-xf', f, '-C', dir, '-T', names], { stdio: 'pipe' }); } catch { /* what came out is asked below */ }
  rmSync(names, { force: true });
  for (const o of take) if (existsSync(join(dir, o.n)) && statSync(join(dir, o.n)).size === o.size) got.add(o.n);
  return got;
}
/** The packable parts of a walk that lie in dir as the bucket has them, packed; nothing when the pack there already holds as many. -> { files, bytes } or null */
export async function packWalk(base, token, walk, dir) {
  const all = (await list(base, token, `twins/${walk}/`)).map((o) => ({ n: basename(o.key), size: o.size, at: o.last_modified })).filter((o) => PACKABLE.test(o.n));
  const have = all.filter((o) => existsSync(join(dir, o.n)) && statSync(join(dir, o.n)).size === o.size), was = await packOf(walk);
  if (have.length < 100 || (was && all.filter((o) => was.files[o.n] === o.size).length >= have.length)) return null;
  const at = new Date().toISOString(), f = join(process.env.RUNNER_TEMP || tmpdir(), `packing-${walk}.tar`), names = `${f}.txt`; writeFileSync(names, have.map((o) => o.n).sort().join('\n') + '\n');
  execFileSync('tar', ['-cf', f, '-C', dir, '-T', names], { stdio: 'pipe' }); rmSync(names, { force: true });
  const bytes = statSync(f).size, pieces = Math.ceil(bytes / PIECE), fd = openSync(f, 'r');
  try { for (let i = 0; i < pieces; i++) { const b = Buffer.alloc(Math.min(PIECE, bytes - i * PIECE)); readSync(fd, b, 0, b.length, i * PIECE); await writeObject(BUCKET, `packs/${walk}.tar.p${String(i).padStart(2, '0')}`, b, 'application/x-tar'); } } finally { closeSync(fd); }
  await writeObject(BUCKET, `packs/${walk}.json`, Buffer.from(JSON.stringify({ v: 1, at, bytes, pieces, files: Object.fromEntries(have.map((o) => [o.n, o.size])) })), 'application/json');
  renameSync(f, packTar(walk)); return { files: have.length, of: all.length, bytes };
}

async function main() {
  let [cmd, walk, ...rest] = process.argv.slice(2);
  // (docs/TWIN-TUNING.md 6.92 (4) 5: where the video's own solve put a walk is a bench print, and is never kept with the walk)
  if (cmd === 'put' && rest.some((f) => /onref[^/]*\.json$/.test(f) && existsSync(f) && readFileSync(f, 'utf8').includes('"video-placed"'))) throw new Error('placed by its own video, a bench print: REFUSED, never kept with a walk');
  const token = process.env.CLOUDFLARE_API_TOKEN;
  if (!token) throw new Error('no CLOUDFLARE_API_TOKEN');
  const base = `${API}/accounts/${await account(token)}/r2/buckets/${BUCKET}`;
  // "refs": which maps have a reference walk kept (the owner, 2026-11-15: "Have any walks been saved as references???").
  // Dates and sizes only: a map's id is a place, and this is printed in a public log.
  if (cmd === 'refs') {
    const all = await list(base, token, 'refs/');
    const now = all.filter((o) => !o.key.startsWith('refs/backup/')), old = all.filter((o) => o.key.startsWith('refs/backup/'));
    console.log(`\nReference walks kept: ${now.length} map${now.length === 1 ? '' : 's'} have one (${old.length} replaced earlier ones kept as backups).`);
    now.sort((a, b) => new Date(b.last_modified) - new Date(a.last_modified)).forEach((o, i) => console.log(`  map ${i + 1}: saved ${new Date(o.last_modified).toISOString()}, ${(o.size / 1e6).toFixed(1)} MB`));
    return;
  }
  // "thermal-index": every walk with a thermal placement filed under its map (2026-11-16: the site's old map rule
  // refused the owner's home map's id, so its walk was converted but never filed and the water site saw none). The
  // key holds the id encoded (scan/src/thermal.js mapKey). Counts only: a map's id is a place, and this log is public.
  // THE WALKS THE OWNER HAS NAMED (2026-11-28): every walk with seg-names.json, when it was last saved and how many names
  // it holds. Walk ids, times and counts only: a walk's own title can be a place, and this log is public.
  if (cmd === 'named') {
    // and since 2026-11-28 every walk with the owner's corrections of the labeller (fix.json, scan/public/label.html)
    const rows = (await list(base, token, 'twins/')).filter((o) => /^twins\/\d{13}\/(seg-names|fix)\.json$/.test(o.key));
    rows.sort((x, y) => new Date(y.last_modified) - new Date(x.last_modified));
    console.log(`\nNAMED WALKS: ${rows.length}.`);
    for (const o of rows) {
      const w = o.key.split('/')[1];
      let n = '?';
      const fix = o.key.endsWith('/fix.json');
      try {
        const j = JSON.parse(Buffer.from(await readObject(BUCKET, o.key)).toString('utf8'));
        n = fix ? (() => { const ph = Object.values(j.photos || {}); return `${ph.filter((x) => x.done).length} photos corrected and done, ${ph.length} touched, ${ph.reduce((a, x) => a + (x.drawn || 0), 0).toLocaleString()} cells drawn`; })()
          : `${Object.values(j.names || {}).filter(Boolean).length} things, ${Object.values(j.shapes || {}).filter(Boolean).length} single shapes`;
      } catch { /* the count only */ }
      console.log(`  walk ${w} (begun ${new Date(Number(w)).toISOString().slice(0, 16)} UTC): ${fix ? 'corrections' : 'names'} saved ${new Date(o.last_modified).toISOString().slice(0, 16)} UTC; ${n}.`);
    }
    return;
  }
  // HOW MUCH THE BUCKET HOLDS, WALK BY WALK (2026-11-20; the owner: the full recordings are "probably over 5 GB... and
  // we've never actually used them"). Sizes and counts only.
  if (cmd === 'sizes') {
    const by = new Map();
    let other = 0;
    for (const o of await list(base, token, '')) {
      const m = /^twins\/([^/]+)\/(.+)$/.exec(o.key);
      if (!m) { other += o.size || 0; continue; }
      const w = by.get(m[1]) || { all: 0, rec: 0, pics: 0, thermal: 0, n: 0 };
      w.all += o.size || 0; w.n++;
      if (/^recording\./.test(m[2])) w.rec += o.size || 0;
      else if (/^key-\d+\.jpg$/.test(m[2])) w.pics++;
      else if (/^thermal/.test(m[2])) w.thermal += o.size || 0;
      by.set(m[1], w);
    }
    const mb = (b) => (b / 1e6).toFixed(0), rows = [...by.entries()].sort((a, b) => (a[0] < b[0] ? 1 : -1));
    const tot = rows.reduce((a, [, w]) => a + w.all, 0), rec = rows.reduce((a, [, w]) => a + w.rec, 0);
    console.log(`\nTHE TWIN BUCKET: ${rows.length} walks, ${(tot / 1e9).toFixed(2)} GB; of that the full recordings ${(rec / 1e9).toFixed(2)} GB in ${rows.filter(([, w]) => w.rec).length} walks; everything outside the walks ${mb(other)} MB.`);
    for (const [id, w] of rows) console.log(`  ${/^\d{13}$/.test(id) ? new Date(Number(id)).toISOString().slice(0, 16) : 'undated'}  walk ${id}: ${mb(w.all)} MB (${w.n} parts, ${w.pics} photos)${w.rec ? `, recording ${mb(w.rec)} MB` : ''}${w.thermal ? `, thermal ${mb(w.thermal)} MB` : ''}`);
    return;
  }
  // THE OLD FULL RECORDINGS DELETED (the owner, 2026-11-20: "Yes delete the old full recordings"; 4 GB in 17 walks, never
  // opened, all made with Geospatial Depth on). Only twins/<walk>/recording.*, only walks begun before BEFORE (a date),
  // listed before anything goes, and nothing goes if the list is longer than MOST. Sizes and dates only.
  if (cmd === 'prune-recordings') {
    const before = Date.parse(process.env.BEFORE || ''), most = Number(process.env.MOST || 0);
    if (!Number.isFinite(before) || !most) throw new Error('BEFORE (a date) and MOST (how many at most) are needed');
    const all = (await list(base, token, 'twins/')).filter((o) => /^twins\/\d{13}\/recording\.[a-z0-9]+$/.test(o.key));
    const go = all.filter((o) => Number(o.key.split('/')[1]) < before), stay = all.filter((o) => !go.includes(o));
    const gb = (a) => (a.reduce((x, o) => x + (o.size || 0), 0) / 1e9).toFixed(2);
    console.log(`\nFull recordings: ${all.length} kept in the bucket (${gb(all)} GB). Begun before ${new Date(before).toISOString().slice(0, 10)}: ${go.length} (${gb(go)} GB); from then on: ${stay.length} (${gb(stay)} GB), which stay.`);
    for (const o of go) console.log(`  to go: ${new Date(Number(o.key.split('/')[1])).toISOString().slice(0, 16)}  ${((o.size || 0) / 1e6).toFixed(0)} MB`);
    for (const o of stay) console.log(`  stays: ${new Date(Number(o.key.split('/')[1])).toISOString().slice(0, 16)}  ${((o.size || 0) / 1e6).toFixed(0)} MB`);
    if (go.length > most) { console.log(`That is more than the ${most} expected: NOTHING deleted.`); process.exit(1); }
    if (process.env.CONFIRM !== 'delete') { console.log('Listed only (no CONFIRM=delete): nothing deleted.'); return; }
    let done = 0, failed = 0;
    for (const o of go) {
      const r = await fetch(`${base}/objects/${o.key.split('/').map(encodeURIComponent).join('/')}`, { method: 'DELETE', headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
      if (r?.ok) done++; else { failed++; console.log(`  NOT deleted (${r?.status || 'no answer'}): the recording of ${new Date(Number(o.key.split('/')[1])).toISOString().slice(0, 16)}`); }
    }
    const left = (await list(base, token, 'twins/')).filter((o) => /^twins\/\d{13}\/recording\.[a-z0-9]+$/.test(o.key));
    console.log(`Deleted ${done} recordings${failed ? `, ${failed} could NOT be deleted` : ''}. Full recordings now in the bucket: ${left.length} (${gb(left)} GB).`);
    if (failed) process.exitCode = 1;
    return;
  }
  if (cmd === 'thermal-index') {
    const placed = (await list(base, token, 'twins/')).filter((o) => /^twins\/[^/]+\/thermal-placement\.json$/.test(o.key));
    const have = new Set((await list(base, token, 'thermal-index/')).map((o) => o.key));
    let filed = 0, already = 0, bad = 0;
    for (const o of placed) {
      const w = o.key.split('/')[1];
      let p = null; try { p = JSON.parse(Buffer.from(await readObject(BUCKET, o.key)).toString('utf8')); } catch { p = null; }
      const map = p?.map;
      if (typeof map !== 'string' || !/^[^\x00-\x1f\x7f/]{1,256}$/.test(map) || !walkOk(w)) { bad++; continue; }
      const key = `thermal-index/${encodeURIComponent(map)}/${w}`;
      if (have.has(key)) { already++; continue; }
      const origin = Array.isArray(p.origin) && p.origin.length === 2 && p.origin.every(Number.isFinite) ? p.origin : null;
      await writeObject(BUCKET, key, Buffer.from(JSON.stringify({ walk: w, map, origin, at: Date.now() })), 'application/json');
      filed++;
    }
    console.log(`\nThermal walks filed under their maps: ${placed.length} walks with a placement; ${filed} filed now, ${already} already filed, ${bad} unreadable.`);
    return;
  }
  // "latest": the walk whose twin was written to last (so nobody copies an id off a phone)
  if (walk === 'latest') {
    const all = await list(base, token, 'twins/');
    const newest = all.filter((o) => /\/live\.json$/.test(o.key)).sort((a, b) => new Date(b.last_modified) - new Date(a.last_modified))[0];
    if (!newest) throw new Error('no twins yet');
    walk = newest.key.split('/')[1];
    console.log(`The latest walk: ${walk}`);
  }
  if (!walkOk(walk)) throw new Error('which walk? (the number on its twin page)');
  // the later steps of workflow S2 use the walk as found here
  // "big <walk> <dir> <name>": one large part (a recording, over a gigabyte) written to disk as it arrives, never held whole
  if (cmd === 'big') {
    if (!walkOk(walk)) throw new Error('which walk?');
    const [dir, n] = rest;
    mkdirSync(dir, { recursive: true });
    const { createWriteStream, statSync } = await import('node:fs');
    const { pipeline } = await import('node:stream/promises');
    const { Readable } = await import('node:stream');
    for (let t = 0; t < 4; t++) {
      if (t) await new Promise((ok) => setTimeout(ok, 5000 * 2 ** t));
      const r = await fetch(`${base}/objects/twins/${encodeURIComponent(walk)}/${encodeURIComponent(n)}`, { headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
      if (r?.status === 404) throw new Error('that part is not beside the walk');
      if (!r?.ok || !r.body) continue;
      const ok = await pipeline(Readable.fromWeb(r.body), createWriteStream(join(dir, n))).then(() => true, () => false);
      const want = Number(r.headers.get('content-length')) || 0, got = statSync(join(dir, n)).size;
      if (ok && (!want || want === got)) { console.log(`Read: ${(got / 1e6).toFixed(0)} MB.`); return; }
    }
    throw new Error('the part could not be read whole');
  }
  // "putbig <walk> <file>": one file too large for the API's own write (300 MB), sent in pieces by the bucket's S3 door with the runner's aws; its size asked again after
  if (cmd === 'putbig') {
    const s = await s3Is(token), f = rest[0], n = basename(f), size = statSync(f).size; if (!s) throw new Error('the bucket\'s own door did not open');
    if (!/^recording-slim\.mp4$/.test(n)) throw new Error('only a recording\'s lighter copy is written this way');
    const env = { ...process.env, AWS_ACCESS_KEY_ID: s.id, AWS_SECRET_ACCESS_KEY: s.secret, AWS_DEFAULT_REGION: 'auto', AWS_REQUEST_CHECKSUM_CALCULATION: 'when_required', AWS_RESPONSE_CHECKSUM_VALIDATION: 'when_required' };
    try { execFileSync('aws', ['s3', 'cp', f, `s3://${BUCKET}/twins/${walk}/${n}`, '--endpoint-url', `https://${s.host}`, '--only-show-errors', '--content-type', 'video/mp4'], { env, stdio: 'pipe' }); } catch (e) { throw new Error(`not sent: ${String(e.stderr || '').replace(/https?:\/\/\S+/g, '<link>').replaceAll(s.id, '#').slice(0, 300)}`); }
    const o = (await list(base, token, `twins/${walk}/${n}`))[0]; if (o?.size !== size) throw new Error(`the bucket holds ${o?.size ?? 'nothing'} of ${size} bytes`);
    console.log(`${n}: kept (${(size / 1e6).toFixed(0)} MB)`); return;
  }
  // "parts <walk> <dir> <name>...": only the named parts of a twin (a study that needs two files does not read 4,000)
  if (cmd === 'pack') {
    const r = await packWalk(base, token, walk, rest[0]); console.log(r ? `Walk ${walk} packed: ${r.files.toLocaleString('en-US')} of its ${r.of.toLocaleString('en-US')} parts in one file, ${(r.bytes / 1e6).toFixed(0)} MB.` : `Walk ${walk}: its pack stands (or too few of its parts are here to make one).`); return;
  }
  if (cmd === 'parts') {
    if (!walkOk(walk)) throw new Error('which walk?');
    const [dir, ...names] = rest;
    mkdirSync(dir, { recursive: true });
    let got = 0, bytes = 0, refused = 0;
    // a name ending in * is every part beginning so ("cloud-*": the walk's own points), found by listing
    let all = []; const listed = new Map(), of = (o) => { const n = basename(o.key); listed.set(n, { n, size: o.size, at: o.last_modified }); return n; }; let keys = null;      // (the pictures' parts are listed once, whatever is asked of them)
    for (const n of names) {
      if (n.endsWith('*')) all.push(...(await list(base, token, `twins/${walk}/${n.slice(0, -1)}`)).map(of));
      // "key-*.sem": every part beginning and ending so (the pictures' label grids without the pictures)
      else if (n.includes('*')) { const [pre, suf] = n.split('*'), l = pre === 'key-' ? (keys ??= (await list(base, token, `twins/${walk}/${pre}`)).map(of)) : (await list(base, token, `twins/${walk}/${pre}`)).map(of); all.push(...l.filter((x) => x.endsWith(suf))); }
      else all.push(n);
    }
    const wanted = all.length, packed = process.env.NO_PACK ? new Set() : await fromPack(walk, dir, all.map((n) => listed.get(n)).filter(Boolean)); for (const n of packed) { got++; bytes += listed.get(n).size; }
    all = all.filter((n) => !packed.has(n));
    let i = 0;
    await Promise.all(Array.from({ length: await s3Open() ? 24 : 4 }, async () => {
      while (i < all.length) {
        const n = all[i++];
        let b = null;
        for (let t = 0; t < 5 && !b; t++) { if (t) await new Promise((ok) => setTimeout(ok, 3000 * 2 ** t)); b = await readObject(BUCKET, `twins/${walk}/${n}`).catch(() => undefined); if (b === null) break; }
        if (b) { writeFileSync(join(dir, n), b); got++; bytes += b.length; } else if (b === undefined) refused++;
      }
    }));
    // (said in the folder too: what is made from part of a walk is not to be kept as if from all of it, lay-walks.sh)
    if (refused) writeFileSync(join(dir, 'refused.txt'), `${refused}\n`);
    console.log(`Twin parts read: ${got} of ${wanted}, ${(bytes / 1e6).toFixed(1)} MB${packed.size ? ` (${packed.size} out of its pack)` : ''}${refused ? `; ${refused} REFUSED by the store` : ''}.`);
    if (!got) throw new Error('none of the parts asked for is there');
    return;
  }
  if (cmd === 'get' && process.env.GITHUB_ENV) (await import('node:fs')).appendFileSync(process.env.GITHUB_ENV, `WALK=${walk}\n`);
  if (cmd === 'get') {
    const dir = rest[0] || 'twin';
    mkdirSync(dir, { recursive: true });
    const objs = (await list(base, token, `twins/${walk}/`)).filter((o) => !/\/splat[.-]/.test(o.key) && !(!process.env.WITH_SEGMENTS && /\/segments-/.test(o.key)) && !/\/study-/.test(o.key) && !/\/seg-\d+\.png$/.test(o.key) && !/\/segments-[a-z-]+\.(png|jpg)$/.test(o.key) && !/\/recording(-slim)?\.mp4$/.test(o.key) && !(process.env.NO_PICTURES && /\/key-\d+\.jpg$/.test(o.key)));
    let bytes = 0, failed = 0;
    const why = {};
    // backs off on a refusal: four place runs at once (8 requests each, retried at once) lost 218 of 566 parts to
    // the API's rate limit on 2026-11-08
    // a walk of 2,500 parts met the API's rate limit even so (21 parts refused seven times each, 2026-11-21, and the
    // 3D view was then made from a walk with a part missing): fewer at once, more tries, a longer wait on a 429
    let wait429 = 0;
    const packed = process.env.NO_PACK ? new Set() : await fromPack(walk, dir, objs.map((o) => ({ n: basename(o.key), size: o.size, at: o.last_modified })));
    await pool(objs, await s3Open() ? 24 : 4, async (o) => {
      if (packed.has(basename(o.key))) { bytes += o.size; return; }
      const q = await byS3(token, BUCKET, o.key); if (q) { writeFileSync(join(dir, basename(o.key)), q); bytes += q.length; return; }
      let last = 'no answer';
      for (let t = 0; t < 12; t++) {
        if (t) await new Promise((ok) => setTimeout(ok, (last === '429' ? Math.min(90000, 5000 * 2 ** Math.min(t - 1, 4)) : Math.min(30000, 1000 * 2 ** (t - 1))) * (0.75 + Math.random() / 2)));
        if (last === '429') wait429++;
        const r = await fetch(`${base}/objects/${o.key.split('/').map(encodeURIComponent).join('/')}`, { headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
        const b = r?.ok ? await r.arrayBuffer().then((x) => Buffer.from(x), () => null) : null;
        if (b) { writeFileSync(join(dir, basename(o.key)), b); bytes += b.length; return; }
        last = r ? (r.ok ? 'cut off' : String(r.status)) : 'no answer';
        if (r?.status === 404) break;
      }
      failed++; why[last] = (why[last] || 0) + 1;
    });
    const pics = objs.filter((o) => /\/key-\d+\.jpg$/.test(o.key)).length;
    console.log(`Twin read: ${objs.length - failed} parts, ${(bytes / 1e6).toFixed(1)} MB, ${pics} pictures${failed ? `, ${failed} could not be read (${Object.entries(why).map(([k, n]) => `${n} x ${k}`).join(', ')})` : ''}.`);
    if (!existsSync(join(dir, 'meta.json')) && objs.some((o) => /\/meta\.json$/.test(o.key))) { console.log('The twin\'s meta.json could not be read: run it again.'); process.exit(1); }
    if (!objs.length) { console.log('No twin under that walk.'); process.exit(1); }
    // STRICT: a step that MAKES something from the whole walk (the 3D view's files, the classes) must not run on a
    // walk with parts missing
    if (process.env.STRICT && failed) { console.log(`STRICT: ${failed} parts could not be read: nothing is made from a walk with parts missing. Run it again.`); process.exit(1); }
  } else if (cmd === 'put') {
    for (const f of rest) {
      if (!existsSync(f)) continue; // a pattern that matched nothing (twin/study-*)
      const name = basename(f), body = readFileSync(f);
      // tried again on a refusal: one 5xx among 267 parts failed two naming runs on 2026-11-19
      let r = null;
      for (let t = 0; t < 5 && !r?.ok; t++) {
        if (t) await new Promise((ok) => setTimeout(ok, 1500 * 2 ** (t - 1)));
        r = await fetch(`${base}/objects/twins/${encodeURIComponent(walk)}/${encodeURIComponent(name)}`, { method: 'PUT', headers: { Authorization: `Bearer ${token}`, 'Content-Type': TYPES[name.split('.').pop()] || 'application/octet-stream' }, body }).catch(() => null);
      }
      console.log(`${name}: ${r?.ok ? `kept (${(body.length / 1e6).toFixed(1)} MB)` : `NOT kept (${r?.status || 'no answer'})`}`);
      if (!r?.ok) process.exitCode = 1;
    }
    // the site keeps its listing of the walks (src/twin.js INDEX): taken away, so what was just put is listed
    await deleteObject(BUCKET, 'index/twins.json').catch(() => {});
  } else throw new Error('get or put');
}

if (process.argv[1] && process.argv[1].endsWith('twin-r2.mjs')) main().catch((e) => { console.log(`Twin: ${e.message}`); process.exit(1); });
