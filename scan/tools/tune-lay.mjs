/**
 * THE LIDAR'S RETURNS LAID FINER (core session, 2026-12-24; docs/TWIN-TUNING.md 6.38 to 6.44). The owner finds the shade map too dark, and thinks the fault is not how light passes a branch but
 * where the branches are laid. The shade map lays them coarsely (public/shade/canopy.js): what a column's returns say is spread evenly over a square metre by a metre of height, and over the nine
 * square metres round it where fewer than 4 pulses came down. The kept model file has every return, to the centimetre. This lays them other ways, so that tune_gap.py can say which one lets
 * through what the pictures show. It makes no map and changes none: it writes another light dir beside the one writeLight made.
 *
 *   node scan/tools/tune-lay.mjs lay <grid dir with points> <light dir in> <light dir out> --way <name> [--alone 1] [--radius 1] [--weight 1] [--times 1] [--fill 1] [--leaf 0]
 *   node scan/tools/tune-lay.mjs points <grid dir with points> <older grid dir>       the returns put beside a grid made before they were kept (an evidence tar's), if it is the very same lidar
 *   node scan/tools/tune-lay.mjs bench [--woods 4] [--per 2,4,8] [--ways same+blob] [--moved 0.5] [--grown 1] [--bark 0.5] [--least 0.06] [--wide 0.4] [--trees 15] [--limbs 110]
 *   node scan/tools/tune-lay.mjs --selftest [--show]
 *
 *   grid dir   tune-score.mjs grid's, made from a model file that has its returns (grid-pt*.i32 ... beside it); light dir: tune-score.mjs light's, made from that very grid.
 *
 * TO JUDGE A LAYING, SAY --alone 1. tune_gap.py reads the FUSED copy of every map it is given, and the lidar alone of the FIRST map only: a lidar laid anew in the lidar's own files is never asked of a picture. With --alone the lidar's cells are written in the fused files too, so every cell
 * laid is judged and none of the walks' stands in the way; `--way file --alone 1` is the lidar as it is, to be the first map:   tune_gap.py judge ... --map now <file alone> --map ball <blob alone>
 * (without it the fused map is judged, with only those of its cells laid anew that the walks left as they were; the run says what share that is).
 *
 * THE WAYS, and what each of them keeps:
 *   file     nothing is laid: the file's own numbers. For --alone, and with --times the control for being merely thinner.
 *   same     as the shade map lays it, rebuilt from the points. It is there to prove the points are read right: how much of the file's own numbers it gives back is told, and why not where not (on the other ways in a word, and in full when it is little).
 *   own      no pooling: every column by its own pulses, however few. Keeps: the light straight down through a column is the share of its own pulses that reached the grass.
 *   gather   what a pooled column stops is put on the columns of its 3 x 3 whose returns it came from, cube by cube and by how much of a pulse fell there. Keeps: all that is stopped, layer by layer (what came from a roof's returns goes back to the roof).
 *   half     each cube's is put on those of its four half-metre cells its own returns fell in, by how much fell. Keeps: every cube's mean. A cube with no return of its own stays even.
 *   both     gather, then half.
 *   blob     each return a ball (--radius, metres) of what it stopped: its share of a pulse, set against the pulses that came as far down in the 3 x 3 round it. Keeps: what the map pooled everywhere stops, all told. It lays plant where the file has none, by as much as a ball reaches over a cube's face (of the others only own does, where a column's own few pulses leave it solid).
 * AND THE KNOBS, on any way:
 *   weight   what a return is taken to have stopped of its pulse. 1: 1 / (number of returns), as now. A number over 1: every return but the last (1 / number)^it, the last the rest, so a twig on the way down counts for less and the pulse still adds up to one. bright: its brightness, of all the brightness that came back
 *            from there and beneath; only the ratios within a neighbourhood count, so the flight's own scale does not matter. Then the whole comes out too thin (what is too dim to be a return is not in it) and --times is to be fitted to the pictures.
 *   times    a plain factor on all the lidar's plant laid.
 *   alone 1  the lidar alone in the fused files too (above).
 *   fill 0   the cubes canopy.js calls solid only because nothing was seen beneath them are given back what was measured in them.
 *   leaf 1   in the leaf copy too, a cell the laying emptied goes if nothing at all is left within a metre of it. Else the leaf copy is not touched: no picture says anything of it.
 * NEVER TOUCHED: what is built, what is under the ground, the walks' own plant; and in the fused copy every cell the fusing changed (shaved, thinned, moved, emptied): only where it left the lidar as it was does the lidar's new laying go in, and a return in a cell the walks changed is no ball there. A cell the walks emptied stays empty.
 *   Solid plant (a dense spruce, or solid by the fill) stands as it is unless --fill 0. The lidar alone, the other half of a light dir, is laid anew everywhere.
 *
 * WHICH OUGHT TO WIN, known before any real number, from two readers' made-up woods. ONE is `bench`: bare woods of rods whose every line of light is known, a laser flown over them with a footprint of 0.4 m and up to 5 returns, its points through the shade map's own code; 8 woods, 19,488 patches of sky and the ground under
 * four suns; 2, 4 and 8 pulses a square metre. TWO is the second reader's, made with nothing of ONE's and not kept here (2026-12-24): trees grown by the pipe rule, 280,000 rods a wood, on a sloping lot with a house, 400 fine rays a pulse, all light by lines cast, the maps read back from the files in metres; 4 woods in each of 6 settings,
 * mostly 3 pulses a square metre. "Made as light as the truth": after a plain factor, so that being thinner wins nothing.
 *   - THE SMEAR IS THE GREATER PART OF THE DARKNESS, near seven tenths of it in both. ONE: the trees' true plant spread over 3 x 3 metres reads 2.9 points of light too dark, the lidar as it is laid now 3.8 to 4.2; TWO 2.3 of 3.1, and 3.0 of 4.3 in a denser wood. The amount is not far wrong: what is laid now holds 102 to 112% of the plant there truly is (ONE;
 *     82 to 97% where the trees are denser, and there it reads 2 to 3 too dark), 122 to 132% (TWO). (This head first said the smear was the lesser part. Its own table did not.) It would take a factor of 0.74 to 0.9 to put the light right.
 *   - own IS THE WORST on a thin cloud: a column of one pulse is all or nothing, and all is a wall. At 8 pulses a square metre it is the same map.
 *   - gather, half and both WIN MOSTLY BY BEING THINNER. The half of the patches that are nearly open sky come out better, and the light as a whole is nearer; but made as light as the truth none is better than the map as it is by more than a hair, and on the ground they are worse. The few returns there are do not say which half metre a branch is in: they say where the pulses happened to fall.
 *   - blob IS THE ONE that also puts the light where it belongs, in both: made as light as the truth a ball of 1 m has 2 to 3% less error in the sky (none at 8 pulses) and 1 to 7% on the ground (ONE), 5 to 9% and 3 to 8% (TWO: 4 woods of 4 at 3 and at 6 pulses, in a denser wood, where the lidar's wood stood half a metre off with other twigs, and where the laser lost
 *     its dim returns). As it comes it is 0.6 to 0.9 of a point less dark. A wood a metre off wants a ball of 1.5 m and gains 2%; a ball of half a metre is then worse than the map as it is. It is the ball and not the pooling: pooled evenly everywhere is 1 to 4% worse than now (TWO).
 *   - weight 2 IS NO GOOD: thinner, and in the wrong places. weight bright IS NOT TO BE LEANED ON: 1 / number gives a twig and a limb the same half of a pulse and its brightness tells them apart, which is worth 7 to 12% in the sky and 6 to 9% on the ground in ONE's woods; in TWO's 1 to 6%, nothing with the wood a metre off, and 11% WORSE where bark is half as bright as the
 *     ground and returns under a tenth of a pulse are lost. It comes out half as dense as the truth and wants a factor near 2, which only the pictures could give.
 *   - HOW DARK OR LIGHT THE LIDAR READS HANGS ON WHAT THE LASER COULD STILL SEE. With such bark and such losses (`bench --bark 0.5 --least 0.1`) the same code holds 22% of the plant and reads 13 points too LIGHT (TWO: 5). So a factor found on one flight says nothing of another's.
 *   - NONE OF THEM BRINGS BACK MUCH of a sky that is clear and that the map does not show so. The map as it is passes 95 to 97 in 100 there (94 in the denser woods), a ball of 1 m 97 (95 to 96), both, for being thinner, 98 to 99. The second lot's map passes 89 where the pictures show over 95: if it is anything like these woods, most of that is not the laying's. In TWO's it falls to 94 where the lidar's wood stands 1.5 m off and to 93 where 4 trees of 16 are gone since the flight, and then PHANTOM SHADE (the picture clear, the model stopping over a
 *     third) is 2.4 and 4.6% of the patches, where a fresh wood has 0.5 and no laying changes it: tune_gap.py prints that number for the lidar alone.
 *   - WHAT tune_gap.py WOULD SAY OF THE RIGHT ANSWER (TWO; "of the light it moves ..% goes the pictures' way", beside the lidar as it is): a ball of 1 m 65 to 67 on fresh wood, 63 with the wood half a metre off, 57 a metre off, and THE SAME within 2 or 3 points were the pictures' crowns a quarter thinner or denser than read. Being merely 6% thinner scores 66 to
 *     70 too, but swings from 55 to 80 with that doubt. So a share of two thirds is no bar to set here: the ball is known by standing still, and by 60 to 62 beside the plain thinning that gives as much light (`--way file --times 0.94 --alone 1`; 53, which is nothing, a metre off).
 *   What the woods leave out: trees grown, cut or fallen since the flight; leaves held through the winter; needles; a slope; an automatic gain on the laser's brightness.
 *
 * Prints counts and shares only. The files are PRIVATE.
 */
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { deflateSync } from 'node:zlib';
import { buildCanopy, GRASS_M, MAX_OVER_M, SOLID_MU } from '../../public/shade/canopy.js';
import { mercScale, toMerc } from '../../public/shade/ept.js';
import { finishedModel } from '../../public/shade/model-out.js';
import { seasonalCanopy } from '../../public/shade/seasonal.js';
import { CROWN_ABOVE_M, MAX_OVER_M as CROWN_UNDER_M } from '../../public/shade/structures.js';
import { HOLDS, readGrid, writeGrid, writeLight } from './tune-score.mjs';

const num = (v) => Math.round(v).toLocaleString('en-US');
const pct = (a, b) => (b > 0 ? `${((100 * a) / b).toFixed(Math.abs(a / b) < 0.1 ? 1 : 0)}%` : '-');
const say = (s) => console.log(s.length > 890 ? `${s.slice(0, 887)}...` : s);
const put = (p, a) => writeFileSync(p, Buffer.from(a.buffer, a.byteOffset, a.byteLength));
const readF32 = (p) => { const b = readFileSync(p); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
const readU8 = (p) => new Uint8Array(readFileSync(p));

const S = 2;                                    // half-metre cells to a lidar metre (fuse.js FUSE_SUB)
const P_MIN = Math.exp(-SOLID_MU), SOLID_BELOW = 0.03, MIN_PULSES = 4; // canopy.js's own numbers (the self-test holds this file to what canopy.js makes)
const { nothing: NOTHING, lidarPlant: PLANT, built: BUILT, builtPart: PART } = HOLDS;
export const WAYS = {
  file: 'nothing laid anew: the file\'s own numbers', same: 'as the shade map lays it, rebuilt from the points', own: 'no pooling: each column by its own pulses', gather: 'pooled for how much, laid where returns fell', half: 'each cube\'s on the half-metre cells its returns fell in',
  both: 'gathered, then on the half-metre cells', blob: 'each return a small ball of what it stopped',
};
export const KNOBS = { radius: 1, weight: '1', times: 1, fill: 1, leaf: 0, alone: 0 };

// ---------------------------------------------------------------------------------------------- the returns, counted as canopy.js counts them

/** The sum of each layer over the 3 x 3 columns round each column. */
function nine(a, W, H, nz) {
  const out = new Float32Array(a.length);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) for (let v = Math.max(0, y - 1); v <= Math.min(H - 1, y + 1); v++) for (let u = Math.max(0, x - 1); u <= Math.min(W - 1, x + 1); u++) for (let o = (y * W + x) * nz, i = (v * W + u) * nz, l = 0; l < nz; l++) out[o + l] += a[i + l];
  return out;
}

/** What a return is taken to have stopped, of its pulse. '1': 1 / (number of returns), as canopy.js; a number p over 1: every return but the last (1 / number)^p, the last one the rest, so a pulse still adds up to one; 'bright': its brightness (only the ratios within a neighbourhood count). */
export function weighed(P, weight = '1') {
  const n = P.ptX.length, out = new Float32Array(n), p = Number(weight);
  if (weight === 'bright') { let any = 0; for (let i = 0; i < n; i++) if ((out[i] = P.ptI[i]) > 0) any++; if (any < 0.9 * n) throw new Error('--weight bright: this cloud\'s returns carry no brightness'); return out; }
  if (!(p >= 1)) throw new Error('--weight: 1, a power over 1, or bright');
  for (let i = 0; i < n; i++) { const m = Math.max(1, P.ptRet[i] & 15), last = (P.ptRet[i] >> 4) >= m; out[i] = p === 1 ? 1 / m : last ? 1 - (m - 1) * m ** -p : m ** -p; }
  return out;
}

/** The returns by column and cube: ret (weighed, a cube each), floor (those that reached the grass), their 3 x 3 sums, and each column's own pulses. */
export function pulsesOf(G, weight = '1') {
  const { points: P, nz, z0, dz, lidar: { meta: { grid: g }, arrays: { ground, kind } } } = G, W = g.w, H = g.h, N = W * H, cx = g.cell * 100, cy = (g.cellY || g.cell) * 100, n = P.ptX.length;
  const wt = weighed(P, weight), one = weighed(P), cube = new Int32Array(n).fill(-1), x = new Float32Array(n), y = new Float32Array(n), ret = new Float32Array(N * nz), floor = new Float32Array(N), ret1 = weight === '1' ? ret : new Float32Array(N * nz), floor1 = weight === '1' ? floor : new Float32Array(N), crown = new Float32Array(N * nz);
  let used = 0, pulses = 0;
  for (let i = 0; i < n; i++) {
    if (P.ptCls[i] === 7 || P.ptCls[i] === 18) continue;
    x[i] = P.ptX[i] / cx; y[i] = P.ptY[i] / cy; const c = Math.floor(P.ptX[i] / cx), r = Math.floor(P.ptY[i] / cy); if (c < 0 || r < 0 || c >= W || r >= H) continue;
    const k = r * W + c, z = P.ptZ[i] / 100, over = z - ground[k]; if (over > MAX_OVER_M) continue;
    used++; pulses += one[i];
    const l = Math.min(nz - 1, Math.max(0, Math.floor((z - z0) / dz)));
    if (over > CROWN_ABOVE_M && over < CROWN_UNDER_M) crown[k * nz + l]++;
    if (z <= ground[k] + GRASS_M) { floor[k] += wt[i]; if (floor1 !== floor) floor1[k] += one[i]; continue; }
    cube[i] = k * nz + l; ret[cube[i]] += wt[i]; if (ret1 !== ret) ret1[cube[i]] += one[i];
  }
  const own = Float32Array.from(floor1); for (let k = 0; k < N; k++) for (let l = 0; l < nz; l++) own[k] += ret1[k * nz + l];
  return { W, H, N, nz, z0, dz, ground, kind, n, used, pulses, weight, wt, cube, x, y, z: P.ptZ, ret, floor, own, own9: nine(own, W, H, 1), ret9: nine(ret, W, H, nz), floor9: nine(floor, W, H, 1), crown, few: Uint8Array.from(own, (v) => (v < MIN_PULSES - 1e-4 ? 1 : 0)), cellM: g.cell * mercScale(g.lat) };
}

