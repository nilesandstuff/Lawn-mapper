/**
 * MADE-UP YARDS WHOSE WALLS ARE KNOWN, for the self-test of the wall faces' step 0 (docs/TWIN-TUNING.md 6.127; wall-faces.mjs --selftest, scan/test/wall-faces.test.js). Nothing of a lot is in them.
 * yard(): the 3D file as together-file.js gives it, lengths in INCHES here and written as cm: walls with true thickness (near and far looks, filled haze either side), a walk's own shift, turn and bow on each wall, clumped strays, windows, a wall with a slight
 * slant, a jog, corners; hedges, a fence, a car, a rail, a wood pile, bushes; ground. nowalls: the same with no building, and every thing as often called built as the option says. It is the second design's yard of 6.127 (5), drawn by the same lots.
 * one(): a single straight wall set exactly where it is said. of(): what stands at a place. write(): the file as surfaces.py writes it.
 */
import { gzipSync } from 'node:zlib';

export const rng = (s) => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const D = Math.PI / 180;
export function yard(seed, o = {}) {
  o = { walks: 6, sure: .68, shiftSure: .8, shiftBad: 8, walkSd: 2.6, walkBad: 9, turn: 7.7, bow: 4, haze: 1, clump: .07, things: 1, apart: 0, once: 1, nowalls: 0, slant: 3, misname: 1, ground: .8, leak: .03, lone: .5, ...o };
  const r = rng(seed * 7919 + 13), N = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()), U = (a, b) => a + (b - a) * r(), F = 12;
  const dots = [];      // x y z kind used walk depth-class
  const put = (x, y, z, kind, used, w, q = 1) => { if (z > 0) dots.push([x, y, z, kind, used, w, q]); };
  const walls = [], things = [];
  // buildings as corner lists (ft), counter-clockwise, so the outside is to the right of each side going ccw
  const turn = (P, a, cx, cy) => P.map(([x, y]) => [(x * Math.cos(a) - y * Math.sin(a) + cx) * F, (x * Math.sin(a) + y * Math.cos(a) + cy) * F]);
  const a0 = U(0, 90) * D, s0 = Math.tan(o.slant * D);
  const house = turn([[0, 0], [16, 0], [16, 2], [30, 2], [30, 2 + 0], [44, 2 + 14 * s0], [44, 26], [20, 26], [20, 34], [0, 34]].filter((p, i, a) => !i || p[0] !== a[i - 1][0] || p[1] !== a[i - 1][1]), a0, 60, 60);
  const garage = turn([[0, 0], [22, 0], [22, 20], [0, 20]], a0 + U(-25, 25) * D, 60 - 40 * Math.cos(a0) + 10, 60 - 40 * Math.sin(a0) - 30);
  const shed = turn([[0, 0], [10, 0], [10, 8], [0, 8]], U(0, 90) * D, 60 + 62 * Math.cos(a0 + .6), 60 + 62 * Math.sin(a0 + .6));
  const B = o.nowalls ? [] : [house, garage, shed]; let id = 0;
  B.forEach((P, b) => P.forEach((p, i) => { const q = P[(i + 1) % P.length], L = Math.hypot(q[0] - p[0], q[1] - p[1]); walls.push({ id: id++, b, x: p[0], y: p[1], ux: (q[0] - p[0]) / L, uy: (q[1] - p[1]) / L, L, tall: b === 2 ? 84 : 108 }); }));
  for (const w of walls) { w.nx = w.uy; w.ny = -w.ux; }      // outward
  const inside = (x, y, m = 0) => B.some((P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [xi, yi] = P[i], [xj, yj] = P[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; });
  // ---- a flat standing thing seen by the walks
  const sheet = (w, kinds, k) => {
    const wins = []; for (let t = 30; t + 60 < w.L && k.win; t += U(70, 130)) wins.push([t, t + U(28, 42), 36, 78]);
    const bad = r() > o.sure, all = N() * (bad ? o.shiftBad : o.shiftSure); w.all = all; w.wins = wins;
    let who = [...Array(o.walks).keys()].filter(() => r() < .72); if (!who.length) who = [Math.floor(r() * o.walks)]; if (w.once) who = [who[0]];
    w.who = who;
    for (const q of who) {
      const sd = r() < .25 ? o.walkBad : o.walkSd, off = all + N() * sd + (o.apart ? (q % 2 ? o.apart / 2 : -o.apart / 2) : 0), tr = N() * o.turn / 1.35 / 2 * (sd > o.walkSd ? 1.4 : .7), bo = (N() * o.bow / 2 + (r() < .7 ? 1 : -1) * 1.0) * (sd > o.walkSd ? 1 : .6), near = r() < .55;
      const a = r() < .5 ? 0 : U(0, .45) * w.L, b = r() < .5 ? w.L : U(.55, 1) * w.L, s = near ? U(2.2, 3.5) : U(4.5, 8);
      const n = (b - a) / F * (w.tall / F) * k.dense * (near ? 1 : .7);
      for (let i = 0; i < n; i++) {
        const t = U(a, b), z = U(0, w.tall), v = 2 * t / w.L - 1, glass = wins.some((g) => t > g[0] && t < g[1] && z > g[2] && z < g[3]);
        let d = off + tr * v + bo * (1 - v * v) + N() * s, t1 = t; if (glass) { if (r() < .7) continue; d = -Math.abs(N()) * 30 - 6; }
        put(w.x + w.ux * t1 + w.nx * d, w.y + w.uy * t1 + w.ny * d, z, kinds(t, z), 2, q, near ? 2 : 1);
      }
      // filled haze either side, heavier behind, in broad lumps
      const m = n * .55 * o.haze, lump = [...Array(Math.ceil(m / 25))].map(() => [U(a, b), U(0, w.tall), (r() < .6 ? -1 : 1) * Math.abs(N()) * 20]);
      for (let i = 0; i < m; i++) { const l = lump[i % lump.length]; put(w.x + w.ux * (l[0] + N() * 9) + w.nx * (l[2] + N() * 7), w.y + w.uy * (l[0] + N() * 9) + w.ny * (l[2] + N() * 7), l[1] + N() * 12, kinds(l[0], l[1]), 2, q, 0); }
    }
    // clumps thicker than the wall: a stretch where more dots stand 1 to 2.5 ft off than on the wall
    for (let t = 24; t < w.L; t += 48) if (r() < o.clump * (k.clump ?? 1)) { const d = (r() < .6 ? -1 : 1) * U(12, 30), q = who[Math.floor(r() * who.length)], n = 4 * w.tall / F * 42; for (let i = 0; i < n; i++) { const tt = t + U(-26, 26), dd = d + N() * 3.5 + (tt - t) * .1; put(w.x + w.ux * tt + w.nx * dd, w.y + w.uy * tt + w.ny * dd, U(0, w.tall), 8, 2, q, 0); } }
  };
  const once = o.once && walls.length ? 7 : -1; if (once >= 0) walls[once].once = true;
  for (const w of walls) sheet(w, () => (r() < .93 ? 8 : 7), { win: w.b < 2, dense: 26 });
  // ---- things that are no walls
  const free = (x, y, m = 30) => !B.some((P) => P.some(([a, b], i) => { const q = P[(i + 1) % P.length], L = Math.hypot(q[0] - a, q[1] - b), t = Math.max(0, Math.min(1, ((x - a) * (q[0] - a) + (y - b) * (q[1] - b)) / L / L)); return Math.hypot(x - a - t * (q[0] - a), y - b - t * (q[1] - b)) < m; })) && !inside(x, y);
  const spot = (m) => { for (let i = 0; i < 400; i++) { const x = U(0, 130) * F, y = U(0, 130) * F; if (free(x, y, m)) return [x, y]; } return [0, 0]; };
  const lumpy = (name, L, T, H, built, dense, soft) => {
    const [x, y] = spot(name === 'rail' ? 60 : 200), a = U(0, 180) * D, ux = Math.cos(a), uy = Math.sin(a); things.push({ name, x, y, ux, uy, L, T });
    const ph = [U(0, 6), U(0, 6), U(0, 6)]; const zone = [...Array(Math.ceil(L / 24))].map(() => r() < built * o.misname);
    for (let q = 0; q < o.walks; q++) { if (r() > .7) continue; const ox = N() * 3, oy = N() * 3;
      for (const side of [1, -1]) { if (r() < .35) continue; const n = L / F * H / F * dense;
        for (let i = 0; i < n; i++) { const t = U(-L / 2, L / 2), z = U(0, H), deep = Math.abs(N()) * soft, d = side * (T / 2 * (name === 'car' ? (Math.sqrt(Math.max(0, 1 - Math.pow(Math.abs(2 * t / L), 4))) * (z > 36 ? .78 : 1)) : 1) + (soft > 3 ? 4 * Math.sin(t / 14 + ph[0]) + 3 * Math.sin(z / 11 + ph[1]) : 0) - deep) + N() * 3.5, k = zone[Math.max(0, Math.min(zone.length - 1, Math.floor((t + L / 2) / 24)))] ? 8 : name === 'hedge' ? 2 : 7;
          put(x + ux * t - uy * d + ox, y + uy * t + ux * d + oy, z, k, k === 8 ? 2 : 0, q, 1); } } }
  };
  if (o.things) {
    lumpy('hedge', U(18, 34) * F, 36, 50, .3, 26, 6); lumpy('tall hedge', U(18, 30) * F, 40, 90, .35, 26, 6);
    lumpy('car', 15 * F, 70, 58, .7, 30, 1); lumpy('wood pile', 8 * F, 20, 48, .8, 26, 3); lumpy('rail', 14 * F, 3, 40, .7, 14, 1);
    { const [x, y] = spot(120), a = U(0, 180) * D, L = U(30, 50) * F, w = { x, y, ux: Math.cos(a), uy: Math.sin(a), L, tall: 72 }; w.nx = w.uy; w.ny = -w.ux; const z = [...Array(Math.ceil(L / 48))].map(() => r() < .45 * o.misname); things.push({ name: 'fence', x: x + w.ux * L / 2, y: y + w.uy * L / 2, ux: w.ux, uy: w.uy, L, T: 3 }); sheet(w, (t) => (z[Math.max(0, Math.min(z.length - 1, Math.floor(t / 48)))] ? 8 : 7), { win: false, dense: 24, clump: 0 }); }
    for (let i = 0; i < 9; i++) { const w = walls.length && r() < .5 ? walls[Math.floor(r() * walls.length)] : null; let [x, y] = spot(60); if (w) { const t = U(0, w.L), d = U(18, 70); x = w.x + w.ux * t + w.nx * d; y = w.y + w.uy * t + w.ny * d; } things.push({ name: 'bush', x, y, ux: 1, uy: 0, L: 40, T: 40 }); const n = 500, b = r() < .5 * o.misname; for (let j = 0; j < n; j++) { const u = U(0, 2 * Math.PI), R = 20 + N() * 4; put(x + R * Math.cos(u), y + R * Math.sin(u), U(0, 48), b ? 8 : 2, b ? 2 : 0, Math.floor(r() * o.walks), 0); } }
    for (let i = 0; i < 12; i++) { const [x, y] = spot(24), q = Math.floor(r() * o.walks), a = U(0, 180) * D, n = U(80, 420), s = [U(4, 16), U(3, 8)]; for (let j = 0; j < n; j++) { const u = N() * s[0], v = N() * s[1]; put(x + u * Math.cos(a) - v * Math.sin(a), y + u * Math.sin(a) + v * Math.cos(a), U(0, 80), 8, 2, q, 0); } }
  }
  // ---- ground, both sides of what stands free; a little named ground inside (through doors and glass)
  for (let i = 0; i < 130 * 130; i++) { const gx = (i % 130) * F, gy = Math.floor(i / 130) * F, io = inside(gx + 6, gy + 6); if (r() > (io ? o.leak : o.ground)) continue; if (o.oneside && things.some((h) => { const X = gx + 6 - h.x, Y = gy + 6 - h.y, t = X * h.ux + Y * h.uy, d = Y * h.ux - X * h.uy; return Math.abs(t) < h.L / 2 + 12 && d > 0 && d < 130; })) continue; for (let j = 0; j < 14; j++) put(gx + U(0, F), gy + U(0, F), Math.abs(N()) * 2.5 + .1, 1, 1, Math.floor(r() * o.walks)); }
  // ---- one dot a 3 in cube, over all walks; then what the other looks say of each, by how many dots of OTHER walks stand within 4 in beside how many looked (rough)
  const S = new Map(); for (let i = dots.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [dots[i], dots[j]] = [dots[j], dots[i]]; }
  const nb = new Map(), kk = (a, b, c) => ((a + 2048) * 8192 + b + 2048) * 64 + c;
  for (const d of dots) { const k = kk(Math.floor(d[0] / 3), Math.floor(d[1] / 3), Math.min(63, Math.floor(d[2] / 3))); if (!S.has(k)) S.set(k, d); const q = kk(Math.floor(d[0] / 6), Math.floor(d[1] / 6), Math.min(63, Math.floor(d[2] / 12))); const e = nb.get(q) || nb.set(q, [0, 0]).get(q); e[0]++; e[1] |= 1 << d[5]; }
  const keep = [...S.values()].sort((a, b) => a[5] - b[5]), n = keep.length, pos = new Int16Array(n * 3), col = new Uint8Array(n * 4), used = new Uint8Array(n), over = new Uint8Array(n), seen = new Uint8Array(n), asked = new Uint8Array(n), cnt = Array(o.walks).fill(0), mx = 65 * F, my = 65 * F;
  keep.forEach((d, i) => {
    pos[i * 3] = Math.round((d[0] - mx) * 2.54); pos[i * 3 + 1] = Math.round((d[1] - my) * 2.54); pos[i * 3 + 2] = Math.round(d[2] * 2.54); col[i * 4] = 150; col[i * 4 + 1] = 140; col[i * 4 + 2] = 130; col[i * 4 + 3] = d[3]; used[i] = d[4]; over[i] = Math.min(255, Math.round(d[2] * .254)); cnt[d[5]]++;
    const e = nb.get(kk(Math.floor(d[0] / 6), Math.floor(d[1] / 6), Math.min(63, Math.floor(d[2] / 12)))), m = e[0]; seen[i] = Math.min(255, 1 + Math.floor(m / 3)); asked[i] = r() < o.lone ? 255 : Math.round(200 * Math.max(0, Math.min(1, m / 22 + N() * .18)));
  });
  let at = 0; const W = cnt.map((c, q) => { const w = { id: String(1700000000001 + q), n: c, start: at }; at += c; return w; });
  const cellM = .3048, i0 = -80, j0 = -80, T = { hdr: { n, middle: [0, 0], grid: { i0, j0, w: 160, h: 160, cellM }, asked: 1, over: 1, seen: 1, walks: W.map(({ id, n }) => ({ id, n })) }, walks: W, pos, col, used, over, seen, asked };
  for (const w of walls) { w.x -= mx; w.y -= my; } for (const t of things) { t.x -= mx; t.y -= my; }
  return { T, walls, things };
}

