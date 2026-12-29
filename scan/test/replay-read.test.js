// A WALK ITS OWN VIDEO PLACED (docs/TWIN-TUNING.md 6.92 (4) 5) IS A BENCH PRINT: refused by the laying (as handed to it, and as an earlier night's file: `lay start=live`), by the update's mover, by the store, and by every bench task but a roof-edge
// run named vp.. . The laying's own reader and surfaces.py refuse it in scan/tools/replay_read_yard.py. And a replay is packed with its pictures by what its own record says.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { delimiter, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { moveOnto, VIDEO_PLACED } from '../tools/twin-onref.mjs';

const root = fileURLToPath(new URL('../..', import.meta.url)), top = mkdtempSync(join(tmpdir(), 'vp-')), W = '1799000000001';
const laid = { v: 1, by: 'the walks together', windows: [{ c: 2, M: { theta: 0.1, tx: 1, ty: 2, s: 1 }, up: 0.2, sd: 0.05 }] }, vp = { ...laid, name: VIDEO_PLACED, bench: 'A BENCH PRINT' };
const OFF = `--import=data:text/javascript,${encodeURIComponent("globalThis.fetch=async()=>{console.log('THE STORE IS ASKED');process.exit(7)}")}`;      // (nothing here goes out: what would have ends there, and says so)
const put = (f, o) => { mkdirSync(join(f, '..'), { recursive: true }); writeFileSync(f, typeof o === 'string' ? o : JSON.stringify(o)); return f; };
const sh = (args, env = {}, cwd = root) => { const r = spawnSync(args[0], args.slice(1), { cwd, encoding: 'utf8', timeout: 60000, env: { ...process.env, CLOUDFLARE_API_TOKEN: '', VP_BENCH: '', TUNE_NEW: '', TUNE_OLD: '', NODE_OPTIONS: OFF, ...env } }); return [r.status, `${r.stdout}${r.stderr}`]; };

// the name is one and the same in the tools that write it and those that refuse it
assert.match(readFileSync(join(root, 'scan/tools/tune_common.py'), 'utf8'), new RegExp(`^VP = "${VIDEO_PLACED}"`, 'm'));

// THE LAYING, for the update and for the bench: with python's spaces or without; as the walk's own file, or as an earlier night's
for (const [where, text] of [['m1-W/onref.json', JSON.stringify(vp)], ['m1-W/onref.json', JSON.stringify(vp, null, 1)], ['work/was-W/onref-laid.json', JSON.stringify(vp)], ['m1-W/onref-laid.json', JSON.stringify(vp)]]) {
  const d = mkdtempSync(join(top, 'lay-')), a = join(d, `m1-${W}`), b = join(d, 'm1-1799000000009'); put(join(b, 'onref.json'), laid); put(join(a, 'onref.json'), laid); put(join(d, where.replace(/W/, W)), text); put(join(d, 'work/laid.txt'), `${W}\n`);
  const [code, out] = sh(['bash', 'scan/tools/lay-walks.sh', join(d, 'work'), b, a], { LAY_DRY: '1' }); assert.equal(code, 1, where); assert.match(out, /placed by its own video, a bench print: REFUSED\. NOTHING IS LAID/); assert.ok(!existsSync(join(d, 'work/laid.txt')));
}
// one that an earlier night's keeping would hand it from the store
{ const d = mkdtempSync(join(top, 'store-')), a = join(d, `m1-${W}`), bin = join(d, 'bin'); put(join(a, 'onref.json'), laid); const f = put(join(bin, 'node'), `#!/bin/bash\nfor x in "$@"; do case "$x" in *was-*) mkdir -p "$x"; echo '${JSON.stringify(vp)}' > "$x/onref-laid.json" ;; esac; done\n`); chmodSync(f, 0o755);
  const [code, out] = sh(['bash', 'scan/tools/lay-walks.sh', join(d, 'work'), a], { LAY_DRY: '', PATH: bin + delimiter + process.env.PATH }); assert.equal(code, 1); assert.match(out, /NOTHING IS LAID/); }

// THE UPDATE'S MOVER: refused before anything of the walk is touched; the same without the name is not stopped for that
{ const d = join(top, 'move'); put(join(d, 'onref.json'), vp); put(join(d, 'fit.json'), { ok: true }); assert.throws(() => moveOnto(d), /bench print: REFUSED/); assert.equal(readFileSync(join(d, 'fit.json'), 'utf8'), '{"ok":true}');
  put(join(d, 'onref.json'), {}); put(join(d, 'fit.json'), { ok: true, by: VIDEO_PLACED }); assert.throws(() => moveOnto(d), /bench print: REFUSED/);
  put(join(d, 'onref.json'), laid); put(join(d, 'fit.json'), { ok: true, moved: true }); assert.throws(() => moveOnto(d), /moved already/); }

