import assert from 'node:assert/strict';
import { holdStretches, trackBreaks } from '../lib/hold.js';

let q = 7; const rnd = () => (q = (q * 16807) % 2147483647) / 2147483647, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2831853 * rnd());
const put = (T, x, y) => { const c = Math.cos(T.theta) * T.s, s = Math.sin(T.theta) * T.s; return [c * x - s * y + T.tx, s * x + c * y + T.ty]; };
/** a walk of 12 minutes round a lot: records 5 a second; jump: at that second the phone's frame moves 0.9 m */
function walk({ jump = null, stall = null, lost = null } = {}) {
  const recs = []; let x = 0, z = 0, h = 0, odo = 0, dx = 0, dz = 0;
  for (let i = 0; i < 3600; i++) {
    const t = i / 5; h += 0.06 * Math.sin(t / 7) + (Math.hypot(x, z) > 14 ? 0.12 * Math.sin(Math.atan2(-x, -z) - h) : 0);
    const st = 0.14; x += st * Math.sin(h); z += st * Math.cos(h); odo += st;
    if (jump != null && t === jump) { dx += 0.8; dz += 0.4; }
    if (lost != null && t === lost) { odo += 10; dx -= 0.7; }
    if (stall != null && t > stall && t < stall + 1.6) continue;
    recs.push([t, odo, x + dx, 1.4, z + dz, 0]);
  }
  return recs;
}
const T = { theta: 0.7, tx: 12, ty: -5, s: 1 };
const truth = (recs, breaks, shift) => recs.map((r) => { const k = breaks.filter((b) => b <= r[1]).length; return put(T, r[2] - (k ? shift[0] : 0), -(r[4] - (k ? shift[1] : 0))); });
const off = (recs, wins, want) => { const e = recs.map((r, i) => { const w = wins.reduce((m, v) => (Math.abs(v.c - r[1]) < Math.abs(m.c - r[1]) ? v : m)); const p = put(w.M, r[2], -r[4]); return Math.hypot(p[0] - want[i][0], p[1] - want[i][1]); }).sort((a, b) => a - b); return [e[e.length >> 1], e[Math.floor(e.length * 0.95)]]; };

// NO JUMP WHERE THERE IS NONE, one where there is, and a page that stalled is not one
assert.equal(trackBreaks(walk()).length, 0);
assert.equal(trackBreaks(walk({ stall: 200 })).length, 0);
{ const b = trackBreaks(walk({ jump: 300 })); assert.equal(b.length, 1); assert.ok(Math.abs(b[0] - 300 * 5 * 0.14) < 0.3, b[0]); }
assert.equal(trackBreaks(walk({ lost: 400 })).length, 1);
console.log('hold (jumps told from stalls): ok');

// STRETCHES THAT JITTER are drawn together; ones that do not are left where they were
{ const recs = walk(), end = recs[recs.length - 1][1], want = truth(recs, [], [0, 0]);
  const wins = (sd) => { const w = []; for (let c = 15; c < end; c += 15) w.push({ c, M: { theta: T.theta + sd * 0.03 * gauss(), tx: T.tx + sd * gauss(), ty: T.ty + sd * gauss(), s: 1 } }); return w; };
  const w = wins(0.25), a = off(recs, w, want), b = off(recs, holdStretches(w, recs).windows, want);
  assert.ok(b[0] < 0.6 * a[0] && b[1] < 0.7 * a[1], `${a} -> ${b}`);
  const still = wins(0), c = off(recs, holdStretches(still, recs).windows, want); assert.ok(c[1] < 1e-6);
  // one stretch matched to the wrong place, 1.5 m out, does not bend its neighbours
  const wild = wins(0.05); wild[9].M = { ...wild[9].M, tx: wild[9].M.tx + 1.5 }; assert.ok(off(recs, holdStretches(wild, recs).windows, want)[1] < 0.15); }
console.log('hold (stretches held together): ok');

// ACROSS A JUMP nothing is held: each side keeps its own place, to the step
{ const recs = walk({ jump: 300 }), end = recs[recs.length - 1][1], b = trackBreaks(recs), want = truth(recs, b, [0.8, 0.4]), w = [];
  const side = (c) => (c < b[0] ? T : (() => { const p = put({ ...T, tx: 0, ty: 0 }, 0.8, -0.4); return { ...T, tx: T.tx - p[0], ty: T.ty - p[1] }; })());
  for (let c = 15; c < end; c += 15) w.push({ c, M: { ...side(c), tx: side(c).tx + 0.1 * gauss(), ty: side(c).ty + 0.1 * gauss() } });
  const h = holdStretches(w, recs); assert.equal(h.breaks, 1); assert.equal(h.windows.length, w.length + 2);
  const e = off(recs, h.windows, want); assert.ok(e[1] < 0.12, String(e)); }
console.log('hold (never across a jump): ok');
