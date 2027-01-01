// THE WALKS' ROOF EDGES GO WITH THE MAP, AND NEVER COST IT ANYTHING (docs/TWIN-TUNING.md 6.87 (5), (6), (10); docs/MAPS.md plants.roofEdges). Core session, 2026-12-28.
//   1. what the map's file and the record's copy take of them (scan/tools/surfaces-keep.mjs);
//   2. why the walks are set aside as copies: a walk moved by twin-onref.mjs leaves a copy as it was, and drags a hard link along;
//   3. A MADE-UP RUN OF THE LIVE UPDATE: the shell of .github/workflows/scan-after-walk.yml itself, with stand-ins for the tools and a folder for the bucket (surfaces-keep.mjs is the real one). Every
//      command it calls is listed, so that "with the switch off nothing is different" is a comparison and not a claim.
//   (That the update's own Python can read every file it runs: py311.test.js.)
//   node tools/roof-edges.test.js --against <an older scan-after-walk.yml> [its surfaces-keep.mjs]      the update with the switch off beside that one: the same calls, the same bucket
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { cpSync, existsSync, linkSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { mergedEdges, withBuiltAndCover } from '../scan/tools/surfaces-keep.mjs';

const ROOT = fileURLToPath(new URL('..', import.meta.url)), YML = join(ROOT, '.github/workflows/scan-after-walk.yml'), KEEPER = join(ROOT, 'scan/tools/surfaces-keep.mjs');
const line = (walk, k = 0, more = {}) => ({ id: `${walk}:${k}`, walk, laid: true, borne: true, a: [k, 0, 100], b: [k + 3, 0, 100], over: [2.6, 2.6], out: [0, 1], slope: 0, ends: ['ends', 'reach'], doubt_in: [1, 1], runs: [{ cls: 'depth', from: 0, to: 10, photos: 5, walks: 1, past: 'sky', wall_in: null, beside: null }], ...more });
const file = (at, lines, corners = []) => ({ v: 1, zero: "the lidar's own metres", by: 'the walks', at, rule: '6.85 A', lines, corners });

// ------------------------------------------------------------------------------------------------ the update's shell with stand-ins
/** The stand-in for every tool the shell calls: it writes the call down, then does the least of what the tool does that the shell or a later step looks at. */
const STAND = String.raw`#!/bin/bash
me="${'$'}{0##*/}"; echo "$me $*" >> "$CALLS"; real() { PATH="$REALPATH" command "$@"; }
case "$me" in
  cp) [ "$MODE" = nocopy ] && [[ "$*" == *edge-1/raw-12* ]] && exit 1; real cp "$@"; exit $? ;;
  find) f=$(PATH="$REALPATH" command -v find); exec "$f" "$@" ;; # (and the cp it calls is the stand-in below)
  rm|mv|mkdir|du|tar) real "$me" "$@"; exit $? ;;
  df) if [ "$MODE" = full ]; then echo H; echo "x 1 1 200 1% /"; else echo H; echo "x 1 1 90000 1% /"; fi; exit 0 ;;
  pip) exit 0 ;;
  timeout) while [[ "$1" == -* ]]; do shift 2; done; shift; if [[ "$*" == *eave_carry* ]]; then PATH="$PATH" "$TIMEOUT" -k 1s 1s "$@"; exit $?; fi; exec "$@" ;;
  bash) # lay-walks.sh <work> <walk folder>...
    shift; w="$1"; shift; real mkdir -p "$w"; [ "$MODE" = unlaid ] && exit 0
    for d in "$@"; do i="${'$'}{d##*-}"; echo "$i" >> "$w/laid.txt"; real mkdir -p "$w/mend-$i"; echo mended > "$w/mend-$i/key-0001.rdepth"; done
    # (what the two solves say; nosolve: neither finished, onesolve: one of them, its folder there and no graph.json in it)
    for s in stiff loose; do real mkdir -p "$w/graph-$s"; [ "$MODE" = nosolve ] || { [ "$MODE" = onesolve ] && [ $s = stiff ]; } || echo '{"walks":[]}' > "$w/graph-$s/graph.json"; done; exit 0 ;;
  python)
    [ "$1" = -I ] && shift; t="${'$'}{1##*/}"; shift
    case "$t" in
      sky_open.py) echo '{}' > "$2"; echo '{}' > "$2.crown" ;;
      tune_gap.py) echo x > "$2" ;;
      ground_labels.py) for d in "$@"; do echo names > "$d/key-0001.yk"; done ;;
      surfaces.py) while [ $# -gt 0 ]; do [ "$1" = --keep ] && k="$2"; shift; done; [ "$MODE" = noground ] || echo '{"cellM":0.3048,"i0":0,"j0":0,"w":1,"h":1,"kinds":"AAAA"}' > "$k"; echo '{"kinds":"S"}' > "${'$'}{k%/*}/structures.json" ;;
      eave_carry.py) [ "$1" = live ] || exit 9; out="$2"; made="$3"; shift 3; [ -s "$made/structures.json" ] && [ -s "$made/lidar-built.json" ] || { echo "AssertionError: no walls"; exit 1; }
        ls=""; while [ "$1" = --walk ]; do raw="$2"; ph="$3"; me_="$4"; shift 4; i="${'$'}{raw##*raw-}"
          # what the real one asks of what it is handed: the walk UNMOVED with no photo in it, its kinds, the photos with their names beside them, and the grids put right
          [ "$(real cat "$raw/cloud-0000.bin")" = "as sent $i" ] && [ ! -e "$raw/ground-own.bin" ] && [ -z "$(ls "$raw"/key-*.jpg 2> /dev/null)" ] && [ -s "$raw/yard-kinds.json" ] && [ -s "$ph/key-0001.jpg" ] && [ -s "$ph/key-0001.yk" ] && [ "$(real cat "$me_/key-0001.rdepth")" = mended ] && [ -f "$ph/ground-own.bin" ] || { echo "ValueError: key-0001 of $i"; exit 1; }
          ls="$ls${'$'}{ls:+,}{\"id\":\"$i:0\",\"walk\":\"$i\",\"laid\":true,\"runs\":[]}"; done
        gs=""; while [ "$1" = --graph ]; do [ -s "$2/graph.json" ] || exit 7; gs="$gs ${'$'}{2##*/}"; shift 2; done; echo "NOT LAID, AND WHERE IT STANDS (6.87 (18)): by$gs."
        [ "$*" = "--jobs 4" ] || exit 8
        [ "$MODE" = fails ] && { echo '{"half' > "$out"; echo "ValueError: key-0007.jpg"; exit 1; }; [ "$MODE" = slow ] && { echo '{"half' > "$out"; real sleep 20; }
        [ "$MODE" = none ] && ls=""; echo "{\"v\":1,\"at\":\"$NIGHT\",\"lines\":[$ls],\"corners\":[]}" > "$out"; echo "a line nobody need read"; echo "ROOF EDGES FOR THE MAP: made up." ;;
    esac; exit 0 ;;
  node)
    [ "$1" = -e ] && exec "$NODE" "$@"; while [[ "$1" == --* ]]; do shift; done; t="${'$'}{1##*/}"; shift
    case "$t" in
      surfaces-keep.mjs) exec "$NODE" --import "$FAKE" "$KEEPER" "$@" ;;
      model-get.mjs) echo '{"kinds":[]}' > "$2" ;;
      twin-r2.mjs) c="$1"; i="$2"; shift 2; case "$c" in
        parts) d="$1"; real mkdir -p "$d"; echo "as sent $i" > "$d/cloud-0000.bin"; echo p > "$d/key-0001.jpg"; echo sent > "$d/key-0001.rdepth"; m=A; [[ "$i" == 9* ]] && m=B; echo "{\"map\":\"map$m\"}" > "$d/meta.json"; echo "Twin parts read: 3." ;;
        pack) echo "Walk $i: its pack stands." ;;
        put) for f in "$@"; do [ -f "$f" ] && { real cp "$f" "$STORE/twins%2F$i%2F${'$'}{f##*/}"; echo "${'$'}{f##*/}: kept (0.0 MB)"; }; done ;; esac ;;
      twin-onref.mjs) if [ "$1" = --plan ]; then echo '{"windows":[1]}' > "$2/onref.json"; else echo moved > "$2/cloud-0000.bin"; echo x > "$2/ground-own.bin"; real cp "$4/key-0001.rdepth" "$2/key-0001.rdepth" 2> /dev/null; fi; exit 0 ;;
      after-walk.mjs) [ "$1" = edits ] && echo '{"erased":[]}' > "$3" ;;
      lidar-built.mjs) [ "$MODE" = nolidar ] || echo '{}' > "$2" ;;
      tune-score.mjs) [ "$1" = grid ] && { real mkdir -p "$2"; echo '{}' > "$2/grid.json"; } ;;
      plants-solved.mjs) echo '{"v":1,"at":"solved"}' > "$5" ;;
      plants-pool.mjs) echo '{}' > "$1/plants-map.json" ;;
      plants-keep.mjs) m=$("$NODE" -p "JSON.parse(require('fs').readFileSync('$2/meta.json','utf8')).map"); for k in "" -record; do echo "{\"v\":1,\"boxes\":[],\"walk\":\"$1\",\"at\":\"x\"}" > "$STORE/plants%2F$m$k.json"; done ;;
    esac; exit 0 ;;
esac`;
/** The bucket as a folder, for the real surfaces-keep.mjs: fetch answers out of it, and no wait between two tries is waited. NOREAD: a key it will not hand over. */
const FAKE = `import { existsSync, readFileSync, writeFileSync } from 'node:fs';
const S = process.env.STORE, later = globalThis.setTimeout; globalThis.setTimeout = (f, _ms, ...a) => later(f, 0, ...a);
globalThis.fetch = async (u, i = {}) => { const k = /\\/objects\\/(.+)$/.exec(String(u))?.[1]; if (!k) return new Response('{}'); const f = S + '/' + encodeURIComponent(decodeURIComponent(k));
  if (i.method !== 'PUT' && process.env.NOREAD && decodeURIComponent(k).startsWith(process.env.NOREAD)) return new Response('', { status: 500 });
  if (i.method === 'PUT') { writeFileSync(f, i.body); return new Response('{}'); } return existsSync(f) ? new Response(readFileSync(f)) : new Response('', { status: 404 }); };`;

/** The shell of the step, as GitHub takes it out of the file */
const shellOf = (yml) => { const L = readFileSync(yml, 'utf8').split('\n'), a = L.findIndex((l) => l.includes("- name: The walks' plants and ground, made again as one")), b = L.indexOf('        run: |', a), out = []; assert.ok(a > 0 && b > a); for (let i = b + 1; i < L.length && (!L[i].trim() || L[i].startsWith('          ')); i++) out.push(L[i].slice(10)); return out.join('\n'); };
const ONCE = mkdtempSync(join(tmpdir(), 'after-')), BIN = join(ONCE, 'bin');
function setUp() {
  mkdirSync(BIN); for (const n of ['node', 'python', 'pip', 'timeout', 'bash', 'rm', 'cp', 'mv', 'find', 'mkdir', 'du', 'df', 'tar']) writeFileSync(join(BIN, n), STAND, { mode: 0o755 });
  writeFileSync(join(ONCE, 'fake.mjs'), FAKE);
}
/** One update: plan (its lines), mode (what goes wrong), edges ('yes' or 'no'), store (a folder that is the bucket, kept from one night to the next) -> { code, calls, said, bucket: name -> text } */
function night({ plan = ['11,12'], mode = '', edges = 'no', store = mkdtempSync(join(ONCE, 's-')), at = 'tonight', yml = YML, keeper = KEEPER, noread = '', no } = {}) {
  const dir = mkdtempSync(join(ONCE, 'n-')), real = process.env.PATH; writeFileSync(join(dir, 'step.sh'), shellOf(yml)); writeFileSync(join(dir, 'after-plan.txt'), plan.join('\n') + '\n');
  const which = (n) => spawnSync('/bin/bash', ['-c', `command -v ${n}`], { encoding: 'utf8' }).stdout.trim();
  const r = spawnSync('/bin/bash', ['-e', 'step.sh'], { cwd: dir, encoding: 'utf8', env: { PATH: `${BIN}:${real}`, REALPATH: real, HOME: dir, TIMEOUT: which('timeout'), NODE: process.execPath, FAKE: pathToFileURL(join(ONCE, 'fake.mjs')).href, KEEPER: keeper, CALLS: join(dir, 'calls.txt'), STORE: store, MODE: mode, NIGHT: at, NOREAD: noread,
    CLOUDFLARE_API_TOKEN: 'x', CLOUDFLARE_ACCOUNT_ID: 'y', NO_S3: '1', YARD_LABELLER: 'l', STUDY: '', BIG: 'no', TUNE_OLD: '', TRIAL: '', LAY: 'yes', LAY_FRESH: '', SKY_ON: 'yes', FAR_ON: '25.1.0', SOLVE_ON: 'yes', LAY_REF: 'yes', EDGES_ON: edges, ...(no ? { EDGES_NO: no } : {}) } });
  const bucket = Object.fromEntries(readdirSync(store).sort().map((f) => [decodeURIComponent(f), readFileSync(join(store, f), 'utf8')]));
  return { code: r.status, err: r.stderr, calls: readFileSync(join(dir, 'calls.txt'), 'utf8').trim().split('\n'), said: existsSync(join(dir, 'after.txt')) ? readFileSync(join(dir, 'after.txt'), 'utf8') : '', bucket, store, left: readdirSync(dir).filter((f) => /^(m\d|edge-|solve-)/.test(f)) };
}
/** the same but for the moment it was made at */
const still = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k.replace(/\d{13}(?=\.json$)/, 'T'), v.replace(/\d{4}-\d\d-\d\dT[\d:.]+Z/g, 'T')]));

