/**
 * HOW MUCH OF THE LIDAR'S HOUSES A MAP HAS SOLID, AND WHAT IT HAS SOLID WHERE THE LIDAR HAS NO HOUSE (core session, 2026-12-25; docs/TWIN-TUNING.md 6.72 (a)). For maps made as if the lot had no lidar
 * (tune-make.sh lidar=none, lidar=nohouses): the TRUE lidar file is read here and nowhere else in that run. It judges and decides nothing; what a walk saw where the lidar has nothing is not
 * thereby false (the owner, 2026-12-25), so what lies outside is told apart by how it came to be solid: seen, or filled in.
 *
 *   node scan/tools/inside-judge.mjs <structures.json> <the true lidar file> [a name for the line]
 *
 * Prints sizes only: no ids, no places, no directions.
 */
import { existsSync, readFileSync } from 'node:fs';
import { inflateSync } from 'node:zlib';

const un = (f, k) => new Uint8Array(inflateSync(Buffer.from(f[k], 'base64')));

/** The squares within n squares of the set ones (whole=false), or those with every square within n set (whole=true). */
function reach(m, w, h, n, whole) {
  const out = new Uint8Array(w * h);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    let any = false, all = true;
    for (let a = -n; a <= n; a++) for (let b = -n; b <= n; b++) { const y = r + a, x = c + b, v = y >= 0 && x >= 0 && y < h && x < w && m[y * w + x]; any ||= !!v; all &&= !!v; }
    out[r * w + c] = +(whole ? all : any);
  }
  return out;
}

/** Which of the set pieces each square is in, from 1; 0 none (corners touching count) */
function pieces(m, w, h) {
  const of = new Int32Array(w * h); let n = 0;
  for (let s = 0; s < w * h; s++) {
    if (!m[s] || of[s]) continue;
    const todo = [s]; of[s] = ++n;
    while (todo.length) {
      const i = todo.pop(), r = Math.floor(i / w), c = i % w;
      for (let a = -1; a <= 1; a++) for (let d = -1; d <= 1; d++) { const y = r + a, x = c + d, j = y * w + x; if (y >= 0 && x >= 0 && y < h && x < w && m[j] && !of[j]) { of[j] = n; todo.push(j); } }
    }
  }
  return { of, n };
}

/** Does the square lie between two different houses: on some line through it, one of them on one side and another on the other, no farther than `far` squares each way */
function between(of, w, h, r, c, far) {
  const hit = (a, b) => { for (let k = 1; k <= far; k++) { const y = r + a * k, x = c + b * k; if (y < 0 || x < 0 || y >= h || x >= w) return 0; if (of[y * w + x]) return of[y * w + x]; } return 0; };
  return [[0, 1], [1, 0], [1, 1], [1, -1]].some(([a, b]) => { const p = hit(a, b), q = p && hit(-a, -b); return p && q && p !== q; });
}

