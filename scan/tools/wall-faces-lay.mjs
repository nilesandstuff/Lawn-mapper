/**
 * THE KEPT FACES LAID ON THE VERY FILE THEY WERE FOUND IN, for step 1's judge (core session, 2027-01-02; docs/TWIN-TUNING.md 6.127 (8)). Nothing is found anew and no number is set here: the faces are those step 0 kept (wall-faces.mjs read), and how dots are laid on them is scan/public/wall-faces.js lay().
 *
 *   node scan/tools/wall-faces-lay.mjs <name>-faces.json <mapcloud.bin> <out>      <out>.json: each face, its full squares and how far it steps at an open joint (in), and how many such joints there are; <out>.bin: of each dot what lay() made of it (one byte), then the face it was laid on (two)
 *
 * The step is not in the kept file, for a page has no use for it: it is measured again between the faces' ends by joints()' own test. The file rounds a place to .1 in, so a step within .15 in of the bar is told by what joints() left behind: the last foot of both faces is not drawn.
 * A file that holds the walk kept unread is refused, and so is one that is no map's.
 */
import { readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import * as W from '../public/wall-faces.js';
import { leftWalks, readDots } from './ground-sheet.mjs';

/** step: each face's greatest step at a joint left open, in; 0 none. joints: how many such joints there are (in a chain of three faces the middle one steps at both ends: three faces, two joints). wall-faces.js joints(), on faces that are drawn already */
export function steps(K, R = W.RULE, near = .15) {
  const S = K.map(() => 0); let joints = 0; const last = (f, e) => f.plate[e === 'a' ? 0 : f.plate.length - 1];
  K.forEach((f, i) => K.forEach((g, j) => { const d = f.t[0] * g.t[0] + f.t[1] * g.t[1]; if (j <= i || Math.abs(d) < .94) return; let met = false;
    for (const e of ['a', 'b']) for (const h of ['a', 'b']) { const x = g.p[0] + g.t[0] * g[h] - f.p[0] - f.t[0] * f[e], y = g.p[1] + g.t[1] * g[h] - f.p[1] - f.t[1] * f[e], u = x * f.t[0] + y * f.t[1], v = Math.abs(x * f.t[1] - y * f.t[0]);
      if (Math.abs(u) > 30 || v > R.same || (e === 'a') === (h === 'a' === d > 0) || !(Math.abs(v - R.joint) <= near ? !last(f, e) && !last(g, h) : v > R.joint)) continue; met = true; S[i] = Math.max(S[i], v, R.joint + .01); S[j] = Math.max(S[j], v, R.joint + .01); } joints += met; }));
  return { step: S, joints };
}

export function layKept(kept, file) {
  const o = JSON.parse(readFileSync(kept, 'utf8')); if (o.v !== 1 || !Array.isArray(o.faces) || !(o.level === null || o.level > 0) || (o.level === null && o.faces.length)) throw new Error('NOT KEPT FACES: this is no file of step 0');
  const T = readDots(file); leftWalks(T, []); const K = W.fromFile(o), S = steps(K), { on, to } = W.lay(T, K);
  return { n: T.hdr.n, on, to, told: { level: o.level, n: T.hdr.n, joints: S.joints, faces: K.map((f, i) => ({ p: f.p, t: f.t, a: f.a, b: f.b, from: f.from, lean: f.lean, alone: f.alone, plate: [...f.plate].join(''), step: S.step[i], nt: f.nt, full: [...f.full].join('') })) } };
}

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const a = process.argv.slice(2);
  try {
    if (a.length !== 3) { console.log('wall-faces-lay.mjs <name>-faces.json <mapcloud.bin> <out>'); process.exit(1); }
    const r = layKept(a[0], a[1]); writeFileSync(`${a[2]}.bin`, Buffer.concat([Buffer.from(r.on.buffer, r.on.byteOffset, r.on.byteLength), Buffer.from(r.to.buffer, r.to.byteOffset, r.to.byteLength)])); writeFileSync(`${a[2]}.json`, JSON.stringify(r.told));
  } catch (e) { console.log(/^(NOT A FILE|NOT KEPT|REFUSED)/.test(e.message) ? e.message : `IT STOPPED: ${e.name}, line ${(e.stack || '').match(/wall-faces(?:-lay)?\.(?:mjs|js):(\d+)/)?.[1] || 'not told'}`); process.exit(1); }
}