/** canopy.js's rule from those counts, with seasonal.js's end of a tree's solid fill at its branch floor. -> { mu, filled: the cubes that are solid only for want of anything seen beneath } */
export function canopyOf(Q, { pool = true, fill = true } = {}) {
  const { N, nz, z0, dz, ground, kind, ret, floor, ret9, floor9, few, own, own9 } = Q, mu = new Float32Array(N * nz), filled = new Uint8Array(N * nz);
  for (let k = 0; k < N; k++) {
    const p = pool && few[k], src = p ? ret9 : ret, b = k * nz; let e = p ? floor9[k] : floor[k];
    for (let l = 0; l < nz; l++) { const here = src[b + l]; e += here; if (here > 0 && e > 0) mu[b + l] = -Math.log(Math.max(P_MIN, 1 - here / e)) / dz; }
    if (!fill || !((Q.weight === 'bright' ? (p ? own9 : own)[k] : e) >= MIN_PULSES * 0.5)) continue;
    for (let l = nz - 1, below = e; l >= 0; l--) {
      below -= src[b + l]; if (!(src[b + l] > 0 && below / e < SOLID_BELOW)) continue;
      const end = kind[k] === 2 || kind[k] === 3 ? branchFloor(Q, k) : NaN;
      for (let m = l; m >= 0; m--) { const top = z0 + (m + 1) * dz; if (top <= ground[k] + GRASS_M || top <= ground[k] + end) break; if (mu[b + m] < (SOLID_MU / dz) * 0.999) filled[b + m] = 1; mu[b + m] = SOLID_MU / dz; }
      break;
    }
  }
  return { mu, filled };
}
/** seasonal.js floor10: the height under which a tenth of the crown returns within 2 m fall. */
function branchFloor({ W, H, nz, z0, dz, ground, crown }, k) {
  const x = k % W, y = (k / W) | 0, hist = new Float32Array(nz); let all = 0;
  for (let v = Math.max(0, y - 2); v <= Math.min(H - 1, y + 2); v++) for (let u = Math.max(0, x - 2); u <= Math.min(W - 1, x + 2); u++) for (let l = 0; l < nz; l++) { const c = crown[(v * W + u) * nz + l]; hist[l] += c; all += c; }
  if (all) for (let l = 0, cum = 0; l < nz; l++) if ((cum += hist[l]) >= 0.1 * all) return Math.max(CROWN_ABOVE_M, z0 + l * dz - ground[k]);
  return NaN;
}

// ---------------------------------------------------------------------------------------------- the ways of laying

/* 96 places spread evenly through a ball of radius 1 (Halton's numbers): what a return's ball is laid by */
const BALL = (() => { const h = (i, b) => { let f = 1, r = 0; for (let j = i; j > 0; j = Math.floor(j / b)) { f /= b; r += f * (j % b); } return 2 * r - 1; }, o = []; for (let i = 1; o.length < 3 * 96; i++) { const q = [h(i, 2), h(i, 3), h(i, 5)]; if (q[0] ** 2 + q[1] ** 2 + q[2] ** 2 <= 1) o.push(...q); } return Float32Array.from(o); })();

/**
 * The lidar's plant laid one way, on half-metre cells. `was`, `holds`: the lidar alone as writeLight wrote it (mu, and what
 * each cell holds); `skip`: returns that are to lay nothing (blob).
 * -> { out: mu of the plant, 0 where there is none; n: what became of what the plant stops, as light x square metres (mu x cubic metres) }
 */
export function layLidar(Q, Q1, was, holds, way, K, skip = null) {
  const { W, H, N, nz, z0, dz, ret, floor, ret9, few, wt, cube: at, x, y, ground, cellM } = Q, w = W * S, h = H * S, out = new Float32Array(w * h * nz), A = cellM * cellM, n = { was: 0, laid: 0, toBuilt: 0, toSolid: 0, lost: 0, stayed: 0, solid: 0 };
  const SUB = [0, 1, w, w + 1], corner = (k) => ((k / W) | 0) * S * w + (k % W) * S;
  const base = new Float32Array(N * nz), plant = new Uint8Array(N * nz), solid = new Uint8Array(N * nz), built = new Uint8Array(N * nz), shut = new Uint8Array(N * nz);
  /* what each cube stops before it is laid anew: the file's own number; with other weights, or without the fill, that number times what the change does to the points' own (so what the kept points cannot give back, a rule of the shade map's or an erased return, is not lost by it) */
  const plain = Q.weight === '1' && K.fill, now = canopyOf(Q, { fill: !!K.fill }).mu, then = plain ? now : canopyOf(Q1).mu, hard = (SOLID_MU / dz) * 0.99;
  for (let k = 0; k < N; k++) for (let l = 0; l < nz; l++) {
    const i = k * nz + l, f = corner(k) * nz + l, q = holds[f]; plant[i] = q === PLANT ? 1 : 0; built[i] = q === BUILT || q === PART ? 1 : 0; shut[i] = q === PLANT || q === NOTHING ? 0 : 1;
    if (!plant[i]) continue;
    base[i] = plain ? (way === 'same' ? now[i] : was[f]) : then[i] > 0 && then[i] >= hard === was[f] >= hard ? Math.min(SOLID_MU / dz, (was[f] * now[i]) / then[i]) : was[f];
    n.was += was[f] * dz * A; if (K.fill && base[i] >= hard) { solid[i] = 1; n.solid += base[i] * dz * A; }
  }
  let mu = base;
  if (way === 'own') { const c = canopyOf(Q, { pool: false, fill: !!K.fill }).mu; mu = Float32Array.from(c, (v, i) => (shut[i] ? 0 : v)); }
  if (way === 'gather' || way === 'both') {
    mu = new Float64Array(N * nz);
    for (let k = 0; k < N; k++) for (let l = 0; l < nz; l++) {
      const i = k * nz + l, m = base[i]; if (!(m > 0)) continue;
      if (!few[k] || solid[i] || !(ret9[i] > 0)) { mu[i] += m; if (few[k] && !solid[i]) n.stayed += m * dz * A; continue; }
      const c = k % W, r = (k / W) | 0;
      for (let v = Math.max(0, r - 1); v <= Math.min(H - 1, r + 1); v++) for (let u = Math.max(0, c - 1); u <= Math.min(W - 1, c + 1); u++) {
        const j = (v * W + u) * nz + l; if (!(ret[j] > 0)) continue;
        const part = (m * ret[j]) / ret9[i];
        if (built[j]) n.toBuilt += part * dz * A; else if (solid[j]) n.toSolid += part * dz * A; else if (shut[j]) n.lost += part * dz * A; else mu[j] += part;
      }
    }
  }
  if (way !== 'blob') for (let k = 0; k < N; k++) for (let l = 0; l < nz; l++) if (mu[k * nz + l] > 0) for (const s of SUB) out[(corner(k) + s) * nz + l] = mu[k * nz + l];
  if (way === 'half' || way === 'both') {
    const sub = new Float32Array(N * nz * S * S);
    for (let i = 0; i < Q.n; i++) if (at[i] >= 0) sub[at[i] * S * S + (Math.floor(y[i] * S) % S) * S + (Math.floor(x[i] * S) % S)] += wt[i];
    for (let k = 0; k < N; k++) for (let l = 0; l < nz; l++) {
      const i = k * nz + l; if (!(mu[i] > 0) || solid[i]) continue;
      const t = sub[4 * i] + sub[4 * i + 1] + sub[4 * i + 2] + sub[4 * i + 3]; if (!(t > 0)) { if (way === 'half') n.stayed += mu[i] * dz * A; continue; }
      for (let s = 0; s < 4; s++) out[(corner(k) + SUB[s]) * nz + l] = (4 * mu[i] * sub[4 * i + s]) / t;
    }
  }
  if (way === 'blob') {
    /* what one whole pulse stopped in a cube is worth there: -ln(1 - share stopped) of each of the nine 3 x 3 squares it is counted in, shared out among the returns that made it, so that summed over the returns it is
       what the map pooled everywhere stops. A cube left as it is (a wall, a roof, solid plant) is in no square, neither its returns nor the pulses that ended on it, and a square counts for as much as the rest of it is: a branch beside a roof is not made thick by the roof's returns */
    const a = new Float32Array(N * nz), b = new Float32Array(N * nz), one = new Float32Array(N * nz); for (let k = 0; k < N; k++) for (let l = 0, e = floor[k]; l < nz; l++) { const i = k * nz + l; e += ret[i]; if (!built[i] && !solid[i]) { a[i] = ret[i]; b[i] = e; one[i] = 1; } }
    const a9 = nine(a, W, H, nz), b9 = nine(b, W, H, nz), n9 = nine(one, W, H, nz), all9 = nine(new Float32Array(N).fill(1), W, H, 1), each = new Float32Array(N * nz); for (let i = 0; i < N * nz; i++) if (a9[i] > 0) each[i] = (-Math.log(Math.max(P_MIN, 1 - a9[i] / b9[i])) / a9[i]) * (n9[i] / all9[(i / nz) | 0]);
    const m9 = nine(each, W, H, nz), R = K.radius / cellM, V = dz / (S * S), cells = [];
    for (let k = 0; k < N; k++) for (let l = 0; l < nz; l++) if (solid[k * nz + l]) for (const s of SUB) out[(corner(k) + s) * nz + l] = base[k * nz + l];
    for (let i = 0; i < Q.n; i++) {
      const j = at[i]; if (j < 0 || built[j] || solid[j]) continue;
      const m = wt[i] * m9[j]; if (skip && skip[i]) { n.lost += m * A; continue; }
      cells.length = 0;
      for (let q = 0; q < BALL.length; q += 3) {
        const c = Math.floor((x[i] + R * BALL[q]) * S), r = Math.floor((y[i] + R * BALL[q + 1]) * S), l = Math.floor((Q.z[i] / 100 + K.radius * BALL[q + 2] - z0) / dz); if (c < 0 || r < 0 || c >= w || r >= h || l < 0 || l >= nz) continue;
        const o = ((r / S) | 0) * W + ((c / S) | 0); if (shut[o * nz + l] || solid[o * nz + l] || z0 + (l + 1) * dz <= ground[o] + GRASS_M) continue; cells.push((r * w + c) * nz + l);       // (what would fall in a wall, or under the grass, is laid on the rest of the ball)
      }
      if (!cells.length) { n.lost += m * A; continue; }
      for (const f of cells) out[f] += m / cells.length / V;
    }
  }
  for (let i = 0; i < out.length; i++) { if (K.times !== 1) out[i] *= K.times; if (out[i] > 0) n.laid += (out[i] * dz * A) / (S * S); }
  return { out, n };
}

/** How near the points come to the file's own number, cube by cube of the lidar's plant, and why where they do not. */
export function proof(Q1, was, holds) {
  const { W, N, nz, dz, few } = Q1, w = W * S, { mu, filled } = canopyOf(Q1), o = { cubes: 0, extra: 0, same: 0, near: 0, by: 0, sameBy: 0, nearBy: 0, points: 0, light: 0, solidHere: [0, 0], solidThere: [0, 0], none: [0, 0], other: [0, 0], plantColumns: 0, pooled: 0, filled: 0 };
  for (let k = 0; k < N; k++) {
    let some = 0, a = 0, b = 0;
    for (let l = 0; l < nz; l++) {
      const i = k * nz + l, f = (((k / W) | 0) * S * w + (k % W) * S) * nz + l; if (holds[f] !== PLANT) { if (holds[f] === NOTHING && mu[i] > 0) o.extra++; continue; }
      const v = was[f], hard = (SOLID_MU / dz) * 0.99; some = 1; o.cubes++; o.by += v; o.points += mu[i]; a += v * dz; b += mu[i] * dz; if (filled[i]) o.filled++; if (Math.abs(mu[i] - v) <= 0.1 * v + 1e-6) { o.near++; o.nearBy += v; }
      if (Math.abs(mu[i] - v) <= 0.01 * v + 1e-6) { o.same++; o.sameBy += v; continue; }
      const q = v >= hard && mu[i] < hard ? o.solidThere : mu[i] >= hard && v < hard ? o.solidHere : !(mu[i] > 0) ? o.none : o.other; q[0]++; q[1] += v; 
    }
    o.light += Math.abs(Math.exp(-a) - Math.exp(-b)); o.plantColumns += some; if (some && few[k]) o.pooled++;
  }
  return o;
}

/**
 * A light dir's cells laid anew. L: { lidarBare, lidarKind, lidarLeaf, fusedBare, fusedKind, fusedLeaf }. Nothing of L is changed.
 * -> { ...the same, new; told: the counts }
 */
