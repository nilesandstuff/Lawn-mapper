// Which of the walks' placings the map's update takes (scan/tools/lay-pick.mjs): believed, readable for every walk, and by what its solve never saw
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, existsSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { pick, solveOf } from '../tools/lay-pick.mjs';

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
const stiff = S('k', G(8.6, 1049, true, 4.2, 0.89)), loose = S('l', G(8.3, 1049, true, 5, 0.34)); assert.ok(pick([stiff, loose]).name === 'k' && Math.abs(stiff.off - 10.5) < 0.1 && loose.off > 20);
const tool = fileURLToPath(new URL('../tools/lay-pick.mjs', import.meta.url)), run = (names) => execFileSync('node', [tool, top, names, ...W], { encoding: 'utf8' });
assert.throws(() => run('d,h'), (e) => e.status === 1 && /not believed/.test(e.stdout)); assert.ok(!existsSync(join(top, 'graph')));
assert.match(run('a,b,i'), /b is taken \(a: 9\.5 in by held-out photo ties, 100% of the walking moved; b: 6\.0 in by held-out photo ties, 100% of the walking moved/); assert.equal(JSON.parse(readFileSync(join(top, 'graph', 'graph.json'), 'utf8')).held_out_photos.after[1], 6);
console.log('lay-pick: ok');
