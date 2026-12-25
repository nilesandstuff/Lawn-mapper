/* THE WALKS' GROUND SET ON THE LIDAR'S, AND FUSED (public/lib/walk-ground.js): the one home of that rule. */
import assert from 'node:assert/strict';
import { walkGroundM, fixWalkGround, fuseGround, heldByTime, holdDrift, poolPasses, EASE, FROM, GROUND_NOT_SEEN } from '../public/lib/walk-ground.js';

const w = 60, h = 40, n = w * h;
// THE LIDAR: a smooth slope, 5 cm a square to the east, 200 m up. THE TRUTH: the same slope with a bank the lidar
// smoothed away, 40 cm down across one square at column 30. THE WALK: the truth, from a zero of its own, on the
// squares it stood on (columns 15-44, rows 8-31), with a hole nobody's camera caught and a corner it never reached.
const lidar = new Float32Array(n), truth = new Float32Array(n), walk = new Float32Array(n).fill(NaN);
for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
  const k = r * w + c;
  lidar[k] = 200 + 0.05 * c;
  truth[k] = 200 + 0.05 * c - (c >= 30 ? 0.4 : 0);
  if (c >= 15 && c < 45 && r >= 8 && r < 32 && !(c === 22 && r === 20)) walk[k] = truth[k] - 187.3;
}
// the cover's bytes and back
{
  const lo = Math.min(...[...walk].filter(Number.isFinite)), bytes = new Uint8Array(2 * n);
  for (let k = 0; k < n; k++) { const v = Number.isFinite(walk[k]) ? Math.round((walk[k] - lo) * 100) : GROUND_NOT_SEEN; bytes[2 * k] = v & 255; bytes[2 * k + 1] = v >> 8; }
  const back = walkGroundM(bytes, w, h);
  assert.ok(Number.isNaN(back[0]) && Math.abs(back[20 * w + 20] - (walk[20 * w + 20] - lo)) < 0.006, 'two bytes a square, centimetres, NaN where no walk stood');
  assert.ok(walkGroundM(null, w, h).every(Number.isNaN), 'no layer: nothing stood on');
}
// THE FIX: one number, the middle of the differences; the bank's side does not drag it more than its share
const fix = fixWalkGround(walk, lidar);
assert.ok(fix.ok && fix.n === 30 * 24 - 1, 'every square both have');
assert.ok(fix.offsetM >= 187.3 - 1e-3 && fix.offsetM <= 187.7 + 1e-3, `the walk's zero set on the lidar's, between the two sides of the bank (${fix.offsetM.toFixed(2)})`);
assert.ok(fix.within95M <= 0.41, 'the fixed walk lies within the bank\'s height of the lidar');
assert.equal(fixWalkGround(walk.map((v, k) => (k % 50 ? NaN : v)), lidar).ok, false, 'too few shared squares: no fix');
// THE FUSED GROUND
const F = fuseGround(walk, lidar, w, h, fix);
const at = (c, r) => F.ground[r * w + c], was = (c, r) => F.from[r * w + c];
// where a walk stood: the walk's own shape, so the bank the lidar smoothed away is there, whole
assert.equal(was(20, 20), FROM.WALK);
assert.ok(Math.abs((at(29, 20) - at(30, 20)) - (0.4 - 0.05)) < 1e-4, `the bank is in the fused ground (${(at(29, 20) - at(30, 20)).toFixed(3)} m down across one square)`);
assert.ok(Math.abs((lidar[20 * w + 29] - lidar[20 * w + 30]) + 0.05) < 1e-4, 'and the lidar is not written to');
// the hole in the middle of the walked lawn is no pock: the lidar's shape with its neighbours' correction
assert.equal(was(22, 20), FROM.EASED);
assert.ok(Math.abs(at(22, 20) - (at(21, 20) + at(23, 20)) / 2) < 0.02, 'a square nobody caught, in a walked lawn, lies between its neighbours');
// the seam is a slope: no step bigger than the slope's own plus a share of the correction between any two squares off the walked ground
let worst = 0;
for (let r = 0; r < h; r++) for (let c = 1; c < 15; c++) worst = Math.max(worst, Math.abs((at(c, r) - at(c - 1, r)) - 0.05));
assert.ok(worst < 0.4 / EASE.feather + 0.01, `no cliff at the seam (the worst step off the slope ${worst.toFixed(3)} m)`);
{ // what is let go off the edge: three quarters of the edge's correction on the first square, nothing on the fourth (docs/TWIN-TUNING.md 6.22)
  const c15 = walk[20 * w + 15] + fix.offsetM - lidar[20 * w + 15], got = (c) => (at(c, 20) - lidar[20 * w + c]) / c15;
  assert.ok(Math.abs(c15) > 0.01 && Math.abs(got(14) - 0.75) < 1e-3 && Math.abs(got(12) - 0.25) < 1e-3 && got(11) === 0, `the correction let go over four squares (${got(14).toFixed(2)}, ${got(12).toFixed(2)}, ${got(11)})`);
  assert.equal(was(11, 20), FROM.LIDAR);
  const Fo = fuseGround(walk, lidar, w, h, fix, { gap: 0, hold: 2, feather: 6 }), old = (c) => (Fo.ground[20 * w + c] - lidar[20 * w + c]) / c15;
  assert.ok(Math.abs(old(14) - 1) < 1e-3 && Math.abs(old(13) - 1) < 1e-3 && Math.abs(old(10) - 0.5) < 1e-3, 'the easing of before 2026-12-23, when asked for');
}
// a gap four squares across, walked on both sides, takes the correction whole; one of eight does not in its middle
{
  const W2 = Float32Array.from(lidar.map((v, k) => (Math.floor(k / w) >= 8 && Math.floor(k / w) < 32 ? v + 0.2 : NaN)));
  for (let r = 0; r < h; r++) { for (let c = 10; c < 14; c++) W2[r * w + c] = NaN; for (let c = 30; c < 38; c++) W2[r * w + c] = NaN; }
  const G = fuseGround(W2, lidar, w, h, { ok: true, offsetM: 0 }), d = (c) => G.ground[20 * w + c] - lidar[20 * w + c];
  assert.ok([10, 11, 12, 13].every((c) => Math.abs(d(c) - 0.2) < 1e-4), 'a small gap: whole');
  assert.ok(Math.abs(d(30) - 0.15) < 1e-4 && Math.abs(d(33)) < 1e-4 && Math.abs(d(34)) < 1e-4, `a wide one: let go from each edge (${[30, 31, 32, 33].map((c) => d(c).toFixed(3))})`);
}
// far from any walk: the lidar's ground as it is
assert.equal(was(2, 2), FROM.LIDAR); assert.equal(at(2, 2), lidar[2 * w + 2]);
assert.equal(was(57, 37), FROM.LIDAR);
// where the lidar has none and a walk stood: the walk's alone; where neither: nothing
{
  const L2 = Float32Array.from(lidar); L2[20 * w + 25] = NaN; L2[1] = NaN;
  const F2 = fuseGround(walk, L2, w, h, fix);
  assert.equal(F2.from[20 * w + 25], FROM.WALK); assert.ok(Math.abs(F2.ground[20 * w + 25] - (walk[20 * w + 25] + fix.offsetM)) < 1e-6);
  assert.equal(F2.from[1], FROM.NONE); assert.ok(Number.isNaN(F2.ground[1]));
}
// a walk not to be believed somewhere (trust) is not used there; a fix that is not ok fuses nothing
{
  const trust = new Uint8Array(n).fill(1); for (let r = 0; r < h; r++) for (let c = 30; c < w; c++) trust[r * w + c] = 0;
  const F3 = fuseGround(walk, lidar, w, h, fix, { trust });
  assert.notEqual(F3.from[20 * w + 40], FROM.WALK, 'not trusted: not the walk\'s');
  const F5 = fuseGround(walk, lidar, w, h, { ...fix, believed: false });
  assert.ok(F5.walked === 0 && F5.eased === 0 && F5.ground.every((v, k) => v === lidar[k]), 'a fix not believed yet: the lidar\'s ground comes back');
  const F4 = fuseGround(walk, lidar, w, h, { ok: false, offsetM: 0 });
  assert.ok(F4.walked === 0 && F4.eased === 0 && F4.ground.every((v, k) => v === lidar[k]), 'no fix: the lidar\'s ground comes back');
}
// THE WALK'S SLOW WANDER HELD BY THE LIDAR (holdDrift): a lawn that truly rises 1 m across 80 squares, with a 0.25 m
// step in it the lidar smooths away; a walk that has the step exactly but whose height wanders by 0.4 m across the lot
// and sits 3 m off. Held over 20 squares: the wander and the 3 m are gone, the step is the walk's, sharp.
{
  const W = 80, H = 30, truth = new Float32Array(W * H), lid = new Float32Array(W * H), wk = new Float32Array(W * H).fill(NaN);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const k = y * W + x; truth[k] = 100 + x / 80 + (x >= 40 ? 0.25 : 0);
    lid[k] = 100 + x / 80 + 0.25 / (1 + Math.exp(-(x - 39.5) / 3));           // the step smeared over about ten squares
    if (y >= 5 && y < 25) wk[k] = truth[k] - 97 + 0.4 * Math.sin(x / 25);      // walked in a band; drifting; 3 m off
  }
  const drift = holdDrift(wk, lid, W, H, { window: 20 });
  const at = (x, y) => wk[y * W + x] + drift[y * W + x];
  assert.ok(Math.abs((at(40, 15) - at(39, 15)) - (0.25 + 1 / 80)) < 0.02, `the step is the walk's (${(at(40, 15) - at(39, 15)).toFixed(3)} m across one square)`);
  let worst = 0; for (let x = 12; x < 68; x++) if (Math.abs(x - 40) > 12) worst = Math.max(worst, Math.abs(at(x, 15) - truth[15 * W + x]));
  assert.ok(worst < 0.03, `away from the step the wander is gone (${worst.toFixed(3)} m at the worst)`);
  // where nothing was walked nearby there is no correction, and the fusing leaves the lidar's ground there
  const far = new Float32Array(W * H).fill(NaN); far[15 * W + 40] = 3;
  assert.ok(Number.isNaN(holdDrift(far, lid, W, H, { window: 20 })[15 * W + 40]), 'one square alone is not believed');
  const Fd = fuseGround(wk, lid, W, H, { ok: true, offsetM: 0, drift });
  assert.ok(Math.abs(Fd.ground[15 * W + 60] - truth[15 * W + 60]) < 0.03 && Fd.from[15 * W + 60] === FROM.WALK && Fd.from[0] !== FROM.WALK && Math.abs(Fd.ground[0] - lid[0]) < 0.05, 'fused with the drift held: the walk where it stood, the lidar (eased) elsewhere');
}
console.log(`walk-ground: ok (the bank kept: ${(at(29, 20) - at(30, 20)).toFixed(2)} m across a square the lidar had as ${(lidar[20 * w + 29] - lidar[20 * w + 30]).toFixed(2)}; ${F.walked} squares the walk's, ${F.eased} leaned on)`);

