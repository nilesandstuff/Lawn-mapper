/**
 * WALLS DRAWN AS FACES (docs/TWIN-TUNING.md 6.127), step 0: the finder finds on a small made-up yard what the version settled on the bench found there (the numbers below are that version's); its bars are the frozen ones; print B's self-test with a yard whose
 * walls are known and one with none; the way in (tune-measure.sh shapes why=looks faces=yes) with stand-ins for the store: both self-tests before anything is fetched, and a tool that dies ends it red and without a word. node scan/test/wall-faces.test.js
 */
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { RULE, findFaces } from '../public/wall-faces.js';
import { selftest } from '../tools/wall-faces.mjs';
import { yard } from '../tools/wall-faces-yard.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..'), BASH = spawnSync('sh', ['-c', 'command -v bash']).stdout.toString().trim();

// each run as the bench version has it: a place on it (in), the way it runs, from and to (in), its lean, its sign, the feet that may be drawn
const BENCH = [[-67.9,-45.8,-0.4766,-18.4,329.6,-0.0002,0.815,29],[-139.3,245.4,0.8778,161.6,449.6,-0.0046,0.749,24],[145,-502.4,0.9603,-534.4,-258.4,0.0025,0.77,23],[69.8,-304.6,0.9683,-498.4,-246.4,0.0008,0.678,19],[-245.5,-81.9,-0.2675,-510.4,-270.4,0.0052,0.765,20],[400.8,195.3,-0.4645,29.6,269.6,0.0035,0.771,20],[11.3,-39,0.9254,-498.4,-294.4,0.1645,0.331,10],[9.1,-27,0.8742,-78.4,113.6,-0.0016,0.746,16],[-803.5,228.3,0.2629,353.6,533.6,0.0162,0.717,15],[-489.2,-140.3,-0.2426,-450.4,-282.4,-0.0052,0.668,14],[16.1,-34.2,0.8346,281.6,449.6,-0.0009,0.699,14],[0,-10.6,0.8631,125.6,281.6,0.0118,0.571,13],[-112.5,63.8,0.5845,701.6,821.6,0.0014,0.446,9],[668.4,-44.5,0.0727,-102.4,5.6,0.0143,0.585,9],[-198,331.8,0.8895,17.6,113.6,-0.0039,0.619,8],[130.8,57.7,-0.4368,305.6,401.6,-0.0001,0.616,8],[366,666.6,-0.8937,53.6,149.6,0.0018,0.494,8],[-644.7,92.4,0.111,-162.4,-78.4,0.0107,0.291,5],[-302.6,144.2,0.469,-462.4,-378.4,-0.0976,0.417,7],[-72.6,25.3,0.3944,677.6,761.6,-0.01,0.508,7],[-34.8,-124.9,-0.9871,593.6,677.6,0.0047,0.294,3],[-531.1,-416.2,-0.5949,353.6,425.6,-0.0857,0.413,6],[-205.5,250,0.8689,-570.4,-498.4,0.0286,0.436,6],[143.5,-20.8,0.0923,533.6,605.6,0.0307,0.594,6],[288.7,597.8,-0.8981,29.6,101.6,0.0133,0.367,6],[454.5,-10.1,0.1072,-186.4,-114.4,-0.0037,0.5,6]];
{
  const T = yard(5, { walks: 4 }).T, F = findFaces(T), off = [0.3, 0.3, 0.002, 0.3, 0.3, 0.002, 0.01, 0]; assert.equal(T.hdr.n, 316415, 'another yard than the bench had'); assert.equal(F.length, BENCH.length);
  F.forEach((f, k) => [...f.p, f.t[0], f.a, f.b, f.lean, f.gain, f.plate.reduce((a, b) => a + b, 0)].forEach((v, j) => assert.ok(Math.abs(v - BENCH[k][j]) <= off[j], `run ${k}, number ${j}: ${v}, the bench ${BENCH[k][j]}`)));
  // frozen: 6.127 (2) to (4)
  assert.deepEqual([RULE.low, RULE.high, RULE.cell, RULE.step, RULE.feet, RULE.gap, RULE.same, RULE.named, RULE.both, RULE.stands, RULE.levels[0], RULE.levels.at(-1), RULE.levels.length, RULE.chance, RULE.draws, RULE.piece, RULE.on, RULE.beside, RULE.own, RULE.share, RULE.joint], [1, 9, 3, 1.5, 6, 9, 36, 0.75, 0.5, 7, 0.4, 0.7, 16, 0.1, 99, 2, 6, 36, 4, 0.45, 6]);
  // pure, and nothing that makes a map, and no page, reads it
  const src = (p) => readFileSync(join(ROOT, p), 'utf8'); assert.ok(!/\b(document|window|fetch|THREE)\b|^import/m.test(src('scan/public/wall-faces.js').replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/.*$/gm, '')));
  for (const p of ['scan/tools/surfaces.py', 'scan/public/app.js', 'scan/public/together-view.js', 'scan/public/together.html', 'public/shade/fuse.js', 'public/lib/walk-ground.js']) assert.ok(!/wall-faces/.test(src(p)), p); assert.match(src('scan/tools/wall-faces.mjs'), /^const DRAWS = 10;/m); assert.match(src('scan/tools/wall_looks.py'), /^BEST = 10\. /m);
}
{ const L = []; await selftest((s) => L.push(s), 3); assert.match(L.at(-1), /selftest OK/); }      // (three draws here; the bench's own run of it takes the ten of the rule)

