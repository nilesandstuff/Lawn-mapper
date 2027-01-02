/**
 * THE WALLS' PAGE IN A BROWSER AT A PHONE'S SIZE, on a made-up yard (core session, 2027-01-02; docs/TWIN-TUNING.md 6.127 (10)). By hand, not in the deploy: it needs playwright and its chromium, and three.js from the net or from a folder.
 *
 *   node scan/tools/walls-page-check.mjs [--three <folder with three.module.js and OrbitControls.js>] [--pictures <folder>]
 *
 * The bench's own way in makes the two files (wall-showing.mjs), the site's own route serves them and keeps what is said (scan/src/eyes.js), the store alone is stood in for. madeUp() is the unit test's too (scan/test/walls-page.test.js).
 */
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { asFile, drawnFaces, findFaces } from '../public/wall-faces.js';
import { eyes } from '../src/eyes.js';
import { make } from './wall-showing.mjs';
import { write, yard } from './wall-faces-yard.mjs';

/** A made-up map m6 with its kept faces, and what step 1 would have kept of them: of face 0 nothing could be judged, of face 1 the second half, of face 2 its first foot and its fifth (so that the three between are in doubt), of the rest all. rise: how much its ground rises to the east. The map's coloured squares and the lidar's outline lie under it as in a real file, its grid about its middle (bare: both empty). -> the folder's files */
export function madeUp(d, seed = 5001, level = .54, { rise = .05, bare = false } = {}) {
  const T = yard(seed).T, mid = [1234.5, -678.25]; for (let i = 0; i < T.hdr.n; i++) { const c = { 1: [88, 104, 62], 8: [196, 178, 150], 2: [52, 84, 40] }[T.col[i * 4 + 3]] || [120, 110, 100], k = .8 + .4 * ((i * 7919) % 97) / 97; for (let j = 0; j < 3; j++) T.col[i * 4 + j] = Math.min(255, c[j] * k); T.pos[i * 3 + 2] += Math.round(T.pos[i * 3] * rise); }
  const K = drawnFaces(findFaces(T), level), F = JSON.parse(asFile(K, level)).faces, feet = F.map((f) => [...f.plate].map((v, j) => (v === '1' ? j : -1)).filter((j) => j >= 0)), all = feet.flat().length;
  const P = (i, j) => { const f = F[i], u = f.from + (j + .5) * 12; return [0, 1].map((k) => +((f.p[k] + f.t[k] * u) * .0254 + mid[k]).toFixed(2)); }, no = [feet[0], feet[1].slice(feet[1].length >> 1), [feet[2][0], feet[2][4]]];
  const G = T.hdr.grid, under = [new Uint8Array(G.w * G.h).fill(1), new Uint8Array(G.w * G.h)], lay = (f, lo, hi, g, v) => { for (let u = f.a; u <= f.b; u += 6) for (let s = lo; s <= hi; s += 6) under[g][(Math.floor((f.p[1] + f.t[1] * u - f.t[0] * s) / 12) - G.j0) * G.w + Math.floor((f.p[0] + f.t[0] * u + f.t[1] * s) / 12) - G.i0] = v; }; lay(F[1], 18, 150, 0, 5); lay(F[1], -150, -18, 0, 11); for (const f of F) lay(f, -12, 12, 0, 8); lay(F[1], -120, 12, 1, 1);      // turf, by a wall paving and a pool, built at the walls' feet, and a building of the lidar's
  const grid = { ...G, i0: G.i0 + Math.round(mid[0] / G.cellM), j0: G.j0 + Math.round(mid[1] / G.cellM) };
  const where = no.map((J, i) => ({ what: 'not judged', face: i, ft: J.length, of: feet[i].length, sort: 'x', from: P(i, J[0]), to: P(i, J.at(-1)) })), un = no.flat().length;
  mkdirSync(join(d, 'kept/faces'), { recursive: true }); const at = { cloud: join(d, 'm6.bin'), judged: join(d, 'judged.json'), kept: join(d, 'kept'), out: join(d, 'out') };
  writeFileSync(at.cloud, write(T, { middle: mid, grid, planes: [], at: '2027-01-02T00:00:00Z' }, bare ? null : under)); writeFileSync(join(d, 'kept/faces/m6-faces.json'), asFile(K, level)); writeFileSync(join(d, 'kept/faces/told.json'), JSON.stringify({ maps: { m6: { level, faces: F.length, feet: all, alone: 0 } } }));
  const J = { word: 'x', maps: { m6: { level, faces: F.length, drawn: all, seen: all - un, off: [1.8, 3.3, 10], every: [all - un, 1.9, 4.2, 10], share: { words: .02, bench: .034 }, where } } }; writeFileSync(at.judged, JSON.stringify(J).replace('"word"', '"bad":NaN,"word"')); return { ...at, T, F, J, all, un, feet, under };
}
/** The store, stood in for */
export const store = (files = {}) => { const m = new Map(Object.entries(files).map(([k, b], i) => [k, { bytes: Buffer.from(b), etag: `f${i}` }])); let n = 0; return { m, get: async (k) => { const o = m.get(k); return o ? { ...o, body: new Response(o.bytes).body, size: o.bytes.length } : null; }, put: async (k, v) => { const o = { bytes: Buffer.from(typeof v === 'string' ? v : new Uint8Array(v)), etag: `e${++n}` }; m.set(k, o); return o; } }; };