export function lay(G, L, way, K_ = {}) {
  const K = { ...KNOBS, ...K_, weight: String(K_.weight ?? KNOBS.weight) }; if (!WAYS[way]) throw new Error(`--way: ${Object.keys(WAYS).join(', ')}`);
  if (!G.points) throw new Error('this grid has none of the lidar\'s returns beside it: make it again (tune-score.mjs grid), from a lidar model that has them');
  const { w, h, nz, dz } = G, n = w * h * nz, Q1 = pulsesOf(G), Q = K.weight === '1' ? Q1 : pulsesOf(G, K.weight);
  /* a light dir made from another lidar model of the same lot (the shade map builds it anew now and then) has the same size and other numbers: nothing would say so but a poor proof */
  { const { mu } = G.lidar.arrays; let off = 0, of = 0; for (let k = 0; k < Q1.N; k++) for (let l = 0, f = (((k / Q1.W) | 0) * S * w + (k % Q1.W) * S) * nz; l < nz; l++) { const q = L.lidarKind[f + l]; if (q !== PLANT && !(q === NOTHING && mu[k * nz + l] > 0)) continue; of++; if (Math.abs(L.lidarBare[f + l] - mu[k * nz + l]) > 1e-4) off++; } if (off > 0.001 * of) throw new Error(`the lidar in this light dir is not the lidar of this grid (${pct(off, of)} of its plant's cubes have another number): make the light dir again from this grid`); }
  for (let r = 0; r < h; r += S) for (let c = 0; c < w; c += S) for (let l = 0; l < nz; l++) { const i = (r * w + c) * nz + l, v = L.lidarBare[i]; if (L.lidarBare[i + nz] !== v || L.lidarBare[i + w * nz] !== v || L.lidarBare[i + (w + 1) * nz] !== v) throw new Error('the lidar in this light dir is not one number a metre cube: it was laid finer already'); }
  /* the middle brightness of a whole pulse on the ground, and of a pulse that came back in two the plant's and the ground's */
  const seen = [[], [], []], { ptRet, ptI } = G.points; for (let i = 0; i < ptRet.length; i++) { const m = ptRet[i] & 15, low = Q1.wt[i] > 0 && Q1.cube[i] < 0; if (ptI[i] > 0 && (m === 2 || (m === 1 && low))) seen[m === 1 ? 0 : low ? 2 : 1].push(ptI[i]); } const mid = seen.map((a) => a.sort((p, q) => p - q)[a.length >> 1] || 0);
  const told = { way, ...K, bright: mid.every((v) => v > 0) ? mid.slice(1).map((v) => v / mid[0]) : null, proof: proof(Q1, L.lidarBare, L.lidarKind), pulses: Q1.pulses, returns: Q1.used, area: Q1.N * Q1.cellM ** 2 }, A = layLidar(Q, Q1, L.lidarBare, L.lidarKind, way, K); told.mass = A.n;
  /* where the fusing left the lidar as it was: the lidar's plant, or nothing, in both, and the same number */
  const free = new Uint8Array(n); for (let i = 0; i < n; i++) if ((L.lidarKind[i] === PLANT || L.lidarKind[i] === NOTHING) && (L.fusedKind[i] === PLANT || L.fusedKind[i] === NOTHING) && Math.abs(L.fusedBare[i] - L.lidarBare[i]) <= 1e-5) free[i] = 1;
  /* a return in a cell the walks changed lays nothing in the fused copy, or its ball would hang over the air they saw empty */
  let F = A; if (way === 'blob' && !K.alone) { const skip = new Uint8Array(Q.n); let any = 0; for (let i = 0; i < Q.n; i++) if (Q.cube[i] >= 0) { const f = (Math.floor(Q.y[i] * S) * w + Math.floor(Q.x[i] * S)) * nz + (Q.cube[i] % nz); if (!free[f] && L.lidarKind[f] === PLANT) { skip[i] = 1; any++; } } told.silent = any; if (any) F = layLidar(Q, Q1, L.lidarBare, L.lidarKind, way, K, skip); }
  const out = {};
  for (const [name, from, may] of [['lidar', A.out, null], ['fused', F.out, free]]) {
    const bare = Float32Array.from(L[`${name}Bare`]), kind = Uint8Array.from(L[`${name}Kind`]), leaf = Float32Array.from(L[`${name}Leaf`]), t = { before: 0, after: 0, open: 0, gone: 0, fresh: 0, by: 0, byWas: 0, leaves: 0 }, went = [];
    for (let i = 0; i < n; i++) {
      const k = kind[i]; if (k === PLANT) { t.before++; t.byWas += bare[i]; }
      if (k === PLANT || k === NOTHING) if (!may || may[i]) { const v = from[i]; if (k === PLANT) { t.open++; if (!(v > 0)) { t.gone++; went.push(i); } } else if (v > 0) t.fresh++; bare[i] = v; kind[i] = v > 0 ? PLANT : NOTHING; }
      if (kind[i] === PLANT) { t.after++; t.by += bare[i]; }
    }
    if (K.leaf) for (const i of went) if (leaf[i] > 0 && !within(bare, i, w, h, nz, dz)) { leaf[i] = 0; t.leaves++; }
    out[`${name}Bare`] = bare; out[`${name}Kind`] = kind; out[`${name}Leaf`] = leaf; told[name] = t;
  }
  if (K.alone) { for (const a of ['Bare', 'Kind', 'Leaf']) out[`fused${a}`] = out[`lidar${a}`].slice(); told.fused = told.lidar; }
  return { ...out, told };
}
/** Is anything at all in the bare copy within a metre of this cell, middle to middle? */
function within(bare, i, w, h, nz, dz) {
  const l = i % nz, f = (i - l) / nz, c = f % w, r = (f / w) | 0, up = Math.floor(1 / dz + 1e-9);
  for (let v = -up; v <= up; v++) for (let y = -S; y <= S; y++) for (let x = -S; x <= S; x++) { if ((x / S) ** 2 + (y / S) ** 2 + (v * dz) ** 2 > 1 + 1e-9 || c + x < 0 || r + y < 0 || c + x >= w || r + y >= h || l + v < 0 || l + v >= nz) continue; if (bare[((r + y) * w + c + x) * nz + l + v] > 0) return true; }
  return false;
}

const FILES = { lidarBare: 'light-lidar-bare.f32', lidarLeaf: 'light-lidar-leaf.f32', lidarKind: 'light-lidar-kind.u8', fusedBare: 'light-fused-bare.f32', fusedLeaf: 'light-fused-leaf.f32', fusedKind: 'light-fused-kind.u8' };
export function readLight(dir, G) {
  const j = JSON.parse(readFileSync(join(dir, 'light.json'), 'utf8')), n = G.w * G.h * G.nz; if (j.w !== G.w || j.h !== G.h || j.nz !== G.nz || Math.abs(j.z0 - G.z0) > 1e-3 || Math.abs(j.dz - G.dz) > 1e-6) throw new Error('the light dir was made on another grid');
  if (j.laid) throw new Error('this light dir was laid anew already: give the one writeLight made');
  const L = Object.fromEntries(Object.entries(FILES).map(([k, f]) => [k, (f.endsWith('u8') ? readU8 : readF32)(join(dir, f))])); for (const [k, a] of Object.entries(L)) if (a.length !== n) throw new Error(`${FILES[k]} is not of this grid`);
  return { ...L, json: j };
}
/** One light dir into another. */
export async function layDir(grid, from, to, way, K = {}) {
  if (resolve(from) === resolve(to)) throw new Error('the light dir is not to be written over: name another');
  const G = await readGrid(grid), L = readLight(from, G), o = lay(G, L, way, K); mkdirSync(to, { recursive: true });
  for (const f of readdirSync(from)) if (/^light/.test(f) && !Object.values(FILES).includes(f)) copyFileSync(join(from, f), join(to, f));
  for (const [k, f] of Object.entries(FILES)) put(join(to, f), o[k]);
  if (Number(K.alone)) {        // no walk's plant is in it, and whose leaves a column has is the lidar's own word (as writeLight says it: 1 denser in leaf, 2 plant that is the same; what is built has none)
    const { w, h, nz } = G, { kind } = G.lidar.arrays, leafs = new Uint8Array(w * h); for (let f = 0; f < w * h; f++) { const k = kind[(((f / w) | 0) >> 1) * (w / S) + ((f % w) >> 1)]; let some = 0, more = 0; for (let i = f * nz; i < (f + 1) * nz; i++) { if (L.lidarBare[i] > 0) some = 1; if (L.lidarLeaf[i] > L.lidarBare[i] + 1e-6) more = 1; } leafs[f] = more ? 1 : some && k !== 1 && k !== 4 ? 2 : 0; }
    put(join(to, 'light-leafs.u8'), leafs); put(join(to, 'light-fused-fill.f32'), new Float32Array(w * h * nz));
  }
  const counts = Object.fromEntries(['fused', 'lidar'].map((m) => { const c = new Array(6).fill(0); for (const v of o[`${m}Kind`]) c[v]++; return [m, Object.fromEntries(Object.entries(HOLDS).map(([k, v]) => [k, c[v]]))]; }));
  writeFileSync(join(to, 'light.json'), JSON.stringify({ ...L.json, counts, laid: { by: 'tune-lay.mjs', way, ...KNOBS, ...K } })); tell(o.told); return o.told;
}
/** The returns of a grid that has them put beside an older one of the same lidar: the evidence of a run stands on its own grid, and need not be made again for this. Refused when anything of the lidar differs. */
export async function lendPoints(from, to) {
  if (resolve(from) === resolve(to)) throw new Error('points: two grids, the one with the returns first');
  const A = await readGrid(from), B = await readGrid(to), same = (a, b) => a.length === b.length && a.every((v, i) => v === b[i] || (v !== v && b[i] !== b[i])); if (!A.points) throw new Error('points: the first grid has none of the lidar\'s returns');
  for (const k of ['w', 'h', 'nz', 'z0', 'dz']) if (A[k] !== B[k]) throw new Error(`points: the two grids are not of the same lidar model (${k})`); const g = A.lidar.meta.grid, q = B.lidar.meta.grid; for (const k of ['x0', 'y1', 'cell']) if (g[k] !== q[k]) throw new Error('points: the two grids do not lie in the same place'); for (const k of ['ground', 'kind', 'mu']) if (!same(A.lidar.arrays[k], B.lidar.arrays[k])) throw new Error(`points: the lidar model was built anew between the two grids (another ${k}): make the older one's evidence again`);
  for (const f of readdirSync(from)) if (/^grid-pt[A-Z]/.test(f)) copyFileSync(join(from, f), join(to, f)); const j = JSON.parse(readFileSync(join(to, 'grid.json'), 'utf8')); writeFileSync(join(to, 'grid.json'), JSON.stringify({ ...j, points: A.points.ptX.length })); if (!(await readGrid(to)).points) throw new Error('points: not all of them were there'); say(`THE LIDAR'S RETURNS put beside the older grid: ${num(A.points.ptX.length)}; its lidar is the same in every cube.`);
}
function tell(t) {
  const p = t.proof, m = t.mass, part = ([c, by], what) => (c ? `${what} ${num(c)} (${pct(by, p.by)})` : ''), knobs = [t.way === 'blob' ? `radius ${t.radius} m` : '', `weight ${t.weight}`, `times ${t.times}`, t.fill ? '' : 'nothing filled solid', t.leaf ? 'the leaf copy emptied too' : '', t.alone ? 'the lidar alone' : ''].filter(Boolean).join(', ');
  const full = t.way === 'same' || p.near < 0.9 * p.cubes;
  say(`THE LIDAR LAID ANEW, way "${t.way}" (${WAYS[t.way]}; ${knobs}): ${num(t.returns)} returns, ${(t.pulses / t.area).toFixed(1)} pulses a square metre. ${num(p.pooled)} of the ${num(p.plantColumns)} columns with plant caught under ${MIN_PULSES} pulses of their own and were pooled (${pct(p.pooled, p.plantColumns)}).${full ? '' : ` The points give back the file's own number within 10% in ${pct(p.near, p.cubes)} of the plant's cubes (way "same" tells it in full).`}`);
  if (full) say(`  REBUILT FROM THE POINTS, as the shade map lays them: ${num(p.same)} of the ${num(p.cubes)} cubes of the lidar's plant come out within 1% (${pct(p.same, p.cubes)}), ${pct(p.near, p.cubes)} within 10%; together they stop ${pct(p.points, p.by)} of what the file's do, and straight down through a column the light differs by ${((100 * p.light) / Math.max(1, p.plantColumns)).toFixed(2)} points on the average. ${p.same === p.cubes ? 'All of them.' : `The others, and their share of what is stopped: ${[part(p.solidThere, 'solid in the file and not by the points'), part(p.solidHere, 'solid by the points and not in the file'), part(p.none, 'nothing by the points (erased returns, or a rule of the shade map\'s)'), part(p.other, 'another number (the points are kept to the centimetre, so one at a cube\'s face or the grass line changes sides; or a return erased next door)')].filter(Boolean).join('; ')}.`}`);
  if (full) say(`    Solid only for want of anything seen beneath: ${num(p.filled)} cubes. Plant by the points where the file has none: ${num(p.extra)} cubes.`);
  if (p.near < 0.8 * p.cubes || Math.abs(p.points / p.by - 1) > 0.1) say(`  MIND: THE POINTS DO NOT GIVE THE FILE'S NUMBERS BACK (${pct(p.near, p.cubes)} of the cubes within 10%, ${pct(p.points, p.by)} of what it stops): returns are missing from the kept points, or the file was made by other rules. ${t.way === 'file' ? 'Nothing is laid by them here.' : 'What is laid by them is not to be judged before that is understood.'}`);
  if (t.bright && (full || t.weight === 'bright')) say(`  BRIGHTNESS, for --weight bright to stand on: of the pulses that came back in two, the plant's return is ${pct(t.bright[0], 1)} and the ground's ${pct(t.bright[1], 1)} as bright as a whole pulse on the ground (the middle ones). If brightness is a share of the pulse the two come to about 100%; 1 / number takes them for 50 and 50.`);
  say(`  WHAT THE LIDAR'S PLANT STOPS (as it was 100%): laid ${pct(m.laid, m.was)}; of it left as they were ${pct(m.solid, m.was)} in solid cubes${m.stayed ? ` and ${pct(m.stayed, m.was)} where no return says where` : ''}.${m.toBuilt || m.toSolid ? ` Given back to the roofs and walls whose returns had been spread over the air beside them ${pct(m.toBuilt, m.was)}, to solid cubes ${pct(m.toSolid, m.was)}.` : ''}${m.lost > 1e-6 * m.was ? ` No room for ${pct(m.lost, m.was)}.` : ''}`);
  for (const [k, what] of t.alone ? [['lidar', 'THE LIDAR ALONE, written as the fused map too, which is what tune_gap.py judges']] : [['lidar', 'THE LIDAR ALONE'], ['fused', 'THE FUSED MAP']]) { const q = t[k]; say(`  ${what}: ${num(q.before)} half-metre cells of the lidar's plant before, ${num(q.after)} after${k === 'fused' ? `; ${num(q.open)} of them stood as the lidar had them and could be laid anew (${pct(q.open, q.before)})${t.silent ? `, ${num(t.silent)} returns silent in cells the walks changed` : ''}` : ''}: ${num(q.gone)} emptied, ${num(q.fresh)} new. What they stop: ${pct(q.by, q.byWas)} of before.${t.leaf ? ` In leaf ${num(q.leaves)} cells emptied.` : ''}`); }
}