// THE STORE: never kept with a walk under any of its names (told before anything is asked of the store)
for (const n of ['onref.json', 'onref-laid.json', 'onref-map.json']) { const [code, out] = sh(['node', 'scan/tools/twin-r2.mjs', 'put', W, put(join(top, 'put', n), vp)]); assert.equal(code, 1); assert.match(out, /REFUSED, never kept with a walk/); }
assert.match(sh(['node', 'scan/tools/twin-r2.mjs', 'put', W, put(join(top, 'put', 'onref.json'), laid)])[1], /no CLOUDFLARE_API_TOKEN/);

// THE BENCH'S OWN GRAPHS: given to a run that says VP_BENCH=yes alone, by name and by what is inside
assert.match(sh(['node', 'scan/tools/tune-r2.mjs', 'get', join(top, 'g'), 'graph-vp1.tar'])[1], /bench print: REFUSED/); assert.match(sh(['node', 'scan/tools/tune-r2.mjs', 'get', join(top, 'g'), 'graph-vp1.tar'], { VP_BENCH: 'yes' })[1], /^THE STORE IS ASKED/);
assert.match(sh(['node', 'scan/tools/tune-r2.mjs', 'get', join(top, 'g'), 'graph-ln1.tar'])[1], /^THE STORE IS ASKED/);
{ const d = join(top, 'in'), g = join(d, 'tar/graph'), bin = join(d, 'bin'); mkdirSync(join(d, 'scan/tools'), { recursive: true }); cpSync(join(root, 'scan/tools/tune-graph-in.sh'), join(d, 'scan/tools/tune-graph-in.sh')); const at = join(d, `raw-${W}`, 'onref.json');
  const node = put(join(bin, 'node'), '#!/bin/bash\nmkdir -p "$3"; cp x.tar "$3/$4"\n'); chmodSync(node, 0o755); const go = (o, env) => { put(at, 'as it was'); put(join(g, `graph-${W}.json`), o); assert.equal(spawnSync('tar', ['-cf', 'x.tar', '-C', 'tar', 'graph'], { cwd: d }).status, 0); return [...sh(['bash', 'scan/tools/tune-graph-in.sh', 'x', '.'], { PATH: bin + delimiter + process.env.PATH, ...env }, d), readFileSync(at, 'utf8')]; };
  const no = go(vp, {}); assert.equal(no[0], 1); assert.match(no[1], /bench print: REFUSED here/); assert.equal(no[2], 'as it was'); const yes = go(vp, { VP_BENCH: 'yes' }); assert.equal(yes[0], 0, yes[1]); assert.match(yes[1], /A BENCH PRINT/); assert.equal(JSON.parse(yes[2]).name, VIDEO_PLACED);
  const was = go(laid, {}); assert.equal(was[0], 0, was[1]); assert.doesNotMatch(was[1], /BENCH/); assert.equal(was[2], JSON.stringify(laid)); }

// WHO MAY SAY SO: tune-measure.sh alone, for a run named vp.. of three tasks; nothing handed down from outside counts
{ const text = readFileSync(join(root, 'scan/tools/tune-measure.sh'), 'utf8'), line = text.split('\n').find((l) => l.startsWith('unset VP_BENCH')); assert.ok(line);
  const said = (what, run, more = '') => sh(['bash', '-c', `WHAT=${what}; RUN=${run}; set -- ${more}; ${line}\necho "=\${VP_BENCH:-no}"`], { VP_BENCH: 'yes' })[1].trim();
  for (const t of ['undersides', 'edges', 'eaves']) { assert.equal(said(t, 'vp1'), '=yes'); assert.equal(said(t, 'ecn'), '=no'); } for (const t of ['trunks', 'lay', 'make', 'later', 'refs', 'graph', 'replays', 'pins']) assert.equal(said(t, 'vp1'), '=no', t); assert.match(said('edges', 'vp1', 'look=yes'), /draws nothing/); }

// THE PACK: a replay's pictures and depth come with it by its own meta.json, old walks as before
{ const y = readFileSync(join(root, '.github/workflows/scan-tune.yml'), 'utf8'), line = y.split('\n').find((l) => l.includes('"replayOf"') && l.includes('&& MORE=')); assert.ok(line); const d = join(top, 'pack');
  const more = (meta) => { put(join(d, 'meta.json'), meta); return sh(['bash', '-e', '-c', `set -o pipefail; W=1; REPLAY=2; D=${d}; MORE=""\n${line}\necho "=$MORE"`])[1].trim(); };
  assert.match(more({ walk: W, replayOf: '1797627607573' }), /^=key-\*\.jpg .*key-\*\.rdepth/); assert.match(more(JSON.stringify({ replayOf: '1797627607573' }, null, 1)), /key-/); assert.equal(more({ walk: W }), '='); assert.equal(more({ walk: W, replayOf: null }), '='); }
rmSync(top, { recursive: true, force: true });
console.log('replay-read: ok');
