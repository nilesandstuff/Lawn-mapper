// Which of the walks' placings the map's update takes (scan/tools/lay-pick.mjs): believed, readable for every walk, and by what its solve never saw
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, existsSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { oneZero, pick, solveOf, take } from '../tools/lay-pick.mjs';

const W = ['1700000000001', '1700000000002'], win = (over = {}) => ({ v: 1, by: 'the walks together', windows: [{ c: 2, M: { theta: 0.1, tx: 1, ty: 2, s: 1.01, ...over }, up: 0.2 }] });
const top = mkdtempSync(join(tmpdir(), 'pick-')), make = (name, g, a = win(), b = win()) => { const d = join(top, `graph-${name}`); mkdirSync(d); if (g) writeFileSync(join(d, 'graph.json'), JSON.stringify(g)); [a, b].forEach((o, i) => o && writeFileSync(join(d, `graph-${W[i]}.json`), typeof o === 'string' ? o : JSON.stringify(o))); return d; };
const G = (off, n = 500, believe = true, halves = 5, share_in = 1) => ({ believe, share_in, halves_in: [halves, 20], held_out_photos: { n, after: [off / 2, off, off * 2], maps: [15, 26, 35] } });
const S = (name, ...a) => ({ name, ...solveOf(make(name, ...a), W) });
const good = S('a', G(9.5)), better = S('b', G(6)), few = S('c', G(1, 20, true, 4)), no = S('d', G(1, 500, false)), gone = S('e', null), hole = S('f', G(1), win(), null), nan = S('g', G(1), win({ tx: null })), torn = S('h', G(1), win(), '{"v":1,"win'), someOut = S('i', G(7), win(), { v: 1, by: 'the reference', windows: [], out: true }), none = S('j', G(1), { ...win(), out: true }, { ...win(), refused: true });
assert.deepEqual([good.ok, good.off, better.off], [true, 9.5, 6]); assert.deepEqual([few.off, few.by], [4, 'the halves of the lot']);
assert.deepEqual([someOut.ok, someOut.off], [true, 7], 'a walk it leaves out does not spoil the others');
for (const s of [no, gone, hole, nan, torn, none]) assert.equal(s.ok, false, `${s.name} is not to be taken`);
assert.equal(pick([good, better, no]).name, 'b'); assert.equal(pick([good, no, few]).name, 'a', 'one its ties judged before one they could not'); assert.equal(pick([no, gone]), null); assert.equal(pick([few, no]).name, 'c');
// the second lot's own two (graph g9 a and c): a hair better by its ties alone, and a third of the walking moved for nine tenths
const stiff = S('k', G(8.6, 1049, true, 4.2, 0.89)), loose = S('l', G(8.3, 1049, true, 5, 0.34)); assert.ok(pick([stiff, loose]).name === 'k' && Math.abs(stiff.off - 10.5) < 0.1 && loose.off > 19);
// THE WORD join (2026-12-25): what stood counts as laid, and what the map would have is the solve's own reckoning, tie by tie. Without `stands_in` the reckoning is the old one, whatever else the file says
{ const j = (stands_in, would, share_in = 0.9) => ({ ...G(4, 500, true, 5, share_in), stands_in, held_out_photos: { n: 500, after: [2, 4, 8], maps: [6, 18, 39], would } }), a = S('m', j(0.7, [2, 5, 20])), b = S('n', j(undefined, [2, 5, 20])), c = S('o', j(0.7, undefined));
  assert.deepEqual([a.off, a.share, a.stands], [5, 0.9, 0.7]); assert.ok(b.stands === 0 && Math.abs(b.off - (0.9 * 4 + 0.1 * 18)) < 1e-9 && Math.abs(c.off - b.off) < 1e-9); assert.equal(pick([b, a]).name, 'm'); }