// BELIEVED A SQUARE AT A TIME (poolPasses, 2026-12-08): two walks with zeros of their own and a slow wander each, over a
// lawn with a bank the lidar smooths away; a strip only one walk saw; a patch where the two disagree by 6 in.
{
  const W = 60, H = 40, N = W * H, truth = new Float32Array(N), lid = new Float32Array(N);
  for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) {
    truth[r * W + c] = 100 + 0.01 * c + (c >= 30 ? 0.3 : 0);                       // a 1 ft bank at column 30
    lid[r * W + c] = 100 + 0.01 * c + 0.3 / (1 + Math.exp(-(c - 29.5) / 3));       // the lidar's: the same rise, smeared over 20 ft
  }
  const mk = (zero, tilt, rows, bad) => { const k = [], z = [];
    for (let r = rows[0]; r < rows[1]; r++) for (let c = 2; c < W - 2; c++) { const q = r * W + c; k.push(q); z.push(truth[q] - zero + tilt * (c / W) + (bad && bad(c, r) ? 0.15 : 0)); }
    return { k: Int32Array.from(k), z: Float32Array.from(z) }; };
  const a = mk(97.2, 0.10, [2, 30]), b = mk(12.5, -0.08, [10, 38], (c, r) => c >= 44 && c < 50 && r >= 14 && r < 20);
  const p = poolPasses([a, b], lid, W, H);
  const sq = (c, r) => r * W + c;
  assert.ok(p.trust[sq(20, 20)] === 2 && p.trust[sq(40, 20)] === 2, 'where both walks stood and agree: believed');
  assert.equal(p.trust[sq(20, 5)], 0, 'a strip one walk alone saw: not believed');
  assert.equal(p.trust[sq(46, 16)], 0, 'where the two walks lie 6 in apart: not believed');
  assert.ok(Number.isFinite(p.ground[sq(20, 5)]), 'but its ground is still kept, for the eye');
  const step = p.ground[sq(31, 20)] - p.ground[sq(28, 20)], lstep = lid[sq(31, 20)] - lid[sq(28, 20)];
  assert.ok(Math.abs(step - 0.33) < 0.03 && lstep < 0.2, `the bank is the walks' own, not the lidar's smear (${step.toFixed(3)} m over 3 squares; the lidar ${lstep.toFixed(3)})`);
  assert.ok(Math.abs(p.ground[sq(10, 20)] - truth[sq(10, 20)]) < 0.05, `and far from the bank the pooled ground sits on the lidar's frame (${(p.ground[sq(10, 20)] - truth[sq(10, 20)]).toFixed(3)} m off)`);
  const F2 = fuseGround(p.ground, lid, W, H, { ok: true, offsetM: 0, believed: true }, { trust: p.trust, hold: 0, feather: 0 });
  assert.equal(F2.from[sq(20, 5)], FROM.LIDAR, 'fused: the lidar\'s ground where the walks are not believed');
  assert.equal(F2.from[sq(20, 20)], FROM.WALK, 'fused: the walks\' where they are');
  // one walk in stretches: two stretches over the same squares are two passes
  const s1 = mk(50, 0.05, [2, 20]);
  const p2 = poolPasses([{ k: s1.k, z: s1.z, sk: Int32Array.from([...s1.k, ...s1.k]), sz: Float32Array.from([...s1.z, ...Array.from(s1.z, (v) => v + 0.01)]) }], lid, W, H);
  assert.equal(p2.trust[sq(20, 10)], 2, 'two stretches of one walk agreeing: believed');
  const p3 = poolPasses([s1], lid, W, H);
  assert.equal(p3.believed, 0, 'one walk, one pass: nothing believed');
  // many passes that scatter pin their middle down (2026-12-09): six stretches spread over 3.5 in, no two thirds within 2 in
  const off = [-0.045, -0.03, -0.01, 0.01, 0.03, 0.045];
  const p4 = poolPasses([{ k: s1.k, z: s1.z, sk: Int32Array.from(off.flatMap(() => [...s1.k])), sz: Float32Array.from(off.flatMap((d) => Array.from(s1.z, (v) => v + d))) }], lid, W, H);
  assert.equal(p4.trust[sq(20, 10)], 6, 'six scattered stretches: believed at their middle');
  assert.ok(p4.byMany > 0 && p4.passes[6] > 0 && p4.onePass.n > 0 && p4.halves.n > 0, 'and counted as such, with the measures of itself');
  // two camps 8 in apart are not believed however many
  const camp = [-0.1, -0.1, -0.1, 0.1, 0.1, 0.1];
  const p5 = poolPasses([{ k: s1.k, z: s1.z, sk: Int32Array.from(camp.flatMap(() => [...s1.k])), sz: Float32Array.from(camp.flatMap((d) => Array.from(s1.z, (v) => v + d))) }], lid, W, H);
  assert.equal(p5.believed, 0, 'two camps that disagree: not believed');
}
console.log('walk-ground: pooled passes ok');
// HELD BY ONE NUMBER, A WALK OR ALL OF THEM (2026-12-23): walks that agree about a hump the lidar smoothed away keep it whole; held in squares they lose
// some of it; by one number for all, a walk standing higher than the others keeps standing higher (nothing evens it but its own placing)
{
  const w = 60, h = 60, n = w * h, lid = new Float32Array(n).fill(100), hump = (c, r) => 0.4 * Math.exp(-((c - 30) ** 2 + (r - 30) ** 2) / 72);
  const walk = (zero, off = 0) => { const k = [], z = []; for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) { k.push(r * w + c); z.push(hump(c, r) + zero + off); } return { k: Int32Array.from(k), z: Float32Array.from(z) }; };
  const top = 30 * w + 30, a = [walk(1.2), walk(-0.7)], b = [walk(1.2), walk(1.2, 0.03)];
  const sq = poolPasses(a, lid, w, h), one = poolPasses(a, lid, w, h, { held: 'walk' }), all = poolPasses(b, lid, w, h, { held: 'all' }), same = poolPasses(a, lid, w, h, { held: 'squares' });
  assert.deepEqual([...same.ground], [...sq.ground], 'the default is what it was');
  assert.ok(one.ground[top] - 100 > 0.37 && sq.ground[top] - 100 < 0.25 && one.believed === n, `the hump ${(one.ground[top] - 100).toFixed(2)} by one number, ${(sq.ground[top] - 100).toFixed(2)} in squares`);
  assert.ok(Math.abs(all.ground[top] - 100 - 0.4) < 0.03 && all.bandM > 0.025 && poolPasses(b, lid, w, h, { held: 'walk' }).bandM < 0.005, 'one number for all leaves what parts them');
  assert.equal(poolPasses([{ k: Int32Array.from([1]), z: Float32Array.from([1]) }], new Float32Array(n).fill(NaN), w, h, { held: 'walk' }).passed, 0, 'no lidar, nothing');
  // two walks laid on one another and a third that was not: the two keep the hump and stand by one number, the third is held in squares as ever
  const mix = poolPasses([...b.map((x) => ({ ...x, laid: true })), walk(-0.7)], lid, w, h), two = poolPasses(b, lid, w, h, { held: 'all' }), lone = poolPasses([{ ...walk(1.2), laid: true }, walk(-0.7)], lid, w, h);
  assert.ok(Math.abs(mix.ground[top] - two.ground[top]) < 0.03 && mix.ground[top] - 100 > 0.35, `the laid two are believed over the one in squares (${(mix.ground[top] - 100).toFixed(2)})`);
  assert.ok(Math.abs(lone.ground[top] - sq.ground[top]) < 1e-3, 'one alone is laid on nothing: in squares');
  // two groups laid on different nights, over two zeros a foot and a half apart: never by one number for both (it would put a false step in the ground)
  const far = (k0) => { const x = walk(k0), keep = []; for (let i = 0; i < x.k.length; i++) if ((x.k[i] % w < 30) === (k0 > 0)) keep.push(i); return { k: Int32Array.from(keep, (i) => x.k[i]), z: Float32Array.from(keep, (i) => x.z[i]), laid: true }; };
  const split = poolPasses([far(1.2), far(1.2), far(1.2), far(-0.7), far(-0.7)], lid, w, h), flat = (c) => split.ground[10 * w + c] - 100 - hump(c, 10);
  assert.ok(Math.abs(flat(8)) < 0.06 && Math.abs(flat(52)) < 0.06, `no step between them (${flat(8).toFixed(2)}, ${flat(52).toFixed(2)})`);
  console.log('walk-ground: held by one number ok');
}
// WHERE THE LIDAR HAS NO GROUND (2026-12-25, docs/LIDAR-GATES.md row 14): a house 40 x 36 ft stood there at the flight and is gone; one walk went over its place, a second beside it
{
  const w = 90, h = 60, n = w * h, sq = (c, r) => r * w + c, truth = Float32Array.from({ length: n }, (_, k) => 100 + 0.01 * (k % w)), lid = truth.slice(), house = (c, r) => c >= 20 && c < 60 && r >= 12 && r < 48;
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) if (house(c, r) || c >= 80) lid[sq(c, r)] = NaN;
  const walk = (zero, on) => { const k = []; for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) if (on(c, r)) k.push(sq(c, r)); return { k: Int32Array.from(k), z: Float32Array.from(k, (q) => truth[q] - zero) }; };
  const ws = [walk(3, (c, r) => r >= 6 && r < 54), walk(-8, (c, r) => r < 20)], was = poolPasses(ws, lid, w, h), now = poolPasses(ws, lid, w, h, { alone: true });
  assert.ok(Number.isNaN(was.ground[sq(40, 30)]), 'in the middle of the hole, 21 ft from any ground of the lidar\'s: nothing, as it was');
  assert.ok(Math.abs(now.ground[sq(40, 30)] - truth[sq(40, 30)]) < 0.02 && now.trust[sq(40, 30)] === 0 && now.trust[sq(40, 16)] === 2, 'with `alone`: the walk\'s own there, one pass and so not trusted, two where two passed');
  for (let k = 0; k < n; k++) if (Number.isFinite(lid[k])) assert.ok(Object.is(was.ground[k], now.ground[k]) && was.trust[k] === now.trust[k], 'and where the lidar has ground nothing is changed');
  const fix = { ok: true, offsetM: 0, believed: true }, F = fuseGround(now.ground, lid, w, h, fix, { trust: now.trust }), G = fuseGround(now.ground, lid, w, h, fix, { trust: now.trust, alone: true }), un = fuseGround(now.ground, lid, w, h, { ...fix, believed: false }, { trust: now.trust, alone: true });
  assert.ok(F.from[sq(40, 30)] === FROM.NONE && Number.isNaN(F.ground[sq(40, 30)]) && !('alone' in F), 'without the word the fused ground has a hole there');
  assert.ok(G.from[sq(40, 30)] === FROM.WALK_ALONE && Math.abs(G.ground[sq(40, 30)] - truth[sq(40, 30)]) < 0.02 && G.from[sq(85, 30)] === FROM.WALK_ALONE && G.from[sq(85, 58)] === FROM.NONE, 'with it the walk\'s, past the lidar\'s edge too; where nobody walked still none');
  for (let k = 0; k < n; k++) if (Number.isFinite(lid[k])) assert.ok(Object.is(F.ground[k], G.ground[k]) && F.from[k] === G.from[k], 'and nothing else');
  assert.ok(un.from[sq(40, 30)] === FROM.WALK_ALONE && un.walked === 0 && fuseGround(now.ground, lid, w, h, { ok: false, offsetM: 0 }, { alone: true }).from[sq(40, 30)] === FROM.NONE, 'a ground not believed over the lidar\'s is still the only one there; a fix that failed gives no height at all');
  console.log(`walk-ground: where the lidar has no ground ok (${G.alone} squares the walk's alone)`);
}
// HELD BY THE WALKS' OWN CROSSINGS (2026-12-25, row 13): a yard dug down 1 ft over 30 x 30 ft since the flight, and a walk whose height wanders 6 in and more, in lanes east and west and then north and south. Held in squares the digging is
// filled back in by most of a foot; by one number the wander stays; by the crossings the digging is kept and the wander is gone. A walk that never crosses itself says nothing of its wander: held in squares, as ever, and said so
{
  const W = 100, H = 100, N = W * H, dug = (c, r) => c >= 30 && c < 60 && r >= 35 && r < 65, lid = Float32Array.from({ length: N }, (_, k) => 100 + 0.01 * (k % W) + 0.005 * Math.floor(k / W)), truth = lid.map((v, k) => v - (dug(k % W, Math.floor(k / W)) ? 0.3048 : 0));
  const walk = (zero, both = true, lanes = 8, jump = 0) => { const m = new Map(); let ft = 0;
    const see = (c, r) => { const t = ft / 3, s = Math.floor(t / 10); for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) { const x = c + a, y = r + b, key = (y * W + x) * 1000 + s; if (x >= 0 && y >= 0 && x < W && y < H && !m.has(key)) m.set(key, truth[y * W + x] - zero + 0.15 * Math.sin(t / 55) + 0.05 * Math.sin(t / 21 + 1) + (t > 200 ? jump : 0)); } };
    for (const north of both ? [0, 1] : [0]) for (let L = 6, i = 0; L < W - 4; L += lanes, i++) for (let u = 3; u < W - 3; u++, ft++) { const v = i % 2 ? W - 1 - u : u; if (north) see(L, v); else see(v, L); }
    const ks = [...m.keys()].sort((a, b) => a - b), at = new Map(); for (const q of ks) { const k = Math.floor(q / 1000); if (!at.has(k)) at.set(k, []); at.get(k).push(m.get(q)); }
    return { k: Int32Array.from(at.keys()), z: Float32Array.from(at.values(), (v) => { v.sort((a, b) => a - b); return v[v.length >> 1]; }), sk: Int32Array.from(ks, (q) => Math.floor(q / 1000)), ss: Int32Array.from(ks, (q) => q % 1000), sz: Float32Array.from(ks, (q) => m.get(q)) }; };
  const off = (p, on) => { const v = []; for (let k = 0; k < N; k++) if (Number.isFinite(p.ground[k]) && on(k % W, Math.floor(k / W))) v.push(Math.abs(p.ground[k] - truth[k]) * 39.37); v.sort((a, b) => a - b); return v[Math.floor(0.8 * v.length)]; };
  const inside = (c, r) => c >= 33 && c < 57 && r >= 38 && r < 62, beside = (c, r) => !(c >= 28 && c < 62 && r >= 33 && r < 67), a = walk(97), by = (ws, held) => { const p = poolPasses(ws, lid, W, H, { held }); return [off(p, inside), off(p, beside), p]; };
  const S = by([a], 'squares'), O = by([a], 'walk'), T = by([a], 'time'), J = by([walk(97, true, 8, 0.4)], 'time'), two = by([a, walk(-5, true, 9)], 'time'), L = walk(97, false), l1 = by([L], 'squares'), l2 = by([L], 'time'), bare = by([{ ...a, ss: undefined }], 'time');
  assert.ok(S[0] > 8 && O[1] > 3, `the fault is in the made-up walk (${S[0].toFixed(1)}, ${O[1].toFixed(1)} in)`);
  assert.ok(T[0] < 1 && T[1] < 1 && T[2].believed > 1.5 * S[2].believed && T[2].byTime.wholes === 1 && T[2].byTime.inSquares === 0 && T[2].how.some((x) => x === 2), `by its crossings: the dug yard off by ${T[0].toFixed(1)} in on 80%, the rest ${T[1].toFixed(1)} (${JSON.stringify(T[2].byTime)})`);
  assert.ok(J[0] < 1.5 && J[1] < 1.5, `a jump of the phone's tracking, 16 in, is followed (${J[0].toFixed(1)}, ${J[1].toFixed(1)} in)`);
  assert.ok(two[0] < 1 && two[1] < 1 && two[2].byTime.wholes === 1, 'two walks from zeros 330 ft apart come out as one, with one number from the lidar for both');
  assert.ok(l2[2].byTime.passes === 0 && l2[2].how.every((x) => x < 2) && l2[2].ground.every((v, k) => Object.is(v, l1[2].ground[k])), 'a walk that never crosses itself: held in squares, to the bit');
  assert.ok(bare[2].ground.every((v, k) => Object.is(v, S[2].ground[k])), 'and one whose passes do not say of which stretch they are');
  // two walks laid on one another and two laid another night, over ground they do not share: each pair one height, whatever the lidar says between them; a fifth walk, not laid, crosses all four and ties them
  const half = (wk, west, up) => { const keep = [...wk.k.keys()].filter((i) => (wk.k[i] % W < 50) === west); return { k: Int32Array.from(keep, (i) => wk.k[i]), z: Float32Array.from(keep, (i) => truth[wk.k[i]] + up), laid: true }; };
  const four = [half(a, true, -97), half(a, true, -96.98), half(a, false, 5), half(a, false, 5.02)], q = heldByTime(four, lid, W, H), g = by([...four, walk(12)], 'time');
  assert.ok(q.said.stretches === 2 && q.said.wholes === 2 && Math.abs(q.of[0][0] - 97) < 0.03 && Math.abs(q.of[2][0] + 5) < 0.03 && g[2].byTime.wholes === 1 && g[0] < 1 && g[1] < 1, JSON.stringify([q.said, q.of[0][0], q.of[2][0], g[0], g[1]]));
  console.log(`walk-ground: held by the walks' own crossings ok (dug ground / the rest off by, 80%, in: in squares ${S[0].toFixed(1)} / ${S[1].toFixed(1)}, one number ${O[0].toFixed(1)} / ${O[1].toFixed(1)}, by the crossings ${T[0].toFixed(1)} / ${T[1].toFixed(1)})`);
}
