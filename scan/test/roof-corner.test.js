// scan/lib/roof-corner.js: which roof corners, and marking one by two aims. node scan/test/roof-corner.test.js
import assert from 'node:assert/strict';
import { eaveOf, roofCorners, roofCornersAny, newSight, sight, crossing, lookOf, HOLD_MS } from '../lib/roof-corner.js';
import { lidarMarks } from '../lib/lidar-marks.js';
import { referenceFit, place } from '../lib/walkref.js';

const rng = (seed) => { let sd = seed; return () => { sd = (sd + 0x6d2b79f5) | 0; let t = Math.imul(sd ^ (sd >>> 15), 1 | sd); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

// WHICH CORNERS: a house 12 x 10 m with eaves 3 m up, and a tall barn (eaves 6 m), lawn round the house only
{
  const r = rng(4), P = [];
  for (let i = 0; i < 60 * 40 * 4; i++) {
    const e = r() * 60, n = r() * 40;
    const house = e >= 10 && e <= 22 && n >= 10 && n <= 20, barn = e >= 40 && e <= 50 && n >= 10 && n <= 20;
    P.push({ e, n, h: house ? 5.5 - 2.5 * Math.abs(n - 15) / 5 + (r() - 0.5) * 0.05 : barn ? 9 - 3 * Math.abs(n - 15) / 5 : (r() - 0.5) * 0.05, kind: house || barn ? 1 : 0 });
  }
  const pts = { n: P.length, e: (i) => P[i].e, nn: (i) => P[i].n, hag: (i) => P[i].h, bright: () => 0, kind: (i) => P[i].kind };
  const M = lidarMarks([0, 0, 60, 40], pts);
  const lawn = [[[2, 2], [30, 2], [30, 22], [22.5, 22], [22.5, 8], [9.5, 8], [9.5, 22], [2, 22]]]; // a U round the house's south
  const all = roofCorners(M, pts, []), near = roofCorners(M, pts, lawn);
  // every building corner with an eave, offered or not: at least the offered ones, each marked as picked
  { const any = roofCornersAny(M, pts);
    assert.ok(any.length >= all.length, 'no fewer than the offered');
    assert.ok(all.every((c) => any.some((k) => Math.hypot(k.at[0] - c.at[0], k.at[1] - c.at[1]) < 0.05)), 'the offered corners are among them');
    assert.ok(any.every((c) => c.picked && Number.isFinite(c.eaveM)), 'each with its eave'); }
  const at = (c, w) => Math.hypot(c.at[0] - w[0], c.at[1] - w[1]);
  console.log(`corners offered: ${all.length} with no lawn, ${near.length} by the lawn: ${near.map((c) => `${c.label} (eave ${c.eaveM} m, ${c.lawnM} m from the lawn${c.sure ? ', sure' : ''})`).join('; ')}`);
  assert.equal(all.length, 4, 'the house\'s four corners; none of the barn\'s (its eaves are 6 m up)');
  for (const w of [[10, 10], [22, 10], [22, 20], [10, 20]]) assert.ok(all.some((c) => at(c, w) < 0.4), `the corner at ${w} within 0.4 m`);
  assert.ok(all.every((c) => Math.abs(c.eaveM - 3) < 0.6), `eaves about 3 m (${all.map((c) => c.eaveM)})`);
  assert.ok(all.find((c) => at(c, [22, 20]) < 0.4).label === 'north-east corner' && all.find((c) => at(c, [10, 10]) < 0.4).label === 'south-west corner', 'named by where they are on the house');
  assert.ok(near.length >= 2 && near.length <= 4 && near.every((c) => c.lawnM <= 4.57), 'only those within 15 ft of a lawn edge');
}

// MARKING ONE: a corner at (5, 3, -8) in the session (3 m over ground at y = 0); the phone 1.4 m up
const C = [5, 3, -8];
const quatTo = (from, to, wob = [0, 0]) => {
  const d = [to[0] - from[0], to[1] - from[1], to[2] - from[2]], yaw = Math.atan2(-d[0], -d[2]) + wob[0], pitch = Math.atan2(d[1], Math.hypot(d[0], d[2])) + wob[1];
  const qy = [0, Math.sin(yaw / 2), 0, Math.cos(yaw / 2)], qx = [Math.sin(pitch / 2), 0, 0, Math.cos(pitch / 2)];
  const [ax, ay, az, aw] = qy, [bx, by, bz, bw] = qx;
  return { x: aw * bx + ax * bw + ay * bz - az * by, y: aw * by - ax * bz + ay * bw + az * bx, z: aw * bz + ax * by - ay * bx + az * bw, w: aw * bw - ax * bx - ay * by - az * bz };
};
{
  const l = lookOf(quatTo([0, 1.4, 0], C)), d = [C[0], C[1] - 1.4, C[2]], n = Math.hypot(...d);
  assert.ok(Math.hypot(l[0] - d[0] / n, l[1] - d[1] / n, l[2] - d[2] / n) < 1e-9, 'a camera turned toward a point looks at it');
  const X = crossing([{ o: [0, 0, 0], d: [1, 0, 0] }, { o: [3, -2, 0], d: [0, 1, 0] }]);
  assert.ok(Math.hypot(X.p[0] - 3, X.p[1], X.p[2]) < 1e-9 && Math.max(...X.miss) < 1e-9, 'two lines that cross, cross where they cross');
}
/** A walk: stand at each place for `ms`, aiming at `aim` with a hand's tremor; between places, walk there in 2 s. */
function run(S, places, { tremorDeg = 0.15, seed = 1 } = {}) {
  const r = rng(seed); let t = 0; const said = [];
  const frame = (pos, aim) => { const tw = (tremorDeg * Math.PI) / 180; sight(S, { t, pos: { x: pos[0], y: pos[1], z: pos[2] }, quat: quatTo(pos, aim, [(r() - 0.5) * tw, (r() - 0.5) * tw]), tracking: 'normal' }); if (said[said.length - 1] !== S.say) said.push(S.say); t += 33; };
  let at = places[0].pos;
  for (const p of places) {
    for (let k = 1; k <= 60 && !S.done; k++) frame(at.map((v, i) => v + (p.pos[i] - v) * k / 60), [C[0], 0.5, C[2]]); // walking: the phone down at the wall's foot
    at = p.pos;
    for (let ms = 0; ms < p.ms && !S.done; ms += 33) frame(at, p.aim);
  }
  return { said, t };
}
{
  // the plain case: aim, step 5 m round, aim
  const S = newSight({ eaveM: 3, groundY: 0 });
  const { said, t } = run(S, [{ pos: [0, 1.4, 0], aim: C, ms: 1500 }, { pos: [5.5, 1.4, -1], aim: C, ms: 1500 }]);
  console.log(`said: ${said.join(' | ')}`);
  assert.ok(S.done?.ok, `marked (${S.done?.why || ''})`);
  const off = Math.hypot(S.done.position.x - C[0], S.done.position.z - C[2]);
  console.log(`marked ${(off * 39.37).toFixed(1)} in from the corner on the level, from ${S.done.sights} aims ${S.done.turnDeg.toFixed(0)} degrees apart, the lines ${(S.done.missM * 39.37).toFixed(1)} in apart, in ${(t / 1000).toFixed(1)} s`);
  assert.ok(off < 0.08, 'within 3 in of the corner');
  assert.ok(said.some((s) => /Step to your (right|left)|step to your right/.test(s)) && said[said.length - 1] === 'Marked');
  assert.ok(t < 2 * 2000 + 2 * (HOLD_MS + 800), 'no waiting beyond the two holds');
}
{
  // walking about with the phone low marks nothing; nor does a hold too short
  const S = newSight({ eaveM: 3, groundY: 0 });
  run(S, [{ pos: [0, 1.4, 0], aim: [3, 0, -3], ms: 3000 }, { pos: [1, 1.4, 0], aim: C, ms: 400 }]);
  assert.equal(S.rays.length, 0, 'nothing taken');
}
{
  // the second aim on the WRONG corner (the next one along, 4 m off): refused, a third aim asked for, then marked
  const S = newSight({ eaveM: 3, groundY: 0 }), W = [C[0] + 4, 3, C[2]];
  const { said } = run(S, [{ pos: [0, 1.4, 0], aim: C, ms: 1500 }, { pos: [5.5, 1.4, -1], aim: W, ms: 1500 }, { pos: [8.5, 1.4, -4], aim: C, ms: 1500 }, { pos: [1, 1.4, -3], aim: C, ms: 1500 }]);
  console.log(`a wrong aim: ${said.join(' | ')}`);
  assert.ok(said.some((s) => /Once more/.test(s)), 'it asks again');
  if (S.done?.ok) assert.ok(Math.hypot(S.done.position.x - C[0], S.done.position.z - C[2]) < 0.1, 'and what it marks is the right corner');
  else console.log(`  (not marked by the end: ${S.done?.why || S.say})`); // still asking, or gave up saying why: never a wrong mark
}
{
  // aiming at the gutter of a roof 6 m up when this corner's eave is 3 m: never marked
  const S = newSight({ eaveM: 3, groundY: 0 }), H = [5, 6, -8];
  run(S, [{ pos: [0, 1.4, 0], aim: H, ms: 1500 }, { pos: [5.5, 1.4, -1], aim: H, ms: 1500 }, { pos: [9, 1.4, -5], aim: H, ms: 1500 }, { pos: [2, 1.4, -2], aim: H, ms: 1500 }, { pos: [7, 1.4, -1], aim: H, ms: 1500 }]);
  assert.ok(!S.done?.ok, 'a corner at the wrong height is not this corner');
}
{
  // THE CROSSING SAYS HOW HIGH A CORNER IS (2026-12-25, EAVE_REFUSES false): a corner truly 6 ft over the lidar's eave, seen by a camera whose depth says so
  const top = [C[0], 3 + 1.83, C[2]], from = [[0, 1.4, 0], [5.5, 1.4, -1], [9, 1.4, -5], [2, 1.4, -2], [7, 1.4, -1]];
  const walk = (S, aims, depths = null, round = from) => { let t = 0; const r = rng(3), w = () => ((r() - 0.5) * 0.15 * Math.PI) / 180; round.forEach((p, i) => { const a = aims[i % aims.length], d = depths ? depths(p, a) : undefined; for (let k = 0; k < 50 && !S.done; k++) { sight(S, { t, pos: { x: p[0], y: p[1], z: p[2] }, quat: quatTo(p, a, [w(), w()]), tracking: 'normal', depths: d }); t += 33; } t += 500; }); return S; };
  const true5 = (p, a) => { const d = Math.hypot(a[0] - p[0], a[1] - p[1], a[2] - p[2]); return [d, d + 0.1, d - 0.1, null, d]; };
  const was = walk(newSight({ eaveM: 3, groundY: 0 }), [top]), now = walk(newSight({ eaveM: 3, groundY: 0, eaveRefuses: false }), [top], true5);
  assert.ok(!was.done?.ok, 'as it was: refused');
  assert.ok(now.done?.ok && now.done.sights === 2 && Math.abs(now.done.eaveOffM - 1.83) < 0.1 && Math.hypot(now.done.position.x - top[0], now.done.position.z - top[2]) < 0.1, `marked by its own crossing (${now.done?.why || now.say}; ${now.done?.eaveOffM})`);
  assert.ok(now.done.w > 0.05 && now.done.w < 0.5, `and counts for less (${now.done.w})`);
  // branches in front: each aim is on whichever the walker took for the corner; the lines do not cross, and it is refused as now
  const twigs = [[2, 2.6, -3], [5.5, 2.9, -4], [6, 2.4, -7], [3.5, 3.1, -5], [6.2, 2.8, -3.4]]; let i = 0; const T = newSight({ eaveM: 3, groundY: 0, eaveRefuses: false }); { let t = 0; for (const p of from) { const a = twigs[i++]; for (let k = 0; k < 50 && !T.done; k++) { sight(T, { t, pos: { x: p[0], y: p[1], z: p[2] }, quat: quatTo(p, a), tracking: 'normal' }); t += 33; } t += 500; } }
  assert.ok(!T.done?.ok && T.rays.length >= 2, `aims at branches: not marked (${T.done?.why || T.detail})`);
  // a corner at the lidar's own height: the very same mark either way, and no weight written
  const a = walk(newSight({ eaveM: 3, groundY: 0 }), [C]), b = walk(newSight({ eaveM: 3, groundY: 0, eaveRefuses: false }), [C]);
  assert.deepEqual(a.done, b.done); assert.ok(!('w' in b.done));
  // THE LIDAR'S EAVE 6 ft, OR 16, OVER THE TRUE ONE (a tree read as the eave), OR UNDER THE PHONE (an old flight): "too far" and "too close under it" were asked of the lidar's height, so the true corner could not be aimed at
  for (const eaveM of [4.83, 8, 1.2]) { const S = walk(newSight({ eaveM, groundY: 0, eaveRefuses: false }), [C], null, [[0, 1.4, 0], [9, 1.4, -1], [12, 1.4, -8], [10, 1.4, -13]]); assert.ok(S.done?.ok && Math.hypot(S.done.position.x - C[0], S.done.position.z - C[2]) < 0.15 && S.done.w < 0.6, `the lidar's eave at ${eaveM} m, the corner at 3: ${S.done?.why || S.detail || 'marked'}`); }
  // a low corner aimed down at still wants the depth
  const D = walk(newSight({ eaveM: 1.1, groundY: 0, eaveRefuses: false }), [[C[0], 1.1, C[2]]]); assert.equal(D.rays.length, 0);
  console.log(`roof-corner (the crossing decides): marked ${(now.done.eaveOffM * 3.281).toFixed(1)} ft over the lidar's eave, weight ${now.done.w}; branches: ${T.done?.why || T.detail}`);
}
{
  // A LOW CORNER (the owner, 2026-11-16, R3 on a stone wall about 6 ft tall): its top 1.8 m up, aimed at from chest
  // height a few metres off, the aim nearly level (1.8 m and 2.3 m tops, phone at 1.4 m: 3-10 degrees up, under the roof rule's 8 at 1.8)
  for (const top of [1.8, 2.3]) {
    const W = [C[0], top, C[2]], S = newSight({ eaveM: top, groundY: 0 });
    const { said } = run(S, [{ pos: [0, 1.4, 0], aim: W, ms: 1500 }, { pos: [5.5, 1.4, -1], aim: W, ms: 1500 }]);
    assert.ok(S.done?.ok, `a ${top} m top marked from chest height (${S.done?.why || said[said.length - 1]})`);
    const off = Math.hypot(S.done.position.x - W[0], S.done.position.z - W[2]);
    assert.ok(off < 0.1 && Math.abs(S.done.position.y - top) < 0.1, `at the top corner: ${off.toFixed(2)} m on the level, ${S.done.position.y.toFixed(2)} high`);
    assert.ok(!said.some((x) => /Tilt up/.test(x)), 'never told to tilt up');
  }
  // a top level with the phone (1.55 m, the phone at 1.4): too flat to place; it says to hold the phone lower
  const F = newSight({ eaveM: 1.55, groundY: 0 }), fs = run(F, [{ pos: [0, 1.4, 0], aim: [C[0], 1.55, C[2]], ms: 1500 }]);
  assert.ok(F.rays.length === 0 && /a little lower/.test(F.detail), `too flat: ${F.detail}`);
  void fs;
  // a top below the phone, aimed down at, with no depth to say the aim is on it: not taken (the wall's foot is as steady)
  const D = newSight({ eaveM: 1.1, groundY: 0 });
  run(D, [{ pos: [0, 1.4, 0], aim: [C[0], 1.1, C[2]], ms: 1500 }]);
  assert.equal(D.rays.length, 0, 'a downward aim needs the depth');
  // and a roof eave still wants the aim up: a nearly level aim at a 3 m eave is not taken
  const R = newSight({ eaveM: 3, groundY: 0 });
  run(R, [{ pos: [0, 1.4, 0], aim: [C[0] + 30, 1.6, C[2]], ms: 1500 }]);
  assert.equal(R.rays.length, 0, 'a roof corner keeps its tilt rule');
  console.log('roof-corner (a low corner: a wall top near or under the phone): ok');
}
{
  // a shakier hand (0.5 degrees): still marked, a little less exactly
  const offs = [];
  for (let seed = 1; seed <= 6; seed++) { const S = newSight({ eaveM: 3, groundY: 0 }); run(S, [{ pos: [0, 1.4, 0], aim: C, ms: 2500 }, { pos: [5.5, 1.4, -1], aim: C, ms: 2500 }, { pos: [8, 1.4, -4], aim: C, ms: 2500 }], { tremorDeg: 0.5, seed }); assert.ok(S.done?.ok, `seed ${seed}: marked (${S.done?.why || S.say})`); offs.push(Math.hypot(S.done.position.x - C[0], S.done.position.z - C[2])); }
  console.log(`a shakier hand, 6 tries: ${offs.map((v) => (v * 39.37).toFixed(1)).join(', ')} in off`);
  assert.ok(Math.max(...offs) < 0.12);
}
// MAY A WALK BE THE REFERENCE? (walkref.js referenceFit)
{
  const T0 = { theta: 0.6, tx: 12, ty: -7 }, inv = (m) => { const c = Math.cos(-T0.theta), s2 = Math.sin(-T0.theta), x = m[0] - T0.tx, y = m[1] - T0.ty; return [c * x - s2 * y, s2 * x + c * y]; };
  const mk = (id, map, by, off = [0, 0]) => { const a = inv(map); return { id, map, ar: [a[0] + off[0], a[1] + off[1]], by }; };
  const two = referenceFit([mk('a', [0, 0], 'ROOF'), mk('b', [12, 5], 'ROOF')]);
  assert.ok(two.ok && two.roof && two.n === 2, 'two roof corners the right distance apart: kept');
  const p = place(two.T, ...inv([6, 2])); assert.ok(Math.hypot(p[0] - 6, p[1] - 2) < 1e-6, 'and they place the walk');
  assert.ok(!referenceFit([mk('a', [0, 0], 'ROOF'), mk('b', [12, 5], 'ROOF', [0.5, 0])]).ok, 'two corners marked 0.5 m too far apart: not kept');
  assert.ok(!referenceFit([mk('a', [0, 0], 'ROOF'), mk('b', [1.5, 1], 'ROOF')]).ok, 'two corners 6 ft apart: too close to turn by');
  assert.ok(!referenceFit([mk('a', [0, 0], 'ROOF')]).ok && !referenceFit([mk('a', [0, 0], 'DEPTH'), mk('b', [9, 3], 'DEPTH')]).ok, 'one corner, or two ground marks: not kept');
  assert.ok(referenceFit([mk('a', [0, 0], 'DEPTH'), mk('b', [9, 3], 'DEPTH'), mk('c', [2, 11], 'DEPTH')]).ok, 'three marks that agree: kept');
  assert.ok(!referenceFit([mk('a', [0, 0], 'ROOF'), mk('b', [9, 3], 'ROOF'), mk('c', [2, 11], 'ROOF', [1, 0])]).ok, 'three corners, one a metre out: not kept');
  // a corner marked again: the later mark counts; ground marks are left out when two roof corners are there
  assert.ok(referenceFit([mk('a', [0, 0], 'ROOF', [2, 0]), mk('a', [0, 0], 'ROOF'), mk('b', [12, 5], 'ROOF'), mk('c', [4, 4], 'DEPTH', [3, 3])]).ok, 'the later mark of a corner, and no ground marks');
}
// THE TIERS: with the original rules giving fewer than three, the looser distances' corners follow as tier 2
{
  const r = rng(8), P = [];
  for (let i = 0; i < 40 * 40 * 4; i++) { const e = r() * 40, n = r() * 40, house = e >= 10 && e <= 24 && n >= 12 && n <= 24; P.push({ e, n, h: house ? 6.5 - 1.6 * Math.abs(n - 18) / 6 + (r() - 0.5) * 0.05 : (r() - 0.5) * 0.05, kind: house ? 1 : 0 }); }
  const pts = { n: P.length, e: (i) => P[i].e, nn: (i) => P[i].n, hag: (i) => P[i].h, bright: () => 0, kind: (i) => P[i].kind };
  const C = roofCorners(lidarMarks([0, 0, 40, 40], pts), pts, []);
  console.log(`a house with eaves 16 ft up: ${C.length} corners, tiers ${C.map((c) => c.tier).join(', ')}`);
  assert.ok(C.length >= 3 && C.every((c) => c.tier === 2), 'none under 15 ft, so the 18 ft tier is offered');
}
// A NEIGHBOUR'S ROOF: offered, marked offLot, and not counted toward three
{
  const r = rng(12), P = [];
  for (let i = 0; i < 70 * 40 * 4; i++) {
    const e = r() * 70, n = r() * 40;
    const mine = e >= 10 && e <= 24 && n >= 12 && n <= 24, theirs = e >= 40 && e <= 52 && n >= 12 && n <= 22;
    // mine: eaves 16 ft up (none under 15 ft); theirs: eaves 10 ft up, four good corners
    P.push({ e, n, h: mine ? 6.5 - 1.6 * Math.abs(n - 18) / 6 + (r() - 0.5) * 0.05 : theirs ? 5.5 - 2.5 * Math.abs(n - 17) / 5 + (r() - 0.5) * 0.05 : (r() - 0.5) * 0.05, kind: mine || theirs ? 1 : 0 });
  }
  const pts = { n: P.length, e: (i) => P[i].e, nn: (i) => P[i].n, hag: (i) => P[i].h, bright: () => 0, kind: (i) => P[i].kind };
  const M = lidarMarks([0, 0, 70, 40], pts), lot = [[[2, 2], [32, 2], [32, 38], [2, 38]]];
  const C = roofCorners(M, pts, [], { lot });
  const own = C.filter((c) => !c.offLot), other = C.filter((c) => c.offLot);
  console.log(`with a neighbour's house: ${own.length} of the lot's own (tiers ${own.map((c) => c.tier).join(',')}), ${other.length} of the neighbour's (tiers ${other.map((c) => c.tier).join(',')})`);
  assert.ok(other.length >= 3 && other.every((c) => c.at[0] > 35), 'the neighbour\'s corners are offered, and said to be off the lot');
  assert.ok(own.length >= 3 && own.every((c) => c.tier === 2 && c.at[0] < 30), 'and do not count: the lot\'s own house still gets its looser tier');
  const without = roofCorners(M, pts, [], {});
  assert.ok(without.every((c) => c.tier === 1), 'with no property line given every building counts, as before');
}
// THE CAMERA'S DEPTH AGAINST WHAT IT SHOULD READ
{
  const at = { pos: { x: 0, y: 1.4, z: 0 }, quat: quatTo([0, 1.4, 0], C), tracking: 'normal' }, range = Math.hypot(C[0], C[1] - 1.4, C[2]);
  const hold = (S, depths, ms = 1500) => { for (let t = 0; t < ms && !S.rays.length; t += 33) sight(S, { ...at, t, depths }); return S; };
  let S = hold(newSight({ eaveM: 3, groundY: 0 }), [3, 3.1, 2.9, 3, 3.2]);
  assert.equal(S.rays.length, 0, 'a branch 10 ft off in front of a corner 31 ft away: not taken');
  assert.ok(/reads 10 ft/.test(S.detail) && /about 3[01] ft/.test(S.detail), S.detail);
  S = hold(newSight({ eaveM: 3, groundY: 0 }), [range + 0.3, null, range - 0.2, null, range]);
  assert.equal(S.rays.length, 1, 'the roof at the expected range with sky beside it: taken');
  S = hold(newSight({ eaveM: 3, groundY: 0 }), [null, null, null, null, null]);
  assert.equal(S.rays.length, 1, 'a camera that reads nothing there (sky all round a thin edge) does not hold it up');
  S = hold(newSight({ eaveM: 3, groundY: 0 }), null);
  assert.equal(S.rays.length, 1, 'nor does a phone with no depth');
}
console.log('roof-corner: ok');

// THE OWNER'S WALK OF 2026-11-12: R2 refused, its aims meeting 3.9 ft below the eave the lidar gave
{
  // the eave at a corner: a low roof (2.9 m) with a higher one (4.1 m) within reach holding most of the returns
  const low = Array.from({ length: 6 }, (_, i) => 2.85 + i * 0.02), high = Array.from({ length: 34 }, (_, i) => 4.0 + (i % 10) * 0.03);
  const hs = [...low, ...high, 1.7, 2.2].sort((a, b) => a - b); // and two stray wall returns
  assert.ok(Math.abs(eaveOf(hs) - 2.9) < 0.1, `the lower roof's eave, not the higher one's nor a wall's stray return (${eaveOf(hs)})`);
  const plain = Array.from({ length: 30 }, (_, i) => 3 + i * 0.03);
  assert.ok(Math.abs(eaveOf(plain) - 3.1) < 0.2, `a plain roof's eave is its low edge (${eaveOf(plain)})`);
  assert.equal(eaveOf([2, 3, 4]), 2, 'too few returns for a level: the old share');

  // a corner 1.2 m lower than the eave the lidar gave (4.2 m; the corner is at 3): refused alone, taken when the
  // lined-up map puts the corner there
  const places = [{ pos: [3, 1.4, -4.5], aim: C, ms: 1500 }, { pos: [7.5, 1.4, -5], aim: C, ms: 1500 }, { pos: [8.5, 1.4, -9], aim: C, ms: 1500 }, { pos: [6, 1.4, -11.5], aim: C, ms: 1500 }];
  const A = newSight({ eaveM: 4.2, groundY: 0 }); run(A, places);
  assert.ok(A.done && !A.done.ok && /below the roof edge the lidar has/.test(A.done.why), `refused, saying which way it is off (${A.done?.why}; ${A.say}; ${A.detail})`);
  const B = newSight({ eaveM: 4.2, groundY: 0, expect: { x: C[0] + 1, z: C[2] - 1 } }); run(B, places);
  assert.ok(B.done?.ok && Math.abs(B.done.eaveOffM + 1.2) < 0.1, `taken where the map places it (${B.done?.why || ''})`);
  const B2 = newSight({ eaveM: 4.2, groundY: 0, expect: { x: C[0] + 6, z: C[2] } }); run(B2, places);
  assert.ok(B2.done && !B2.done.ok, 'not where the map places it: still refused');
  // the eave's height handed in (from a corner already marked) is used, not the ground under the phone
  const D = newSight({ eaveM: 3, groundY: 0.9, eaveY: C[1] }); run(D, [{ pos: [0, 1.4, 0], aim: C, ms: 1500 }, { pos: [5.5, 1.4, -1], aim: C, ms: 1500 }]);
  assert.ok(D.done?.ok, `the eave's own height beats a wrong ground (${D.done?.why || ''})`);
  // the step has a direction, and it follows the way the phone goes
  const E = newSight({ eaveM: 3, groundY: 0 }); const { said } = run(E, [{ pos: [0, 1.4, 0], aim: C, ms: 1500 }, { pos: [-5.5, 1.4, -1], aim: C, ms: 1500 }]);
  assert.ok(said.some((x) => /Step to your left/.test(x)), `walking left, it says left (${said.join(' | ')})`);
  console.log('roof-corner (the lower eave, the placed corner, the step\'s direction): ok');
}
