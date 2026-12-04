/**
 * THE PICKED PUBLIC PICTURES INTO THE TWIN BUCKET (core session, 2026-12-04; scan/tools/lessons_fetch.py made them).
 *
 *   node scan/tools/lessons-r2.mjs put <dir> [fresh]
 *   node scan/tools/lessons-r2.mjs get <dir>           index.json, state.json (the owner's decisions) and img/ back out
 *
 * <dir>/img/*.jpg and <dir>/mask/*.png go to lessons/img/ and lessons/mask/; <dir>/index.json is JOINED to the index
 * already there (a picture already in it keeps its place and the owner's decision about it, which is kept by its id in
 * lessons/state.json and never touched here; new pictures follow, in the order given). `fresh` replaces the index
 * instead. The bucket is private; this prints counts only.
 */
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { BUCKET, readObject, writeObject } from './twin-r2.mjs';

const [cmd, dir, how] = process.argv.slice(2);
if (!['put', 'get'].includes(cmd) || !dir) { console.log('lessons-r2: put <dir> [fresh] | get <dir>'); process.exit(1); }
if (cmd === 'get') {
  mkdirSync(join(dir, 'img'), { recursive: true });
  const ib = await readObject(BUCKET, 'lessons/index.json');
  if (!ib) { console.log('lessons-r2: no pictures have been picked yet'); process.exit(1); }
  writeFileSync(join(dir, 'index.json'), ib);
  const sb = await readObject(BUCKET, 'lessons/state.json');
  if (sb) writeFileSync(join(dir, 'state.json'), sb);
  const items = JSON.parse(ib.toString('utf8')).items;
  let k = 0, got = 0;
  await Promise.all(Array.from({ length: 6 }, async () => {
    while (k < items.length) { const it = items[k++]; const b = await readObject(BUCKET, `lessons/img/${it.id}.jpg`); if (b) { writeFileSync(join(dir, 'img', `${it.id}.jpg`), b); got++; } }
  }));
  console.log(`lessons-r2: ${got} of ${items.length} pictures read; the owner's decisions ${sb ? 'read' : 'not there yet'}`);
  process.exit(0);
}
const index = JSON.parse(readFileSync(join(dir, 'index.json'), 'utf8'));
let old = null;
if (how !== 'fresh') { const b = await readObject(BUCKET, 'lessons/index.json'); try { old = b ? JSON.parse(b.toString('utf8')) : null; } catch { old = null; } }
const have = new Set((old?.items || []).map((i) => i.id));
const fresh = index.items.filter((i) => !have.has(i.id));
let bytes = 0, n = 0;
const todo = [];
for (const i of fresh) todo.push([`img/${i.id}.jpg`, 'image/jpeg'], [`mask/${i.id}.png`, 'image/png']);
let at = 0;
await Promise.all(Array.from({ length: 6 }, async () => {
  while (at < todo.length) {
    const [f, type] = todo[at++];
    const b = readFileSync(join(dir, f));
    await writeObject(BUCKET, `lessons/${f}`, b, type);
    bytes += b.length; n++;
  }
}));
const out = { v: 1, at: index.at, seed: index.seed, sets: { ...(old?.sets || {}), ...index.sets }, items: [...(old?.items || []), ...fresh] };
await writeObject(BUCKET, 'lessons/index.json', Buffer.from(JSON.stringify(out)), 'application/json');
console.log(`lessons-r2: ${fresh.length} new pictures (${n} files, ${(bytes / 1e6).toFixed(1)} MB) of ${index.items.length} picked; ${out.items.length} in the index, ${Object.keys(out.sets).length} sources; ${readdirSync(join(dir, 'img')).length} were on disk`);