// ---------------------------------------------------------------------------------------------- a made-up wood, a laser flown over it, and the light

const SIDE = 44, HIGH = 14, LAT = 41, ORIGIN = [-1, LAT], ZG = 100.3, EYE = 1.55, RAD = Math.PI / 180;
function dice(seed) { let a = seed >>> 0; const u = () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; u.in = (p, q) => p + (q - p) * u(); u.normal = () => Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(2 * Math.PI * u()); return u; }

/**
 * Bare trees as rods, seven numbers each: x0 y0 z0 x1 y1 z1 radius, x metres from the west edge, y from the NORTH, z over level ground. A trunk, limbs an inch or two thick,
 * branchlets on them, twigs a third of an inch thick in sprays (tune_gap.py wood() is the model; there the twigs stand singly). Near half the trees stand close, in a wood; the
 * rest by themselves on a lawn; four bushes. `grown`: another seed for everything thinner than a limb, for a lidar flown years before.
 */
function wood(seed, { trees = 15, limbs = 110, grown = null } = {}) {
  const g = dice(seed), t = dice(grown ?? seed + 77), R = [], at = [], mix = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u), along = (a, d, l) => a.map((v, i) => v + d[i] * l);
  const rod = (a, b, r) => R.push(a[0], a[1], Math.max(0, a[2]), b[0], b[1], Math.max(0, Math.min(HIGH, b[2])), r), way = (q, up = 0.35) => { const v = [q.normal(), q.normal(), Math.abs(q.normal()) + up], n = Math.hypot(...v); return v.map((c) => c / n); };
  for (let i = 0; i < trees; i++) { const close = i < trees * 0.45; let p; for (let k = 0; k < 200; k++) { p = close ? [g.in(6, 18), g.in(7, SIDE - 7)] : [g.in(20, SIDE - 6), g.in(6, SIDE - 6)]; if (at.every((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) > (close ? 4 : 7.5))) break; } at.push(p); }
  for (const [x, y] of at) {
    const H = g.in(8.5, 13), wide = g.in(2.6, 4.4), n = Math.round(limbs * g.in(0.6, 1.25)); rod([x, y, 0], [x, y, 0.4 * H], 0.14); rod([x, y, 0.4 * H], [x, y, 0.8 * H], 0.08);
    for (let i = 0; i < n; i++) {
      const z = g.in(0.25, 0.8) * H, a = g.in(0, 2 * Math.PI), q = g.in(0.35, 1) * wide, p = [x, y, z], e = [x + q * Math.cos(a), y + q * Math.sin(a), Math.min(H, z + q * g.in(0.25, 0.9))]; rod(p, e, g.in(0.012, 0.028));
      for (let j = 0; j < 4; j++) { const b = mix(p, e, t.in(0.3, 1)), c = along(b, way(t), t.in(0.6, 1.2)); rod(b, c, 0.007); for (let k = 0; k < 5; k++) { const u = mix(b, c, t.in(0.2, 1)); rod(u, along(u, way(t), t.in(0.3, 0.8)), 0.004); } }
    }
  }
  for (let s = 0; s < 4; s++) { const x = g.in(20, SIDE - 4), y = g.in(4, SIDE - 4); for (let i = 0; i < 90; i++) { const p = [x + g.normal() * 0.5, y + g.normal() * 0.5, 0], e = along(p, way(g, 0.8), g.in(0.8, 1.9)); rod(p, e, 0.006); for (let k = 0; k < 4; k++) { const u = mix(p, e, g.in(0.3, 1)); rod(u, along(u, way(g), g.in(0.2, 0.5)), 0.003); } } }
  return Float64Array.from(R);
}

/** A rod's shadow taken out of a picture: each pixel loses the share of it the band covers (after tune_gap.py draw). */
function band(clear, w, h, u0, v0, h0, u1, v1, h1) {
  const flat = Math.abs(u1 - u0) >= Math.abs(v1 - v0); if (!flat) [u0, v0, u1, v1] = [v0, u0, v1, u1]; if (u1 < u0) [u0, v0, h0, u1, v1, h1] = [u1, v1, h1, u0, v0, h0]; if (u1 - u0 < 1e-6) return;
  const slope = (v1 - v0) / (u1 - u0), wide = Math.sqrt(1 + slope * slope), W = flat ? w : h, H = flat ? h : w;
  for (let i = Math.max(0, Math.floor(u0)), e = Math.min(W, Math.floor(u1) + 1); i < e; i++) {
    const a = Math.max(u0, i), b = Math.min(u1, i + 1); if (b <= a) continue; const m = (a + b) / 2 - u0, v = v0 + slope * m, half = (h0 + ((h1 - h0) * m) / (u1 - u0)) * wide;
    for (let j = Math.max(0, Math.floor(v - half)), f = Math.min(H, Math.floor(v + half) + 1); j < f; j++) { const c = (Math.min(v + half, j + 1) - Math.max(v - half, j)) * (b - a); if (c > 0) clear[flat ? j * w + i : i * w + j] *= 1 - Math.min(1, c); }
  }
}

/**
 * WHAT PEOPLE STANDING IN IT SEE, 25 to 75 degrees up and all the way round: six pictures a place, in blocks of a degree as tune_gap.py's, gathered into patches of `size`
 * degrees. -> { n, D: the way of each block's middle, place, patch, omega: the share of the sphere, clear: how much of it is sky }
 */
function looks(rods, places, size = 7.5) {
  const F = 280, B = 5, w = Math.ceil((2 * F * 0.56) / B) * B, h = Math.ceil((2 * F * 0.52) / B) * B, o = { place: [], D: [], clear: [], omega: [], patch: [] }; let patches = 0;
  for (const [pi, C] of places.entries()) {
    const ids = new Map();
    for (let v = 0; v < 6; v++) {
      const az = v * 60 * RAD, ce = Math.cos(50 * RAD), se = Math.sin(50 * RAD), sa = Math.sin(az), ca = Math.cos(az), fwd = [ce * sa, -ce * ca, se], rt = [ca, sa, 0], dn = [se * sa, -se * ca, -ce], clear = new Float32Array(w * h).fill(1), dot = (d, a) => d[0] * a[0] + d[1] * a[1] + d[2] * a[2];
      for (let i = 0; i < rods.length; i += 7) {
        let [A, Z] = [0, 3].map((e) => { const d = [rods[i + e] - C[0], rods[i + e + 1] - C[1], rods[i + e + 2] - C[2]]; return [dot(d, rt), dot(d, dn), dot(d, fwd)]; }); if (A[2] < 0.3 && Z[2] < 0.3) continue;
        if (A[2] < 0.3 || Z[2] < 0.3) { const t = (0.3 - A[2]) / (Z[2] - A[2]), m = A.map((q, k) => q + (Z[k] - q) * t); if (A[2] < 0.3) A = m; else Z = m; }
        band(clear, w, h, (F * A[0]) / A[2] + w / 2, (F * A[1]) / A[2] + h / 2, (F * rods[i + 6]) / A[2], (F * Z[0]) / Z[2] + w / 2, (F * Z[1]) / Z[2] + h / 2, (F * rods[i + 6]) / Z[2]);
      }
      for (let q = 0; q < h / B; q++) for (let p = 0; p < w / B; p++) {
        const x = ((p + 0.5) * B - w / 2) / F, y = ((q + 0.5) * B - h / 2) / F, n = 1 / Math.sqrt(1 + x * x + y * y), d = [0, 1, 2].map((k) => (fwd[k] + x * rt[k] + y * dn[k]) * n), el = Math.asin(d[2]) / RAD; if (el < 25 || el > 75) continue;
        const turn = ((Math.atan2(d[0], -d[1]) / RAD - v * 60 + 540) % 360) - 180; if (turn < -30 || turn >= 30) continue;      // (each way is asked of one picture only)
        let s = 0; for (let j = 0; j < B; j++) for (let i = 0; i < B; i++) s += clear[(q * B + j) * w + p * B + i];
        const eb = Math.floor((el - 25) / size), na = Math.max(1, Math.round((360 * Math.cos((25 + (eb + 0.5) * size) * RAD)) / size)), key = eb * 1000 + Math.floor((((turn + v * 60 + 360) % 360) / 360) * na); if (!ids.has(key)) ids.set(key, patches++);
        o.place.push(pi); o.D.push(...d); o.clear.push(s / B ** 2); o.omega.push(n ** 3); o.patch.push(ids.get(key));
      }
    }
  }
  return { places, patches, n: o.clear.length, place: o.place, D: Float64Array.from(o.D), clear: Float32Array.from(o.clear), omega: Float32Array.from(o.omega), patch: Int32Array.from(o.patch) };
}

const SUNS = [[90, 0], [60, 200], [40, 140], [30, 235]];     // degrees up, and round from the north: straight down first
const toSun = ([el, az]) => [Math.cos(el * RAD) * Math.sin(az * RAD), -Math.cos(el * RAD) * Math.cos(az * RAD), Math.sin(el * RAD)];
/** The light on the ground, half-metre cell by cell, from the rods' own shadows (drawn 2 in a pixel). */
function onGround(rods, sun, px = 0.05) {
  const n = Math.round(SIDE / px), clear = new Float32Array(n * n).fill(1), d = toSun(sun), se = d[2], ce = Math.hypot(d[0], d[1]), sx = ce > 1e-9 ? d[0] / ce : 1, sy = ce > 1e-9 ? d[1] / ce : 0, cot = ce / se;
  for (let i = 0; i < rods.length; i += 7) {
    const x0 = rods[i] - sx * cot * rods[i + 2], y0 = rods[i + 1] - sy * cot * rods[i + 2], x1 = rods[i + 3] - sx * cot * rods[i + 5], y1 = rods[i + 4] - sy * cot * rods[i + 5], len = Math.hypot(x1 - x0, y1 - y0); if (len < 1e-6) continue;
    const al = (-(y1 - y0) * sx + (x1 - x0) * sy) / len, half = rods[i + 6] * Math.sqrt((al / se) ** 2 + 1 - al * al); band(clear, n, n, x0 / px, y0 / px, half / px, x1 / px, y1 / px, half / px);      // (a shadow is drawn out along the sun's way, 1 / sin of its height, and not across it)
  }
  const m = Math.round(0.5 / px), w = 2 * SIDE, out = new Float32Array(w * w); for (let r = 0; r < w; r++) for (let c = 0; c < w; c++) { let s = 0; for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) s += clear[(r * m + j) * n + c * m + i]; out[r * w + c] = s / (m * m); }
  return out;
}
/** Does one fine line pass every rod? The other road to the same light, for the test of the two above. */
function passes(rods, C, d) {
  for (let i = 0; i < rods.length; i += 7) {
    const e = [rods[i + 3] - rods[i], rods[i + 4] - rods[i + 1], rods[i + 5] - rods[i + 2]], m = [rods[i] - C[0], rods[i + 1] - C[1], rods[i + 2] - C[2]], de = d[0] * e[0] + d[1] * e[1] + d[2] * e[2], ee = e[0] ** 2 + e[1] ** 2 + e[2] ** 2, dm = d[0] * m[0] + d[1] * m[1] + d[2] * m[2], em = e[0] * m[0] + e[1] * m[1] + e[2] * m[2], k = ee - de * de;
    const s = k > 1e-12 ? Math.min(1, Math.max(0, (de * dm - em) / k)) : 0, t = dm + s * de; if (t < 0.3) continue; if ((m[0] + s * e[0] - t * d[0]) ** 2 + (m[1] + s * e[1] - t * d[1]) ** 2 + (m[2] + s * e[2] - t * d[2]) ** 2 < rods[i + 6] ** 2) return 0;
  }
  return 1;
}

/**
 * THE LASER. `wide`: its footprint, m (Gaussian, to where 1/7 of its middle's light is left). A pulse comes down one of three slants (the flight lines), loses to each rod what the rod covers of it, and what
 * comes back is smoothed by the pulse's own length (`long`, m, one sigma). A return: a peak of `least` of the pulse or more, `apart` m from the last one, `most` at the most. `bark`: how bright bark is beside the ground.
 */
const LASER = { wide: 0.4, least: 0.06, most: 5, apart: 0.7, long: 0.28, bark: 1, slants: [[0.14, 0.02], [-0.2, -0.05], [0.05, 0.17]] };
/** `per` pulses a square metre over the wood -> seven numbers a return: x, y, z, which return, of how many, class, brightness. `moved`: everything it saw stood so far off (m). */
function fly(rods, per, seed, { laser = {}, moved = [0, 0] } = {}) {
  const L = { ...LASER, ...laser }, g = dice(seed), sg = L.wide / 4, cut = 2.6 * sg, cs = 0.25, W = Math.ceil((SIDE + 12) / cs), pts = [], bin = 0.1, z0 = -1, nb = Math.ceil((HIGH + 2) / bin), reach = Math.ceil(cut / cs), ks = Math.ceil((3 * L.long) / bin), ker = Array.from({ length: 2 * ks + 1 }, (_, i) => Math.exp(-0.5 * (((i - ks) * bin) / L.long) ** 2)), hit = new Float64Array(nb), amp = new Float64Array(nb);
  for (const [dx, dy] of L.slants) {
    /* in the slant's own frame the beam falls straight down; the rods in pieces of 4 cm, the thick ones in strips */
    const X = [], Y = [], Z = [], area = [], cell = [];
    for (let i = 0; i < rods.length; i += 7) {
      const r = rods[i + 6], ax = rods[i] - dx * rods[i + 2], ay = rods[i + 1] - dy * rods[i + 2], ex = rods[i + 3] - dx * rods[i + 5] - ax, ey = rods[i + 4] - dy * rods[i + 5] - ay, len = Math.hypot(ex, ey), n = Math.max(1, Math.ceil(len / 0.04)), st = Math.max(1, Math.ceil((2 * r) / 0.04)); if (len < 1e-4) continue;
      for (let k = 0; k < n; k++) for (let s = 0; s < st; s++) { const t = (k + 0.5) / n, o = ((s + 0.5) / st - 0.5) * 2 * r, x = ax + ex * t - (ey / len) * o + moved[0], y = ay + ey * t + (ex / len) * o + moved[1], c = Math.floor((x + 6) / cs), q = Math.floor((y + 6) / cs); if (c < 0 || q < 0 || c >= W || q >= W) continue; X.push(x); Y.push(y); Z.push(rods[i + 2] + (rods[i + 5] - rods[i + 2]) * t); area.push(((len / n) * 2 * r) / st); cell.push(q * W + c); }
    }
    const start = new Uint32Array(W * W + 1); for (const c of cell) start[c + 1]++; for (let c = 0; c < W * W; c++) start[c + 1] += start[c]; const fill = start.slice(0, W * W), idx = new Uint32Array(cell.length); cell.forEach((c, i) => { idx[fill[c]++] = i; });
    for (let s = Math.round((per / L.slants.length) * SIDE * SIDE); s > 0; s--) {
      const x = g() * SIDE, y = g() * SIDE, c0 = Math.floor((x + 6) / cs), r0 = Math.floor((y + 6) / cs); hit.fill(0); amp.fill(0);
      for (let r = Math.max(0, r0 - reach); r <= Math.min(W - 1, r0 + reach); r++) for (let c = Math.max(0, c0 - reach); c <= Math.min(W - 1, c0 + reach); c++) for (let q = start[r * W + c]; q < start[r * W + c + 1]; q++) { const i = idx[q], d2 = (X[i] - x) ** 2 + (Y[i] - y) ** 2; if (d2 <= cut * cut) hit[Math.floor((Z[i] - z0) / bin)] += (area[i] * Math.exp(-d2 / (2 * sg * sg))) / (2 * Math.PI * sg * sg); }
      const back = (b, v) => { for (let k = -ks; k <= ks; k++) if (b + k >= 0 && b + k < nb) amp[b + k] += v * ker[k + ks]; }; let left = 1;
      for (let b = nb - 1; b >= 0; b--) if (hit[b] > 0) { const e = left * (1 - Math.exp(-hit[b])); left -= e; back(b, e * L.bark); }
      back(Math.floor(-z0 / bin), left); const peaks = [];
      for (let b = nb - 2; b > 0; b--) if (amp[b] >= L.least && amp[b] >= amp[b + 1] && amp[b] > amp[b - 1] && (!peaks.length || (peaks.at(-1)[0] - b) * bin >= L.apart)) peaks.push([b, amp[b]]);
      const kept = peaks.length > L.most ? [...peaks.slice(0, L.most - 1), peaks.at(-1)] : peaks;
      kept.forEach(([b, v], i) => { const z = z0 + (b + 0.5) * bin + g.normal() * 0.03 + (g() - 0.5) * bin, u = x + dx * z, t = y + dy * z; if (u >= 0 && t >= 0 && u < SIDE && t < SIDE) pts.push(u, t, z, i + 1, kept.length, i === kept.length - 1 && Math.abs(z) < 0.25 ? 2 : 1, Math.round(1000 * v)); });
    }
  }
  return pts;
}

