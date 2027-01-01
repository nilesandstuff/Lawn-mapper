// A picture's depth put into the picture's own frame (scan/lib/keyframe.js).
import assert from 'node:assert';
import { createHash } from 'node:crypto';
import { intoPicture, invert, centreOf, turnBetween, frameRing, frameFrom } from '../lib/keyframe.js';

const persp = (fovy, aspect, n, f) => { const t = 1 / Math.tan(fovy / 2); return [t / aspect, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, (2 * f * n) / (n - f), 0]; };
// a camera at c, turned yaw about the vertical: its view matrix (session to camera), column-major
const viewOf = (c, yaw) => { const s = Math.sin(yaw), k = Math.cos(yaw); const R = [k, 0, -s, 0, 1, 0, s, 0, k]; /* camera-to-world rows */
  const w2c = [R[0], R[3], R[6], R[1], R[4], R[7], R[2], R[5], R[8]]; // transpose
  const t = [-(w2c[0] * c.x + w2c[1] * c.y + w2c[2] * c.z), -(w2c[3] * c.x + w2c[4] * c.y + w2c[5] * c.z), -(w2c[6] * c.x + w2c[7] * c.y + w2c[8] * c.z)];
  return [w2c[0], w2c[3], w2c[6], 0, w2c[1], w2c[4], w2c[7], 0, w2c[2], w2c[5], w2c[8], 0, t[0], t[1], t[2], 1]; };
const nx = 36, ny = 64, proj = persp((60 * Math.PI) / 180, nx / ny, 0.1, 100);

// a scene: a wall 4 m ahead (z = -4) below the horizon line y = 0.5, sky above. A camera's grid of it:
function gridOf(view) {
  const iP = invert(proj), iV = invert(view), C = centreOf(view);
  const mul = (m, x, y, z, w) => [m[0] * x + m[4] * y + m[8] * z + m[12] * w, m[1] * x + m[5] * y + m[9] * z + m[13] * w, m[2] * x + m[6] * y + m[10] * z + m[14] * w, m[3] * x + m[7] * y + m[11] * z + m[15] * w];
  const hit = (x, y) => {
    const u = 2 * x - 1, v = 1 - 2 * y, a = mul(iP, u, v, -1, 1), b = mul(iP, u, v, 1, 1);
    const d = mul(iV, b[0] / b[3] - a[0] / a[3], b[1] / b[3] - a[1] / a[3], b[2] / b[3] - a[2] / a[3], 0);
    if (d[2] >= -1e-6) return null;
    const s = (-4 - C.z) / d[2], p = { x: C.x + s * d[0], y: C.y + s * d[1], z: -4 };
    return p.y < 0.5 ? p : null;
  };
  const cell = (x, y) => [(Math.min(nx - 1, Math.floor(x * nx)) + 0.5) / nx, (Math.min(ny - 1, Math.floor(y * ny)) + 0.5) / ny];
  return { at: (x, y) => hit(...cell(x, y)), conf: () => 1, label: (x, y) => (hit(...cell(x, y)) ? 'building' : 'sky'), labelConf: () => 1 };
}

// 1. the same frame: every cell keeps its own distance and label
{
  const V = viewOf({ x: 0, y: 0, z: 0 }, 0), src = gridOf(V), out = intoPicture(src, { view: V, proj }, { view: V, proj }, nx, ny);
  let bad = 0, n = 0;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const p = src.at((i + 0.5) / nx, (j + 0.5) / ny), k = j * nx + i;
    if (p) { n++; if (Math.abs(out.dist[k] - Math.hypot(p.x, p.y, p.z)) > 1e-3) bad++; }
    else if (out.dist[k]) bad++;
    if (out.label[k] !== (p ? 'building' : 'sky')) bad++;
  }
  assert.ok(n > 500 && bad === 0, `the same frame changes nothing (${bad} of ${n})`);
}

// 2. the depth frame turned 6 degrees and a foot to the side of the picture's: written cell for cell the wall's edge
//    is off by cells; put into the picture's frame it agrees with what the picture's own camera would see
{
  const Vp = viewOf({ x: 0, y: 0, z: 0 }, 0), Vd = viewOf({ x: 0.3, y: 0, z: 0 }, (6 * Math.PI) / 180);
  assert.ok(Math.abs(turnBetween(Vp, Vd) - 6) < 1e-3);
  const src = gridOf(Vd), truth = gridOf(Vp), out = intoPicture(src, { view: Vd, proj }, { view: Vp, proj }, nx, ny);
  let seen = 0, right = 0, labels = 0, labelsRight = 0, naive = 0, both = 0;
  for (let j = 2; j < ny - 2; j++) for (let i = 2; i < nx - 2; i++) {
    const x = (i + 0.5) / nx, y = (j + 0.5) / ny, k = j * nx + i, p = truth.at(x, y);
    const want = p ? Math.hypot(p.x, p.y, p.z) : 0;
    if (out.dist[k] && want) { seen++; if (Math.abs(out.dist[k] - want) < 0.05 * want) right++; }
    if (out.label[k] != null) { labels++; if (out.label[k] === (p ? 'building' : 'sky')) labelsRight++; }
    const q = src.at(x, y);      // the old way: the depth frame's cell taken as the picture's
    if (q && want) { both++; if (Math.abs(Math.hypot(q.x, q.y, q.z) - want) < 0.01 * want) naive++; }
  }
  assert.ok(seen > 400 && right / seen > 0.97, `distances right in the picture's frame (${right} of ${seen})`);
  assert.ok(labels > 1200 && labelsRight / labels > 0.95, `labels right (${labelsRight} of ${labels})`);
  assert.ok(naive / both < 0.5, 'the test has teeth: cell for cell, the distances are not the picture\'s');
}

