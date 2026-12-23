/**
 * A WALK'S STRETCHES HELD TOGETHER ON THE MAP (core session, 2026-12-23; docs/TWIN-TUNING.md 6.7). Pure.
 *
 * refkeep.js placeOnShape gives every 15 m of a walk the turn and shift its own shapes ask for, by itself. Against the twin
 * (three walks laid in it by their photos) the walks so placed stood 10.8 in off in the middle, and the phone's own path,
 * laid down whole, 6.6: ARCore wanders half an inch to an inch a root second, and the stretches jitter by more than that.
 * So each stretch takes one turn and shift fitted to the answers of ALL the stretches within OVER_M of walking of it
 * either way, the nearer the more, a wild one outvoted; and never across a jump of the tracking, after which the phone
 * stands in another frame.
 */
export const OVER_M = 120;      // m of walking: the weight falls as a bell of this width (394 ft; 98 to 787 ft were tried)
const REACH_M = 30;             // no stretch speaks for a moment farther than this from its middle (twin-onref.mjs placerOf)

/** The track's records, tracked ones only: [[t s, odo m, x, y, z, state]] -> the walk's count of metres at each JUMP (the
 *  phone's place moved as no walker does, or tracking was lost and taken up elsewhere). A page that stalls stamps an old
 *  pose late and then catches up in one step: that is no jump (docs/SCAN-PLAN.md 59). The rule is tune_place.py read_path's. */