/** The returns through the shade map's own steps to its finished model, as the page makes it. `toCm`: the cloud itself on whole centimetres, so that the kept points are the very ones the map was made of. */
function survey(pts, { toCm = false, slope = 0 } = {}) {
  const cell = 1 / mercScale(LAT), [ox, oy] = toMerc(ORIGIN), grid = { x0: ox - (SIDE / 2) * cell, y1: oy + (SIDE / 2) * cell, cell, w: SIDE, h: SIDE, lat: LAT }, n = pts.length / 7, cm = (v) => (toCm ? (Math.floor(v * 100) + 0.5) / 100 : v), whole = (v) => (toCm ? Math.round(v * 100) / 100 : v);
  const cols = { n, x: new Float64Array(n), y: new Float64Array(n), z: new Float64Array(n), cls: new Uint8Array(n), ret: new Uint8Array(n), nret: new Uint8Array(n), intensity: new Uint16Array(n) };
  for (let i = 0; i < n; i++) { cols.x[i] = grid.x0 + whole(cm(pts[7 * i]) * cell); cols.y[i] = grid.y1 - whole(cm(pts[7 * i + 1]) * cell); cols.z[i] = whole(ZG + pts[7 * i + 2] + slope * (pts[7 * i] - 0.5 * pts[7 * i + 1])); cols.ret[i] = pts[7 * i + 3]; cols.nret[i] = pts[7 * i + 4]; cols.cls[i] = pts[7 * i + 5]; cols.intensity[i] = pts[7 * i + 6]; }
  const model = buildCanopy(cols, grid), season = seasonalCanopy(cols, model, { green: null });
  return Object.assign(finishedModel({ model, season, cols }), { cols, grid });
}
/** The grid and the lidar's own cells as writeLight has them (no walk): for many layings without a file. */
function bareGrid(lidar) {
  const { grid: g, layers: { nz, z0, dz } } = lidar.meta, w = g.w * S, h = g.h * S, { mu, kind, ground } = lidar.arrays, was = new Float32Array(w * h * nz), holds = new Uint8Array(w * h * nz);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) { const k = ((r / S) | 0) * g.w + ((c / S) | 0), f = r * w + c; for (let l = 0; l < nz; l++) { const v = mu[k * nz + l]; was[f * nz + l] = v; holds[f * nz + l] = z0 + (l + 1) * dz <= ground[k] ? HOLDS.underGround : !(v > 0) ? NOTHING : (kind[k] === 1 || kind[k] === 4) && v >= SOLID_MU / 2 ? BUILT : PLANT; } }
  return { G: { w, h, nz, z0, dz, lidar, points: lidar.arrays }, was, holds };
}
/** What each half-metre cell truly stops, from the rods in it (as tune_gap.py cells_of): the best such a grid could say. */
function trueCells(rods, { w, h, nz, z0 }) {
  const o = new Float32Array(w * h * nz), g = dice(1), ways = Array.from({ length: 200 }, () => { const s = g.in(Math.sin(25 * RAD), Math.sin(75 * RAD)), c = Math.sqrt(1 - s * s), a = g.in(0, 2 * Math.PI); return [c * Math.cos(a), c * Math.sin(a), s]; });
  for (let i = 0; i < rods.length; i += 7) {
    const e = [0, 1, 2].map((k) => rods[i + 3 + k] - rods[i + k]), len = Math.hypot(...e); if (len < 1e-6) continue; const side = ways.reduce((a, d) => a + Math.sqrt(1 - ((e[0] * d[0] + e[1] * d[1] + e[2] * d[2]) / len) ** 2), 0) / ways.length, n = Math.ceil(len / 0.04);
    for (let k = 0; k < n; k++) { const t = (k + 0.5) / n, c = Math.floor((rods[i] + e[0] * t) * S), r = Math.floor((rods[i + 1] + e[1] * t) * S), l = Math.floor(rods[i + 2] + e[2] * t + ZG - z0); if (c >= 0 && r >= 0 && c < w && r < h && l >= 0 && l < nz) o[(r * w + c) * nz + l] += ((len / n) * 2 * rods[i + 6] * side) / 0.25; }
  }
  return o;
}
/** The same spread evenly over a metre cube, or over the 3 x 3 of them. */
function spread(a, { w, h, nz }, round) {
  const o = new Float32Array(a.length); for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) for (let l = 0; l < nz; l++) { let s = 0, n = 0; const R = r - (r % S), C = c - (c % S); for (let y = R - S * round; y < R + S + S * round; y++) for (let x = C - S * round; x < C + S + S * round; x++) if (x >= 0 && y >= 0 && x < w && y < h) { s += a[(y * w + x) * nz + l]; n++; } o[(r * w + c) * nz + l] = s / n; } return o;
}

/** The light left along one line in M maps at once, laid side by side (mu[cell * M + map]); lengths in metres, C in metres from the north-west corner and absolute up. */
function through(mu, M, { w, h, nz, z0, dz }, C, d, start, tau) {
  tau.fill(0); const vx = d[0] * S, vy = d[1] * S, vz = d[2] / dz, px = C[0] * S + vx * start, py = C[1] * S + vy * start, pz = (C[2] - z0) / dz + vz * start; let i = Math.floor(px), j = Math.floor(py), k = Math.floor(pz), t = start;
  const next = (v, p, q) => (v > 1e-9 ? t + (q + 1 - p) / v : v < -1e-9 ? t + (q - p) / v : Infinity), sx = vx > 0 ? 1 : -1, sy = vy > 0 ? 1 : -1, ix = Math.abs(1 / vx), iy = Math.abs(1 / vy); let nx = next(vx, px, i), ny = next(vy, py, j), nk = next(vz, pz, k);
  while (i >= 0 && j >= 0 && i < w && j < h && k < nz) { const e = Math.min(nx, ny, nk), q = ((j * w + i) * nz + k) * M, ln = e - t; for (let m = 0; m < M; m++) tau[m] += mu[q + m] * ln; t = e; if (nx <= e) { i += sx; nx += ix; } else if (ny <= e) { j += sy; ny += iy; } else { k++; nk += 1 / vz; } }
}

