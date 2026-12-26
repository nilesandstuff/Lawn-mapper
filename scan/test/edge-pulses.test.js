// scan/lib/edge-pulses.js: a roof's edge by the pulses that clipped it. node scan/test/edge-pulses.test.js
import { edgePulses, edgeSay } from '../lib/edge-pulses.js';
import assert from 'node:assert/strict';
let seed = 3; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
for (const cw of [false, true]) { const out = 0.18, ps = [], foot = 0.3; for (let i = 0; i < 6000; i++) { const e = rnd() * 40 - 20, n = rnd() * 40 - 20, d = Math.max(Math.abs(e) - 7, Math.abs(n) - 5); if (d < -foot * 0.7) ps.push({ e, n, h: 4, ret: 1, nret: 1 }); else if (d > foot * 0.7) ps.push({ e, n, h: 0, ret: 1, nret: 1 }); else ps.push({ e, n, h: 4, ret: 1, nret: 2 }, { e, n, h: 0, ret: 2, nret: 2 }); }
  const w = 7 + out, h = 5 + out, ring = [[-w, -h], [w, -h], [w, h], [-w, h]]; if (cw) ring.reverse();
  const S = edgePulses(ring, ps); assert.equal(S.length, 4); const m = S.map((s) => s.first.p50); assert.ok(m.every((x) => Math.abs(x + out) < 0.1), m.join()); console.log(edgeSay(S).join('\n')); }
console.log('edge-pulses: ok');