if (process.argv[2] === '--against') {
  setUp(); let bad = 0; const keeper = process.argv[4] ? resolve(process.argv[4]) : KEEPER;
  for (const [nm, o] of [['one map', {}], ['two maps', { plan: ['11,12', '91,92|90'] }], ['no lidar', { mode: 'nolidar' }], ['no walk laid', { mode: 'unlaid' }], ['no ground made of walks that are laid', { mode: 'noground' }], ['ten walks', { plan: ['20,19,18,17,16,15,14,13,12,11|10'] }]]) {
    const a = night({ ...o, yml: resolve(process.argv[3]), keeper }), b = night(o), same = a.calls.join('\n') === b.calls.join('\n') && a.said.replace(/\d{4}-\d\d-\d\dT[\d:.]+Z/g, 'T') === b.said.replace(/\d{4}-\d\d-\d\dT[\d:.]+Z/g, 'T') && a.code === b.code && JSON.stringify(still(a.bucket)) === JSON.stringify(still(b.bucket));
    console.log(`${nm}: ${a.calls.length} calls before, ${b.calls.length} now, ended ${a.code} and ${b.code}, ${Object.keys(b.bucket).length} things in the bucket: ${same ? 'the same' : 'NOT THE SAME'}`); if (!same) bad++;
  }
  rmSync(ONCE, { recursive: true, force: true }); process.exit(bad ? 1 : 0);
}

