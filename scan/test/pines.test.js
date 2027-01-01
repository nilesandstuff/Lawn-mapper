/**
 * WHERE THE PINES ARE LOST, the way in (scan/tools/pines.sh; docs/TWIN-TUNING.md 6.123), run whole with stand-ins for the store, the labeller and the map: the walk kept unread is never asked for, whoever names it and wherever; and nothing is told
 * of a map that is not the one asked for. The counting itself is tried by scan/tools/pine_trail_yard.py, which the bench runs before it reads anything. node scan/test/pines.test.js
 */
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..'), KEPT = '1798409126535', SIX = ['1798666624082', '1796846156385', '1796674435810', '1796506957481', '1796332044737', '1796247961444'];
const BASH = spawnSync('sh', ['-c', 'command -v bash']).stdout.toString().trim();
const STUBS = {
  node: `echo "node $*" >> "$ASKED_LOG"
case "$1 $2" in
  *model-get.mjs*) [ "$NO_BEFORE" = 1 ] && [[ "$2" == *v3* ]] && exit 1; echo x > "$3" ;;
  *"twin-r2.mjs parts") mkdir -p "$4"; [ "$SHORT" = "$3" ] && { echo 1 > "$4/refused.txt"; }; echo '{}' > "$4/meta.json"; for e in jpg rdepth; do echo x > "$4/key-0000.$e"; done; echo c > "$4/cloud-0000.bin" ;;
  *"tune-r2.mjs get") mkdir -p "$3"; for f in "\${@:4}"; do case "$f" in
      mend-*.tar) m="\${f%.tar}"; mkdir -p t/"$m"; echo x > t/"$m"/key-0000.rdepth; tar -cf "$3/$f" -C t "$m" ;;
      graph-*.tar) rm -rf t; mkdir -p t/graph; for w in $GRAPH_OF; do echo '{"windows":[{}]}' > "t/graph/graph-$w.json"; done; tar -cf "$3/$f" -C t graph ;;
      *) echo '{}' > "$3/$f" ;; esac; done ;;
  *"after-walk.mjs edits") echo '{}' > "$4" ;;
  *lidar-built.mjs*) echo '{}' > "$3" ;;
esac`,
  python: `echo "python $*" >> "$ASKED_LOG"
case " $* " in
  *" --selftest "*) echo "selftest OK"; [ "$BROKEN" != 1 ] ;;
  *" answers "*) [[ " $MUTE " != *" $4 "* ]] ;;
  *" name "*) for d in "$@"; do case "$d" in base/m1-*) echo x > "$d/key-0000.yk"; [ "$NO_ADE" = 1 ] || echo x > "$d/key-0000.ade" ;; esac; done ;;
  *" read "*) echo "THE WORD"; echo '{}' > "$6" ;;
esac`,
  npm: 'true',
  bash: `case "$1" in
  *tune-make.sh) echo "make $*" >> "$ASKED_LOG"; n=0; for d in raw-*; do n=$((n+1)); [ "$n" = 3 ] && [ "$UNMOVED" = 1 ] && { echo "  THE RAW WALK IS NOT THE PACK'S; left as the pack has it."; continue; }; echo "\${d#raw-}  put on the map again by its 9 stretches on the reference, held together"; done; [ "$NO_MAP" = 1 ] || echo x > m1-1798666624082/pines.npz ;;
  *) exec ${BASH} "$@" ;;
esac`,
};

const go = (words = [], env = {}) => {
  const d = mkdtempSync(join(tmpdir(), 'pines-')), bin = join(d, 'bin'), at = join(d, 'at'), log = join(d, 'asked.txt');
  try {
    mkdirSync(bin); mkdirSync(at); writeFileSync(log, '');
    for (const f of ['scan', 'public', '.github']) symlinkSync(join(ROOT, f), join(at, f));
    for (const [n, s] of Object.entries(STUBS)) { writeFileSync(join(bin, n), `#!${BASH}\n${s}\n`); chmodSync(join(bin, n), 0o755); }
    const r = spawnSync(BASH, ['scan/tools/pines.sh', ...words], { cwd: at, encoding: 'utf8', input: '', env: { PATH: `${bin}:${process.env.PATH}`, ASKED_LOG: log, RUN: 'pn1', PACK: '1796674435810', GRAPH_OF: SIX.join(' '), ...env } });
    return { code: r.status, out: r.stdout + r.stderr, asked: readFileSync(log, 'utf8'), kept: existsSync(join(at, 'pines-pn1.json')) };
  } finally { rmSync(d, { recursive: true, force: true }); }
};
const store = (a) => a.split('\n').filter((l) => l.startsWith('node '));

