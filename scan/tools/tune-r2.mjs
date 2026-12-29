/**
 * WHAT THE TUNING BY THE TWIN KEEPS BETWEEN RUNS (core session, 2026-12-23; docs/TWIN-TUNING.md): private files under
 * study/twin-tune/ in the twin bucket (the raw walks packed, the photos' cameras, the clean twin). Not study-r2.mjs,
 * whose put empties its folder first.
 *
 *   node scan/tools/tune-r2.mjs put <file>...              files to study/twin-tune/<their names>
 *   node scan/tools/tune-r2.mjs get <dir> <name|prefix*>...  those files into <dir> (an error when a plain name is not there)
 *   node scan/tools/tune-r2.mjs list                       names, sizes and days
 *
 * A file over 90 MB is kept in pieces (<name>.p00, .p01...; Cloudflare's own door takes no more at once) and joined again
 * when it is read by its plain name or by a prefix that matches it.
 *
 * Counts, sizes and the files' own names only are printed.
 */
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { API, BUCKET, account, deleteObject, list, readObject, writeObject } from './twin-r2.mjs';

const PRE = 'study/twin-tune/', PIECE = 90e6, piece = (n) => n.replace(/\.p\d\d$/, '');
const [cmd, ...rest] = process.argv.slice(2);
// (a graph named vp.. holds walks their own video placed, docs/TWIN-TUNING.md 6.92 (4) 5: for a run named vp.. of the roof edges and for nothing else; tune-measure.sh says VP_BENCH=yes there alone)
if (cmd === 'get' && process.env.VP_BENCH !== 'yes' && rest.slice(1).some((n) => n.startsWith('graph-vp'))) { console.log('that graph holds walks their own video placed, a bench print: REFUSED here'); process.exit(1); }
if (cmd === 'put') {
  let bytes = 0;
  const was = await list(`${API}/accounts/${await account(process.env.CLOUDFLARE_API_TOKEN)}/r2/buckets/${BUCKET}`, process.env.CLOUDFLARE_API_TOKEN, PRE);
  for (const f of rest) {
    if (!/^[a-z0-9][a-z0-9._-]{0,80}$/.test(basename(f))) throw new Error('a name of small letters, figures, . _ -');
    let b = readFileSync(f);
    // (6.92 (4) 5: what a run named vp.. of the roof edges keeps says inside what it is. Put in as text: Python's files may hold NaN)
    if (process.env.VP_BENCH === 'yes' && /\.json$/.test(f) && /^\s*\{\s*"/.test(b.subarray(0, 40).toString())) b = Buffer.concat([Buffer.from(`{"placed_by":"video-placed","bench":"A BENCH PRINT (docs/TWIN-TUNING.md 6.92 (4) 5): never for a map, a home, a record or the reference",`), b.subarray(b.indexOf('{') + 1)]);
    if (b.length <= PIECE) await writeObject(BUCKET, PRE + basename(f), b);
    else for (let i = 0; i * PIECE < b.length; i++) await writeObject(BUCKET, `${PRE}${basename(f)}.p${String(i).padStart(2, '0')}`, b.subarray(i * PIECE, (i + 1) * PIECE));
    if (b.length > PIECE) console.log(`  kept in ${Math.ceil(b.length / PIECE)} pieces.`);
    // what an earlier keeping of the same name left that this one did not write over (more pieces, or the whole)
    const n = basename(f), mine = b.length <= PIECE ? new Set([n]) : new Set(Array.from({ length: Math.ceil(b.length / PIECE) }, (_, i) => `${n}.p${String(i).padStart(2, '0')}`));
    for (const o of was) { const x = o.key.slice(PRE.length); if (piece(x) === n && !mine.has(x)) await deleteObject(BUCKET, o.key); }
    bytes += b.length;
  }
  console.log(`Tuning files kept: ${rest.length}, ${(bytes / 1e6).toFixed(1)} MB.`);
} else if (cmd === 'get' || cmd === 'list') {
  const token = process.env.CLOUDFLARE_API_TOKEN;
  const base = `${API}/accounts/${await account(token)}/r2/buckets/${BUCKET}`;
  const have = (await list(base, token, PRE)).map((o) => ({ name: o.key.slice(PRE.length), size: o.size, at: o.last_modified }));
  if (cmd === 'list') { for (const o of have) console.log(`  ${o.name}: ${(o.size / 1e6).toFixed(1)} MB, ${new Date(o.at).toISOString().slice(0, 16)}`); console.log(`${have.length} files.`); }
  else {
    const [dir, ...names] = rest;
    mkdirSync(dir, { recursive: true });
    const want = [];
    for (const n of names) {
      const got = n.endsWith('*') ? have.filter((o) => o.name.startsWith(n.slice(0, -1))) : have.filter((o) => o.name === n || (piece(o.name) === n && !have.some((q) => q.name === n)));
      if (!got.length && !n.endsWith('*')) { console.log(`not kept yet: ${n}`); process.exit(1); }
      want.push(...got.map((o) => o.name));
    }
    let bytes = 0, i = 0;
    await Promise.all(Array.from({ length: 3 }, async () => {
      while (i < want.length) { const n = want[i++]; let b = null; for (let t = 0; t < 5 && !b; t++) { if (t) await new Promise((ok) => setTimeout(ok, 3000 * 2 ** t)); b = await readObject(BUCKET, PRE + n).catch(() => null); } if (!b) throw new Error(`could not be read: ${n}`); writeFileSync(join(dir, n), b); bytes += b.length; }
    }));
    for (const n of new Set(want.filter((x) => piece(x) !== x).map(piece))) {
      const parts = want.filter((x) => piece(x) === n && x !== n).sort();
      writeFileSync(join(dir, n), Buffer.concat(parts.map((x) => readFileSync(join(dir, x))))); parts.forEach((x) => rmSync(join(dir, x)));
    }
    console.log(`Tuning files read: ${want.length}, ${(bytes / 1e6).toFixed(1)} MB.`);
  }
} else if (cmd === 'drop') {   // (only the drawn photos of eave_show.py, once they were looked at: nothing else can be taken away here)
  for (const n of rest) { if (!/^eave-show-[a-z0-9]{1,20}\.tar$/.test(n)) throw new Error('only eave-show-<run>.tar'); await deleteObject(BUCKET, PRE + n); }
  console.log(`Drawn photos taken away: ${rest.length}.`);
} else { console.log('tune-r2: put|get|list|drop'); process.exit(1); }
