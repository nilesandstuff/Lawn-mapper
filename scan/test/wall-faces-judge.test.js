/**
 * WALLS DRAWN AS FACES (docs/TWIN-TUNING.md 6.127 (8)), step 1: the kept faces are laid on their own file as they were when they were found, and the steps at open joints come back from the kept file; the way in (tune-measure.sh shapes why=faces) with stand-ins for the store: the self-test before anything is fetched, once and no more, a tool that
 * dies ends it red and without a word, and no number of the rule is a word. The counting itself is tried by scan/tools/wall_faces_judge_yard.py, which the bench runs before it reads anything. node scan/test/wall-faces-judge.test.js
 */
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { RULE, asFile, drawnFaces, findFaces, fromFile, lay } from '../public/wall-faces.js';
import { readDots } from '../tools/ground-sheet.mjs';
import { layKept, steps } from '../tools/wall-faces-lay.mjs';
import { write, yard } from '../tools/wall-faces-yard.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..'), BASH = spawnSync('sh', ['-c', 'command -v bash']).stdout.toString().trim(), src = (p) => readFileSync(join(ROOT, p), 'utf8');
const box = (fn) => { const d = mkdtempSync(join(tmpdir(), 'judge-')); try { return fn(d); } finally { rmSync(d, { recursive: true, force: true }); } };

box((d) => { // the kept file and back: the same dots on the same faces, and the steps
  let stepped = 0; for (const [s, level] of [[5001, 0.54], [5008, 0.5]]) {
    const Y = yard(s), f = join(d, 'a.bin'), k = join(d, 'a.json'); writeFileSync(f, write(Y.T)); const T = readDots(f), K = drawnFaces(findFaces(T), level), L = lay(T, K); writeFileSync(k, asFile(K, level)); const r = layKept(k, f); let other = 0;
    for (let i = 0; i < T.hdr.n; i++) other += r.on[i] !== L.on[i] || r.to[i] !== L.to[i]; assert.ok(other <= 0.002 * T.hdr.n, `${other} dots laid otherwise`); assert.equal(r.told.level, level); assert.equal(r.told.faces.length, K.length); assert.ok(K.length > 5);
    r.told.faces.forEach((g, i) => { assert.ok(Math.abs(g.step - (K[i].step || 0)) < 0.2, `a step of ${K[i].step} came back as ${g.step}`); assert.equal(g.step > RULE.joint, (K[i].step || 0) > RULE.joint); assert.equal(g.plate, [...K[i].plate].join('')); assert.equal(g.full.length, 12 * g.nt); stepped += g.step > 0; });
  } assert.ok(stepped >= 2, 'no joint was tried');
  // right at the bar, where the kept file rounds: what joints() left behind says it
  const two = (v, end) => fromFile({ faces: [{ p: [0, 0], t: [1, 0], a: -60, b: 60, from: -60, lean: 0, plate: `111111111${end}`, alone: 0 }, { p: [122, v], t: [1, 0], a: -60, b: 60, from: -60, lean: 0, plate: `${end}111111111`, alone: 0 }] }), over = (v, end) => steps(two(v, end)).step.map((x) => x > RULE.joint);
  assert.deepEqual([over(6, '0'), over(6, '1'), over(6.1, '1'), over(5.8, '0'), over(6.3, '1'), over(8, '0')], [[true, true], [false, false], [false, false], [false, false], [true, true], [true, true]]);
  // and how many joints: three faces in a chain have two, whichever way each is laid; the finder's own count of stepped faces is three
  const chain = fromFile({ faces: [[0, 0, 1], [122, 8, -1], [244, 0, 1]].map(([x, y, t]) => ({ p: [x, y], t: [t, 0], a: -60, b: 60, from: -60, lean: 0, plate: '0111111110', alone: 0 })) }), c = steps(chain); assert.equal(c.joints, 2); assert.equal(c.step.filter((x) => x > RULE.joint).length, 3); assert.equal(steps(two(8, '0')).joints, 1); assert.equal(steps(two(3, '1')).joints, 0);
  const k = join(d, 'b.json'), f = join(d, 'a.bin'); for (const bad of ['{"v":2,"level":0.5,"faces":[]}', '{"v":1,"faces":[]}', '{"v":1,"level":null,"faces":[{}]}']) { writeFileSync(k, bad); assert.throws(() => layKept(k, f), /^Error: NOT KEPT FACES/); }
  writeFileSync(k, '{"v":1,"level":null,"faces":[]}'); assert.ok(layKept(k, f).on.every((v) => v === 0)); const Y = yard(5001); writeFileSync(f, write(Y.T, { walks: Y.T.hdr.walks.map((w, q) => (q ? w : { ...w, id: '1798409126535' })) })); assert.throws(() => layKept(k, f), /^Error: REFUSED: this map holds the walk kept unread/);
});
{ // the bars are 6.127 (4)'s, none is a word, and nothing that makes a map, and no page, reads the judge
  const j = src('scan/tools/wall_faces_judge.py'); assert.match(j, /^BARS = dict\(reach=\.40, walls=6, at50=4\.5, at80=10\., over=\.15, nowall=\.10, judged=\.50, joints=\.10, today=1\.3, sure=1\.1, faint=1\.2\)/m); assert.ok(!/environ|argparse/.test(j)); assert.match(j, /if WL\.NEVER in ids:/);
  for (const p of ['scan/tools/surfaces.py', 'scan/public/app.js', 'scan/public/together-view.js', 'scan/public/together.html', 'public/shade/fuse.js']) assert.ok(!/wall.faces.(judge|lay)/.test(src(p)), p);
}

