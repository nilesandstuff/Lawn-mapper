/**
 * THE WALKS' NEAR LOOKS AGAINST THE 3D FILE'S DOTS, the way in (tune-measure.sh shapes why=looks; tune-make.sh study=..+wall-looks; docs/TWIN-TUNING.md 6.124), run with stand-ins for the store: the walk kept unread is in no asking and no map of it is
 * made; nothing is told of a map that is not the one asked for; and the ground laid out as one surface for the count of holes (clear-view.mjs). The counting itself is tried by scan/tools/wall_looks_yard.py, which the bench runs before it reads anything. node scan/test/wall-looks.test.js
 */
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..'), KEPT = '1798409126535', WALKS = ['1700000000001', '1700000000002'], BASH = spawnSync('sh', ['-c', 'command -v bash']).stdout.toString().trim(), NODE = process.execPath;
const STUBS = {
  node: `echo "node $*" >> "$ASKED_LOG"
case "$1 $2" in
  *"tune-r2.mjs get") mkdir -p "$3"; for f in "\${@:4}"; do case "$f" in
      maps-*.tar) m="\${f%.tar}"; [ "$m" = "maps-$GONE" ] && exit 1; rm -rf t; mkdir -p t/"$m"; echo x > t/"$m"/mapcloud.bin; [[ "$m" == maps-w* ]] && [ "$m" != "maps-$PLAIN" ] && echo x > t/"$m"/wall-looks.npz; tar -cf "$3/$f" -C t "$m" ;;
      *) echo '{}' > "$3/$f" ;; esac; done ;;
esac`,
  python: `echo "\${DOTS_HEIGHTS:+OLD }python $*" >> "$ASKED_LOG"
case " $* " in *" --selftest "*) echo "selftest OK"; [ "$BROKEN" != 1 ] ;; *" read "*) echo "THE WORD" ;; *) exit "\${WORDS_BAD:-0}" ;; esac`,
};
const box = (fn) => { const d = mkdtempSync(join(tmpdir(), 'looks-')); try { return fn(d); } finally { rmSync(d, { recursive: true, force: true }); } };
const run = (tool, words, env = {}, before = () => {}) => box((d) => {
  const bin = join(d, 'bin'), at = join(d, 'at'), log = join(d, 'asked.txt'); mkdirSync(bin); mkdirSync(at); writeFileSync(log, ''); symlinkSync(join(ROOT, 'scan'), join(at, 'scan'));
  for (const [n, s] of Object.entries(STUBS)) { writeFileSync(join(bin, n), `#!${BASH}\n${s}\n`); chmodSync(join(bin, n), 0o755); }
  before(at); const r = spawnSync(BASH, [`scan/tools/${tool}`, ...words], { cwd: at, encoding: 'utf8', input: '', env: { PATH: `${bin}:${process.env.PATH}`, ASKED_LOG: log, PACK: '1796674435810', RUN: 'x1', WALKS: '', ...env } });
  return { code: r.status, out: r.stdout + r.stderr, asked: readFileSync(log, 'utf8'), there: (f) => existsSync(join(at, f)), left: spawnSync('ls', [at], { encoding: 'utf8' }).stdout };
});
const WORDS = ['shapes', 'why=looks', 'made=wl6+wl5', 'clean=c2', 'tie=tlm'];

