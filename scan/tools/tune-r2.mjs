/**
 * WHAT THE TUNING BY THE TWIN KEEPS BETWEEN RUNS (core session, 2026-12-23; docs/TWIN-TUNING.md): private files under
 * study/twin-tune/ in the twin bucket (the raw walks packed, the photos' cameras, the clean twin). Not study-r2.mjs,
 * whose put empties its folder first.
 *
 *   node scan/tools/tune-r2.mjs put <file>...              files to study/twin-tune/<their names>
 *   node scan/tools/tune-r2.mjs get <dir> <name|prefix*>...  those files into <dir> (an error when a plain name is not there)
 *   node scan/tools/tune-r2.mjs list                       names, sizes and days
 *
 * Counts, sizes and the files' own names only are printed.
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { API, BUCKET, account, list, readObject, writeObject } from './twin-r2.mjs';

const PRE = 'study/twin-tune/';
const [cmd, ...rest] = process.argv.slice(2);
if (cmd === 'put') {
  let bytes = 0;
  for (const f of rest) {
    if (!/^[a-z0-9][a-z0-9._-]{0,80}$/.test(basename(f))) throw new Error('a name of small letters, figures, . _ -');
    const b = readFileSync(f);
    await writeObject(BUCKET, PRE + basename(f), b);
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
      const got = n.endsWith('*') ? have.filter((o) => o.name.startsWith(n.slice(0, -1))) : have.filter((o) => o.name === n);
      if (!got.length && !n.endsWith('*')) { console.log(`not kept yet: ${n}`); process.exit(1); }
      want.push(...got.map((o) => o.name));
    }
    let bytes = 0, i = 0;
    await Promise.all(Array.from({ length: 3 }, async () => {
      while (i < want.length) { const n = want[i++], b = await readObject(BUCKET, PRE + n); if (!b) throw new Error(`could not be read: ${n}`); writeFileSync(join(dir, n), b); bytes += b.length; }
    }));
    console.log(`Tuning files read: ${want.length}, ${(bytes / 1e6).toFixed(1)} MB.`);
  }
} else { console.log('tune-r2: put|get|list'); process.exit(1); }