/** Light said against light true: the lean, the error (half and four in five under; root mean square), and how much of the variation it follows (tune_gap.py follow). */
function beside(m, p) {
  const n = p.length, mean = (a) => a.reduce((x, y) => x + y, 0) / n, mp = mean(p), e = Float64Array.from(m, (v, i) => Math.abs(v - p[i])).sort(); let se = 0, all = 0; for (let i = 0; i < n; i++) { se += (m[i] - p[i]) ** 2; all += (p[i] - mp) ** 2; }
  return { lean: 100 * (mean(m) - mp), half: 100 * e[n >> 1], four: 100 * e[Math.floor(0.8 * n)], rms: 100 * Math.sqrt(se / n), follows: 100 * (1 - se / all) };
}
/** A wood with everything known of its light. */
function world(seed, { places = 12, ...o } = {}) {
  const rods = wood(seed, o), g = dice(seed + 1000), L = looks(rods, Array.from({ length: places }, () => [g.in(5, SIDE - 5), g.in(5, SIDE - 5), EYE])), om = new Float64Array(L.patches), sky = new Float64Array(L.patches); for (let i = 0; i < L.n; i++) { om[L.patch[i]] += L.omega[i]; sky[L.patch[i]] += L.omega[i] * L.clear[i]; }
  const mid = Float64Array.from(om).sort()[L.patches >> 1], keep = [...om.keys()].filter((i) => om[i] > mid / 2); return { seed, rods, L, om, sky: sky.map((v, i) => v / om[i]), keep, ground: SUNS.map((s) => onGround(rods, s)) };
}
/** Maps ([name, mu]) asked of a wood's light: by patches of sky, and on the ground cell by cell. Then all of it again with each map's plant made so much denser or thinner that its light is right as a whole: what is left is the laying's own. */
function judged(Wd, maps, G, times = null) {
  const M = maps.length, n = maps[0][1].length, mu = new Float32Array(n * M), { L, om, sky, keep, ground } = Wd, tau = new Float64Array(M), sum = maps.map(() => new Float64Array(L.patches)), dark = new Float32Array(L.n * M); maps.forEach(([, a], m) => { for (let i = 0; i < n; i++) mu[i * M + m] = a[i] * (times ? times[m] : 1); });
  for (let i = 0; i < L.n; i++) { const C = L.places[L.place[i]]; through(mu, M, G, [C[0], C[1], ZG + C[2]], [L.D[3 * i], L.D[3 * i + 1], L.D[3 * i + 2]], 0.3, tau); for (let m = 0; m < M; m++) { sum[m][L.patch[i]] += L.omega[i] * Math.exp(-tau[m]); dark[i * M + m] = tau[m]; } }
  const truth = keep.map((i) => sky[i]), said = sum.map((s) => keep.map((i) => s[i] / om[i])), over = (a, f) => { let s = 0, k = 0; truth.forEach((v, i) => { if (f(v)) { s += a[i]; k++; } }); return (100 * s) / k; };
  const out = maps.map(([name], m) => ({ name, sky: beside(said[m], truth), clear: over(said[m], (v) => v > 0.95), dark: over(said[m], (v) => v < 1 / 3), ground: [] })), edge = 6;
  SUNS.forEach((s, q) => { const d = toSun(s), T = maps.map(() => []), t = []; for (let r = edge; r < G.h - edge; r++) for (let c = edge; c < G.w - edge; c++) { through(mu, M, G, [(c + 0.5) / S, (r + 0.5) / S, ZG + 0.05], d, 0, tau); for (let m = 0; m < M; m++) T[m].push(Math.exp(-tau[m])); t.push(ground[q][r * G.w + c]); } out.forEach((o, m) => o.ground.push(beside(T[m], t))); });
  if (!times) {
    const want = truth.reduce((a, b) => a + b, 0) / truth.length, ok = new Uint8Array(L.patches); for (const i of keep) ok[i] = 1;
    out.forEach((o, m) => { let lo = 0.05, hi = 10; for (let k = 0; k < 18; k++) { const f = Math.sqrt(lo * hi); let s = 0; for (let i = 0; i < L.n; i++) if (ok[L.patch[i]]) s += (L.omega[i] / om[L.patch[i]]) * Math.exp(-f * dark[i * M + m]); if (s / keep.length > want) lo = f; else hi = f; } o.times = Math.sqrt(lo * hi); });
    judged(Wd, maps, G, out.map((o) => o.times)).forEach((e, m) => { out[m].even = e; });
  }
  return out;
}
const TRIED = [['same', 'same'], ['own', 'own'], ['gather', 'gather'], ['half', 'half'], ['both', 'both'], ['blob 0.25', 'blob', { radius: 0.25 }], ['blob 0.5', 'blob', { radius: 0.5 }], ['blob 0.75', 'blob', { radius: 0.75 }], ['blob 1', 'blob', { radius: 1 }], ['blob 1.5', 'blob', { radius: 1.5 }], ['same, weight 2', 'same', { weight: '2' }], ['blob 1, weight 2', 'blob', { radius: 1, weight: '2' }], ['same, bright', 'same', { weight: 'bright' }], ['blob 1, bright', 'blob', { radius: 1, weight: 'bright' }]];
/** Every way of `list` in one wood, seen by one laser. */
function trial(Wd, per, { list = TRIED, laser = {}, moved = [0, 0], older = null, dim = null, oracles = false, seed = 11 } = {}) {
  const pts = fly(older || Wd.rods, per, seed + Wd.seed, { laser, moved }); if (dim) dim(pts); const { G, was, holds } = bareGrid(survey(pts)), Q1 = pulsesOf(G), qs = { 1: Q1 };
  const maps = list.map(([name, way, k = {}]) => { const K = { ...KNOBS, ...k }; qs[K.weight] ??= pulsesOf(G, K.weight); return [name, layLidar(qs[K.weight], Q1, was, holds, way, K).out]; });
  if (!oracles) return judged(Wd, maps, G);
  const t = trueCells(Wd.rods, G), up = (a) => { let q = 0; for (let i = 0; i < a.length; i++) if (G.z0 + ((i % G.nz) + 1) * G.dz > ZG + GRASS_M) q += a[i]; return q; }, all = up(t); maps.unshift(['TRUE half metres', t], ['TRUE metre cubes', spread(t, G, 0)], ['TRUE, 3 x 3 spread', spread(t, G, 1)]);
  return judged(Wd, maps, G).map((o, m) => ({ ...o, plant: (100 * up(maps[m][1])) / all }));
}
/** The mean over woods, a row a way; `won`: in how many of them its error, as light as the truth, was less than that of the map as it is (the sky, the ground). */
function meanOf(trials) {
  const as = trials[0].findIndex((o) => o.name === 'same'); return trials[0].map(({ name }, m) => { const a = (f) => trials.reduce((s, t) => s + f(t[m]), 0) / trials.length, g = (o, f) => o.ground.reduce((s, q) => s + f(q), 0) / o.ground.length;
    return { name, lean: a((o) => o.sky.lean), half: a((o) => o.sky.half), four: a((o) => o.sky.four), rms: a((o) => o.sky.rms), follows: a((o) => o.sky.follows), clear: a((o) => o.clear), dark: a((o) => o.dark), times: a((o) => o.times), plant: a((o) => o.plant), evenRms: a((o) => o.even.sky.rms), evenFollows: a((o) => o.even.sky.follows), evenClear: a((o) => o.even.clear), gLean: a((o) => g(o, (q) => q.lean)), gRms: a((o) => g(o, (q) => q.rms)), gFollows: a((o) => g(o, (q) => q.follows)), down: a((o) => o.ground[0].rms), gEven: a((o) => g(o.even, (q) => q.rms)), won: as < 0 || as === m ? '' : [(o) => o.even.sky.rms, (o) => g(o.even, (q) => q.rms)].map((f) => trials.filter((t) => f(t[m]) < f(t[as])).length).join(', ') }; });
}
function table(title, rows) {
  const f = (v, n = 6, d = 1) => v.toFixed(d).padStart(n); say(title);
  say('    laid                 |  sky, patches of 7.5 degrees: light less true, error half / 4 in 5 / rms, follows | clear passes, dark | OF THE TRUE PLANT it holds | AS LIGHT AS THE TRUTH: times, rms, follows, clear | ground: less true, rms, follows, straight down | as light | nearer than "same" in how many woods, sky, ground');
  for (const o of rows) say(`    ${o.name.padEnd(20)} |${f(o.lean)}${f(o.half)}${f(o.four)}${f(o.rms)}${f(o.follows, 5, 0)}% |${f(o.clear)}${f(o.dark, 5, 0)} |${f(o.plant, 5, 0)}% |${f(o.times, 6, 2)}${f(o.evenRms)}${f(o.evenFollows, 5, 0)}%${f(o.evenClear)} |${f(o.gLean)}${f(o.gRms)}${f(o.gFollows, 5, 0)}%${f(o.down)} |${f(o.gEven)} | ${o.won}`);
}
function bench(o) {
  const n = Number(o.woods || 4), pers = String(o.per || '2,4,8').split(',').map(Number), mv = Number(o.moved || 0), laser = Object.fromEntries(['least', 'wide', 'bark'].filter((k) => o[k]).map((k) => [k, Number(o[k])])), list = o.ways ? TRIED.filter(([t]) => String(o.ways).split('+').some((q) => t.includes(q))) : TRIED;
  const W = Array.from({ length: n }, (_, i) => world(3 + i, { ...(o.trees ? { trees: Number(o.trees) } : {}), ...(o.limbs ? { limbs: Number(o.limbs) } : {}) }));
  say(`${n} made-up woods, ${num(W.reduce((a, q) => a + q.keep.length, 0))} patches of sky (${(100 * W.reduce((a, q) => a + q.keep.reduce((s, i) => s + q.sky[i], 0) / q.keep.length, 0) / n).toFixed(1)}% of it seen), the ground under ${SUNS.length} suns.${mv ? ` The lidar's wood stood ${mv} m off.` : ''}${o.grown ? ' Its twigs and branchlets were others.' : ''}`);
  for (const per of pers) table(`  ${per} PULSES A SQUARE METRE`, meanOf(W.map((q) => trial(q, per, { list, laser, moved: [0.8 * mv, 0.6 * mv], older: o.grown ? wood(q.seed, { grown: q.seed + 500, ...(o.trees ? { trees: Number(o.trees) } : {}), ...(o.limbs ? { limbs: Number(o.limbs) } : {}) }) : null, oracles: true }))));
}

// ---------------------------------------------------------------------------------------------- the self-test

/** A lot on a slope (6 in 100), with a house at the wood's edge, a spruce nothing got through, a hedge to the knee and a walk's record in it: plant only the walk has, low air seen open under the trees, a band of high air seen empty. -> { dir (its files), G, L } */
async function madeLot({ toCm = true } = {}) {
  const pts = [], all = fly(wood(3), 4, 21), g = dice(4), house = [29, 38, 27, 35], spruce = [33, 38, 13, 18], into = (i, q) => all[i] > q[0] && all[i] < q[1] && all[i + 1] > q[2] && all[i + 1] < q[3]; for (let i = 0; i < all.length; i += 7) if (!into(i, house) && !into(i, spruce)) for (let k = 0; k < 7; k++) pts.push(all[i + k]);
  for (let i = 4 * (house[1] - house[0]) * (house[3] - house[2]); i > 0; i--) pts.push(g.in(house[0], house[1]), g.in(house[2], house[3]), 4.6 + 0.03 * g.normal(), 1, 1, 1, 700);
  for (let i = 8 * 25; i > 0; i--) { const x = g.in(33, 38), y = g.in(13, 18), z = g.in(8, 9.5); pts.push(x, y, z, 1, 2, 1, 400, x, y, x > 34.5 ? z - 0.8 : g.in(4, 7), 2, 2, 1, 300); } for (let i = 60; i > 0; i--) pts.push(g.in(20, 27), g.in(38, 41), g.in(0.35, 0.95), 1, 1, 1, 500);
  const lidar = survey(pts, { toCm, slope: 0.06 }), cm = 0.3048, pack = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength)).toString('base64'), boxes = [], half = SIDE / 2, sq = 0.6096, i0 = Math.floor(-half / sq), sw = 2 * -i0, seen = new Uint8Array(sw * sw).fill(255), bands = new Uint8Array(2 * sw * sw).fill(255);
  for (const [x0, y0, lo, hi] of [[23, 4, 3, 24], [8, 36, 25, 52]]) for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) boxes.push([Math.floor((x0 - half) / cm) + i, Math.floor((half - y0) / cm) - j, lo, hi]);
  for (let r = 0; r < sw; r++) for (let c = 0; c < sw; c++) { const x = half + (i0 + c + 0.5) * sq, y = half - (i0 + r + 0.5) * sq; if (x > 12 && x < 30 && y > 14 && y < 27) seen[r * sw + c] = 24; if (x > 8 && x < 15 && y > 8 && y < 20) { bands[2 * (r * sw + c)] = 40; bands[2 * (r * sw + c) + 1] = 75; } }
  const plants = { v: 1, cellM: cm, boxes, walk: '1796083200000', seen: { cellM: sq, i0, j0: i0, w: sw, h: sw, capDm: 24, notSeen: 255, enc: 'zlib+base64', clearTo: pack(seen) }, clearHigh: { cellM: sq, i0, j0: i0, w: sw, h: sw, unitDm: 1, notSeen: 255, enc: 'zlib+base64', bands: pack(bands) } };
  const dir = mkdtempSync(join(tmpdir(), 'lay-')), log = console.log; await writeGrid(join(dir, 'grid'), lidar, ORIGIN, null, plants); const G = await readGrid(join(dir, 'grid')); console.log = () => {}; try { await writeLight(join(dir, 'light'), { G, plants }); } finally { console.log = log; }
  return { dir, G, L: readLight(join(dir, 'light'), G), lidar, pts };
}