{ // as it is launched
  const r = go(); assert.equal(r.code, 0, r.out); assert.ok(r.kept && /THE WORD/.test(r.out), r.out);
  const s = store(r.asked); assert.ok(!r.asked.includes(KEPT), 'the walk kept unread is in no asking'); assert.ok(!/maps-\w*\.tar|study-r2/.test(s.join('\n')), 'nor a made map or a study pack, which hold it');
  assert.deepEqual(s.filter((l) => / parts /.test(l)).map((l) => l.split(' ')[3]), SIX); assert.ok(s.some((l) => l.includes('graph-cu1m.tar')) && /put pines-pn1\.json/.test(s.at(-1)));
  assert.match(r.asked, /name yard\.onnx yard\.json --before before\.onnx before\.json base\/m1-1798666624082/); assert.match(r.asked, /make .*mend=yes far=25:1:never sky=2:15:30 study=default\+pines/); assert.match(r.asked, /read .* --live/);
  const a = r.asked.split('\n'), i = (re) => a.findIndex((l) => re.test(l)); assert.ok(i(/--selftest/) === 0 && i(/ answers yard/) > 0 && i(/ answers before/) < i(/ parts /) && i(/ parts /) < i(/ name /) && i(/ name /) < i(/^make/) && i(/^make/) < i(/ read /));
}
// the walk kept unread, in every place where a walk can be named: the store is not asked for anything
for (const [w, e] of [[[`graph=${KEPT}`]], [[`told=${KEPT}`]], [[`before=${KEPT}`]], [[KEPT]], [[], { ASKED: KEPT }], [[], { ASKED: `${SIX[0]},${KEPT}` }], [[], { PACK: KEPT }], [[], { RUN: KEPT }]]) {
  const r = go(w, e); assert.notEqual(r.code, 0); assert.match(r.out, /kept unread is named/); assert.equal(r.asked, '', 'nothing was asked, no list either');
}
{ // a graph laid with it: refused before any place of it is used
  const r = go(['graph=lm1'], { GRAPH_OF: [...SIX, KEPT].join(' ') }); assert.notEqual(r.code, 0); assert.match(r.out, /laid with the walk kept unread/); assert.ok(!/^make| name /m.test(r.asked));
}
{ // and the one door itself
  const src = readFileSync(join(ROOT, 'scan/tools/pines.sh'), 'utf8').split('\n').filter((l) => !/^\s*#/.test(l)).join('\n'), door = src.match(/^ask\(\).*$/m)[0];
  assert.equal(src.replace(door, '').match(/(^|[\s;|&(])node /g), null, 'every asking goes through ask()');
  for (const a of [`scan/tools/twin-r2.mjs parts ${KEPT} x`, 'scan/tools/tune-r2.mjs get got maps-nm1o.tar', 'scan/tools/study-r2.mjs get 1796674435810 pack', `scan/tools/tune-r2.mjs get got raw-${KEPT}.tar.*`]) {
    const r = spawnSync(BASH, ['-c', `set -f; stop() { echo "$1"; exit 1; }; KEPT=${KEPT}; node() { echo ASKED; }; ${door}; ask ${a}`], { encoding: 'utf8' }); assert.equal(r.status, 1); assert.ok(!r.stdout.includes('ASKED'), a);
  }
}
// what is not the map asked for gives no word
for (const [e, why] of [[{ BROKEN: '1' }, /SELF-TEST FAILED/], [{ SHORT: SIX[2] }, /did not give all of it/], [{ GRAPH_OF: SIX.slice(1).join(' ') }, /no place in the graph/], [{ NO_ADE: '1' }, /photos without names/], [{ UNMOVED: '1' }, /NOT EVERY WALK WAS MOVED/], [{ NO_MAP: '1' }, /THE MAP WAS NOT MADE/]]) {
  const r = go([], e); assert.notEqual(r.code, 0, String(why)); assert.match(r.out, why); assert.ok(!r.kept && !/ read /.test(r.asked), 'nothing told, nothing kept');
}
for (const e of [{ NO_BEFORE: '1' }, { MUTE: 'before.onnx' }]) { const r = go([], e); assert.equal(r.code, 0, r.out); assert.match(r.out, /today's alone/); assert.ok(!r.asked.includes('--before')); }
{ const r = go([], { MUTE: 'yard.onnx' }); assert.notEqual(r.code, 0); assert.match(r.out, /THE LABELLER GIVES NO ANSWER/); assert.ok(!/ parts |graph-|mend-/.test(r.asked), 'a labeller that will not load is found before any walk is fetched'); }
{ const r = go(['before=no', 'live=no']); assert.equal(r.code, 0); assert.ok(!/--before|--live|v3/.test(r.asked)); }
{ const r = go(['told=pn1']); assert.equal(r.code, 0, r.out); assert.deepEqual(store(r.asked), ['node scan/tools/tune-r2.mjs get got pines-pn1.json pines-told-pn1.json'], 'no walk is read again'); }
assert.match(go(['grpah=x']).out, /not a word it knows/); assert.match(go([], { ASKED: SIX[0] }).out, /leave walks empty/);
{ // the bench's own file knows the task
  const y = readFileSync(join(ROOT, '.github/workflows/scan-tune.yml'), 'utf8'); assert.match(y, /inputs\.task == 'pines'/); assert.match(y, /bash scan\/tools\/pines\.sh \$WORDS/); assert.ok(!y.includes(KEPT));
}
console.log('pines: ok');