try {
  // ---------------------------------------------------------------------------------------------- 1. into the file and the record
  {
    const old = file('monday', [line('1'), line('2'), line('3', 0, { earlier: 'sunday' })], [[9, 9, 9]]), now = file('tuesday', [line('2', 4), line('4')], [[1, 1, 1]]), was = JSON.stringify([old, now]), m = mergedEdges(old, now, ['2', '4']);
    assert.deepEqual(m.lines.map((l) => [l.id, l.earlier]), [['2:4', undefined], ['4:0', undefined], ['1:0', 'monday'], ['3:0', 'sunday']], "a walk out of the pool keeps its line, and since when; one in it speaks by tonight's alone");
    { const l = line('1', 0, { laid: false, stands: 'ties', tie_in: 5.4 }); assert.deepEqual(mergedEdges(file('monday', [l]), now, ['2', '4']).lines.at(-1), { ...l, earlier: 'monday' }, 'a line that stands by its ties keeps the words when it is carried over (6.87 (18))'); }
    assert.deepEqual(m.lines.slice(0, 2), now.lines, "tonight's stand as they are"); assert.deepEqual({ ...m.lines[2], earlier: undefined }, { ...old.lines[0], earlier: undefined }, 'carried over whole'); assert.deepEqual([m.at, m.corners], ['tuesday', [[1, 1, 1]]]);
    assert.deepEqual(mergedEdges(old, file('tuesday', []), ['1', '2', '3']).lines, [], 'every walk asked again, and no edge found: none');
    const n = mergedEdges(old, null, ['2', '4']); assert.deepEqual(n.lines.map((l) => [l.id, l.earlier]), [['1:0', 'monday'], ['2:0', 'monday'], ['3:0', 'sunday']], 'no file tonight: the old one serves again, every line with its earlier'); assert.equal(n.at, 'monday');
    assert.deepEqual(mergedEdges(null, now, ['2', '4']), now); assert.equal(mergedEdges(null, null, []), null); for (const bad of [{}, { v: 2, lines: [] }, { v: 1 }, 'x']) { assert.equal(mergedEdges(bad, null, []), null); assert.deepEqual(mergedEdges(old, bad, ['2']), n); }
    { const q = mergedEdges(old, { ...file('tuesday', [line('4')]), unread: ['2'] }, ['2', '4']); assert.deepEqual(q.lines.map((l) => [l.id, l.earlier]), [['4:0', undefined], ['1:0', 'monday'], ['2:0', 'monday'], ['3:0', 'sunday']], 'a walk of the pool that could not be asked keeps its lines'); assert.ok(!('unread' in q)); }
    assert.deepEqual(mergedEdges(old, now, [2, 4]), m, 'walks named by number'); assert.equal(JSON.stringify([old, now]), was, 'what is handed in is not written');

    const doc = { v: 1, boxes: [[0, 0, 10, 20]], walk: '7', at: 'old' }, cover = { cellM: 0.3048, i0: 0, j0: 0, w: 1, h: 1, kinds: 'AAAA' }, st = { kinds: 'S' }, sv = { v: 1, at: 'solved' }, size = (d) => Buffer.byteLength(JSON.stringify(d));
    const bare = withBuiltAndCover(doc, st, cover, 'now', Infinity, sv), a = withBuiltAndCover(doc, st, cover, 'now', Infinity, sv, m);
    assert.ok(a.withEdges && a.withSolved && a.withCover && a.doc.roofEdges === m); assert.deepEqual({ ...a.doc, roofEdges: undefined }, { ...bare.doc, roofEdges: undefined }); assert.equal(Object.keys(a.doc).at(-1), 'roofEdges', 'last');
    const b = withBuiltAndCover(doc, st, cover, 'now', size(bare.doc) + 100, sv, m); assert.equal(JSON.stringify(b.doc), JSON.stringify(bare.doc), 'too large with the edges: the map as it is without them, to the byte'); assert.ok(b.withEdges === false && b.withSolved && b.withCover && /roof edges are NOT put/.test(b.why));
    for (const more of [[Infinity], [Infinity, sv], [Infinity, sv, null], [size(bare.doc), sv]]) assert.equal(JSON.stringify(withBuiltAndCover({ ...doc, roofEdges: m }, st, cover, 'now', ...more)), JSON.stringify(withBuiltAndCover(doc, st, cover, 'now', ...more)), 'edges the file had are taken out, and are no part of what must fit');
    assert.equal(withBuiltAndCover({ ...doc, roofEdges: old }, st, cover, 'now', Infinity, sv, m).doc.roofEdges, m, 'nor do they stand in the way of the new ones'); assert.equal(withBuiltAndCover(doc, st, cover, 'now', 20, sv, m).doc, null);
    console.log("roof-edges: a walk out of the pool keeps its lines, one in it speaks by tonight's; in the record last, and never at another part's cost: ok");
  }

  // ---------------------------------------------------------------------------------------------- 2. a copy, and not a link
  {
    const w = join(ONCE, 'walk'), say = console.log; mkdirSync(w); const { moveOnto } = await import('../scan/tools/twin-onref.mjs');
    writeFileSync(join(w, 'cloud-0000.bin'), Buffer.from(Float32Array.from([0, 5, 2, 0.8, -6, -1.2]).buffer)); writeFileSync(join(w, 'track-0000.bin'), Buffer.from(Float32Array.from([1, 5, 1, 1.5, -2, 0, 0, 0, 1, 0]).buffer));
    writeFileSync(join(w, 'keys-0000.json'), JSON.stringify([{ t: 1, odo: 5, view: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -1, -1.5, 2, 1] }])); writeFileSync(join(w, 'key-0001.jpg'), 'photo'); writeFileSync(join(w, 'key-0001.rdepth'), 'as sent');
    writeFileSync(join(w, 'onref.json'), JSON.stringify({ windows: [{ c: 5, M: { theta: 0.6, tx: 4, ty: -3, s: 1.04 } }], n: 3, worstM: 0.1 })); const mend = join(ONCE, 'mend'); mkdirSync(mend); writeFileSync(join(mend, 'key-0001.rdepth'), 'put right');
    // (the copying is the update's own line, taken out of the file)
    const how = /\{ (mkdir -p "\$EDGE\/raw-\$W" && find .*? \{\} \+); \}/.exec(readFileSync(YML, 'utf8'))?.[1]; assert.ok(how && /-exec cp -t/.test(how), 'the line that sets a walk aside is not found');
    const c = spawnSync('/bin/bash', ['-ec', how], { encoding: 'utf8', cwd: ONCE, env: { PATH: process.env.PATH, EDGE: 'edge', W: '1', D: 'walk' } }); assert.equal(c.status, 0, c.stderr); const link = join(ONCE, 'link'); mkdirSync(link); for (const f of readdirSync(w)) linkSync(join(w, f), join(link, f));
    const all = (d) => Object.fromEntries(readdirSync(d).sort().map((f) => [f, readFileSync(join(d, f)).toString('base64')])), sent = all(w), copy = join(ONCE, 'edge', 'raw-1'); delete sent['key-0001.jpg']; assert.deepEqual(all(copy), sent, 'all of the walk but its photos');
    console.log = () => {}; try { moveOnto(w, mend); } finally { console.log = say; }
    assert.deepEqual(all(copy), sent, 'the copy is as the phone sent it'); assert.ok(existsSync(join(w, 'ground-own.bin')) && !existsSync(join(copy, 'ground-own.bin')));
    const l = all(link), moved = Object.keys(sent).filter((f) => l[f] !== sent[f]); assert.deepEqual(moved, ['cloud-0000.bin', 'key-0001.rdepth', 'keys-0000.json', 'track-0000.bin'], 'a hard link is moved along: so the test tests something');
    console.log(`roof-edges: a walk set aside is as the phone sent it after the move (a hard link is not: ${moved.length} of its files moved along): ok`);
  }

  // ---------------------------------------------------------------------------------------------- 3. the update
  {
    setUp();
    const edgy = (c) => /edge|^du |^df /.test(c), rec = (n, k = '-record') => JSON.parse(n.bucket[`plants/mapA${k}.json`]), home = (n) => JSON.parse(n.bucket['roof-edges/mapA.json']), ids = (d) => (d?.lines || []).map((l) => `${l.id}${l.earlier ? ` of ${l.earlier}` : ''}`), walks = (n, w) => JSON.parse(n.bucket[`twins/${w}/mapwalks.json`]);
    const okay = (n, why) => { assert.equal(n.code, 0, `${why}: ended ${n.code}\n${n.err}\n${n.said}`); assert.deepEqual(n.left, [], `${why}: nothing is left lying`); };
    // OFF: no command of it, and nothing of it anywhere
    const off = night(); okay(off, 'off'); assert.ok(!off.calls.some(edgy), off.calls.filter(edgy).join('\n')); assert.ok(!/edge/i.test(JSON.stringify(off.bucket)) && !/edge/i.test(off.said)); assert.ok(off.calls.length > 40 && rec(off).solved && rec(off).structures && rec(off).cover);
    /** the calls of a night with the switch on, without the edges' own, are those of a night with it off; and so is all else the map has */
    const asOff = (n, was, why) => {
      const bare = (c) => c.filter((x) => !edgy(x) || /surfaces-keep/.test(x)).map((x) => x.replace(/ --edges [\d,]+/, '')); assert.deepEqual(bare(n.calls), bare(was.calls), `${why}: another call than with the switch off`);
      const less = (b) => Object.fromEntries(Object.entries(still(b)).filter(([k]) => !/roof-edges/.test(k)).map(([k, v]) => { const { roofEdges: _r, edgesWalk: _w, edgesAt: _a, ...rest } = JSON.parse(v); return [k, JSON.stringify(rest)]; })); assert.deepEqual(less(n.bucket), less(was.bucket), `${why}: the map lost or gained something else`); };
    // ON
    const store = mkdtempSync(join(ONCE, 's-')), on = night({ edges: 'yes', store, at: 'monday' }); okay(on, 'on'); asOff(on, off, 'on');
    assert.deepEqual([ids(home(on)), ids(rec(on).roofEdges), ids(rec(on, '').roofEdges), ids(JSON.parse(on.bucket['twins/11/roof-edges.json']))], Array(4).fill(['11:0', '12:0'])); assert.match(on.said, /ROOF EDGES FOR THE MAP: made up/); assert.ok(!/nobody need read/.test(on.said));
    for (const w of ['11', '12']) { const m = walks(on, w); assert.deepEqual([m.edgesWalk, m.cloudWalk, m.walks], ['11', undefined, ['11', '12']]); assert.match(m.edgesAt, /^\d{4}-/); }
    { const at = (s) => { const i = on.calls.findIndex((c) => c.includes(s)); assert.ok(i >= 0, s); return i; }, order = ['lay-walks.sh', 'tune_gap.py photos', 'edge-1/raw-11', 'edge-1/raw-12', 'twin-onref.mjs --move m1-11', 'mv m1-lay/mend-11', 'rm -rf m1-lay', 'plants-keep.mjs', 'ground_labels.py', 'surfaces.py m1-11', 'ground-fix.mjs', 'plants-solved.mjs make', 'eave_carry.py live', 'surfaces-keep.mjs', 'put 11 m1-11/roof-edges.json', 'put 11 mapwalks.json', 'after-walk.mjs done'].map(at);
      assert.deepEqual(order, [...order].sort((p, q) => p - q), `in the order of 6.87 (6): ${order}`); }
    // IT FAILS, IT RUNS OUT OF TIME, the walks cannot be set aside: the map as with the switch off, and the edges it had serve again
    for (const [mode, why] of [['fails', /it stopped with 1 ValueError\)/], ['slow', /it ran out of its ten minutes/], ['full', /no room on the disk/], ['nocopy', /the walks could not be set aside/]]) {
      const s = mkdtempSync(join(ONCE, 's-')); cpSync(store, s, { recursive: true }); const o = mkdtempSync(join(ONCE, 's-')); cpSync(store, o, { recursive: true });
      const n = night({ edges: 'yes', mode, store: s, at: 'tuesday' }), was = night({ store: o }); okay(n, mode); asOff(n, was, mode); assert.match(n.said, /ROOF EDGES: not made tonight; the ones the map had stay/); assert.match(n.said, why); assert.ok(!/key-0/.test(n.said), 'no photo is named in the log');
      assert.equal(n.bucket['roof-edges/mapA.json'], on.bucket['roof-edges/mapA.json'], 'the home stays, to the byte'); assert.deepEqual(ids(rec(n).roofEdges), ['11:0 of monday', '12:0 of monday']); assert.equal(walks(n, '12').edgesWalk, '11');
      // ...and the switch turned off again: no copy, nothing drawn, the home stays
      assert.equal(rec(was).roofEdges, undefined); assert.equal(rec(was, '').roofEdges, undefined); assert.equal(walks(was, '12').edgesWalk, undefined); assert.equal(was.bucket['roof-edges/mapA.json'], on.bucket['roof-edges/mapA.json']);
      // ...and on a map that had none: none, and as with the switch off
      if (mode === 'fails') { const m = night({ edges: 'yes', mode }); okay(m, mode); asOff(m, off, mode); assert.ok(!Object.keys(m.bucket).some((k) => /roof-edges/.test(k)) && !rec(m).roofEdges && !walks(m, '11').edgesWalk); }
    }
    // WHAT THE NIGHT'S SOLVES SAY OF A WALK NOT LAID (6.87 (18)) goes to the step, each that finished; with none the step runs as it did
    assert.match(on.said, /WHERE IT STANDS \(6\.87 \(18\)\): by graph-stiff graph-loose\.\n.*ROOF EDGES FOR THE MAP/);
    for (const [mode, by, args] of [['nosolve', 'by.', 'edge-1/mend-12 --jobs 4'], ['onesolve', 'by graph-loose.', 'edge-1/mend-12 --graph edge-1/graph-loose --jobs 4']]) {
      const n = night({ edges: 'yes', mode }); okay(n, mode); asOff(n, off, mode); assert.ok(n.said.includes(`WHERE IT STANDS (6.87 (18)): ${by}`), n.said); assert.ok(n.calls.some((c) => c.includes('eave_carry.py live') && c.endsWith(args)), mode); assert.deepEqual(ids(home(n)), ['11:0', '12:0']); }
    // EVERY WALK LOOKED AT AGAIN AND NO EDGE FOUND: there is none to show, and no page is sent to look for one
    { const s = mkdtempSync(join(ONCE, 's-')), n = night({ edges: 'yes', mode: 'none', store: s }); okay(n, 'none'); asOff(n, off, 'none'); assert.deepEqual(home(n).lines, []); assert.ok(!rec(n).roofEdges && !walks(n, '11').edgesWalk && !n.bucket['twins/11/roof-edges.json']); }
    // NO LIDAR, NO WALK LAID: the step is not run
    for (const [mode, why] of [['nolidar', /the map has no lidar/], ['unlaid', /no walk of it is laid/]]) { const n = night({ edges: 'yes', mode }), was = night({ mode }); okay(n, mode); asOff(n, was, mode); assert.match(n.said, why); assert.ok(!n.calls.some((c) => /eave_carry|edge-1\/raw/.test(c))); }
    // WALKS LAID AND NO GROUND MADE OF THEM: red as before, with the switch or without
    assert.deepEqual([night({ mode: 'noground' }).code, night({ mode: 'noground', edges: 'yes' }).code], [1, 1]);
    // ...AND NOT LAID, NO GROUND: the plants were made anew, and the edges the map had go with them
    { const s = mkdtempSync(join(ONCE, 's-')); cpSync(store, s, { recursive: true }); const d = join(ONCE, 'bare'); mkdirSync(d); writeFileSync(join(d, 'meta.json'), '{"map":"mapA"}'); writeFileSync(join(s, 'plants%2FmapA-record.json'), '{"v":1,"boxes":[]}');
      const k = (...a) => spawnSync(process.execPath, ['--import', pathToFileURL(join(ONCE, 'fake.mjs')).href, KEEPER, '11', d, ...a], { encoding: 'utf8', env: { ...process.env, STORE: s, CLOUDFLARE_API_TOKEN: 'x', CLOUDFLARE_ACCOUNT_ID: 'y', NO_S3: '1' } }), get = () => JSON.parse(readFileSync(join(s, 'plants%2FmapA-record.json'), 'utf8'));
      assert.equal(k().status, 0); assert.equal(get().roofEdges, undefined); const r = k('--edges', '11,12'); assert.equal(r.status, 0, r.stderr); assert.deepEqual(ids(get().roofEdges), ['11:0 of monday', '12:0 of monday']); }
    // WHAT THE OWNER SAID HAS NO ROOF EDGE (6.121 (4); EDGES_NO): with `no`, or with the edges off, not one thing is other; with `said` the keeper is told, and the home keeps the line
    { const n = night({ edges: 'yes', no: 'no', at: 'monday' }), o = night({ no: 'said' }), m = night({ edges: 'yes', no: 'said', at: 'monday' }); assert.deepEqual([n.calls, still(n.bucket)], [on.calls, still(on.bucket)]); assert.deepEqual([o.calls, still(o.bucket)], [off.calls, still(off.bucket)]); okay(m, 'said'); assert.deepEqual(m.calls.map((c) => c.replace(' --edges-no said', '')), on.calls); assert.ok(m.calls.some((c) => c.endsWith('--edges 11,12 --edges-no said'))); assert.deepEqual(still(m.bucket), still(on.bucket), 'nothing said yet: every line'); assert.match(m.said, /0 places with no roof edge/);
      const s = mkdtempSync(join(ONCE, 's-')), d = join(ONCE, 'noed'); mkdirSync(d); writeFileSync(join(d, 'meta.json'), '{"map":"mapA"}'); writeFileSync(join(s, 'plants%2FmapA-record.json'), '{"v":1,"boxes":[]}'); const gone = { id: 's1', ask: 'q', kind: 'line', cls: 'depth', say: 'none', of: '11:0', ft: 5, line: { a: [1, 0, 100], b: [2.5, 0, 100], n: [0, 1] } }, L2 = file('monday', [line('11'), line('12', 20)]);
      const k = (word, noread = '') => { writeFileSync(join(d, 'roof-edges.json'), JSON.stringify(L2)); const r = spawnSync(process.execPath, ['--import', pathToFileURL(join(ONCE, 'fake.mjs')).href, KEEPER, '11', d, '--edges', '11,12', ...word], { encoding: 'utf8', env: { ...process.env, STORE: s, NOREAD: noread, CLOUDFLARE_API_TOKEN: 'x', CLOUDFLARE_ACCOUNT_ID: 'y', NO_S3: '1' } }); assert.equal(r.status, word[1] === 'all' ? 1 : 0, r.stderr); return [ids(JSON.parse(readFileSync(join(s, 'plants%2FmapA-record.json'), 'utf8')).roofEdges), ids(JSON.parse(readFileSync(join(d, 'roof-edges.json'), 'utf8'))), ids(JSON.parse(readFileSync(join(s, 'roof-edges%2FmapA.json'), 'utf8')))]; };
      const both = ['11:0', '12:20'], less = ['12:20']; writeFileSync(join(s, 'eyes%2Ffirst%2Flines-said.json'), JSON.stringify({ v: 1, answers: [gone] })); assert.deepEqual(k([]), [both, both, both]); assert.deepEqual(k(['--edges-no', 'said']), [less, less, both], 'not drawn, and kept in its home'); assert.deepEqual(k(['--edges-no', 'said'], 'eyes/'), [both, both, both], 'what was said cannot be read: all are drawn'); assert.deepEqual(k([]), [both, both, both], 'the way back'); k(['--edges-no', 'all']);
      writeFileSync(join(s, 'eyes%2Ffirst%2Flines-said.json'), JSON.stringify({ v: 1, answers: [gone, { id: 'u', undo: 's1' }] })); assert.deepEqual(k(['--edges-no', 'said']), [both, both, both], 'taken back by the owner'); }
    // TWO MAPS IN ONE RUN: the second's folders and its home are its own
    { const n = night({ edges: 'yes', plan: ['11,12', '91,92|90'], at: 'monday' }), was = night({ plan: ['11,12', '91,92|90'] }); okay(n, 'two maps'); asOff(n, was, 'two maps'); assert.equal(n.calls.filter((c) => /^python .*eave_carry/.test(c)).length, 2); assert.ok(n.calls.some((c) => c.includes('--walk edge-2/raw-91 m2-91 edge-2/mend-91 --walk edge-2/raw-92 m2-92 edge-2/mend-92 --graph edge-2/graph-stiff --graph edge-2/graph-loose --jobs 4'))); assert.deepEqual([walks(n, '12').edgesWalk, walks(n, '92').edgesWalk], ['11', '91']); assert.deepEqual([ids(home(n)), ids(JSON.parse(n.bucket['roof-edges/mapB.json'])), ids(JSON.parse(n.bucket['plants/mapB-record.json']).roofEdges)], [['11:0', '12:0'], ['91:0', '92:0'], ['91:0', '92:0']]); }
    // TEN WALKS, AND AN ELEVENTH PUTS ONE OUT: its line stays, and says since when; the night after, still
    { const ten = [20, 19, 18, 17, 16, 15, 14, 13, 12, 11], s = mkdtempSync(join(ONCE, 's-')), a = night({ edges: 'yes', store: s, plan: [ten.join(',')], at: 'monday' }); okay(a, 'ten'); assert.equal(ids(home(a)).length, 10);
      const b = night({ edges: 'yes', store: s, plan: [`21,${ten.slice(0, 9).join(',')}|11`], at: 'tuesday' }); okay(b, 'eleven'); const want = [...[21, ...ten.slice(0, 9)].map((w) => `${w}:0`), '11:0 of monday']; for (const d of [home(b), rec(b).roofEdges, JSON.parse(b.bucket['twins/21/roof-edges.json'])]) assert.deepEqual(ids(d), want);
      assert.equal(Object.keys(b.bucket).filter((k) => /^roof-edges\/backup\/mapA-\d+\.json$/.test(k)).length, 1, 'the one before is kept'); const c = night({ edges: 'yes', store: s, plan: [`21,${ten.slice(0, 9).join(',')}|11`], at: 'wednesday' }); assert.deepEqual(ids(home(c)), want);
      // the home cannot be READ: it is not written over, or that line would be gone; tonight's are shown
      const d = night({ edges: 'yes', store: s, plan: [`21,${ten.slice(0, 9).join(',')}|11`], at: 'thursday', noread: 'roof-edges/' }); okay(d, 'not read'); assert.equal(d.bucket['roof-edges/mapA.json'], c.bucket['roof-edges/mapA.json']); assert.deepEqual(ids(rec(d).roofEdges), want.slice(0, 10)); assert.ok(rec(d).solved && rec(d).structures); }
    console.log(`roof-edges: the update, made up: off, ${off.calls.length} calls and none of the edges'; on, failing, out of time, no room, a copy that fails, no lidar, not laid, two maps, an eleventh walk: every other call and all else of the map as with it off: ok`);
  }
} finally { rmSync(ONCE, { recursive: true, force: true }); }