/** Every way held to what it says it does, on that lot; what a return is and where it fell is worked out here by itself, from the kept numbers. Throws where one does not. */
export function checks({ G, L }, assert) {
  const { w, h, nz, z0, dz } = G, n = w * h * nz, P = G.points, Q1 = pulsesOf(G), cm = G.lidar.meta.grid.cell * 100, W = w / S, near = (a, b, tol, what) => assert.ok(Math.abs(a - b) <= tol, `${what}: ${a}, wanted ${b}`), sum = (a, on = () => true) => { let t = 0; for (let i = 0; i < a.length; i++) if (on(i)) t += a[i]; return t; };
  /* the returns over the grass: of a pulse, how much; by half-metre cell and by metre cube */
  const fell = new Float64Array(n), inCube = new Float64Array(W * (h / S) * nz), low = new Float64Array(W * (h / S)), spots = [];
  for (let i = 0; i < P.ptX.length; i++) { const c = Math.floor((P.ptX[i] / cm) * 2), r = Math.floor((P.ptY[i] / cm) * 2), k = (r >> 1) * W + (c >> 1), z = P.ptZ[i] / 100, one = 1 / (P.ptRet[i] & 15); if (c >= w || r >= h) continue; if (z <= G.lidar.arrays.ground[k] + GRASS_M) { low[k] += one; continue; } const l = Math.floor((z - z0) / dz); fell[(r * w + c) * nz + l] += one; inCube[k * nz + l] += one; spots.push(P.ptX[i] / cm, P.ptY[i] / cm, (z - z0) / dz); }
  const cubeOf = (i) => { const l = i % nz, f = (i - l) / nz; return ((((f / w) | 0) >> 1) * W + ((f % w) >> 1)) * nz + l; }, plant = (i) => L.lidarKind[i] === PLANT, hard = (v) => v >= SOLID_MU * 0.99, V = dz / 4, was = sum(L.lidarBare, plant) * V, solid = sum(L.lidarBare, (i) => plant(i) && hard(L.lidarBare[i])) * V;
  const p = proof(Q1, L.lidarBare, L.lidarKind); assert.ok(p.cubes > 3000 && p.same === p.cubes && !p.extra && p.filled > 8, `the shade map's own numbers from the points: ${JSON.stringify(p)}`);
  const free = (i) => (L.fusedKind[i] === PLANT || L.fusedKind[i] === NOTHING) && (L.lidarKind[i] === PLANT || L.lidarKind[i] === NOTHING) && Math.abs(L.fusedBare[i] - L.lidarBare[i]) < 1e-5, copy = Object.fromEntries(Object.keys(FILES).map((k) => [k, L[k].slice()]));
  const emptied = sum(L.lidarBare, (i) => plant(i) && !(L.fusedBare[i] > 0)), only = sum(L.fusedBare, (i) => L.fusedKind[i] === HOLDS.walkPlant), wall = sum(L.lidarBare, (i) => L.lidarKind[i] === BUILT); assert.ok(emptied > 20 && only > 20 && wall > 500, `the lot has what is to be left alone: ${[emptied, only, wall]}`);
  const run = (way, K = {}) => {
    const o = lay(G, L, way, K), name = `${way} ${JSON.stringify(K)}`; let bad = 0, moved = 0, wrong = 0, thick = 0;
    for (let i = 0; i < n; i++) {
      const a = plant(i) || L.lidarKind[i] === NOTHING; if (!a && (o.lidarBare[i] !== L.lidarBare[i] || o.lidarKind[i] !== L.lidarKind[i])) bad++; if (!free(i) && (o.fusedBare[i] !== L.fusedBare[i] || o.fusedKind[i] !== L.fusedKind[i])) bad++;
      if (free(i) && way !== 'blob' && o.fusedBare[i] !== o.lidarBare[i]) wrong++; if (way !== 'own' && K.fill !== 0 && !K.times && !K.weight && plant(i) && hard(L.lidarBare[i]) && Math.abs(o.lidarBare[i] - L.lidarBare[i]) > 1e-4) thick++; if (Math.abs(o.lidarBare[i] - L.lidarBare[i]) > 1e-4 * L.lidarBare[i] + 1e-6) moved++; if ((o.lidarKind[i] === PLANT && !(o.lidarBare[i] > 0)) || (o.lidarKind[i] === NOTHING && o.lidarBare[i] > 0) || (o.fusedKind[i] === PLANT && !(o.fusedBare[i] > 0)) || (o.fusedKind[i] === NOTHING && o.fusedBare[i] > 0)) wrong++;
    }
    assert.equal(bad, 0, `${name}: a wall, the ground, the walks' plant or what the walks changed was touched`); assert.equal(wrong, 0, `${name}: the two copies, or what a cell holds`); assert.equal(thick, 0, `${name}: solid plant is left as it is`); if (!K.leaf) assert.deepEqual([o.fusedLeaf, o.lidarLeaf], [L.fusedLeaf, L.lidarLeaf], `${name}: the leaf copy`);
    const m = o.told.mass, laid = sum(o.lidarBare, (i) => o.lidarKind[i] === PLANT) * V; near(m.laid, laid, 1e-3 * laid, `${name}: what it says it laid`); near(m.was, was, 1e-3 * was, `${name}: what was there`); return Object.assign(o, { laid, moved });
  };
  { const o = run('same'); near(o.laid, was, 1e-3 * was, 'the same map again'); assert.ok(o.moved < 0.01 * p.cubes * 4, `the same map again: ${o.moved} cells differ`); }
  { const o = run('same', { fill: 0 }), q = canopyOf(Q1), f0 = canopyOf(Q1, { fill: false }).mu; let given = 0; for (let i = 0; i < n; i++) if (plant(i)) { const c = cubeOf(i); near(o.lidarBare[i], f0[c], 1e-3 * f0[c] + 1e-5, 'the fill taken back'); if (q.filled[c]) given++; } assert.ok(given >= 12 && o.laid < was, 'what was solid only for want of anything beneath'); }
  /* its own pulses: straight down a column passes the share of them that reached the grass */
  { const o = run('own', { fill: 0 }); let asked = 0; for (let k = 0; k < low.length; k++) { let up = 0, tau = 0, f = (((k / W) | 0) * S * w + (k % W) * S) * nz, ok = low[k] > 0.05; for (let l = 0; l < nz; l++) { up += inCube[k * nz + l]; tau += o.lidarBare[f + l] * dz; if (L.lidarKind[f + l] !== PLANT && inCube[k * nz + l] > 0) ok = false; } if (!ok || !(up > 0)) continue; near(Math.exp(-tau), low[k] / (low[k] + up), 1e-4, 'the light straight down a column by its own pulses'); asked++; } assert.ok(asked > 300); }
  /* the same law with the other weights, what a return stopped worked out here: its brightness as kept, or a power */
  for (const [weight, of] of [['bright', (i) => P.ptI[i]], ['2', (i) => { const m = P.ptRet[i] & 15; return P.ptRet[i] >> 4 === m ? 1 - (m - 1) / m ** 2 : 1 / m ** 2; }]]) {
    const o = run('own', { fill: 0, weight }), here = new Float64Array(low.length), grass = new Float64Array(low.length); let asked = 0; for (let i = 0; i < P.ptX.length; i++) { const c = Math.floor(P.ptX[i] / cm), r = Math.floor(P.ptY[i] / cm); if (c >= W || r >= h / S) continue; (P.ptZ[i] / 100 <= G.lidar.arrays.ground[r * W + c] + GRASS_M ? grass : here)[r * W + c] += of(i); }
    for (let k = 0; k < low.length; k++) { let tau = 0, ok = low[k] > 0.05 && here[k] > 0 && grass[k] > 0.02 * here[k]; const f = (((k / W) | 0) * S * w + (k % W) * S) * nz; for (let l = 0; l < nz; l++) { tau += o.lidarBare[f + l] * dz; if (L.lidarKind[f + l] !== PLANT && inCube[k * nz + l] > 0) ok = false; } if (!ok) continue; near(Math.exp(-tau), grass[k] / (grass[k] + here[k]), 1e-3, `weight ${weight}: the light straight down a column`); asked++; } assert.ok(asked > 300);
  }
  /* what the file has by a rule the points know nothing of is kept: another weight, or no fill, changes the file's number in the measure it changes the points' own */
  { const soft = (a) => a.map((v) => (v > 0 && !hard(v) ? 0.8 * v : v)), G8 = { ...G, lidar: { ...G.lidar, arrays: { ...G.lidar.arrays, mu: soft(G.lidar.arrays.mu) } } }, L8 = { ...L, lidarBare: L.lidarBare.map((v, i) => (plant(i) && v > 0 && !hard(v) ? 0.8 * v : v)) }; for (const way of ['same', 'gather']) { const a = lay(G, L, way, { weight: '2' }).lidarBare, b = lay(G8, L8, way, { weight: '2' }).lidarBare; let off = 0; for (let i = 0; i < n; i++) if (plant(i) && !hard(L.lidarBare[i]) && a[i] > 0 && Math.abs(b[i] - 0.8 * a[i]) > 1e-3 * a[i] && !hard(a[i])) off++; assert.ok(off < 0.02 * p.cubes, `${way}: a rule of the file's own is lost in ${off} cells`); } }
  /* gathered: nothing lost, and nothing left where no return fell */
  const back = (o) => o.told.mass.toBuilt + o.told.mass.toSolid + o.told.mass.lost;
  const gat = run('gather'); near(gat.laid + back(gat), was, 1e-3 * was, 'gathered: all of it is somewhere'); assert.ok(gat.told.mass.toBuilt > 0 && gat.told.proof.pooled > 200, 'a roof\'s returns were spread over the air beside it');
  { let air = 0; for (let i = 0; i < n; i++) if (gat.lidarKind[i] === PLANT && !hard(gat.lidarBare[i]) && !(inCube[cubeOf(i)] > 0)) air++; assert.ok(air < 0.002 * n / nz, `gathered: ${air} cells of plant with no return in their cube`); }
  /* on half-metre cells: each cube's own, and just where its returns fell */
  for (const [way, from] of [['half', L.lidarBare], ['both', gat.lidarBare]]) {
    const o = run(way), A = new Float64Array(inCube.length), B = new Float64Array(inCube.length); let astray = 0; for (let i = 0; i < n; i++) if (plant(i)) { const q = cubeOf(i); A[q] += from[i]; B[q] += o.lidarBare[i]; if (inCube[q] > 0 && !hard(from[i]) && from[i] > 0 && fell[i] > 0 !== o.lidarBare[i] > 0) astray++; }
    for (let q = 0; q < A.length; q++) if (Math.abs(A[q] - B[q]) > 1e-3 * A[q] + 1e-5) assert.fail(`${way}: a cube's own was not kept, ${A[q]} and ${B[q]}`); assert.equal(astray, 0, `${way}: cells filled where no return fell, or empty where one did`);
  }
  let all = 0;        // what the map pooled everywhere stops, square by square, what is left as it is in none of them
  for (let r = 0; r < h / S; r++) for (let c = 0; c < W; c++) for (let l = 0; l < nz; l++) { let here = 0, into = 0, some = 0, of = 0; for (let y = Math.max(0, r - 1); y <= Math.min(h / S - 1, r + 1); y++) for (let x = Math.max(0, c - 1); x <= Math.min(W - 1, c + 1); x++) { of++; const k = y * W + x, i = (y * S * w + x * S) * nz + l; if (L.lidarKind[i] === BUILT || (plant(i) && hard(L.lidarBare[i]))) continue; some++; here += inCube[k * nz + l]; into += low[k]; for (let m = 0; m <= l; m++) into += inCube[k * nz + m]; } if (here > 0) all += -Math.log(Math.max(P_MIN, 1 - here / into)) * (some / of) * dz; }
  /* a ball round each return: the whole of what the map pooled everywhere stops, none of it farther off than the ball reaches, and some of it where the return is */
  for (const radius of [0.25, 0.75]) {
    const o = run('blob', { radius }); near(o.laid - solid + back(o), all, 2e-3 * was, `balls of ${radius} m: all of it is somewhere`); const may = new Uint8Array(n), mayF = new Uint8Array(n), R = 2 * radius; let far = 0, bare = 0, over = 0;
    for (let i = 0; i < spots.length; i += 3) { const [x, y, z] = [spots[i] * 2, spots[i + 1] * 2, spots[i + 2]], f = (Math.floor(y) * w + Math.floor(x)) * nz + Math.floor(z), told_ = free(f); for (let r = Math.max(0, Math.floor(y - R)); r <= Math.min(h - 1, Math.floor(y + R)); r++) for (let c = Math.max(0, Math.floor(x - R)); c <= Math.min(w - 1, Math.floor(x + R)); c++) for (let l = Math.max(0, Math.floor(z - radius / dz)); l <= Math.min(nz - 1, Math.floor(z + radius / dz)); l++) { may[(r * w + c) * nz + l] = 1; if (told_) mayF[(r * w + c) * nz + l] = 1; } if (plant(f) && !(o.lidarBare[f] > 0)) bare++; }
    for (let i = 0; i < n; i++) { if (o.lidarKind[i] === PLANT && !hard(L.lidarBare[i]) && !may[i]) far++; if (free(i) && o.fusedKind[i] === PLANT && !hard(L.lidarBare[i]) && !mayF[i]) over++; } let under = 0; for (let i = 0; i < n; i++) if (o.lidarKind[i] === PLANT && L.lidarKind[i] === NOTHING && z0 + ((i % nz) + 1) * dz <= G.lidar.arrays.ground[(cubeOf(i) / nz) | 0] + GRASS_M) under++; assert.equal(under, 0, `balls of ${radius} m: cells filled under the grass line`); assert.equal(far, 0, `balls of ${radius} m: cells filled farther from any return`); assert.equal(bare, 0, `balls of ${radius} m: returns whose own cell is empty`); assert.equal(over, 0, `balls of ${radius} m: a return the walks' air has emptied still hangs over it`); assert.ok(o.told.silent > 20);
  }
  /* the ball is round, as wide as it is said to be and with its middle at the return: one return at a time, the others silent, where nothing is near that a ball may not enter (cells are 0.5 m wide and dz high: their own spread is taken off) */
  { const Q = pulsesOf(G), K = { ...KNOBS, radius: 1 }, v = [0, 0, 0], c1 = [0, 0, 0]; let m = 0; for (let i = 0; i < Q.n && m < 60; i += 7) {
    if (Q.cube[i] < 0) continue; const x = Q.x[i] * S, y = Q.y[i] * S, z = (Q.z[i] / 100 - z0) / dz; let clear = x > 5 && y > 5 && x < w - 5 && y < h - 5 && z > 3 && z < nz - 3; for (let r = Math.floor(y) - 3; clear && r <= y + 3; r++) for (let c = Math.floor(x) - 3; clear && c <= x + 3; c++) for (let l = Math.floor(z) - 2; l <= z + 2; l++) { const f = (r * w + c) * nz + l; if (!(plant(f) || L.lidarKind[f] === NOTHING) || hard(L.lidarBare[f]) || z0 + l * dz <= G.lidar.arrays.ground[(cubeOf(f) / nz) | 0] + GRASS_M) clear = false; } if (!clear) continue;
    const skip = new Uint8Array(Q.n).fill(1); skip[i] = 0; const { out } = layLidar(Q, Q, L.lidarBare, L.lidarKind, 'blob', K, skip); let t = 0; const a = [0, 0, 0], b = [0, 0, 0]; for (let r = Math.floor(y) - 3; r <= y + 3; r++) for (let c = Math.floor(x) - 3; c <= x + 3; c++) for (let l = Math.floor(z) - 2; l <= z + 2; l++) { const q = out[(r * w + c) * nz + l]; if (!(q > 0)) continue; t += q; [(c + 0.5 - x) / S, (r + 0.5 - y) / S, (l + 0.5 - z) * dz].forEach((d, e) => { a[e] += q * d; b[e] += q * d * d; }); }
    for (let e = 0; e < 3; e++) { c1[e] += a[e] / t; v[e] += b[e] / t; } m++; }
    assert.ok(m >= 40, `${m} returns by themselves`); for (let e = 0; e < 3; e++) { near(c1[e] / m, 0, 0.06, `a ball's middle, ${'xyz'[e]}`); near(v[e] / m - (e < 2 ? 1 / S ** 2 : dz ** 2) / 12, 0.2, 0.04, `a ball of 1 m, its spread along ${'xyz'[e]}`); } }
  /* nothing laid: the file's own numbers, and a factor is a factor on all of it; the lidar alone where the judge reads */
  { const o = run('file'), t = run('file', { times: 0.5 }); let off = 0; for (let i = 0; i < n; i++) if (o.lidarBare[i] !== L.lidarBare[i] || o.fusedBare[i] !== L.fusedBare[i] || Math.abs(t.lidarBare[i] - (plant(i) ? 0.5 : 1) * L.lidarBare[i]) > 1e-6) off++; assert.equal(off, 0, 'the file\'s own numbers'); }
  for (const [way, K] of [['file', {}], ['blob', { radius: 1 }]]) { const o = lay(G, L, way, { ...K, alone: 1 }), q = lay(G, L, way, K); for (const a of ['Bare', 'Kind', 'Leaf']) { assert.deepEqual(o[`fused${a}`], q[`lidar${a}`], 'the lidar alone where the fused map stood'); assert.deepEqual(o[`lidar${a}`], q[`lidar${a}`]); } assert.ok(!o.fusedKind.includes(HOLDS.walkPlant)); }
  /* a light dir of another lidar of the same size is refused */
  { const mu = Float32Array.from(G.lidar.arrays.mu); let k = 0; for (let i = 0; i < mu.length; i++) if (mu[i] > 0 && mu[i] < 4 && ++k % 20 === 0) mu[i] *= 1.1; assert.throws(() => lay({ ...G, lidar: { ...G.lidar, arrays: { ...G.lidar.arrays, mu } } }, L, 'same'), /not the lidar of this grid/); }
  /* what a return weighs: a pulse adds up to one; brightness counts by its ratios alone; a factor is a factor */
  for (const p_ of ['1', '1.5', '2']) { const wt = weighed(P, p_); let whole = 0; for (let i = 0; i < wt.length; i++) { const m = P.ptRet[i] & 15; if (P.ptRet[i] >> 4 !== 1 || i + m > wt.length) continue; let t = 0, ok = true; for (let q = 0; q < m; q++) { t += wt[i + q]; if (P.ptRet[i + q] !== (((q + 1) << 4) | m)) ok = false; } if (ok) { near(t, 1, 1e-5, `weight ${p_}: a pulse adds up to one`); whole++; } } assert.ok(whole > 3000); }
  { const o = run('blob', { weight: 'bright' }), G2 = { ...G, points: { ...P, ptI: P.ptI.map((v) => 3 * v) } }, q = lay(G2, L, 'blob', { weight: 'bright' }), t = run('blob', { weight: 'bright', times: 0.5 }); let off = 0; for (let i = 0; i < n; i++) if (plant(i) && (Math.abs(q.lidarBare[i] - o.lidarBare[i]) > 1e-3 * o.lidarBare[i] + 1e-6 || Math.abs(2 * t.lidarBare[i] - o.lidarBare[i]) > 1e-5 * o.lidarBare[i] + 1e-6)) off++; assert.equal(off, 0, 'three times the brightness, or half the density'); assert.ok(o.laid < 0.8 * was, 'by its brightness a twig stops less than half a pulse'); assert.throws(() => lay({ ...G, points: { ...P, ptI: new Uint16Array(P.ptI.length) } }, L, 'same', { weight: 'bright' }), /no brightness/); }
  { const o = run('same', { weight: '2' }); assert.ok(o.laid < 0.8 * was && o.laid > 0.2 * was, `weight 2 is thinner: ${o.laid / was}`); }
  /* the leaf copy: only where the laying emptied a cell and nothing at all is left within a metre */
  { const o = run('both', { leaf: 1 }); let cut = 0; for (const m of ['lidar', 'fused']) for (let i = 0; i < n; i++) { if (o[`${m}Leaf`][i] === L[`${m}Leaf`][i]) continue; cut++; const l = i % nz, f = (i - l) / nz, c = f % w, r = (f / w) | 0; assert.ok(o[`${m}Leaf`][i] === 0 && L[`${m}Kind`][i] === PLANT && !(o[`${m}Bare`][i] > 0), 'a leaf cell the laying did not empty'); for (const [x, y, v] of [[0, 0, 1], [0, 0, -1], [1, 0, 0], [2, 0, 0], [-2, 0, 0], [0, 2, 0], [0, -2, 0], [1, 1, 0], [-1, 1, 0], [1, -1, 0]]) if (c + x >= 0 && c + x < w && r + y >= 0 && r + y < h && l + v >= 0 && l + v < nz) assert.ok(!(o[`${m}Bare`][((r + y) * w + c + x) * nz + l + v] > 0), 'a leaf cell emptied beside something'); } assert.ok(cut > 5 && o.told.lidar.leaves + o.told.fused.leaves === cut, `${cut} leaf cells emptied`); }
  for (const k of Object.keys(FILES)) assert.deepEqual(L[k], copy[k], 'the light dir handed in was written on');
}