{ // as it is launched
  const r = run('tune-measure.sh', [...WORDS, 'holes=h1+h2']); assert.equal(r.code, 0, r.out); assert.match(r.out, /THE WORD/); const a = r.asked.split('\n');
  assert.match(a[0], /wall_looks\.py --selftest/); assert.ok(!r.asked.includes(KEPT) && !/study-r2|raw-|mend-|parts/.test(r.asked), 'the twin, its tie and made maps, and nothing of a walk');
  assert.ok(a.some((l) => l.endsWith('clear-view.mjs sheet wl6=maps-wl6/mapcloud.bin h1=maps-h1/mapcloud.bin h2=maps-h2/mapcloud.bin'))); assert.ok(a.some((l) => l.endsWith('read got/c2-clean.npz got/tlm-twin-map.json maps-wl6 maps-wl5 --sheet sheet h1=maps-h1 h2=maps-h2')), r.asked);
}
for (const [w, e, why] of [[WORDS, { BROKEN: '1' }, /SELF-TEST FAILED/], [WORDS, { GONE: 'wl5' }, /not kept, or without its 3D view: wl5/], [WORDS, { PLAIN: 'wl6' }, /wl6 was made without the study word/], [[...WORDS, 'holes=wl6'], {}, /named twice/], [[...WORDS, 'graph=lm1'], {}, /not a word why=looks knows/], [['shapes', 'why=looks', 'made=wl6', 'clean=c2'], {}, /why=looks made=<the six/]]) {
  const r = run('tune-measure.sh', w, e); assert.notEqual(r.code, 0, String(why)); assert.match(r.out, why); assert.ok(!/ read /.test(r.asked), 'nothing is read');
}
{ // the judge of the 3D view's dots, its heights taken off where they belong; heights=old the way of before, heights=both the two beside each other (6.126): the old way is never on by itself
  const DOTS = ['dots', 'made=wa+wb', 'clean=c2', 'tie=tlm'], judge = (r) => r.asked.split('\n').filter((l) => /^(OLD )?python .*(tune_dots|ground_sheet_judge|heights_beside)\.py/.test(l) && !l.includes('--selftest')).map((l) => l.replace(/^(OLD )?python -I scan\/tools\/(\w+)\.py.*?(--hang)?( got.*)?$/, '$1$2$3'));
  let r = run('tune-measure.sh', DOTS); assert.equal(r.code, 0, r.out); assert.deepEqual(judge(r), ['tune_dots']); assert.match(r.out, /along the map's own upright/); r = run('tune-measure.sh', [...DOTS, 'heights=old']); assert.deepEqual(judge(r), ['OLD tune_dots']); assert.match(r.out, /THE OLD WAY/);
  r = run('tune-measure.sh', [...DOTS, 'hang=yes', 'heights=both']); assert.equal(r.code, 0, r.out); assert.deepEqual(judge(r).slice(0, 2), ['tune_dots--hang', 'OLD tune_dots--hang']); assert.match(judge(r)[2], /heights_beside/); r = run('tune-measure.sh', ['dots', 'sheet=yes', ...DOTS.slice(1), 'heights=both']); assert.deepEqual(judge(r).slice(0, 2), ['ground_sheet_judge', 'OLD ground_sheet_judge'], r.out);
  for (const [w, e, why] of [[[...DOTS, 'heights=new'], {}, /not a word this knows/], [['shapes', ...DOTS.slice(1), 'heights=both'], {}, /words of the task dots/], [['dots', 'sheet=yes', 'made=wa+wb', 'heights=both'], {}, /clean= and tie= with it/], [DOTS, { BROKEN: '1' }, /SELF-TEST FAILED/]]) { r = run('tune-measure.sh', w, e); assert.notEqual(r.code, 0, String(why)); assert.match(r.out, why); assert.deepEqual(judge(r), [], 'nothing is judged'); }
  for (const more of [[], ['heights=old'], ['heights=both'], ['hang=yes'], ['fill=yes'], ['fill=yes', 'heights=both']]) { r = run('tune-measure.sh', [...DOTS, ...more], { WORDS_BAD: '3' }); assert.notEqual(r.code, 0, `a judge that died ends green: ${more}`); assert.match(r.out, /selftest OK/); assert.ok(judge(r).length, 'it was asked'); r = run('tune-measure.sh', [...DOTS, ...more]); assert.equal(r.code, 0, r.out); }
  // why=level (6.128): after the judge's own print and only then, its self-test before anything is read, with the twin and without one; never beside another word
  const S = ['dots', 'sheet=yes', 'why=level', 'made=wa+wb'], ran = (q) => q.asked.split('\n').filter((l) => /ground[-_]sheet/.test(l) && !/test/.test(l)).map((l) => l.replace(/^.*scan\/tools\//, '')), KEEP = `leave=${KEPT}`;
  r = run('tune-measure.sh', [...S, 'clean=c2', 'tie=tlm', KEEP]); assert.equal(r.code, 0, r.out); const F = 'wa=maps-wa/mapcloud.bin wb=maps-wb/mapcloud.bin'; assert.deepEqual(ran(r), [`ground-sheet.mjs sheet --level --leave ${KEPT} ${F}`, `ground_sheet_judge.py got/c2-clean.npz got/tlm-twin-map.json sheet ${F}`, `ground_sheet_level.py sheet ${F} --twin got/c2-clean.npz got/tlm-twin-map.json --leave ${KEPT}`]); assert.match(r.out, /no near looks are kept beside it/);
  r = run('tune-measure.sh', S); assert.equal(r.code, 0, r.out); assert.deepEqual(ran(r), [`ground-sheet.mjs sheet --alone --level ${F}`, `ground_sheet_level.py sheet ${F}`]); r = run('tune-measure.sh', S.filter((w) => w !== 'why=level')); assert.deepEqual(ran(r), [`ground-sheet.mjs sheet --alone ${F}`], 'without the word as it was');
  r = run('tune-measure.sh', [...S, 'clean=c2', 'tie=tlm'], { WORDS_BAD: '3' }); assert.equal(r.code, 3); assert.equal(ran(r).length, 2, 'a judge that died: nothing more is asked'); for (const [w, e, why] of [[[...S, 'clean=c2', 'tie=tlm', 'heights=both'], {}, /without heights=/], [[...DOTS, 'why=level'], {}, /beside sheet=yes/], [S, { BROKEN: '1' }, /SELF-TEST FAILED/]]) { r = run('tune-measure.sh', w, e); assert.notEqual(r.code, 0); assert.match(r.out, why); assert.deepEqual(ran(r), []); }
  for (const f of ['tune_dots', 'wall_dots_why', 'wall_looks', 'own_line', 'own_heights_judge', 'ground_sheet_judge', 'fill_learnt']) assert.ok(!/- \[0, [^,\n]*(zero|far)[^,\n]*, 0\]/.test(readFileSync(join(ROOT, `scan/tools/${f}.py`), 'utf8')), `${f}: a height taken off along the twin's upright again`);
}
{ // the map it wants: never with the walk kept unread, and its folders are gone before anything is done with the others
  const lay = (at) => { writeFileSync(join(at, 'm1-dirs.txt'), ` m1-${WALKS[0]}\nm1-${KEPT}\nm1-${WALKS[1]}\n`); for (const w of [...WALKS, KEPT]) for (const p of ['m1', 'raw', 'mend']) mkdirSync(join(at, `${p}-${w}`)); };
  for (const w of [['study=default+wall-looks'], ['study=default+wall-looks', `only=${WALKS[0]}+${KEPT}`]]) { const r = run('tune-make.sh', [WALKS[0], 'maps-x', ...w], {}, lay); assert.equal(r.code, 1); assert.match(r.out, /the walk kept unread is among the walks/); assert.ok(!/surfaces|tune-move/.test(r.asked)); }
  const r = run('tune-make.sh', [WALKS[0], 'maps-x', 'study=default+wall-looks', `only=${WALKS.join('+')}`], {}, lay); assert.match(r.out, /no map beside the pack/); assert.ok(!r.left.includes(KEPT) && r.left.includes(`raw-${WALKS[1]}`), r.left);
  assert.ok(run('tune-make.sh', [WALKS[0], 'maps-x', `only=${WALKS.join('+')}`], {}, lay).left.includes(KEPT), 'without the word the folder is as it was');
  const src = readFileSync(join(ROOT, 'scan/tools/wall_looks.py'), 'utf8'), pt = readFileSync(join(ROOT, 'scan/tools/pine_trail.py'), 'utf8'); assert.match(pt, new RegExp(`^NEVER = "${KEPT}"`, 'm')); assert.match(src, /^NEVER = PT\.NEVER$/m); assert.match(src, /if NEVER in ids \+ there:/); assert.match(src, /if n == NEVER:/); assert.match(src, /if NEVER in \[a for a, _ in D\["walks"\]\]:/);
}
{ // GROUND DOTS ASKED ALIKE FROM OVER AND UNDER (6.129): a map of it is never made with the walk kept unread; the task reads the two maps it is given and nothing else, its self-test first; off by default. The rule itself: scan/tools/ground_even_yard.py
  const lay = (at) => { writeFileSync(join(at, 'm1-dirs.txt'), ` m1-${WALKS[0]}\nm1-${KEPT}\nm1-${WALKS[1]}\n`); for (const w of [...WALKS, KEPT]) for (const p of ['m1', 'raw', 'mend']) mkdirSync(join(at, `${p}-${w}`)); };
  for (const word of ['ground-even', 'even-why']) { let r = run('tune-make.sh', [WALKS[0], 'maps-x', `study=default+asked-share+${word}`], {}, lay); assert.equal(r.code, 1); assert.match(r.out, /the walk kept unread is among the walks/); assert.ok(!/surfaces|tune-move/.test(r.asked)); r = run('tune-make.sh', [WALKS[0], 'maps-x', `study=default+${word}`, `only=${WALKS.join('+')}`], {}, lay); assert.match(r.out, /no map beside the pack/); assert.ok(!r.left.includes(KEPT), r.left); }
  const E = ['dots', 'even=yes', 'made=wa+wb'], ran = (q) => q.asked.split('\n').filter((l) => /ground_even\.py/.test(l)).map((l) => l.replace(/^.*ground_even\.py /, '')), F = 'beside wa=maps-wa/mapcloud.bin wb=maps-wb/mapcloud.bin';
  let r = run('tune-measure.sh', E); assert.equal(r.code, 0, r.out); assert.deepEqual(ran(r), ['--selftest', F]); r = run('tune-measure.sh', [...E, 'clean=c2', 'tie=tlm']); assert.deepEqual(ran(r), ['--selftest', `${F} --twin got/c2-clean.npz got/tlm-twin-map.json`]); assert.ok(!/tune_dots|ground_sheet_judge/.test(r.asked)); assert.notEqual(run('tune-measure.sh', E, { WORDS_BAD: '3' }).code, 0);
  for (const [w, e, why] of [[['dots', 'even=yes', 'made=wa'], {}, /made=<without the word>/], [[...E, 'sheet=yes'], {}, /no other word of this task/], [[...E, 'clean=c2'], {}, /made=<without the word>/], [E, { BROKEN: '1' }, /SELF-TEST FAILED/], [E, { GONE: 'wb' }, /not kept, or without its 3D view: wb/], [['shapes', 'even=yes', 'made=wa+wb'], {}, /words of the task dots/]]) { r = run('tune-measure.sh', w, e); assert.notEqual(r.code, 0, String(why)); assert.match(r.out, why); assert.ok(!ran(r).some((l) => l.startsWith('beside'))); }
  const s = readFileSync(join(ROOT, 'scan/tools/surfaces.py'), 'utf8'), g = readFileSync(join(ROOT, 'scan/tools/ground_even.py'), 'utf8'); assert.ok(!/^STUDY_DEFAULT.*(ground-even|even-why)/m.test(s), 'off by default'); assert.match(g, new RegExp(`^UNREAD = "${KEPT}"`, 'm'));
}
{ // the watch is hooked on once, by its word, and the pines' watch does not answer to it
  const s = readFileSync(join(ROOT, 'scan/tools/surfaces.py'), 'utf8'); assert.match(s, /__import__\("wall_looks"\)\.Watch\(\) if "wall-looks" in STUDY else None/); assert.equal(s.match(/PINES\.looks_at\(/g).length, 1); assert.ok(!/looks_at/.test(readFileSync(join(ROOT, 'scan/tools/pine_trail.py'), 'utf8'))); assert.ok(!/^STUDY_DEFAULT.*wall-looks/m.test(s), 'off by default');
}
{ // the ground as one surface, laid out dot by dot: pressed where the page presses it, a map of today's ground gets none, and one made with the walk kept unread is refused
  const file = (f, extra) => { const P = [], walk = []; for (const q of [0, 1]) for (let x = 0; x < 3; x++) for (let y = 0; y < 3; y++) for (let i = 0; i < 12; i++) { P.push([x * 30.48 + 15, y * 30.48 + 15, i === 11 ? 200 : [0, 4, -4][i % 3]]); walk.push(q); }
    const n = P.length, hdr = Buffer.from(JSON.stringify({ n, middle: [0, 0], grid: { i0: 0, j0: 0, w: 3, h: 3, cellM: 0.3048 }, asked: 1, over: 1, seen: 1, walks: [{ id: WALKS[0], n: n / 2 }, { id: WALKS[1], n: n / 2 }], ...extra })), pad = (b) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4)]), head = Buffer.alloc(8); head.write('MCL1'); head.writeUInt32LE(hdr.length, 4);
    const pos = Buffer.from(Int16Array.from(P.flat().map(Math.round)).buffer), col = Buffer.from(P.flatMap(() => [9, 9, 9, 1])); writeFileSync(f, gzipSync(Buffer.concat([pad(Buffer.concat([head, hdr])), pad(pos), col, pad(Buffer.alloc(n, 1)), pad(Buffer.alloc(9)), pad(Buffer.alloc(9)), pad(Buffer.alloc(n)), pad(Buffer.alloc(n, 5)), pad(Buffer.alloc(n, 200))]))); return n; };
  box((d) => {
    const go = (...a) => spawnSync(NODE, [join(ROOT, 'scan/tools/clear-view.mjs'), ...a], { encoding: 'utf8' }), n = file(join(d, 'a.bin'), { under: 'sheet', heights: 'own-heights' }); let r = go(join(d, 's'), `a=${join(d, 'a.bin')}`); assert.equal(r.status, 0, r.stdout + r.stderr);
    const on = readFileSync(join(d, 's/a.on')), z = readFileSync(join(d, 's/a.z')); assert.equal(on.length, n); assert.equal(z.length, 2 * n); for (let i = 0; i < n; i++) { const high = i % 12 === 11; assert.equal(on[i], high ? 0 : 1); assert.equal(z.readInt16LE(2 * i), high ? 200 : 0); }
    file(join(d, 'b.bin'), {}); r = go(join(d, 's'), `b=${join(d, 'b.bin')}`); assert.equal(r.status, 0); assert.match(r.stdout, /no one surface/); assert.ok(!existsSync(join(d, 's/b.on')));
    file(join(d, 'c.bin'), { under: 'sheet', heights: 'own-heights', walks: [{ id: WALKS[0], n: n / 2 }, { id: KEPT, n: n / 2 }] }); r = go(join(d, 's'), `c=${join(d, 'c.bin')}`); assert.equal(r.status, 1); assert.match(r.stdout, /REFUSED: this map holds the walk kept unread/); assert.ok(!existsSync(join(d, 's/c.on')));
  });
}
console.log('wall-looks: ok');