// 3. the ring finds a frame by its time
{
  const r = frameRing(3), V = viewOf({ x: 0, y: 0, z: 0 }, 0);
  for (const t of [10, 43, 76, 110]) r.add(t, V, proj);
  assert.strictEqual(r.at(10), null);            // pushed out
  assert.strictEqual(r.at(76.4).t, 76);
  assert.strictEqual(r.at(90), null);
}
// 4. A SNAPSHOT SAYS BY ITSELF WHERE ITS CAMERA STOOD (docs/TWIN-TUNING.md 6.117): one flat wall alone, and ground with a wall, rounded
//    to the millimetre as the app rounds them; and points that fit no one camera are refused
{
  const V = viewOf({ x: 1.3, y: -0.2, z: 2.1 }, 0.7), iV = invert(V), iP = invert(proj), C = centreOf(V), r3 = (v) => Math.round(v * 1000) / 1000;
  const D = (depth, spoil = () => 0) => { const c = (x, y) => [Math.floor(x * nx), Math.floor(y * ny)]; return { kind: 'smooth', m: (x, y) => r3(depth(...c(x, y))), at: (x, y) => {
    const [i, j] = c(x, y), z = depth(i, j); if (!z) return null;
    const u = ((2 * (i + 0.5)) / nx - 1) / proj[0] * z, v = (1 - (2 * (j + 0.5)) / ny) / proj[5] * z, q = [u, v, -z, 1], p = [0, 1, 2].map((a) => r3(iV[a] * q[0] + iV[4 + a] * q[1] + iV[8 + a] * q[2] + iV[12 + a] + spoil(i, j, a)));
    return { x: p[0], y: p[1], z: p[2] }; } }; };
  for (const depth of [() => 4, (i, j) => (j > ny / 2 ? 1.4 / ((2 * (j + 0.5)) / ny - 1) * proj[5] : 6 + 0.05 * i), (i, j) => ((i + j) % 9 ? 0 : 3 + 0.1 * (j % 7))]) {
    const f = frameFrom(D(depth), proj, nx, ny), c = centreOf(f.view);
    assert.ok(turnBetween(f.view, V) < 0.05 && Math.hypot(c.x - C.x, c.y - C.y, c.z - C.z) < 0.003, `its own camera, ${turnBetween(f.view, V)} degrees and ${Math.hypot(c.x - C.x, c.y - C.y, c.z - C.z)} m off`);
  }
  assert.strictEqual(frameFrom(D(() => 4, (i, j, a) => 0.3 * ((i * 7 + j * 3 + a) % 5 - 2)), proj, nx, ny), null);
  assert.strictEqual(frameFrom(D((i, j) => (i + j * nx < 20 ? 3 : 0)), proj, nx, ny), null);
}
// 7. MADE FASTER, NOT DIFFERENT (2026-12-30): a turned and moved picture of a scene of numbers, to the last bit what it was
//    before the small lists were taken out of it
{
  const proj=[1.9,0,0,0, 0,1.07,0,0, 0.01,-0.02,-1.002,-1, 0,0,-0.2,0];
  const cell=(x,y)=>[Math.floor(x*nx),Math.floor(y*ny)], q=(i,j,m)=>(i*31+j*17)%m;
  const src={ at:(x,y)=>{const [i,j]=cell(x,y),z=1+q(i,j,9)*0.75;return q(i,j,5)===0?null:{x:((2*(i+0.5))/nx-1)/1.9*z,y:(1-(2*(j+0.5))/ny)/1.07*z,z:-z};}, conf:(x,y)=>q(...cell(x,y),256)/255, label:(x,y)=>['sky','tree','building'][q(...cell(x,y),3)], labelConf:(x,y)=>q(...cell(x,y),200)/255 };
  const out=intoPicture(src,{view:[1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1],proj},{view:[0.96,0,0.28,0, 0,1,0,0, -0.28,0,0.96,0, 0.25,-0.125,0.5,1],proj},nx,ny,{far:65});
  const h=createHash('sha256');for(const a of [out.dist,out.conf,out.labelConf])h.update(Buffer.from(a.buffer));h.update(out.label.map(l=>l??'-').join());
  assert.deepEqual([out.n, out.lost, h.digest('hex').slice(0, 16)], [698, 981, 'da2831e47fd63a1f']);
}
console.log('keyframe: ok');
