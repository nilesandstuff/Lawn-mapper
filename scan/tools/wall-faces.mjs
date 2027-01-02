/**
 * WALLS DRAWN AS FACES IN THE 3D VIEW: STEP 0, PRINT B, by the kept maps' dot files alone (core session, 2027-01-02; the rule, frozen before any run: docs/TWIN-TUNING.md 6.127). Bench only: no twin, no lidar, and no map's file is written.
 * What a face is, which are drawn and by what sign is scan/public/wall-faces.js's and is not said again here. Print A, the best any flat face could do, is wall_looks.py's.
 *
 *   node scan/tools/wall-faces.mjs --selftest                                              made-up yards whose walls are known, and one with no wall (wall-faces-yard.mjs)
 *   node scan/tools/wall-faces.mjs read <folder> <name>=<mapcloud.bin> [...]                print B; <folder>/<name>-faces.json, the faces as step 1 is to read them, and <folder>/told.json
 *   node scan/tools/wall-faces.mjs word <print A, wall_looks.py --best> <folder>/told.json  THE WORD OF STEP 0, by the table of 6.127 (4)
 *
 * A file that holds the walk kept unread is refused. Printed: counts, feet and inches; no place, no walk's name.
 */
import { mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import * as W from '../public/wall-faces.js';
import { beside, leftWalks, quantiles, readDots } from './ground-sheet.mjs';

const DRAWS = 10;      // of each of the three ways of chance (6.127 (2) 5)
const num = (v) => Math.round(v).toLocaleString('en-US'), sum = (a) => a.reduce((x, y) => x + y, 0), feet = (f) => sum([...f.plate]);

/** The three ways the file's own built dots are moved by lot */
export const WAYS = { '2 ft columns turned': (T, i) => W.turned(T, 1000 + i), '4 ft columns turned': (T, i) => W.turned(T, 2000 + i, 122), "each walk's 4 ft strewn": (T, i) => W.strewn(T, 3000 + i) };

/** One file -> its faces at its own level, and what chance draws at every level */
export function stepZero(T, draws = DRAWS) {
  const F = W.findFaces(T), C = Object.values(WAYS).map((way) => Array.from({ length: draws }, (_, i) => W.findFaces(way(T, i)).map(({ named, both, top, gain, plate }) => ({ named, both, top, gain, plate }))));
  const level = W.levelOf(F, C), K = W.drawnFaces(F, level), L = W.lay(T, K), chance = W.RULE.levels.map((l) => [l, W.feetAt(F, l), ...C.map((c) => sum(c.map((f) => W.feetAt(f, l))) / draws)]), no = {};
  for (const f of F) { const w = W.word(f, level ?? 9); if (w) no[w] = (no[w] || 0) + f.plate.length; }
  return { F, K, L, level, chance, no, feet: sum(K.map(feet)), alone: sum(K.filter((f) => f.alone).map(feet)) };
}

/** The dots a file names built, and which of them the finder asks (told, in no rule) */
function built(T) {
  const q = { all: 0, asked: 0, unused: 0, lidar: 0 }; const lo = (W.RULE.low - .17) * 3.048, hi = W.RULE.high * 3.048;
  for (let i = 0; i < T.hdr.n; i++) { if (T.col[i * 4 + 3] !== 8) continue; q.all++; const u = T.used[i], h = T.over[i] >= lo && T.over[i] <= hi; if (u === 4) q.lidar++; else if (h && (u === 2 || u === 3)) q.asked++; else if (h) q.unused++; } return q;
}
/** A chance share in 100, with a figure more where the one shown would say other than the bar does */
const share = (v, n) => beside(v / n, W.RULE.chance, false, 0, 100);

/** Print B's lines of one file */
export function told(name, T, r, say = console.log) {
  const at = `  ${name}`, on = [0, 0, 0], real = r.chance.filter((c) => c[1]), all = (o) => Object.entries(o).sort((a, b) => b[1] - a[1]).map(([w, v]) => `${w} ${num(v)}`).join('; ') || 'none';
  const n = built(T); say(`${at}: ${num(T.hdr.n)} dots of ${T.walks.length} walks. Named built ${num(n.all)}: ${num(n.asked)} of them asked (used by the map as built, ${W.RULE.low} to ${W.RULE.high} ft up), ${num(n.unused)} at that height not used by it, ${num(n.lidar)} standing on the lidar; the last two are not asked. ${r.F.length} straight runs of built dots ${W.RULE.feet} ft long or more, ${num(sum(r.F.map((f) => f.plate.length)))} ft.`);
  say(`${at}: CHANCE, the feet drawn from the file's own built dots moved by lot, of 100 drawn from the real ones (${Object.keys(WAYS).join(' / ')}), by level: ${real.map((c) => `${c[0].toFixed(2)}: ${c.slice(2).map((v) => share(v, c[1])).join('/')} of ${num(c[1])} ft`).join('; ') || 'the real ones give no foot at any level'}.`);
  say(`${at}: PRINT B, THE FILE'S OWN LEVEL, the lowest at which each way draws ${100 * W.RULE.chance} or less (must: there is one): ${r.level == null ? 'NONE. This file has no faces' : r.level.toFixed(2)}.`);
  if (r.level != null) {
    for (const v of r.L.on) on[v]++; const J = r.K.filter((f) => f.step > W.RULE.joint).length;
    say(`${at}: DRAWN ${num(r.feet)} ft on ${r.K.length} faces, ${r.K.map((f) => Math.round((f.b - f.a) / 12)).join(' ')} ft long; ${num(sum(r.K.map((f) => sum([...f.full]))))} squares of a foot full. STANDING ALONE ${r.K.filter((f) => f.alone).length} faces, ${num(r.alone)} ft. Corners closed ${sum(r.K.map((f) => f.met || 0)) / 2}; faces left open at a joint that steps over ${W.RULE.joint} in: ${J}. Dots laid on a face ${num(on[1])}, faint beside one ${num(on[2])}; none is left out.`);
  }
  say(`${at}: LEFT AS DOTS, ft of straight run, by the first reason that fits${r.level == null ? ' (no level, so every other run is no more than chance)' : ''}: ${all(r.no)}.`);
}

/** Print B of the files named: every file is asked whether it may be read before one is counted */
export function read(dir, maps, say = console.log, draws = DRAWS) {
  mkdirSync(dir, { recursive: true }); const open = (f) => { const T = readDots(f); leftWalks(T, []); if (!built(T).asked) throw new Error('NOT A FILE THIS CAN READ: it holds no dot named built and used as built, 1 to 9 ft up. That is no map to ask, and no word about chance'); return T; }, out = { draws, maps: {} }; for (const [, f] of maps) open(f);
  say('WALLS AS FACES, STEP 0, PRINT B, by the dot files alone (docs/TWIN-TUNING.md 6.127; no twin, no lidar, no map changes):');
  for (const [name, f] of maps) { const T = open(f), t = performance.now(), r = stepZero(T, draws); told(name, T, r, say); writeFileSync(join(dir, `${name}-faces.json`), W.asFile(r.K, r.level)); out.maps[name] = { level: r.level, feet: r.feet, faces: r.K.length, alone: r.alone }; say(`  ${name}: ${((performance.now() - t) / 1000).toFixed(0)} s.`); }
  writeFileSync(join(dir, 'told.json'), JSON.stringify(out)); return out;
}

/** THE WORD OF STEP 0: 6.127 (4), the first line of its table that fits. A: wall_looks.py --best; B: told.json -> [word, what follows], or null where there is nothing to say it by */
export function wordOf(A, B) {
  const by = [A?.six, A?.five], maps = Object.keys(B?.maps || {}); if (maps.length !== 3 || by.some((a) => !a || !maps.includes(a.map) || !(a.ft > 0) || typeof a.holds !== 'boolean') || by[0].map === by[1].map) return null;
  const none = maps.filter((m) => B.maps[m].level == null);
  if (by.some((a) => !a.holds)) return ['THE WALLS ARE NOT FLAT ENOUGH', 'stop. No finder can mend it; only better depth or truer walks can'];
  if (none.length) return ['THE FILE CANNOT TELL A WALL FROM CHANCE', `stop. No level for ${none.join(', ')}`];
  return ['A AND B HOLD', 'step 1 may be written and run, once, with the faces kept here and no number changed'];
}

export async function selftest(say = console.log, draws = DRAWS) {
  const assert = (await import('node:assert/strict')).default, Y = await import('./wall-faces-yard.mjs'), t0 = performance.now(), dir = mkdtempSync(join(tmpdir(), 'faces-')), log = [], line = (s) => log.push(s);
  try {
    // ONE WALL SET EXACTLY: its place, turn, lean and ends come back; and each reason for which a run stays dots, by itself
    for (const o of [{}, { turn: 0, lean: 0 }, { turn: 150, lean: -.05, L: 200 }]) {
      const q = Y.one(o), F = W.findFaces(q.T); assert.equal(F.length, 1); const [f] = F, a = q.turn * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), X = f.p[0] - q.x, Z = f.p[1] - q.y, off = X * s - Z * c, side = Math.sign(f.t[0] * c + f.t[1] * s), e = [f.a, f.b].map((u) => X * c + Z * s + side * u).sort((x, y) => x - y);
      assert.ok(Math.abs(f.t[0] * s - f.t[1] * c) < .002 && Math.abs(off) < .3 && Math.abs(f.lean * side - q.lean) < .005 && Math.abs(e[0]) < 12 && Math.abs(e[1] - q.L) < 12 && !W.word(f, .7), `a wall set exactly comes back elsewhere: ${off.toFixed(2)} in`);
    }
    for (const [o, want] of [[{ tall: 60 }, 'not seen to stand 7 ft'], [{ sides: 2 }, 'ground close on both sides'], [{ other: .4 }, 'named something else']]) { const F = W.findFaces(Y.one(o).T); assert.deepEqual(F.map((f) => W.word(f, .4)), [want]); assert.equal(W.drawnFaces(F, .4).length, 0); }
    assert.equal(W.word(W.findFaces(Y.one().T)[0], 2), 'no more one line than chance'); assert.equal(W.findFaces(Y.one({ kind: 2 }).T).length, 0, 'a hedge named a plant is no run at all');
    say('  one wall set exactly: found within 0.3 in, with its turn, its lean and its ends within a foot; a low one, one with ground on both sides and one named half a plant each stay dots, by their own reason');

    // A YARD WHOSE WALLS ARE KNOWN, through a file as the map writes it
    const yard = Y.yard(1), file = join(dir, 'a.bin'); writeFileSync(file, Y.write(yard.T)); const T = readDots(file), was = ['pos', 'col', 'used', 'over', 'asked'].map((k) => Buffer.from(T[k]).toString('base64')), r = stepZero(T, draws), d = [], spot = new Set(); let bare = 0; assert.ok(r.level != null, 'no level in a yard full of walls');
    for (const f of r.K) f.plate.forEach((v, c) => { if (!v) return; const u = f.from + (c + .5) * 12, o = Y.of(yard, f.p[0] + f.t[0] * u, f.p[1] + f.t[1] * u, ...f.t); if (o.w) { d.push(Math.abs(o.d)); spot.add(`${o.w.id} ${Math.floor(o.t / 12)}`); } else bare++; });
    const long = sum(yard.walls.map((w) => w.L / 12)), [p50, p80] = quantiles(d, [.5, .8]), reach = spot.size / long; assert.ok(reach >= .4 && p50 <= 4.5 && p80 <= 10 && bare <= .1 * r.feet, `${reach} ${p50} ${p80} ${bare}`);      // (F1 to F3's own bars, where the truth is known)
    say(`  a yard with ${num(long)} ft of wall: its own level ${r.level.toFixed(2)}, ${num(100 * reach)} of 100 ft found, ${p50.toFixed(1)} / ${p80.toFixed(1)} in off at 50 / 80, ${num(bare)} ft drawn where no wall stands`);
    // the drawing: no dot moved over 6 in, none that another look bears out dimmed, the file not touched, twice the same, and the faces' own file draws the same
    { const again = W.asFile(W.drawnFaces(W.findFaces(T), r.level), r.level), back = W.lay(T, W.fromFile(JSON.parse(again))).on; let other = 0; assert.equal(again, W.asFile(r.K, r.level)); assert.deepEqual(['pos', 'col', 'used', 'over', 'asked'].map((k) => Buffer.from(T[k]).toString('base64')), was);
      for (let i = 0; i < T.hdr.n; i++) { other += back[i] !== r.L.on[i]; const on = r.L.on[i]; if (!on) continue; assert.equal(T.col[i * 4 + 3], 8); if (on === 2) { assert.ok(T.asked[i] < 100 || T.asked[i] > 200); continue; } const f = r.K[r.L.to[i]], X = T.pos[i * 3] / 2.54 - f.p[0], Z = T.pos[i * 3 + 1] / 2.54 - f.p[1]; assert.ok(Math.abs(X * f.t[1] - Z * f.t[0] - f.lean * (T.over[i] * 10 / 2.54 - 48)) <= W.RULE.on + 1e-6); } assert.ok(other <= .002 * T.hdr.n, `${other} dots drawn otherwise from the faces' own file`); }
    told('made up', T, r, line);

    // A YARD WITH NO WALL: hedges, a fence, a car, a rail, bushes and loose clumps, far more often called built than they should be
    const bareYard = Y.yard(1, { nowalls: 1, misname: 3 }).T, n = stepZero(bareYard, draws); assert.equal(n.level, null, 'faces where no wall stands'); assert.equal(n.K.length, 0); assert.ok(n.F.length > 2, 'nothing was asked'); told('bare', bareYard, n, line); assert.ok(log.some((s) => /NONE\. This file has no faces/.test(s)));
    say(`  a yard with no wall, its hedges, fence and car called built: ${n.F.length} straight runs, no level, no face`);

    // what may not be read, and the word
    const never = join(dir, 'b.bin'), ids = yard.T.hdr.walks.map((w, q) => (q ? w : { ...w, id: '1798409126535' })); writeFileSync(never, Y.write(yard.T, { walks: ids })); const lines = log.length; assert.throws(() => read(join(dir, 'o'), [['a', file], ['b', never]], line, 1), /^Error: REFUSED: this map holds the walk kept unread/); assert.equal(log.length, lines, 'something was counted first'); writeFileSync(never, Y.write(yard.T, { asked: undefined })); assert.throws(() => readDots(never), /never asked of the other looks/);
    const none = { ...yard.T, col: yard.T.col.slice() }; for (let i = 0; i < none.hdr.n; i++) if (none.col[i * 4 + 3] === 8) none.col[i * 4 + 3] = 2; writeFileSync(never, Y.write(none)); assert.throws(() => read(join(dir, 'o'), [['a', file], ['b', never]], line, 1), /^Error: NOT A FILE THIS CAN READ: it holds no dot named built/); writeFileSync(never, ''); assert.throws(() => read(join(dir, 'o'), [['a', file], ['b', never]], line, 1), /NOT A FILE THIS CAN READ/); assert.equal(log.length, lines, 'something was counted first');
    // two dots put to the far corners of what the file can say (surfaces.py clips there) cost time and no face; and dots that stand on the lidar say nothing of a wall
    { const q = Y.one(), n = q.T.hdr.n, far = Y.more(q.T, [[32767, 32767, 120, 8, 2], [-32767, -32767, 120, 8, 2]]), hung = Y.more(q.T, Array.from({ length: n }, (_, i) => [q.T.pos[i * 3], q.T.pos[i * 3 + 1], 120, 2, 4])), [a, b, c] = [q.T, far, hung].map((T) => W.findFaces(T)); assert.deepEqual([a.length, b.length, c.length], [1, 1, 1], 'a far dot ended the finder'); assert.ok(Math.abs(feet(a[0]) - feet(b[0])) <= 1 && !W.word(b[0], .7)); assert.deepEqual([c[0].named, c[0].top, c[0].gain], [a[0].named, a[0].top, a[0].gain], 'a dot on the lidar was read'); }
    const a = (six, five = true) => ({ six: { ft: 200, holds: six, map: 'x6' }, five: { ft: 200, holds: five, map: 'x5' } }), b = (l6, l5 = .5, l0 = .5) => ({ maps: { x6: { level: l6 }, x5: { level: l5 }, x0: { level: l0 } } });
    for (const [x, y, want] of [[a(true), b(.5), /^A AND B HOLD/], [a(false), b(.5), /NOT FLAT ENOUGH/], [a(true, false), b(null), /NOT FLAT ENOUGH/], [a(true), b(.5, .5, null), /FROM CHANCE/], [a(true), b(null), /FROM CHANCE/]]) assert.match(wordOf(x, y)[0], want);
    for (const [x, y] of [[null, b(.5)], [a(true), { maps: { x6: { level: .5 }, x5: { level: .5 } } }], [{ ...a(true), five: { ft: 0, map: 'x5' } }, b(.5)], [{ ...a(true), five: { ft: 9, holds: true, map: 'other' } }, b(.5)]]) assert.equal(wordOf(x, y), null);
    assert.ok(log.every((s) => s.length < 890 && !/\bNaN\b|undefined|Infinity|17\d{11}|[a-z]:\/|\/tmp/.test(s)), 'a line too long for the log, or one that holds what it may not');
    say('  the walk kept unread stops it before a dot is counted; a file never asked of the other looks, one with no built dot and an empty one are none; two dots at the far corners take no face, dots on the lidar say nothing; the word by each line of the table'); say(`wall-faces selftest OK (${((performance.now() - t0) / 1000).toFixed(0)} s)`);
  } finally { rmSync(dir, { recursive: true, force: true }); }
}

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const [cmd, ...a] = process.argv.slice(2);
  try {
    if (cmd === '--selftest' && !a.length) await selftest();
    else if (cmd === 'read' && a.length > 1 && a.slice(1).every((m) => /^[a-z0-9]{1,20}=./.test(m)) && new Set(a.slice(1).map((m) => m.split('=')[0])).size === a.length - 1) read(a[0], a.slice(1).map((m) => [m.slice(0, m.indexOf('=')), m.slice(m.indexOf('=') + 1)]));
    else if (cmd === 'word' && a.length === 2) {
      const [A, B] = a.map((f) => JSON.parse(readFileSync(f, 'utf8'))), w = wordOf(A, B); if (!w) { console.log('NO WORD: print A found no wall to judge, or the two prints are not of the same three maps'); process.exit(1); }
      console.log(`A, off at 80 by the six ${beside(A.six.at[1], A.bar)} in, by the five ${beside(A.five.at[1], A.bar)} (must: ${A.bar} or less): ${A.six.holds ? 'holds' : 'FAILS'}, ${A.five.holds ? 'holds' : 'FAILS'}. B, a level of its own: ${Object.entries(B.maps).map(([n, m]) => `${n} ${m.level == null ? 'NONE' : m.level.toFixed(2)}`).join(', ')}.`);
      console.log(`THE WORD OF STEP 0 (docs/TWIN-TUNING.md 6.127 (4)): ${w[0]}: ${w[1]}.`);
    } else { console.log('wall-faces.mjs --selftest | read <folder> <name>=<mapcloud.bin> ... | word <print A> <told.json>'); process.exit(1); }
  } catch (e) { console.log(/^(NOT A FILE|REFUSED)/.test(e.message) ? e.message : `IT STOPPED: ${e.name}, line ${(e.stack || '').match(/wall-faces\.(?:mjs|js):(\d+)/)?.[1] || 'not told'}${cmd === '--selftest' ? `: ${String(e.message).split('\n')[0].slice(0, 300)}` : ''}`); process.exit(1); }
}
