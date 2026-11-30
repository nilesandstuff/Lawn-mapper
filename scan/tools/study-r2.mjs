/**
 * A MAP'S PREPARED WALKS, KEPT FOR STUDY (core session, 2026-11-30). The owner, for the day: "work on these things to
 * get the most of the data we have and trim the bad data and unnecessary data... Play around with it". An S4 run spends
 * about 65 of its 70 minutes reading the walks and labelling their pictures, and two minutes on surfaces.py; so S4 run
 * with study "keep" packs its prepared folders (labels, lidar and all) into the twin bucket, under study/<map>/, and
 * S6 (scan-study.yml) unpacks them and runs only surfaces.py, in minutes.
 *
 *   node scan/tools/study-r2.mjs put <map> <file>...    files to study/<map>/<their names>
 *   node scan/tools/study-r2.mjs get <map> <dir>        every file of study/<map>/ into <dir>
 *
 * The bucket is private; this prints counts and sizes only (the packs hold pictures and places, the log is public).
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { API, BUCKET, account, list, readObject, writeObject } from './twin-r2.mjs';

const [cmd, map, ...rest] = process.argv.slice(2);
if (!/^\d{13}$/.test(map || '') || !['put', 'get'].includes(cmd)) { console.log('study-r2: put|get <map (its first walk)> ...'); process.exit(1); }
if (cmd === 'put') {
  // the pack before this one goes first: S6 joins every file it finds
  const token = process.env.CLOUDFLARE_API_TOKEN;
  const base = `${API}/accounts/${await account(token)}/r2/buckets/${BUCKET}`;
  const names = new Set(rest.map((f) => basename(f)));
  for (const o of await list(base, token, `study/${map}/`)) {
    if (names.has(o.key.slice(`study/${map}/`.length))) continue;
    await fetch(`${base}/objects/${o.key.split('/').map(encodeURIComponent).join('/')}`, { method: 'DELETE', headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
  }
  let bytes = 0;
  for (const f of rest) {
    const b = readFileSync(f);
    await writeObject(BUCKET, `study/${map}/${basename(f)}`, b);
    bytes += b.length;
  }
  console.log(`Study kept: ${rest.length} files, ${(bytes / 1e6).toFixed(0)} MB.`);
} else {
  const dir = rest[0] || '.';
  mkdirSync(dir, { recursive: true });
  const token = process.env.CLOUDFLARE_API_TOKEN;
  const base = `${API}/accounts/${await account(token)}/r2/buckets/${BUCKET}`;
  const objs = await list(base, token, `study/${map}/`);
  let bytes = 0;
  for (const o of objs) {
    const b = await readObject(BUCKET, o.key);
    if (!b) continue;
    writeFileSync(join(dir, o.key.slice(`study/${map}/`.length)), b);
    bytes += b.length;
  }
  console.log(`Study read: ${objs.length} files, ${(bytes / 1e6).toFixed(0)} MB.`);
  if (!objs.length) process.exit(1);
}
