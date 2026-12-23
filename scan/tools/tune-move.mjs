/**
 * A PACKED WALK PUT ON THE MAP AGAIN, EXACTLY WHERE THE LAST UPDATE PUT IT (core session, 2026-12-23; docs/TWIN-TUNING.md
 * 5b, the bench). The study pack holds the walks already moved by the code of that day; a change in how a walk is moved
 * (the ground each point carries, the pictures' size) cannot be tried on it. Here the pack's folder gets the walk's raw
 * parts back and is moved by TODAY'S moveTwin with the SAME matches (onref.json's stretches, held together
 * when that is on (twin-onref.mjs HOLD) or on trial (TUNE_NEW=hold); or its own corners when the reference did not place it).
 *
 *   node scan/tools/tune-move.mjs <the pack's walk dir, rewritten> <raw walk dir> [--mend <dir of tune_lag.py's mended grids>] [--drop]
 *
 * --mend: grids put back into their pictures' own frames take the place of the lagging ones. --drop: nothing that lags is
 * read: a picture whose raw depth could not be mended loses all its grids, one whose smoothed depth could not, that one. TUNE_OLD=castscale
 * leaves out the pictures' size, as before 2026-12-23. Counts only.
 */
import { copyFileSync, existsSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { byCorners, heldTogether, moveTwin, nearestOf } from './twin-onref.mjs';
import { fitOf } from './walk-fit.mjs';
import { keepPlan } from '../lib/refkeep.js';

const args = process.argv.slice(2), mi = args.indexOf('--mend'), mend = mi >= 0 ? args.splice(mi, 2)[1] : null, di = args.indexOf('--drop'), drop = di >= 0 && !!args.splice(di, 1);
const [dir, raw] = args, read = (d, n) => { try { return JSON.parse(readFileSync(join(d, n), 'utf8')); } catch { return null; } };
if (!dir || !raw) { console.log('tune-move: <pack walk dir> <raw walk dir>'); process.exit(1); }
const MOVED = /^(cloud-\d{4}\.bin|labels-\d{4}\.bin|track-\d{4}\.bin|keys-\d{4}\.json|near-\d{4}\.json|feet-\d{4}\.json|pts-\d{4}\.json|planes\.json)$/;
const was = readdirSync(dir).filter((f) => MOVED.test(f)), have = readdirSync(raw).filter((f) => MOVED.test(f));
const sizeOf = (d, fs, re) => fs.filter((f) => re.test(f)).reduce((s, f) => s + readFileSync(join(d, f)).length, 0);
const a = sizeOf(dir, was, /^cloud/), b = sizeOf(raw, have, /^cloud/);
if (a !== b) { console.log(`  THE RAW WALK IS NOT THE PACK'S: ${(a / 24).toLocaleString()} points there, ${(b / 24).toLocaleString()} here; left as the pack has it.`); process.exit(1); }
const kinds = new Set(was.map((f) => f.replace(/-?\d{4}\..*$/, '')));
for (const f of was) rmSync(join(dir, f));
for (const f of have) if (kinds.has(f.replace(/-?\d{4}\..*$/, ''))) copyFileSync(join(raw, f), join(dir, f));
const o = read(raw, 'onref.json') || read(dir, 'onref.json'), old = (process.env.TUNE_OLD || '').split(/[\s,]+/).includes('castscale');
let how;
if (o?.windows?.length) {
  const h = o.held ? { windows: o.windows, breaks: 0, held: true } : heldTogether(o.windows, dir);
  const mv = moveTwin(dir, nearestOf(h.windows, o.fallback)), s = o.windows.map((w) => w.M.s ?? 1).sort((p, q) => p - q);
  writeFileSync(join(dir, 'fit.json'), JSON.stringify({ ...(read(dir, 'fit.json') || {}), ok: true, T: { theta: 0, tx: 0, ty: 0, s: 1 }, by: o.by || 'the reference', castScale: s[s.length >> 1] }));
  how = `by its ${o.windows.length} stretches on the reference${h.held ? `, held together, ${h.breaks} jumps` : ''}: ${mv.pts.toLocaleString()} points, ${mv.dropped.toLocaleString()} dropped, ${mv.keys} pictures, ${mv.looks} near looks`;
} else {
  const live = read(dir, 'live.json') || {}, g = keepPlan(live.marks || [], []).g, left = new Set(g?.left || []), own = fitOf(live);
  if (own.ok) { writeFileSync(join(dir, 'fit.json'), JSON.stringify(own)); how = 'left in its own frame, with one fit of its own corners beside it'; } else how = byCorners(dir, (live.marks || []).filter((m) => !left.has(m.id)), g, own, 'no stretches kept') ? 'by its own corners, a stretch at a time' : 'NOT PLACED';
}
let put = 0, out = 0, holes = 0;
if (mend) {
  for (const f of readdirSync(mend)) if (/^key-\d+\.(rdepth|sdepth|sem|depth)$/.test(f) && existsSync(join(dir, f))) { copyFileSync(join(mend, f), join(dir, f)); put++; }
  // (the mended folder holds every grid; its keys say which are LEFT the old way, their camera not found)
  if (drop) for (const kf of readdirSync(mend).filter((f) => /^keys-\d+\.json$/.test(f))) for (const k of read(mend, kf) || []) {
    const left = k.left || []; if (!left.length || !k.name) continue;
    const all = left.includes('rdepth'); if (all) out++; else holes++;
    for (const e of all ? ['rdepth', 'sdepth', 'sem', 'depth'] : left) { const g = join(dir, k.name.replace(/\.[^.]+$/, `.${e}`)); if (existsSync(g)) rmSync(g); }
  }
}
console.log(`  put on the map again ${how}${old ? ' (without their size)' : ''}${mend ? `; ${put} grids mended${drop ? `, ${out} pictures whose raw depth could not be mended left out, ${holes} more without their smoothed depth` : ''}` : ''}.`);