const tool = fileURLToPath(new URL('../tools/lay-pick.mjs', import.meta.url)), run = (names) => execFileSync('node', [tool, top, names, ...W], { encoding: 'utf8' });
assert.throws(() => run('d,h'), (e) => e.status === 1 && /not believed/.test(e.stdout)); assert.ok(!existsSync(join(top, 'graph')));
assert.match(run('m'), /m is taken \(m: 5\.0 in by held-out photo ties, 70% of the walking stands where an earlier night laid it and 20% is laid on it\)/); assert.match(run('a,b,i'), /b is taken \(a: 9\.5 in by held-out photo ties, 100% of the walking moved; b: 6\.0 in by held-out photo ties, 100% of the walking moved/); assert.equal(JSON.parse(readFileSync(join(top, 'graph', 'graph.json'), 'utf8')).held_out_photos.after[1], 6);
// one walk's file put in its folder: the graph's when it is moved, today's when it is left out; laid only over the graph's own zero
{ const g = join(top, 'g'), dir = (id, o) => { const d = join(top, `m1-${id}`); mkdirSync(d); if (o) writeFileSync(join(d, 'onref.json'), JSON.stringify(o)); return d; }, at = (d, n = 'onref.json') => JSON.parse(readFileSync(join(d, n), 'utf8'));
  mkdirSync(g); writeFileSync(join(g, 'graph.json'), JSON.stringify({ zero: 7 })); const put = (id, o) => writeFileSync(join(g, `graph-${id}.json`), JSON.stringify(o)), ref = { by: 'the reference', windows: [{ c: 1 }], n: 3, worstM: 0.2, closing: 1 };
  const a = dir(1, ref), b = dir(2, ref), c = dir(3, { ...win(), zero: 7, n: 2 }), d = dir(4, { ...win(), zero: 5, n: 2 }), e = dir(5, { ...win(), zero: 7, n: 4, worstM: 0.4 });
  put(1, { ...win(), zero: 7 }); put(2, { ...ref, out: true }); put(3, { ...win(), zero: 7, out: true }); put(4, { ...win(), zero: 5, out: true }); put(5, { ...win({ tx: 9 }), zero: 7 });
  assert.deepEqual([take(a, g, 1), at(a).by, at(a).n, at(a).worstM, at(a, 'onref-map.json').by], [true, 'the walks together', 3, 0.2, 'the reference'], 'moved: the graph\'s, with what its corners said kept');
  assert.deepEqual([take(b, g, 2), at(b).by], [false, 'the reference'], 'left out and never laid: today\'s, and not laid'); assert.deepEqual([take(c, g, 3), at(c).out], [true, undefined], 'left out but laid before, over the same zero');
  assert.equal(take(d, g, 4), false, 'laid before over another zero: not one with the rest'); assert.deepEqual([take(e, g, 5), at(e).windows[0].M.tx, at(e).worstM, existsSync(join(e, 'onref-map.json'))], [true, 9, 0.4, false]); assert.equal(take(a, g, 9), false);
  // STARTED BY THE PHOTOS' VOTE (2026-12-26): one not sure enough to be called laid goes with the rest and is not on the list; left out, refused, or over a zero the graph does not say, it stays as it was
  { const by = "its photos, from the phone's own trail", v = { ...win(), by }, n = (over = {}) => ({ ...win({ tx: 9 }), by, zero: 7, ...over }); let i = 20;
    for (const [o, x] of [[n(), 9], [n({ out: true }), 1], [n({ refused: true }), 1], [n({ zero: undefined }), 1], [n({ windows: [] }), 1]]) { const w = dir(++i, v); put(i, o); assert.deepEqual([take(w, g, i), at(w).windows[0].M.tx], [false, x]); }
    const w = dir(30, { ...win(), zero: 7 }); put(30, n()); assert.deepEqual([take(w, g, 30), at(w).windows[0].M.tx], [false, 1], 'never over one an earlier night laid'); }
  assert.deepEqual(oneZero([{ id: 'a', zero: 5 }, { id: 'b', zero: 7 }, { id: 'c', zero: 7 }]), ['b', 'c']); assert.deepEqual(oneZero([]), []);
  const list = join(top, 'laid.txt'); writeFileSync(list, '3\n4\n5\n'); assert.match(execFileSync('node', [tool, '--one-zero', list, c, d, e], { encoding: 'utf8' }), /1 of the 3/); assert.equal(readFileSync(list, 'utf8'), '3\n5\n'); }
// A WALK WITH NO PLACE, LOOKED FOR BY ITS PHOTOS (the word photoplace, 2026-12-26, docs/TWIN-TUNING.md 6.75): that it came so stays said once it is laid, so that what the laying did not take of it is known for what it is
{ const g = join(top, 'gp'), at = (d) => JSON.parse(readFileSync(join(d, 'onref.json'), 'utf8')), dir = (id, o) => { const d = join(top, `m2-${id}`); mkdirSync(d); writeFileSync(join(d, 'onref.json'), JSON.stringify(o)); return d; };
  mkdirSync(g); writeFileSync(join(g, 'graph.json'), JSON.stringify({ zero: 7 })); for (const i of [1, 2]) writeFileSync(join(g, `graph-${i}.json`), JSON.stringify({ ...win(), zero: 7 }));
  const a = dir(1, { ...win(), by: 'its photos, on the walks that stand', n: 0, worstM: 0.5, photos: { walks: 3 } }), b = dir(2, { ...win(), by: 'the reference', n: 3 });
  assert.deepEqual([take(a, g, 1), at(a).by, at(a).worstM, at(a).photos.walks, take(b, g, 2), 'photos' in at(b)], [true, 'the walks together', 0.5, 3, true, false]); }
// the step itself, lay-walks.sh, with the pictures' tools left out (a python and a store that only write down what they are asked): without the word, turned back, or with no walk lost, not one thing more is asked than before; with it, the walk with no place alone
{ const bin = join(top, 'bin'), sh = fileURLToPath(new URL('../tools/lay-walks.sh', import.meta.url)), root = fileURLToPath(new URL('../..', import.meta.url)), f32 = (a) => Buffer.from(Float32Array.from(a).buffer); mkdirSync(bin);
  writeFileSync(join(bin, 'python'), '#!/bin/bash\necho "$*" >> "$ASKED_OF"\n', { mode: 0o755 }); writeFileSync(join(bin, 'node'), `#!/bin/bash\n[[ "$*" == *twin-r2.mjs* ]] && exit 1\nexec "${process.execPath}" "$@"\n`, { mode: 0o755 });
  const T = [1, 2, 3, 4, 5, 6].map((k) => `170000000001${k}`), D = T.map((id, k) => { const d = join(top, `y-${id}`); mkdirSync(d); writeFileSync(join(d, 'cloud-0000.bin'), f32([0, 0, 0, 0, 0, 0])); writeFileSync(join(d, 'live.json'), JSON.stringify({ marks: [] }));
    writeFileSync(join(d, 'track-0000.bin'), f32([0, 0, 0, 1.5, 0, 0, 0, 0, 1, 0])); if (k !== 5) for (let i = 0; i < 9; i++) writeFileSync(join(d, `key-000${i}.jpg`), 'x'); if (k < 3) writeFileSync(join(d, 'onref.json'), JSON.stringify({ ...win(), by: 'the reference' })); if (k === 3) writeFileSync(join(d, 'fit.json'), '{"ok":true}'); return d; });
  let n = 0; const lay = (dirs, words, old = '') => { const w = join(top, `lay${++n}`), log = join(top, `asked${n}`); writeFileSync(log, ''); const out = execFileSync('bash', [sh, w, ...dirs], { encoding: 'utf8', cwd: root, env: { ...process.env, PATH: `${bin}:${process.env.PATH}`, TUNE_NEW: words, TUNE_OLD: old, LAY_DRY: '1', ASKED_OF: log } }); return [out.replaceAll(w, 'WORK').split('\n').sort().join('\n'), readFileSync(log, 'utf8').replaceAll(w, 'WORK').split('\n').sort().join('\n')]; };
  const files = () => D.map((d) => existsSync(join(d, 'onref.json')) && readFileSync(join(d, 'onref.json'), 'utf8')), was = files(), off = lay(D, ''), on = lay(D, 'join photoplace'), asked = on[1].split('\n').filter((l) => l.includes('photo_place.py'));
  assert.ok(!off[1].includes('photo_place') && off[1].includes('photo_ties.py')); assert.deepEqual(lay(D, 'photoplace', 'photoplace'), off, 'turned back'); assert.deepEqual(lay(D, 'photoplaces join'), off, 'another word');
  assert.equal(asked.length, 1); assert.deepEqual([...asked[0].matchAll(/--(stands|lost) WORK\/raw-(\d+)/g)].map((m) => [m[1], m[2]]), [['stands', T[0]], ['stands', T[1]], ['stands', T[2]], ['lost', T[4]]], 'the one placed by its own corners and the one that kept no photos are not asked for');
  assert.equal(on[1].split('\n').filter((l) => !l.includes('photo_place.py')).join('\n'), off[1], 'the rest as ever'); assert.match(on[0], /one fit places it[^]*kept no photos/);
  // FOUND BY ITS PHOTOS AND NOT LAID (the solve here is a stub, and takes nothing): it has no place when the step ends, whatever it was asked for, so nothing after it reads one; the walks that stand keep theirs
  const stub = (solve) => writeFileSync(join(bin, 'python'), `#!${process.execPath}
const fs = require('fs'), a = process.argv.slice(2), tool = String(a[1]), solve = ${JSON.stringify(solve)}; fs.appendFileSync(process.env.ASKED_OF, a.join(' ') + '\\n');
if (tool.endsWith('photo_place.py')) a.forEach((v, i) => v === '--lost' && fs.writeFileSync(a[i + 1] + '/onref.json', JSON.stringify({ v: 1, by: 'its photos, on the walks that stand', n: 0, worstM: 0.5, windows: [{ c: 1, M: { theta: 0, tx: 0, ty: 0, s: 1 } }], photos: {} })));
if (solve && tool.endsWith('photo_ties.py')) fs.writeFileSync(a[2], '');
if (solve && tool.endsWith('walk_graph.py')) { fs.mkdirSync(a[2]); fs.writeFileSync(a[2] + '/graph.json', JSON.stringify({ believe: true, share_in: 1, halves_in: [3], zero: 0 })); a.forEach((v, i) => { if (v !== '--walk') return; const o = JSON.parse(fs.readFileSync(a[i + 1] + '/onref.json')); fs.writeFileSync(a[2] + '/graph-' + a[i + 1].replace(/^.*-/, '') + '.json', JSON.stringify(solve === 'out' && o.photos ? { ...o, out: true } : { ...o, by: 'the walks together', zero: 0 })); }); }
`, { mode: 0o755 });
  const kept = join(D[4], 'onref-photos.json'), hers = () => JSON.parse(readFileSync(join(D[4], 'onref.json'), 'utf8')), again = () => { rmSync(kept, { force: true }); D.forEach((d, i) => { rmSync(join(d, 'onref.json'), { force: true }); if (was[i]) writeFileSync(join(d, 'onref.json'), was[i]); }); };
  stub(''); const found = lay(D, 'photoplace'); assert.deepEqual(files(), was); assert.ok(existsSync(kept)); assert.match(found[0], /0000000015: found by its photos and NOT LAID, for the laying took nothing tonight/); assert.ok(found[1].split('\n').some((l) => l.includes('photo_ties.py') && l.includes(`raw-${T[4]}`)), 'the laying was asked with it');
  // the laying believed, and it left out (put 6 ft wrong it is, and kept its wrong place until 2026-12-26); and laid with the rest, which is when it has one
  again(); stub('out'); const out = lay(D, 'photoplace'); assert.match(out[0], /NOT LAID, for the laying does not bear that place out/); assert.ok(!existsSync(join(D[4], 'onref.json')) && existsSync(kept)); assert.equal(JSON.parse(files()[0]).by, 'the walks together');
  again(); stub('laid'); const all = lay(D, 'photoplace'); assert.ok(!/NOT LAID/.test(all[0]) && !existsSync(kept)); assert.deepEqual([hers().by, hers().worstM, 'photos' in hers()], ['the walks together', 0.5, true]); again(); stub('');
  const none = [lay(D.slice(0, 4), ''), lay(D.slice(0, 4), 'photoplace')]; assert.equal(none[0][1], none[1][1]); assert.match(none[1][0], /LOOKED FOR BY THEIR PHOTOS: none/); assert.deepEqual(files(), was); }
console.log('lay-pick: ok');
