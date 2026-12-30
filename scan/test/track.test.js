// scan/lib/track.js: the pure parts of the tracking interface. node scan/test/track.test.js
import assert from 'node:assert/strict';
import { rankHits, trackingOf8w, engineChoice, CROSS, worldPointsOf, depthTypeOf } from '../lib/track.js';

// the crosshair is the exact centre, so one hit test serves both engines
assert.deepEqual(CROSS, { x: 0.5, y: 0.5 });

// 8th Wall's hit estimates: a found surface first, then an estimated one, then the nearest point; noise dropped
{
  const from = { x: 0, y: 1.5, z: 0 };
  const r = rankHits([
    { type: 'FEATURE_POINT', position: { x: 0, y: 0, z: -2 }, distance: 2.5 },
    { type: 'ESTIMATED_SURFACE', position: { x: 0, y: 0, z: -2.1 }, distance: 2.6 },
    { type: 'FEATURE_POINT', position: { x: 0, y: 0, z: -1 }, distance: 1.8 },
  ], from);
  assert.equal(r.type, 'ESTIMATED_SURFACE');
  const pts = rankHits([
    { type: 'FEATURE_POINT', position: { x: 0, y: 0, z: -2 }, distance: 2.5 },
    { type: 'FEATURE_POINT', position: { x: 0, y: 0, z: -1 }, distance: 1.8 },
  ], from);
  assert.equal(pts.distance, 1.8, 'the nearest point');
  assert.equal(rankHits([{ type: 'FEATURE_POINT', position: { x: 0, y: 0, z: -0.1 }, distance: 0.1 }], from), null, 'too close is noise');
  assert.equal(rankHits([{ type: 'FEATURE_POINT', position: { x: 0, y: 0, z: -40 }, distance: 40 }], from), null, 'too far is noise');
  assert.equal(rankHits([], from), null);
  assert.equal(rankHits(null, from), null);
  const noD = rankHits([{ type: 'DETECTED_SURFACE', position: { x: 0, y: 0, z: -2 } }], from);
  assert.ok(Math.abs(noD.distance - 2.5) < 1e-9, 'a distance worked out from the camera when the engine gives none');
}
// the engine's two words for tracking, and what they mean to us
{
  assert.equal(trackingOf8w('NORMAL', 'UNSPECIFIED'), 'normal');
  assert.equal(trackingOf8w('LIMITED', 'INITIALIZING'), 'lost');
  assert.equal(trackingOf8w('LIMITED', 'UNSPECIFIED'), 'limited');
}
// which engines to offer
{
  assert.deepEqual(engineChoice({ hasXR: true, has8w: true }), { offered: ['webxr', '8thwall'], start: 'webxr' });
  assert.deepEqual(engineChoice({ hasXR: false, has8w: true, ios: true }), { offered: ['8thwall'], start: '8thwall' });
  assert.deepEqual(engineChoice({ hasXR: true, has8w: true, prefer: '8thwall' }), { offered: ['webxr', '8thwall'], start: '8thwall' });
  assert.deepEqual(engineChoice({ hasXR: false, has8w: false, ios: true }), { offered: [], start: null, why: 'no8w-ios' });
  assert.deepEqual(engineChoice({}), { offered: [], start: null, why: 'none' });
}
// 8th Wall's world points: confident, finite ones, as plain session points
{
  const w = worldPointsOf([{ confidence: 0.9, position: { x: 1, y: 0.2, z: -3 } }, { confidence: 0.2, position: { x: 2, y: 0, z: -1 } }, { confidence: 0.8, position: { x: NaN, y: 0, z: 0 } }, { x: 0.5, y: 1, z: -2 }]);
  assert.deepEqual(w, [{ x: 1, y: 0.2, z: -3 }, { x: 0.5, y: 1, z: -2 }]);
  assert.deepEqual(worldPointsOf(null), []);
}
// the depth type is the session's (the spec), not the frame's
assert.equal(depthTypeOf({ depthType: 'raw', depthUsage: 'cpu-optimized', depthDataFormat: 'luminance-alpha' }), 'raw (cpu-optimized, luminance-alpha)');
assert.equal(depthTypeOf({ depthType: 'smooth' }), 'smooth');
assert.match(depthTypeOf({ depthType: null }), /^not said/);
assert.match(depthTypeOf({}), /^not said/);
console.log('track: ok');

// bridge 5: the app's occlusion picture ("w,h,t,<base64 bytes>") as the drawer takes it
{
  const { occFromBridge } = await import('../lib/track.js');
  const bytes = Uint8Array.from([0, 1, 128, 255, 7, 9]);
  const o = occFromBridge(`3,2,12.5,${Buffer.from(bytes).toString('base64')}`, 51);
  assert.deepEqual([o.w, o.h, o.t, o.range], [3, 2, 12.5, 51]); assert.deepEqual(Array.from(o.data), Array.from(bytes));
  assert.equal(occFromBridge('', 51), null); assert.equal(occFromBridge('3,3,1,AAAA', 51), null, 'a picture of the wrong size is refused');
  console.log('track (occlusion picture): ok');
}