/** -> sq ft (a square is a foot): see the names. walled: which houses the walks could have closed at all; byWallsPast, byWallsBetween: what the walls filled past the lidar's eaves, and between two of its houses. str: structures.json; lid: lidar-built.mjs's file. The lidar is the ground plan: all of its houses that lie on the walks' squares */
export function judge(str, lid, { eaves = 2, slack = 2, apart = 24, wallFt = 3 } = {}) {
  const { w, h } = str, k = un(str, 'kinds'), t = un(str, 'tops'), b = str.builtNotSeen ? un(str, 'builtNotSeen') : new Uint8Array(w * h), lk = un(lid, 'kinds'), lt = un(lid, 'tops');
  const house = new Uint8Array(w * h), low = new Uint8Array(w * h), top = new Uint8Array(w * h);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const a = r + str.j0 - lid.j0, d = c + str.i0 - lid.i0; if (a < 0 || d < 0 || a >= lid.h || d >= lid.w) continue;
    const q = a * lid.w + d, i = r * w + c; house[i] = +(lk[q] === 1); low[i] = +(lk[q] === 4); top[i] = lt[q];
  }
  const inner = reach(house, w, h, eaves, true), near = reach(house, w, h, slack, false), nearLow = reach(low, w, h, slack, false);
  const wall = pieces(house, w, h), o = { roof: 0, byWallsPast: 0, byWallsBetween: 0, roofSolid: 0, within: 0, withinSolid: 0, withinByWalls: 0, withinClosed: 0, outside: 0, outsideByWalls: 0, outsideClosed: 0, outsideLow: 0, houses: [], topsUnderM: null };
  for (let i = 0; i < w * h; i++) {
    const s = k[i] === 4; o.roof += house[i]; o.roofSolid += +(house[i] && s);
    if (inner[i]) { o.within++; if (s) { o.withinSolid++; if (b[i] === 1) o.withinByWalls++; else if (b[i] === 2) o.withinClosed++; } }
    // what the walls filled past the lidar's house with no slack at all: the lidar's outline is the eaves', so 2 ft more of it on both sides hid a strip of 8 ft between two houses whole
    if (s && b[i] === 1 && !house[i]) { o.byWallsPast++; if (between(wall.of, w, h, Math.floor(i / w), i % w, apart)) o.byWallsBetween++; }
    if (s && !near[i]) { o.outside++; if (b[i] === 1) o.outsideByWalls++; else if (b[i] === 2) o.outsideClosed++; if (nearLow[i]) o.outsideLow++; }
  }
  // each of the lidar's houses by itself, within its walls: a mean hides a house left open behind one filled
  // `walled`: of its outline (2 ft in from the eaves), how much has a wall the walks SAW within 3 ft: where they never saw its walls no rule can fill it, and that is the walks' coverage, not the rule
  const under = [], P = pieces(inner, w, h), was = new Uint8Array(w * h); for (let i = 0; i < w * h; i++) was[i] = +(k[i] === 4 && !b[i]);
  const byWall = reach(was, w, h, wallFt, false), rim = reach(inner, w, h, 1, true), H = Array.from({ length: P.n }, () => ({ sqft: 0, solid: 0, edge: 0, walled: 0 }));
  for (let i = 0; i < w * h; i++) {
    if (!P.of[i]) continue;
    const q = H[P.of[i] - 1]; q.sqft++; if (k[i] === 4) { q.solid++; if (b[i] === 1 && top[i]) under.push((top[i] - t[i]) / 10); }
    if (!rim[i]) { q.edge++; q.walled += byWall[i]; }
  }
  for (const q of H) if (q.sqft >= 60) o.houses.push({ sqft: q.sqft, solid: q.solid / q.sqft, walled: q.edge ? q.walled / q.edge : 0 });
  under.sort((x, y) => x - y); if (under.length) o.topsUnderM = under[under.length >> 1];
  o.houses.sort((x, y) => y.sqft - x.sqft); return o;
}

export function said(o, name = '') {
  const n = (v) => Math.round(v).toLocaleString('en-US'), p = (a, b) => (b ? `${Math.round((100 * a) / b)}%` : 'none');
  return `  THE LIDAR'S HOUSES, ONLY TO JUDGE BY${name ? ` (${name})` : ''}: under their roofs ${n(o.roof)} sq ft on the walks' squares, solid ${n(o.roofSolid)} (${p(o.roofSolid, o.roof)}); 2 ft in from the eaves ${n(o.within)}, solid ${n(o.withinSolid)} (${p(o.withinSolid, o.within)}; `
    + `${n(o.withinByWalls)} filled by the walls round it, ${n(o.withinClosed)} by the 8 ft closing); by house ${o.houses.slice(0, 8).map((x) => `${n(x.sqft)}: ${Math.round(100 * x.solid)}% (walls seen along ${Math.round(100 * x.walled)}% of it)`).join(', ') || 'none'}.\n     SOLID MORE THAN 2 FT OUTSIDE THEM ${n(o.outside)} sq ft, `
    + `of it filled by the walls round it ${n(o.outsideByWalls)}, by the 8 ft closing ${n(o.outsideClosed)}, at the lidar's low structures ${n(o.outsideLow)}. FILLED BY THE WALLS PAST THEIR EAVES, no 2 ft let go: ${n(o.byWallsPast)} sq ft, between two of them ${n(o.byWallsBetween)}.${o.topsUnderM === null ? '' : ` What the walls filled stands ${(o.topsUnderM * 3.28084).toFixed(0)} ft under the lidar's roof in the middle.`}`;
}

// (by its name: the bench runs it through a linked folder, where the path asked for is not the path it is at)
if (process.argv[1]?.endsWith('inside-judge.mjs')) {
  const [sf, lf, name] = process.argv.slice(2);
  if (!sf || !lf || !existsSync(sf) || !existsSync(lf)) console.log('  THE LIDAR\'S HOUSES, ONLY TO JUDGE BY: not asked (no map, or this lot has no lidar file).');
  else console.log(said(judge(JSON.parse(readFileSync(sf, 'utf8')), JSON.parse(readFileSync(lf, 'utf8'))), name));
}