async function main(a) {
  const opt = (n) => (a.includes(n) ? a[a.indexOf(n) + 1] : null), three = opt('--three'), pics = opt('--pictures'), d = mkdtempSync(join(tmpdir(), 'walls-')), pub = fileURLToPath(new URL('../public/', import.meta.url));
  const Y = madeUp(d); make(Y.kept, Y.judged, 'm6', Y.cloud, Y.out, { id: 'm6a', lot: 'second', run: 'x1' }); const R2 = store({ 'eyes/second/walls.json': readFileSync(join(Y.out, 'walls.json')), 'eyes/second/walls-m6a.bin': readFileSync(join(Y.out, 'walls-m6a.bin')) });
  const srv = http.createServer(async (q, s) => {
    const u = new URL(q.url, 'http://localhost'); if (u.pathname.startsWith('/api/')) { const b = []; for await (const c of q) b.push(c); const r = await eyes(new Request(u, { method: q.method, headers: q.headers, ...(b.length ? { body: Buffer.concat(b) } : {}) }), { TWIN: R2 }, u, { isAdmin: async () => true }); s.writeHead(r.status, Object.fromEntries(r.headers)); return s.end(Buffer.from(await r.arrayBuffer())); }
    if (u.pathname === '/favicon.ico') { s.statusCode = 204; return s.end(); } const f = join(pub, u.pathname); if (!f.startsWith(pub) || !existsSync(f)) { s.statusCode = 404; return s.end(); } s.setHeader('Content-Type', f.endsWith('.html') ? 'text/html' : 'text/javascript'); s.end(readFileSync(f));
  }); await new Promise((ok) => srv.listen(0, ok));
  const { chromium } = createRequire(import.meta.url)('playwright'), br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  try {
    const ctx = await br.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true }), p = await ctx.newPage(), bad = []; p.on('pageerror', (e) => bad.push(e.message)); p.on('console', (m) => { if (m.type() === 'error' && !/status of 404/.test(m.text())) bad.push(m.text()); }); p.on('response', (r) => { if (r.status() > 399 && !/file=walls(-said)?\.json/.test(r.url())) bad.push(`${r.status()} ${new URL(r.url()).pathname}`); });      // (nothing said yet is a 404 of its own)
    if (three) await p.route('https://cdn.jsdelivr.net/**', (r) => r.fulfill({ contentType: 'text/javascript', headers: { 'Access-Control-Allow-Origin': '*' }, body: readFileSync(join(three, r.request().url().split('/').pop())) }));
    const shot = async (n) => { await p.waitForTimeout(900); if (pics) { mkdirSync(pics, { recursive: true }); await p.screenshot({ path: join(pics, `${n}.png`) }); } return p.locator('#stage canvas').screenshot(); }, text = (s) => p.locator(s).textContent(), kept = () => JSON.parse(R2.m.get('eyes/second/walls-said.json')?.bytes || '{"answers":[]}').answers;
    await p.goto(`http://localhost:${srv.address().port}/walls.html?lot=second`); await p.waitForFunction(() => /You see the walls/.test(document.querySelector('#flip').textContent), null, { timeout: 60000 }).catch(async () => { throw new Error(`the page stands at "${await text('#status')}", "${await text('#flip')}": ${bad.join(' | ')}`); });
    const on = await shot('1-walls'); const low = await p.evaluate(() => [document.querySelector('#foot').getBoundingClientRect().bottom, document.documentElement.scrollWidth]); assert.ok(low[0] <= 844 && low[1] <= 390, `all of it is on the phone at once: ${low}`);
    assert.match(await text('#what'), /half stand within 2 in of its walls, 8 of 10 ft within about 5 in; 4 ft in 100 had no wall/);
    // the map's coloured squares and the lidar's outline are in the file and not in the picture: a file without them gives the same one. And it would show: with the line that puts them out taken away it does not
    { const ready = () => p.waitForFunction(() => /You see the walls/.test(document.querySelector('#flip').textContent), null, { timeout: 60000 }), at = 'eyes/second/walls-m6a.bin', full = R2.m.get(at), e = mkdtempSync(join(tmpdir(), 'walls-')), js = readFileSync(join(pub, 'together-walls.js'), 'utf8'), line = 'Y.floor.visible = Y.lidar.visible = false;'; assert.ok(Y.under.every((u) => u.some((v) => v)) && js.includes(line));
      try { madeUp(e, 5001, .54, { bare: true }); R2.m.set(at, { ...full, bytes: readFileSync(join(e, 'm6.bin')) }); } finally { rmSync(e, { recursive: true, force: true }); } assert.ok(!R2.m.get(at).bytes.equals(full.bytes)); await p.reload(); await ready(); assert.ok((await shot('1-bare')).equals(on), 'something flat lies under the yard'); R2.m.set(at, full);
      await p.route('**/together-walls.js', (r) => r.fulfill({ contentType: 'text/javascript', body: js.replace(line, '') })); await p.reload(); await ready(); assert.ok(!(await shot('1-with-the-sheets')).equals(on), 'the squares would be seen'); await p.unroute('**/together-walls.js'); await p.reload(); await ready(); assert.ok((await shot('1-again')).equals(on)); }
    await p.tap('#flip'); const off = await shot('2-dots'); assert.ok(!on.equals(off)); await p.tap('#flip'); assert.ok((await shot('3-back')).equals(on), 'on again is the same picture');
    await p.tap('#next'); await shot('4-first'); assert.match(await text('#pick-say'), /^Wall 1 of \d+: \d+ ft, 0 of them checked/); for (let i = 0; i < 2; i++) await p.tap('#next'); await shot('5-third'); await p.tap('#flip'); await shot('6-third-dots'); await p.tap('#flip');
    // a tap on the stage picks the wall it is on: the middle of the picture, for the last flight ended before one
    const box = await p.locator('#stage canvas').boundingBox(); await p.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2); assert.match(await text('#pick-say'), /^Wall 3 of/); await p.tap('#none'); await shot('7-no-wall'); await p.tap('#said [data-say=mostly]'); await p.waitForFunction(() => document.querySelector('#kept').textContent === 'Saved.');
    await p.waitForTimeout(600); let A = kept(); assert.deepEqual(A.map((e) => [e.showing, e.wall, e.say]), [['m6a', 2, 'nowall'], ['m6a', undefined, 'mostly']]); assert.deepEqual(A[0].face.p, Y.F[2].p); assert.match(await text('#ask'), /1 said to be no wall/); await p.tap('#none'); await p.tap('#undo'); await p.waitForTimeout(1200); A = kept(); assert.equal(A.length, 4); assert.ok(A[2].undo === A[0].id && A[3].undo === A[1].id, 'nothing said is written over');
    await p.reload(); await p.waitForFunction(() => /You see the walls/.test(document.querySelector('#flip').textContent), null, { timeout: 60000 }).catch(async () => { throw new Error(`the page stands at "${await text('#status')}", "${await text('#flip')}": ${bad.join(' | ')}`); }); assert.equal(await p.locator('#said .on').count(), 0); assert.deepEqual(bad, [], 'the page threw');
    R2.m.delete('eyes/second/walls.json'); await p.reload(); await p.waitForFunction(() => /Nothing is waiting/.test(document.querySelector('#status').textContent)); console.log('the walls\' page in a browser: ok');
  } finally { await br.close(); srv.close(); rmSync(d, { recursive: true, force: true }); }
}
if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) await main(process.argv.slice(2)).catch((e) => { console.log(e.stack); process.exit(1); });