// THE WAY IN, as it is launched
const STUBS = {
  node: `echo "node $*" >> "$ASKED_LOG"
case "$*" in
  "-p "*) exec "$NODE" "$@" ;;
  *"tune-r2.mjs get"*) mkdir -p "$3"; for f in "\${@:4}"; do [ "$f" = "$GONE" ] && { echo "not kept yet: $f"; exit 1; }; case "$f" in
      maps-*.tar) m="\${f%.tar}"; rm -rf t; mkdir -p t/"$m"; echo x > t/"$m"/mapcloud.bin; tar -cf "$3/$f" -C t "$m" ;;
      wall-faces-judged-*) [ "$DONE" = yes ] || { [ "$DONE" = lost ] && echo "fetch failed" || echo "not kept yet: $f"; exit 1; } ;;
      wall-faces-*.tar) rm -rf t; mkdir -p t/faces; echo "$TOLD" > t/faces/told.json; echo '{}' > t/best.json; tar -cf "$3/$f" -C t faces best.json ;;
      *) echo '{}' > "$3/$f" ;; esac; done ;;
  *"tune-r2.mjs put"*) [ "$BAD" != put ] ;;
esac`,
  python: `echo "python $*" >> "$ASKED_LOG"
case " $* " in *" --selftest "*) echo "judge selftest OK"; [ "$BAD" != self ] ;; *" read "*) echo "THE PRINT"; [ "$BAD" = dies ] && exit 1; echo '{}' > "\${10}"; [ "$BAD" = mute ] || echo "THE WORD OF STEP 1 (x): A TRIAL PAGE: y." ;; esac`,
};
const TOLD = JSON.stringify({ maps: { m6: {}, m5: {}, m0: {} } });
const run = (words, env = {}) => box((d) => {
  const bin = join(d, 'bin'), at = join(d, 'at'), log = join(d, 'asked.txt'); mkdirSync(bin); mkdirSync(at); writeFileSync(log, ''); symlinkSync(join(ROOT, 'scan'), join(at, 'scan')); for (const [n, s] of Object.entries(STUBS)) { writeFileSync(join(bin, n), `#!${BASH}\n${s}\n`); chmodSync(join(bin, n), 0o755); }
  const r = spawnSync(BASH, ['scan/tools/tune-measure.sh', ...words], { cwd: at, encoding: 'utf8', input: '', env: { PATH: `${bin}:${process.env.PATH}`, NODE: process.execPath, ASKED_LOG: log, PACK: '1798666624082', RUN: 'x1', WALKS: '', BAD: '', GONE: '', DONE: '', TOLD, ...env } }); return { code: r.status, out: r.stdout + r.stderr, asked: readFileSync(log, 'utf8') };
});
const WORDS = ['shapes', 'why=faces', 'from=wf1', 'clean=c2', 'tie=tlm'];
{
  const r = run(WORDS), a = r.asked.split('\n'), i = (s) => a.findIndex((l) => l.includes(s)); assert.equal(r.code, 0, r.out); assert.match(a[0], /wall_faces_judge\.py --selftest/, 'the self-test comes before any file'); assert.ok(!/study-r2|raw-|mend-|parts|1798409126535/.test(r.asked), 'the twin, its air, its tie, the faces and their maps, and nothing of a walk');
  assert.ok(a[i(' read ')].endsWith('read got/c2-clean.npz got/tlm-twin-map.json got/c2-air-locked.npz got/c2-air-second.npz kept wall-faces-judged-wf1.json m6=maps-m6/mapcloud.bin m5=maps-m5/mapcloud.bin m0=maps-m0/mapcloud.bin'), r.asked); assert.ok(a[i('tune-r2.mjs put')].endsWith('put wall-faces-judged-wf1.json')); assert.match(r.out, /THE PRINT[\s\S]*THE WORD OF STEP 1 \(x\): A TRIAL PAGE: y\.\n$/); assert.equal(r.out.match(/THE WORD/g).length, 1);
}
for (const [env, why] of [[{ BAD: 'self' }, /SELF-TEST FAILED/], [{ BAD: 'dies' }, /READER DIED: NO WORD/], [{ BAD: 'mute' }, /READER DIED: NO WORD/], [{ BAD: 'put' }, /could not be kept: NO WORD/], [{ DONE: 'yes' }, /held to the twin already/], [{ DONE: 'lost' }, /does not say/], [{ GONE: 'c2-air-second.npz' }, /is not kept: NOTHING READ/], [{ GONE: 'wall-faces-wf1.tar' }, /no faces kept by a run wf1/], [{ GONE: 'maps-m5.tar' }, /3D view: m5\. NOTHING READ/], [{ TOLD: '{}' }, /of which three maps/], [{ TOLD: '{"maps":{"m6":{},"m5":{},"$(x)":{}}}' }, /of which three maps/]]) {
  const r = run(WORDS, env); assert.notEqual(r.code, 0, `${JSON.stringify(env)}: ends green`); assert.match(r.out, why); assert.ok(!/THE WORD OF STEP 1/.test(r.out), 'a word all the same'); if (env.BAD === 'self') assert.ok(!/tune-r2/.test(r.asked), 'nothing is fetched');
}
assert.equal(run([...WORDS, 'again=yes'], { DONE: 'yes' }).code, 0);
for (const w of [WORDS.slice(0, 4), ['shapes', 'why=faces', 'clean=c2', 'tie=tlm'], [...WORDS, 'joints=2'], [...WORDS, 'made=m6']]) { const r = run(w); assert.notEqual(r.code, 0); assert.match(r.out, /why=faces (from=|knows)/); assert.equal(r.asked, ''); }
console.log('wall-faces-judge.test.js: ok');