// THE WAY IN, as it is launched
const STUBS = {
  node: `echo "node $*" >> "$ASKED_LOG"
case "$*" in
  *"tune-r2.mjs get"*) mkdir -p "$3"; for f in "\${@:4}"; do case "$f" in maps-*.tar) m="\${f%.tar}"; rm -rf t; mkdir -p t/"$m"; echo x > t/"$m"/mapcloud.bin; echo x > t/"$m"/wall-looks.npz; tar -cf "$3/$f" -C t "$m" ;; *) echo '{}' > "$3/$f" ;; esac; done ;;
  *"tune-r2.mjs put"*) tar -tf "$3" >> "$ASKED_LOG"; [ "$BAD" != put ] ;;
  *"wall-faces.mjs --selftest"*) echo "faces selftest"; [ "$BAD" != self ] ;;
  *"wall-faces.mjs read"*) echo "PRINT B"; mkdir -p "$3"; echo "$TOLD" > "$3/told.json"; [ "$BAD" != b ] ;;
  *"wall-faces.mjs word"*) exec "$NODE" "$@" ;;
esac`,
  python: `echo "python $*" >> "$ASKED_LOG"
case " $* " in *" --selftest "*) echo "looks selftest" ;; *" --best best.json "*) echo "PRINT A"; echo "$BEST" > best.json; [ "$BAD" != a ] ;; *) echo "PLAIN" ;; esac`,
};
const A = (six, five) => JSON.stringify({ bar: 10, six: { ft: 200, map: 'm6', at: [3, six, 14], holds: six <= 10 }, five: { ft: 200, map: 'm5', at: [3, five, 14], holds: five <= 10 } }), B = (...l) => JSON.stringify({ maps: Object.fromEntries(['m6', 'm5', 'm0'].map((m, i) => [m, { level: l[i] }])) });
const run = (words, env = {}) => { const d = mkdtempSync(join(tmpdir(), 'faces-')); try {
  const bin = join(d, 'bin'), at = join(d, 'at'), log = join(d, 'asked.txt'); mkdirSync(bin); mkdirSync(at); writeFileSync(log, ''); symlinkSync(join(ROOT, 'scan'), join(at, 'scan')); for (const [n, s] of Object.entries(STUBS)) { writeFileSync(join(bin, n), `#!${BASH}\n${s}\n`); chmodSync(join(bin, n), 0o755); }
  const r = spawnSync(BASH, ['scan/tools/tune-measure.sh', ...words], { cwd: at, encoding: 'utf8', input: '', env: { PATH: `${bin}:${process.env.PATH}`, NODE: process.execPath, ASKED_LOG: log, PACK: '1796674435810', RUN: 'x1', WALKS: '', BAD: '', BEST: A(8, 9.5), TOLD: B(0.5, 0.5, 0.5), ...env } }); return { code: r.status, out: r.stdout + r.stderr, asked: readFileSync(log, 'utf8') };
} finally { rmSync(d, { recursive: true, force: true }); } };
const PLAIN = ['shapes', 'why=looks', 'made=m6+m5', 'clean=c2', 'tie=tlm', 'holes=m0'], WORDS = [...PLAIN, 'faces=yes'];
{
  const r = run(WORDS), a = r.asked.split('\n'), i = (s) => a.findIndex((l) => l.includes(s)); assert.equal(r.code, 0, r.out); assert.ok(i('wall-faces.mjs --selftest') >= 0 && i('wall-faces.mjs --selftest') < i('tune-r2.mjs get') && i('wall_looks.py --selftest') < i('tune-r2.mjs get'), 'the self-tests come before any file');
  assert.ok(a[i('wall-faces.mjs read')].endsWith('read faces m6=maps-m6/mapcloud.bin m5=maps-m5/mapcloud.bin m0=maps-m0/mapcloud.bin')); assert.ok(a[i('--best')].endsWith('maps-m6 maps-m5 --sheet sheet m0=maps-m0 --best best.json')); assert.ok(a[i('tune-r2.mjs put')].endsWith('put wall-faces-x1.tar') && a.includes('best.json') && a.includes('faces/told.json'));
  assert.match(r.out, /PRINT B[\s\S]*PRINT A[\s\S]*A, off at 80 by the six 8\.00 in, by the five 9\.50 [\s\S]*THE WORD OF STEP 0 .*: A AND B HOLD: step 1 may be written/); assert.match(r.out.trim().split('\n').at(-1), /^THE WORD OF STEP 0/);
}
for (const [env, want] of [[{ BEST: A(8, 10.01) }, /NOT FLAT ENOUGH/], [{ BEST: A(8, 10.001), TOLD: B(null, 0.5, 0.5) }, /by the five 10\.001 [\s\S]*NOT FLAT ENOUGH/], [{ TOLD: B(0.5, 0.5, null) }, /CANNOT TELL A WALL FROM CHANCE: stop\. No level for m0/]]) { const r = run(WORDS, env); assert.equal(r.code, 0, r.out); assert.match(r.out, want); }
for (const bad of ['self', 'a', 'b', 'put']) { const r = run(WORDS, { BAD: bad }); assert.notEqual(r.code, 0, `${bad}: a tool that died ends green`); assert.ok(!/THE WORD OF STEP 0/.test(r.out), bad); if (bad === 'self') assert.ok(!/tune-r2/.test(r.asked), 'nothing is fetched'); }
for (const env of [{ BEST: '{}' }, { TOLD: '{}' }]) { const r = run(WORDS, env); assert.notEqual(r.code, 0); assert.match(r.out, /NO WORD/); }
for (const w of [[...PLAIN.slice(0, 5), 'faces=yes'], [...PLAIN.slice(0, 5), 'holes=m0+m1', 'faces=yes']]) { const r = run(w); assert.notEqual(r.code, 0); assert.match(r.out, /asked of three maps/); assert.ok(!/read|get/.test(r.asked)); }
{ const r = run(PLAIN); assert.equal(r.code, 0, r.out); assert.match(r.out, /PLAIN\n$/); assert.ok(!/wall-faces|--best|put/.test(r.asked), 'without the word it is as it was'); }
console.log('wall-faces.test.js: ok');
