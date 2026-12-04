/**
 * THE PICKED PUBLIC PICTURES INTO THE TWIN BUCKET (core session, 2026-12-04; scan/tools/lessons_fetch.py made them).
 *
 *   node scan/tools/lessons-r2.mjs put <dir> [fresh]
 *
 * <dir>/img/*.jpg and <dir>/mask/*.png go to lessons/img/ and lessons/mask/; <dir>/index.json is JOINED to the index
 * already there (a picture already in it keeps its place and the owner's decision about it, which is kept by its id in
 * lessons/state.json and never touched here; new pictures follow, in the order given). `fresh` replaces the index
 * instead. The bucket is private; this prints counts only.
 */
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { BUCKET, readObject, writeObject } from './twin-r2.mjs';

const [cmd, dir, how] = process.argv.slice(2);
if (cmd !== 'put' || !dir) { console.log('lessons-r2: put <dir> [fresh]'); process.exit(1); }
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