export function trackBreaks(recs) {
  const a = [], lost = []; let nl = 0;
  for (const r of [...recs].sort((p, q) => p[0] - q[0])) {
    if (!r.slice(0, 5).every(Number.isFinite)) continue;
    if ((r[5] ?? 0) >= 2) { nl++; continue; }
    if (a.length && r[0] - a[a.length - 1][0] <= 1e-6) continue;
    a.push(r); lost.push(nl);
  }
  const n = a.length; if (n < 12) return [];
  const med = (v) => { const s = [...v].sort((p, q) => p - q); return s.length ? (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2 : 0; };
  const dt = [], step = [], v = [], len = (p) => Math.hypot(p[0], p[1], p[2]);
  for (let i = 0; i + 1 < n; i++) { dt.push(a[i + 1][0] - a[i][0]); step.push([2, 3, 4].map((k) => a[i + 1][k] - a[i][k])); v.push(step[i].map((s) => s / Math.max(dt[i], 0.02))); }
  const off = step.map((s, i) => { const near = v.slice(Math.max(0, i - 5), i + 6), V = [0, 1, 2].map((k) => med(near.map((x) => x[k]))), T = Math.min(dt[i], 1.5); return len(s.map((x, k) => x - V[k] * T)); });
  const lone = [...off], gap = dt.map((x) => x > 0.35), could = dt.map(() => false), plain = [];
  for (let i = 0; i < gap.length; i++) if (!gap[i] && !(i && gap[i - 1])) plain.push(i);
  for (let g = 0; g + 1 < gap.length; g++) {
    if (!gap[g]) continue;
    const i = g + 1; let j = 0; while (j < plain.length && plain[j] < i) j++;
    const near = plain.slice(Math.max(0, j - 5), j + 5); if (!near.length) continue;
    const T = dt[i - 1] + dt[i], both = step[i - 1].map((x, k) => x + step[i][k]), V = [0, 1, 2].map((k) => med(near.map((q) => v[q][k])));
    const two = len(both.map((x, k) => x - V[k] * Math.min(T, 2.5)));
    off[i] = Math.min(off[i], two); off[i - 1] = Math.min(off[i - 1], Math.max(two, 0.1));
    could[i] = len(both) < 0.3 + 1.3 * Math.max(0.5, med(near.map((q) => len(v[q])))) * T;     // no farther than the walker could
  }
  const bar = Math.max(0.45, 6 * 1.4826 * med(lone)), out = [];
  for (let i = 0; i + 1 < n; i++) {
    const jump = off[i] > bar && len(v[i]) > 3 && !could[i];
    const gone = a[i + 1][1] - a[i][1] - Math.hypot(step[i][0], step[i][2]) > 8 || lost[i + 1] > lost[i] || dt[i] > 5;   // (the page adds 10 m to its count when the phone loses its place)
    if (jump || gone) out.push((a[i][1] + a[i + 1][1]) / 2);
  }
  return out;
}

/** The turn and shift (size `s` kept) that lays pts on to, weighted, wild ones outvoted. pts, to: [[x, y]] */
function laid(pts, to, w0, s) {
  let u = w0.map(() => 1), T = null;
  for (let it = 0; it < 10; it++) {
    let W = 0, ax = 0, ay = 0, bx = 0, by = 0;
    pts.forEach((p, i) => { const w = w0[i] * u[i]; W += w; ax += w * p[0]; ay += w * p[1]; bx += w * to[i][0]; by += w * to[i][1]; });
    ax /= W; ay /= W; bx /= W; by /= W;
    let c = 0, d = 0;
    pts.forEach((p, i) => { const w = w0[i] * u[i], X = p[0] - ax, Y = p[1] - ay, E = to[i][0] - bx, N = to[i][1] - by; c += w * (X * E + Y * N); d += w * (X * N - Y * E); });
    const theta = Math.atan2(d, c), C = Math.cos(theta) * s, S = Math.sin(theta) * s;
    T = { theta, tx: bx - (C * ax - S * ay), ty: by - (S * ax + C * ay), s };
    const e = pts.map((p, i) => Math.hypot(C * p[0] - S * p[1] + T.tx - to[i][0], S * p[0] + C * p[1] + T.ty - to[i][1]));
    const order = e.map((x, i) => [x, w0[i]]).sort((p, q) => p[0] - q[0]); let half = order.reduce((q, x) => q + x[1], 0) / 2, m = 0;
    for (const [x, w] of order) { m = x; half -= w; if (half <= 0) break; }
    const k = Math.max(0.3, 1.5 * m);
    u = e.map((x) => (it < 6 ? 1 / Math.max(1, x / k) : 1 / (1 + (x / k) ** 2)));
  }
  return T;
}

/**
 * wins: [{ c: metres walked at its middle, M: { theta, tx, ty, s } }] (session [x, -z] to the map), the matched stretches;
 * recs: the track's records as trackBreaks takes them. -> { windows: the same, held together (two more at each jump, one to
 * either side, so that the nearest is always one of its own part), breaks: how many }, or the stretches as they were when
 * there is too little to hold them by.
 */
export function holdStretches(wins, recs, { overM = OVER_M } = {}) {
  const W = [...wins].sort((a, b) => a.c - b.c);
  if (W.length < 3) return { windows: W, breaks: 0 };
  const breaks = trackBreaks(recs), part = (o) => { let k = 0; while (k < breaks.length && breaks[k] <= o) k++; return k; };
  // the walk's path, a pose a second, and where its own stretch puts each
  const path = []; let last = -Infinity;
  for (const r of [...recs].sort((a, b) => a[0] - b[0])) {
    if ((r[5] ?? 0) >= 2 || r[0] - last < 1 || !r.slice(0, 5).every(Number.isFinite)) continue;
    let best = null, bd = Infinity; for (const w of W) { const d = Math.abs(w.c - r[1]); if (d < bd) { bd = d; best = w; } }
    if (bd > REACH_M) continue;
    last = r[0]; const { theta, tx, ty, s = 1 } = best.M, c = Math.cos(theta) * s, n = Math.sin(theta) * s, x = r[2], y = -r[4];
    path.push({ o: r[1], k: part(r[1]), p: [x, y], q: [c * x - n * y + tx, n * x + c * y + ty] });
  }
  const sizes = W.map((w) => w.M.s ?? 1).sort((a, b) => a - b), size = sizes[sizes.length >> 1];
  const at = (c, k) => {
    const near = path.filter((x) => x.k === k && Math.exp(-0.5 * ((x.o - c) / overM) ** 2) > 1e-3);
    return near.length >= 8 ? laid(near.map((x) => x.p), near.map((x) => x.q), near.map((x) => Math.exp(-0.5 * ((x.o - c) / overM) ** 2)), size) : null;
  };
  const out = W.map((w) => ({ ...w, M: at(w.c, part(w.c)) || w.M }));
  breaks.forEach((b, k) => {
    for (const [c, side] of [[b - 0.05, k], [b + 0.05, k + 1]]) {
      const near = W.reduce((m, w) => Math.min(m, Math.abs(w.c - c)), Infinity), M = near <= REACH_M ? at(c, side) : null;
      if (M) out.push({ c, M });
    }
  });
  return { windows: out.sort((a, b) => a.c - b.c), breaks: breaks.length };
}