// THE APP'S PICTURE WITHOUT UNPACKING ALL OF IT (2026-11-25): one pixel read from its own letters of base64 is the
// pixel the whole unpacking gives, at every offset's remainder
{ const { pictureOf } = await import('../lib/track.js');
  const w = 7, h = 5, raw = new Uint8Array(w * h * 4); for (let i = 0; i < raw.length; i++) raw[i] = (i * 37 + 11) & 255;
  const b64 = (u) => Buffer.from(u).toString('base64');
  const str = `{"w":${w},"h":${h},"t":1.5,"view":[1,0,0,0],"proj":[2,0,0,0],"rgba":"${b64(raw)}","jpeg":"${b64(Uint8Array.from([255, 216, 1, 2, 3]))}"}`;
  const g = pictureOf(str);
  assert.equal(g.w, w); assert.equal(g.h, h); assert.deepEqual(g.proj, [2, 0, 0, 0]);
  for (let k = 0; k < w * h; k++) assert.deepEqual(g.rgb(k), [raw[k * 4], raw[k * 4 + 1], raw[k * 4 + 2]], `pixel ${k}`);
  assert.deepEqual([...g.pixels], [...raw], 'and the whole, when asked for');
  const jb = new Uint8Array(await (await g.blob).arrayBuffer()); assert.deepEqual([...jb], [255, 216, 1, 2, 3]);
  assert.equal(pictureOf('null'), null); assert.equal(pictureOf(''), null); }
console.log('track (the app\'s picture, a pixel at a time): ok');
// bridge 9: a small RGBA under a full-size picture: a pixel asked for by its place in the full picture comes from the small one
{ const { pictureOf } = await import('../lib/track.js');
  const raw = Uint8Array.from([10, 11, 12, 255, 20, 21, 22, 255, 30, 31, 32, 255, 40, 41, 42, 255]);   // 2 x 2
  const g = pictureOf(`{"w":8,"h":8,"t":0,"rw":2,"rh":2,"view":[1],"proj":[1],"rgba":"${Buffer.from(raw).toString('base64')}","jpeg":"AA=="}`);
  assert.deepEqual(g.rgb(0), [10, 11, 12]); assert.deepEqual(g.rgb(7), [20, 21, 22]); assert.deepEqual(g.rgb(7 * 8), [30, 31, 32]); assert.deepEqual(g.rgb(63), [40, 41, 42]);
  assert.equal(g.pw, 2); assert.equal(g.w, 8); }
console.log('track (a small picture under a full one): ok');

// THE DEPTH READ ONCE FOR EACH PICTURE THE APP HAS (2026-12-30; docs/SCAN-PLAN.md 214)
{ const { depthFromGrid, gridKeeper } = await import('../lib/track.js');
  const nx = 4, ny = 3, d = [1, 2, 0, 40, 5, 6, 7, 8, 9, 10, 11, 12], c = [10, 60, 200, 200, 51, 50, 255, 0, 90, 90, 90, 90];
  let t = 1, reads = [];
  // as Snapshots.kt gridJson: no point where there is no depth or the confidence is under the cut; depth and confidence always
  const app = (cut) => { reads.push(cut); return { kind: 'raw', nx, ny, w: 9, h: 9, t, d, c, p: d.flatMap((z, k) => (z <= 0 || c[k] < cut ? [null, null, null] : [k, -k, -z])), l: d.map((_, k) => k), lc: c }; };
  const same = (a, b, what) => { for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) for (const f of ['at', 'm', 'conf', 'label', 'labelConf']) assert.deepEqual(a[f]((i + 0.5) / nx, (j + 0.5) / ny), b[f]((i + 0.5) / nx, (j + 0.5) / ny), `${what}: ${f} ${i},${j}`); };
  same(depthFromGrid(app(0), 0.4, 30, 51), depthFromGrid(app(51), 0.4, 30), 'a whole read cut here is the app\'s own cut');
  const K = gridKeeper({ cut: 51, read: app, stamp: () => `raw ${t}` });
  reads = [];
  const a = K.get(); assert.equal(K.get(), a); assert.deepEqual(reads, [51], 'one read while the app has the same picture');
  assert.equal(K.all(), null, 'the weak cells were left out: not to be had from it');
  t = 2; const b = K.get(true); assert.deepEqual(reads, [51, 0]); same(b, depthFromGrid(app(51), 0.4, 30), 'read whole, the live grid is the same');
  same(K.all(), depthFromGrid(app(0), 0.4, 30), 'and the whole of it is there too'); reads = [];
  assert.equal(K.get(), b); assert.deepEqual(reads, []);
  t = 3; K.get(); K.get(true); assert.deepEqual(reads, [51, 0], 'asked for whole after a cut read: read again');
  // no picture yet, then one; and an app that cannot say which picture it has is read every time
  let has = false; const L = gridKeeper({ cut: 51, read: (x) => (has ? app(x) : null), stamp: () => (has ? 'raw 3' : null) });
  assert.equal(L.get(), null); has = true; assert.ok(L.get());
  const M = gridKeeper({ cut: 51, read: app, stamp: () => null }); reads = []; M.get(); M.get(); assert.equal(reads.length, 2);
  console.log('track (one read a depth picture): ok');
}