/* Faults put in on purpose, each in a copy of this very file: [what, as it is written, as it is made]. The checks are to catch every one. */
const FAULTS = [
  ['the points\' south taken for north', "const c = Math.floor(P.ptX[i] / cx), r = Math.floor(P.ptY[i] / cy);", 'const c = Math.floor(P.ptX[i] / cx), r = H - 1 - Math.floor(P.ptY[i] / cy);'],
  ['east and west of a cube changed over', "(Math.floor(x[i] * S) % S)] += wt[i];", '(1 - (Math.floor(x[i] * S) % S))] += wt[i];'],
  ['the 3 x 3 not shared out among its returns', 'const part = (m * ret[j]) / ret9[i];', 'const part = m * ret[j];'],
  ['a ball in cells where metres are meant', 'const c = Math.floor((x[i] + R * BALL[q]) * S)', 'const c = Math.floor(x[i] * S + S * S * R * BALL[q])'],
  ['a ball twice as heavy', 'out[f] += m / cells.length / V;', 'out[f] += (2 * m) / cells.length / V;'],
  ['what the walks emptied filled again', '&& Math.abs(L.fusedBare[i] - L.lidarBare[i]) <= 1e-5) free[i] = 1;', ') free[i] = 1;'],
  ['a plant laid into walls', "shut[i] = q === PLANT || q === NOTHING ? 0 : 1;", 'shut[i] = 0;'],
  ['a pulse that adds up to more than one', 'last ? 1 - (m - 1) * m ** -p : m ** -p;', 'm ** (-p / 2);'],
  ['every column pooled', '(v < MIN_PULSES - 1e-4 ? 1 : 0)', '(v < 99 ? 1 : 0)'],
  ['a ball half as high as it is wide', '+ K.radius * BALL[q + 2] - z0', '+ 0.5 * K.radius * BALL[q + 2] - z0'],
  ['a ball that goes under the grass', '|| z0 + (l + 1) * dz <= ground[o] + GRASS_M) continue; cells.push', ') continue; cells.push'],
  ['the grass line a hand lower', 'if (z <= ground[k] + GRASS_M) { floor[k]', 'if (z <= ground[k] + GRASS_M - 0.1) { floor[k]'],
  ['the file\'s own rules dropped', 'Math.min(SOLID_MU / dz, (was[f] * now[i]) / then[i])', 'now[i]'],
  ['brightness halved after the first return', '(out[i] = P.ptI[i]) > 0', '(out[i] = P.ptI[i] / (P.ptRet[i] > 31 ? 2 : 1)) > 0'],
  ['leaves taken from beside a branch', 'if (bare[((r + y) * w + c + x) * nz + l + v] > 0) return true;', 'if (bare[((r + y) * w + c + x) * nz + l + v] > 99) return true;'],
];
async function faulty(text, [what, is, made], dir, i) {
  if (text.split(is).length !== 3) throw new Error(`the fault "${what}" no longer fits this file`);              // (once where it does its work, once in the list above)
  const s = text.replace(is, () => made).replace(/from '(\.\.?\/[^']+)'/g, (_, p) => `from '${pathToFileURL(resolve(fileURLToPath(import.meta.url), '..', p)).href}'`), f = join(dir, `fault-${i}.mjs`); writeFileSync(f, s); return import(pathToFileURL(f).href);
}

async function selftest() {
  const { strict: assert } = await import('node:assert'), t0 = Date.now(), log = console.log, quiet = async (fn) => { const got = []; console.log = (q) => got.push(q); try { return [await fn(), got]; } finally { console.log = log; } };
  const lot = await madeLot(), { dir, G, L } = lot;
  /* THE SHADE MAP'S OWN CODE ON THE SAME RETURNS: the same number in every cube, pooled or not */
  { const Q = pulsesOf(G), { cols, grid } = lot.lidar; for (const [opt, mine] of [[{ fillUnder: false }, canopyOf(Q, { fill: false })], [{ pool: 0, fillUnder: false }, canopyOf(Q, { fill: false, pool: false })]]) { const mu = buildCanopy(cols, grid, opt).mu; let off = 0; for (let i = 0; i < mu.length; i++) if (Math.abs(mu[i] - mine.mu[i]) > 1e-4 * mu[i] + 1e-6) off++; assert.ok(mu.length === mine.mu.length && off < 1e-4 * mu.length, `canopy.js and this file differ in ${off} cubes`); } }
  checks(lot, assert);
  const text = readFileSync(fileURLToPath(import.meta.url), 'utf8'); let caught = 0;
  for (const [i, f] of FAULTS.entries()) { const m = await faulty(text, f, dir, i); let seen = null; try { m.checks(lot, assert); } catch (e) { seen = e; } assert.ok(seen?.code === 'ERR_ASSERTION', `a fault the checks do not see: ${f[0]}${seen ? ` (${seen.stack})` : ''}`); if (process.argv.includes('--show')) say(`  ${f[0]}: ${seen.message}`); caught++; }
  /* the files: a light dir as tune_gap.py reads one, laid once and not twice; an older grid still read, and refused here */
  const [told, lines] = await quiet(() => layDir(join(dir, 'grid'), join(dir, 'light'), join(dir, 'out'), 'blob', { radius: 0.5 })), j = JSON.parse(readFileSync(join(dir, 'out', 'light.json'), 'utf8')), n = G.w * G.h * G.nz, bare = readF32(join(dir, 'out', 'light-fused-bare.f32')), kind = readU8(join(dir, 'out', 'light-fused-kind.u8'));
  assert.ok(bare.length === n && kind.length === n && j.laid.way === 'blob' && j.laid.radius === 0.5 && j.counts.fused.lidarPlant === kind.reduce((a, k) => a + (k === PLANT ? 1 : 0), 0) && j.counts.fused.lidarPlant === told.fused.after, 'the light dir written'); for (const f of ['light-leafs.u8', 'light-fused-fill.f32', 'light-fused-leaf.f32']) assert.deepEqual(readFileSync(join(dir, 'out', f)), readFileSync(join(dir, 'light', f)), f);
  assert.ok(lines.length === 4 && lines.every((q) => q.length < 890 && !/undefined|NaN|\[object/.test(q)), lines.join('\n')); await assert.rejects(layDir(join(dir, 'grid'), join(dir, 'out'), join(dir, 'out2'), 'same'), /laid anew already/); await assert.rejects(layDir(join(dir, 'grid'), join(dir, 'light'), join(dir, 'light'), 'same'), /written over/);
  /* the lidar alone in the files the judge reads: what it says of the leaves is what writeLight says when there is no walk at all */
  { const none = { v: 1, cellM: 0.3048, boxes: [], walk: '1' }; await quiet(() => writeLight(join(dir, 'plain'), { G, plants: none })); const [, l] = await quiet(() => layDir(join(dir, 'grid'), join(dir, 'light'), join(dir, 'alone'), 'file', { alone: 1 })); for (const f of [...Object.values(FILES), 'light-leafs.u8', 'light-fused-fill.f32']) assert.deepEqual(readFileSync(join(dir, 'alone', f)), readFileSync(join(dir, 'plain', f)), `the lidar alone: ${f}`); assert.ok(l.length === 3 && !l.some((q) => /MIND/.test(q)), l.join('\n')); }
  /* a third of the kept returns lost: said out loud */
  { const third = Object.fromEntries(Object.entries(G.points).map(([k, a]) => [k, a.filter((_, i) => i % 3)])), [, l] = await quiet(() => tell(lay({ ...G, points: third }, L, 'blob').told)); assert.ok(l.some((q) => /MIND: THE POINTS DO NOT GIVE/.test(q)), l.join('\n')); }
  { const { points, ...older } = JSON.parse(readFileSync(join(dir, 'grid', 'grid.json'), 'utf8')); assert.equal(points, G.points.ptX.length); writeFileSync(join(dir, 'grid', 'grid.json'), JSON.stringify(older)); const O = await readGrid(join(dir, 'grid')); assert.ok(O.points === null && O.lidar.arrays.mu.length * 4 === n, 'an older grid'); assert.throws(() => lay(O, L, 'same'), /none of the lidar/);
    await writeGrid(join(dir, 'grid2'), lot.lidar, ORIGIN); await quiet(() => lendPoints(join(dir, 'grid2'), join(dir, 'grid'))); const back = await readGrid(join(dir, 'grid')); for (const k of Object.keys(G.points)) assert.deepEqual(back.points[k], G.points[k], `the returns lent: ${k}`);
    const mu = lot.lidar.arrays.mu.slice(); mu[mu.findIndex((v) => v > 0)] *= 1.01; await writeGrid(join(dir, 'grid2'), { ...lot.lidar, arrays: { ...lot.lidar.arrays, mu } }, ORIGIN); await assert.rejects(lendPoints(join(dir, 'grid2'), join(dir, 'grid')), /built anew/); }
  /* a cloud not on whole centimetres, as a real one is */
  { const { G: R, was, holds } = bareGrid(survey(lot.pts)), p = proof(pulsesOf(R), was, holds); assert.ok(p.near / p.cubes > 0.93 && p.same < p.cubes && Math.abs(p.points / p.by - 1) < 0.02 && p.light / p.plantColumns < 0.01, `the kept points' centimetres: ${JSON.stringify(p)}`); told.cm = p; }
  rmSync(dir, { recursive: true });
  /* THE LIGHT ITSELF, by two roads that have nothing in common: the pictures and shadows drawn, and single fine lines */
  const W = [3, 4].map((s) => world(s)), { L: K, rods } = W[0], g = dice(8), said = [0, 0, 0, 0], lines_ = 2400;
  for (let q = 0; q < lines_; q++) { const i = Math.floor(g() * K.n), d = [0, 1, 2].map((k) => K.D[3 * i + k] + 0.004 * g.normal()), m = Math.hypot(...d), b = K.clear[i] > 0.7 ? 1 : 0; said[2 * b] += K.clear[i]; said[2 * b + 1] += passes(rods, K.places[K.place[i]], d.map((v) => v / m)); }
  assert.ok(said[2] > 800 && Math.abs(said[0] - said[1]) < 3 * Math.sqrt(said[0]) && Math.abs(said[2] - said[3]) < 0.03 * lines_, `the sky seen, drawn and by lines: ${said}`);
  { let a = 0, b = 0; for (let q = 0; q < 1600; q++) { const s = 1 + (q % 3), x = g.in(8, 36), y = g.in(8, 36); a += W[0].ground[s][Math.floor(y * 2) * 2 * SIDE + Math.floor(x * 2)]; b += passes(rods, [x, y, 0], toSun(SUNS[s])); } assert.ok(Math.abs(a - b) < 0.025 * 1600, `the sun on the ground, drawn and by lines: ${a}, ${b}`); }
  /* WHAT THE MADE-UP WOODS SAY, and what the head of this file rests on */
  const list = TRIED.filter(([t]) => ['same', 'own', 'gather', 'both', 'blob 1', 'blob 1, bright'].includes(t)), at = Object.fromEntries([2, 4].map((per) => { const rows = meanOf(W.map((q) => trial(q, per, { list, oracles: true }))); if (process.argv.includes('--show')) table(`  ${per} pulses a square metre`, rows); return [per, Object.fromEntries(rows.map((r) => [r.name, r]))]; }));
  for (const per of [2, 4]) {
    const r = at[per], true_ = r['TRUE half metres'], shown = JSON.stringify(Object.values(r).map((q) => [q.name, +q.lean.toFixed(1), +q.evenRms.toFixed(1), +q.clear.toFixed(1)]));
    assert.ok(Math.abs(true_.lean) < 1 && true_.follows > 94 && true_.gFollows > 92, `the rods' own cells give the rods' own light: ${shown}`);
    assert.ok(r['TRUE, 3 x 3 spread'].lean < r['TRUE metre cubes'].lean - 1, `the same plant spread thinner over more air stops more light: ${shown}`);
    assert.ok(r.same.lean < -1.5 && r.same.clear < true_.clear - 1 && r.same.dark > true_.dark + 5, `as the shade map lays it: too dark, and most of all where there is nothing: ${shown}`);
    assert.ok(r['blob 1'].lean > r.same.lean + 0.4 && r['blob 1'].clear > r.same.clear + 0.4 && r['blob 1'].evenRms < r.same.evenRms && r['blob 1'].gEven < r.same.gEven, `a ball round each return: ${shown}`);
    assert.ok(r.own.evenRms > r.same.evenRms + 0.7, `no pooling is the worst on a thin cloud: ${shown}`); assert.ok(r.both.half < r.same.half - 1 && r.both.evenRms > r.same.evenRms + 0.3, `gathered on half-metre cells: the middle patch better by being thinner, the whole worse: ${shown}`);
    assert.ok(r['blob 1, bright'].evenRms < r.same.evenRms - 0.4 && r['blob 1, bright'].times > 1.5, `by brightness: ${shown}`);
  }
  log(`tune-lay: ok in ${Math.round((Date.now() - t0) / 1000)} s (every way keeps what it says; ${caught} faults of ${FAULTS.length} put in and seen; the kept points, to the centimetre, give the shade map's number back within 10% in ${pct(told.cm.near, told.cm.cubes)} of the cubes, a cloud on whole centimetres in all)`);
}

async function main() {
  const [cmd, ...rest] = process.argv.slice(2); if (cmd === '--selftest') return selftest();
  const opt = {}; for (let i = rest.findIndex((x) => x.startsWith('--')); i >= 0; i = rest.findIndex((x) => x.startsWith('--'))) { if (rest[i + 1] === undefined || rest[i + 1].startsWith('--')) throw new Error(`${rest[i]} wants a value`); opt[rest[i].slice(2)] = rest[i + 1]; rest.splice(i, 2); }
  if (cmd === 'bench') return bench(opt);
  if (cmd === 'lay') {
    const { way, ...K } = opt; if (rest.length !== 3 || !WAYS[way]) throw new Error(`lay <grid dir> <light dir in> <light dir out> --way ${Object.keys(WAYS).join('|')} [${Object.keys(KNOBS).map((k) => `--${k} <v>`).join('] [')}]`);
    for (const [k, v] of Object.entries(K)) { if (!(k in KNOBS)) throw new Error(`--${k}: the knobs are ${Object.keys(KNOBS).join(', ')}`); if (k !== 'weight') { K[k] = Number(v); if (!(K[k] >= 0 && K[k] <= 10) || (k === 'radius' && !(K[k] >= 0.05 && K[k] <= 3)) || ((k === 'fill' || k === 'leaf' || k === 'alone') && K[k] !== 0 && K[k] !== 1)) throw new Error(`--${k} ${v}: not a number for it`); } }
    return layDir(rest[0], rest[1], rest[2], way, K);
  }
  if (cmd === 'points') { if (rest.length !== 2) throw new Error('points <grid dir with points> <older grid dir>'); return lendPoints(...rest); }
  throw new Error('tune-lay: lay | points | bench | --selftest');
}
if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) main().catch((e) => { console.log(`The laying: ${e instanceof SyntaxError ? 'a file that should be json is not' : String(e?.stack || e).slice(0, 1500)}`); process.exit(1); });
