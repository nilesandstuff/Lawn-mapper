/**
 * THE KEPT WALL FACES PUT BEFORE THE OWNER'S EYES (core session, 2027-01-02; docs/TWIN-TUNING.md 6.127 (10)): one kept map's 3D file, and beside it its faces as step 0 kept them, each foot with a yes where step 1 says the twin could check it. /walls.html?lot=second reads the two (scan/public/together-walls.js). Nothing is found or judged here.
 *
 *   node scan/tools/wall-showing.mjs make <folder of wall-faces-<run>.tar> <wall-faces-judged-<run>.json> <map> <its mapcloud.bin> <out> --id <id> --lot <second> --run <run>
 *
 * WHICH FEET WERE CHECKED. Step 1 kept, of each face, how many feet the twin could not judge and the first and the last of them, not every one. So every foot from that first to that last is shown as not checked: a checked foot between two others may be shown as not checked, never the other way about. The log says how many. On the page a square is blue only where every foot under it was checked (together-walls.js wholly()).
 * The log: counts and feet. The two files are the yard's shape: private.
 */
import { copyFileSync, mkdirSync, readFileSync, realpathSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import * as W from '../public/wall-faces.js';
import { leftWalks, readDots } from './ground-sheet.mjs';

const no = (why) => { throw new Error(`NOT MADE: ${why}`); }, sum = (a) => a.reduce((x, y) => x + y, 0), feet = (f) => [...f.plate].filter((v) => v === '1').length;

/** One face, and what step 1 kept of it (null: every foot was checked) -> a yes or no for every foot, and how many of the no's may have been checked all the same. mid: the map's middle, m */
export function seenOf(f, kept, mid) {
  const out = [...f.plate]; if (!kept) return { seen: out.join(''), wide: 0 };
  const foot = ([e, n]) => { const x = (e - mid[0]) / .0254 - f.p[0], y = (n - mid[1]) / .0254 - f.p[1], c = (x * f.t[0] + y * f.t[1] - f.from) / 12 - .5, j = Math.round(c); if (Math.abs(x * f.t[1] - y * f.t[0]) > 2 || Math.abs(c - j) > .1 || f.plate[j] !== '1') no('a place step 1 kept is on no foot of its face: these are not the faces it judged'); return j; };
  const a = foot(kept.from), b = foot(kept.to); let n = 0; for (let j = a; j <= b; j++) if (out[j] === '1') { out[j] = '0'; n++; }
  if (a > b || n < kept.ft || kept.of !== feet(f)) no('the feet step 1 kept are not those of its faces'); return { seen: out.join(''), wide: n - kept.ft };
}

export function make(kept, judged, map, cloud, out, { id, lot, run }, say = console.log) {
  if (lot !== 'second') no('the faces were judged on the second lot alone: --lot second'); if (!/^[a-z0-9]{1,40}$/.test(id || '') || !/^[a-z0-9]{1,20}$/.test(run || '')) no('--id and --run: small letters and figures');
  const o = JSON.parse(readFileSync(join(kept, 'faces', `${map}-faces.json`), 'utf8')), told = JSON.parse(readFileSync(join(kept, 'faces', 'told.json'), 'utf8')).maps?.[map], J = JSON.parse(readFileSync(judged, 'utf8').replace(/\bNaN\b|-?\bInfinity\b/g, 'null')).maps?.[map];
  if (!told || !J) no(`${map} is not one of the maps those files are of`); if (o.v !== 1 || !o.faces?.length) no('it has no faces'); const all = sum(o.faces.map(feet));
  if (told.faces !== o.faces.length || told.feet !== all || J.faces !== o.faces.length || J.drawn !== all || J.level !== o.level) no('the faces kept and the faces judged are not the same');
  const T = readDots(cloud); leftWalks(T, []); const mid = T.hdr.middle, K = W.fromFile(o), L = W.lay(T, K); if (K.filter((f) => f.full.some((v) => v)).length < K.length / 2) no('most faces have no dots on them in this file: it is another map\'s');
  const at = new Map(J.where.filter((w) => w.what === 'not judged').map((w) => [w.face, w])), S = o.faces.map((f, i) => seenOf(f, at.get(i), mid)), yes = (s) => [...s.seen].filter((v) => v === '1').length, checked = sum(S.map(yes)), wide = sum(S.map((s) => s.wide));
  if (sum([...at.values()].map((w) => w.ft)) !== all - J.seen || checked + wide !== J.seen) no('step 1\'s own counts do not add up with its places');
  const none = Math.max(...Object.values(J.share).filter(Number.isFinite)); const off = J.every?.slice(1, 3);      // (every foot of plate on a wall, as it is drawn; not J.off, which takes of each foot of the twin's wall the nearest plate alone)
  if (off?.length !== 2 || !off.every(Number.isFinite) || !Number.isFinite(none)) no('step 1 kept no distance to tell');
  mkdirSync(out, { recursive: true }); const file = `walls-${id}.bin`; copyFileSync(cloud, join(out, file));
  writeFileSync(join(out, 'walls.json'), JSON.stringify({ v: 1, id, lot, made: new Date().toISOString(), of: { map, faces: run }, file, n: T.hdr.n, bytes: statSync(cloud).size, told: { at50: off[0], at80: off[1], none, drawn: all, checked }, level: o.level, faces: o.faces.map((f, i) => ({ ...f, seen: S[i].seen })) }));
  const on = [0, 0, 0]; for (const v of L.on) on[v]++;
  say(`THE WALLS FOR THE OWNER'S EYES, ${map}, the faces of ${run}: ${K.length} faces, ${all} ft; shown as checked ${checked} ft, as not checked ${all - checked}. Of those last ${wide} ft stand between feet step 1 could not judge and may have been checked: which, it did not keep. On ${S.filter(yes).length} faces something is checked, on ${S.filter((s, i) => yes(s) === feet(o.faces[i])).length} all of it.`);
  say(`  Said on the page, up to the next inch: where checked, of every foot of plate half within ${off[0].toFixed(1)} in, 8 of 10 within ${off[1].toFixed(1)}; no wall there on ${(100 * none).toFixed(0)} of 100 ft. Dots laid on a face ${on[1].toLocaleString('en-US')}, faint beside one ${on[2].toLocaleString('en-US')}, of ${T.hdr.n.toLocaleString('en-US')}. The 3D file, ${(statSync(cloud).size / 1e6).toFixed(1)} MB, is put as it was kept.`);
  return { checked, wide, all };
}

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const [cmd, ...a] = process.argv.slice(2), o = {}; for (let i = a.length - 2; i > 0 && /^--(id|lot|run)$/.test(a[i]); i -= 2) { o[a[i].slice(2)] = a[i + 1]; a.length = i; }
  try { if (cmd !== 'make' || a.length !== 5) { console.log('wall-showing.mjs make <folder> <judged.json> <map> <mapcloud.bin> <out> --id <id> --lot second --run <run>'); process.exit(1); } make(...a, o); }
  catch (e) { console.log(/^(NOT A FILE|NOT MADE|REFUSED)/.test(e.message) ? e.message : `IT STOPPED: ${e.name}, line ${(e.stack || '').match(/wall-(?:showing|faces)\.(?:mjs|js):(\d+)/)?.[1] || 'not told'}`); process.exit(1); }
}
