/**
 * WHERE A ROOF'S EDGE IS, BY THE PULSES THAT ONLY CLIPPED IT (core session, 2026-12-26; docs/TWIN-TUNING.md 6.76). lidar-marks.js sets a roof's side between the last return on the roof and the first on the ground. A pulse is a foot or more wide at the ground: one whose middle passes
 * outside the eave still answers from the roof, at its middle, so the side stands out by up to the pulse's half width. A pulse that gave two answers, roof then ground, straddled the edge. A MEASURE ONLY: nothing is placed by it.
 *
 * sides: [[a, b]] the outline's sides, inside on the right as it runs or the left (told by the returns). ps: [{ e, n, h, ret, nret }], h over the ground. -> per side { lenM, n, single, first, ground: { n, p10, p50, p90 } } in metres outside the side (+ out).
 */
const pct = (a, f) => (a.length ? a[Math.min(a.length - 1, Math.floor(a.length * f))] : null);
const sum = (a) => { a.sort((x, y) => x - y); return { n: a.length, p10: pct(a, 0.1), p50: pct(a, 0.5), p90: pct(a, 0.9) }; };
export function edgePulses(ring, ps, { minLenM = 4, trimM = 1, reachM = 1.5, roofM = 2 } = {}) {
  const out = [];
  const mid = ring.reduce((t, p) => [t[0] + p[0] / ring.length, t[1] + p[1] / ring.length], [0, 0]);
  let area = 0; ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length]; area += (p[0] - mid[0]) * (q[1] - mid[1]) - (q[0] - mid[0]) * (p[1] - mid[1]); });
  const way = area > 0 ? 1 : -1; // + : anticlockwise, the outside on the right as it runs
  ring.forEach((a, i) => {
    const b = ring[(i + 1) % ring.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (L < minLenM) return;
    const u = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], o = [u[1] * way, -u[0] * way], S = [], F = [], G = [];
    for (const p of ps) {
      const x = p.e - a[0], y = p.n - a[1], s = x * u[0] + y * u[1], d = x * o[0] + y * o[1];
      if (s < trimM || s > L - trimM || Math.abs(d) > reachM) continue;
      if (p.h >= roofM) { if (p.nret === 1) S.push(d); else if (p.ret === 1) F.push(d); } else if (p.h < 0.3 && p.nret === 1) G.push(d);
    }
    out.push({ lenM: L, single: sum(S), first: sum(F), ground: sum(G) });
  });
  return out;
}
/** All sides of a lot as one, each side's `first` middle counted once where it has at least `least` such pulses. */
export function edgeSay(sides, least = 4) {
  const inch = (m) => (m == null ? '-' : (m / 0.0254).toFixed(1)), told = sides.filter((s) => s.first.n >= least), ms = told.map((s) => s.first.p50).sort((a, b) => a - b), all = (k, f) => pct(sides.filter((s) => s[k].n >= least).map((s) => s[k][f]).sort((a, b) => a - b), 0.5);
  return [`${sides.length} roof sides of 13 ft or more; ${told.length} with ${least} or more pulses that gave the roof and then something under it. Where those pulses' middles stand from the side as drawn (- inside it): ${inch(pct(ms, 0.2))} / ${inch(pct(ms, 0.5))} / ${inch(pct(ms, 0.8))} in (20 / 50 / 80 in 100 of the sides).`,
    `the middle side: single answers off the roof reach ${inch(all('single', 'p90'))} in out (their outer tenth), single answers off the ground begin ${inch(all('ground', 'p10'))} in out (their inner tenth), the pulses that gave both lie ${inch(all('first', 'p10'))} to ${inch(all('first', 'p90'))} in.`];
}
