import { scene, told, photos, lidar, FT } from './world.mjs'; import { asLot, compose, truth, score, RULES } from './pm.mjs';
const [ks, n0, n1, wr, us] = process.argv.slice(2), a2 = (.1 / FT) ** 2, U = us.split(',');
const hi = (T, O) => { let c = 0; for (let i = 0; i < T.length; i++) if (T[i] === T[i] && O[i] === O[i] && Math.abs(T[i] - O[i]) > .6) c++; return c * a2; };
for (const k of ks.split(',')) { const r = {}; let b = 0; const n = n1 - n0 + 1; for (let s = +n0; s <= +n1; s++) { const S = scene(k, s), T = truth(S), A = told(S, { wrong: wr === 'wrong', side: +(process.env.SIDE || .75), cover: +(process.env.COVER || 1) }), L = asLot(await lidar(S, +(process.env.PER || 2))), B = compose(S, L, [], { C: [] }, { classes: '' }).out, d0 = score(T, B).wrong + hi(T, B); b += d0 / n;
  for (const u of U) { const O = compose(S, L, A, photos(S), RULES[u]).out, w = score(T, O).wrong + hi(T, O), q = r[u] ||= [0, 0]; q[0] += w / n; if (w > d0 + 5) q[1]++; } }
  console.log(`${k} ${n0}-${n1} ${wr}: lidar ${b.toFixed(0)}; ` + U.map((u) => `${u} ${r[u][0].toFixed(0)} (${r[u][1]})`).join('; ')); }