/** what a place on a face stands on, the face running along dx, dy: the wall it is of and how far off it (in, + out), else a thing's name, else what is left */
export function of(Y, x, y, dx, dy, most = 36) {
  let b = null; for (const w of Y.walls) { const X = x - w.x, Z = y - w.y, t = X * w.ux + Z * w.uy, d = X * w.nx + Z * w.ny; if (t < -6 || t > w.L + 6 || Math.abs(dx * w.ux + dy * w.uy) < .94 || Math.abs(d) > most) continue; if (!b || Math.abs(d) < Math.abs(b.d)) b = { w, d, t }; }
  if (b) return b; for (const h of Y.things) { const X = x - h.x, Z = y - h.y, t = X * h.ux + Z * h.uy, d = Z * h.ux - X * h.uy; if (Math.abs(t) < h.L / 2 + 12 && Math.abs(d) < h.T / 2 + 18) return { what: h.name }; } return { what: 'no wall' };
}
/** ONE WALL, set exactly: from x, y (in) for L in, turned `turn` degrees, leaning `lean` in an in of height about 4 ft up, `tall` in high; kind its dots' name, ground on one side or both (`sides`), `other` the share of its dots named a plant */
export function one({ x = 40, y = -25, turn = 33, L = 300, tall = 108, lean = .03, kind = 8, sides = 1, seed = 5, loose = 1.5, other = 0 } = {}) {
  const r = rng(seed), N = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()), c = Math.cos(turn * D), s = Math.sin(turn * D), P = [], put = (t, d, z, k, u) => P.push([x + c * t + s * d, y + s * t - c * d, z, k, u]);
  for (let i = 0; i < L / 12 * tall / 12 * 24; i++) { const z = r() * tall; put(r() * L, N() * loose + lean * (z - 48), z, r() < other ? 2 : kind, 2); }
  for (const side of sides === 2 ? [1, -1] : [1]) for (let i = 0; i < L / 12 * 12 * 14; i++) put(r() * L, side * (12 + r() * 72), Math.abs(N()) * 2, 1, 1);
  const n = P.length, T = { hdr: { n, middle: [0, 0], grid: { i0: -80, j0: -80, w: 160, h: 160, cellM: .3048 }, asked: 1, over: 1, seen: 1, walks: [{ id: '1700000000001', n }] }, walks: [{ id: '1700000000001', n, start: 0 }], pos: new Int16Array(n * 3), col: new Uint8Array(n * 4), used: new Uint8Array(n), over: new Uint8Array(n), seen: new Uint8Array(n).fill(5), asked: new Uint8Array(n).fill(180) };
  P.forEach(([a, b, z, k, u], i) => { T.pos.set([a * 2.54, b * 2.54, z * 2.54].map(Math.round), i * 3); T.col.set([150, 140, 130, k], i * 4); T.used[i] = u; T.over[i] = Math.round(z * .254); }); return { T, x, y, turn, L, lean };
}
/** the same file with dots more, [east, north, height over the ground (cm), name, use], in its last walk */
export function more(T, P) {
  const n = T.hdr.n + P.length, g = (a, k) => { const b = new a.constructor(n * k); b.set(a); return b; }, last = (w, i, a) => (i === a.length - 1 ? { ...w, n: w.n + P.length } : w), o = { ...T, hdr: { ...T.hdr, n, walks: T.hdr.walks.map(last) }, walks: T.walks.map(last), pos: g(T.pos, 3), col: g(T.col, 4), used: g(T.used, 1), over: g(T.over, 1), seen: g(T.seen, 1), asked: g(T.asked, 1) };
  P.forEach(([a, b, z, k, u], q) => { const i = T.hdr.n + q; o.pos.set([a, b, z], i * 3); o.col.set([150, 140, 130, k], i * 4); o.used[i] = u; o.over[i] = Math.min(255, Math.round(z / 10)); o.seen[i] = 5; o.asked[i] = 200; }); return o;
}
/** the file, zipped as the map writes it; more: put over its header; under: the map's squares and the lidar's, a byte a square each (none: empty) */
export function write(T, more = {}, under = null) {
  const pad = (b) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4)]), raw = (a) => pad(Buffer.from(a.buffer, a.byteOffset, a.byteLength)), h = Buffer.from(JSON.stringify({ ...T.hdr, ...more })), head = Buffer.alloc(8), cells = Buffer.alloc(T.hdr.grid.w * T.hdr.grid.h); head.write('MCL1'); head.writeUInt32LE(h.length, 4);
  return gzipSync(Buffer.concat([pad(Buffer.concat([head, h])), raw(T.pos), raw(T.col), raw(T.used), pad(under ? Buffer.from(under[0]) : cells), pad(under ? Buffer.from(under[1]) : cells), raw(T.over), raw(T.seen), raw(T.asked)]));
}
