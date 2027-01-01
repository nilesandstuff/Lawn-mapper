/**
 * A MADE-UP WALK THROUGH THE BUILT PAGE, TIMED (core session, 2026-12-30; docs/SCAN-PLAN.md 214). The page's speed was
 * only ever known from the owner's own walks: a change to its frame work was a guess until the next one. This stands in
 * for the app (window.LawnARNative: frames thirty a second, depth pictures five a second, a camera picture every 0.7 s,
 * as Bridge.kt and Snapshots.kt give them), walks for a while and ends the walk, with the browser slowed down. It says
 * what the page's own stopwatch said (lib/perf.js), how many camera frames it missed, what it asked of the app, and
 * that every kept picture has all its grids.
 *
 *   node scan/tools/page-walk.mjs [--seconds 20] [--slow 4] [--hurry 1] [--yard no]      (needs scan/build, made by scan/tools/prepare.mjs)
 *
 * A LONG WALK (2026-12-31; does a frame cost more as a walk goes on?): --seconds 900 --hurry 5 is 15 minutes of walk in
 * three. Every clock the page has runs five times as fast, the camera with it, so the page has a fifth of the time for
 * each frame: the same as a phone five times slower (and --slow on top of that). Every time it prints is by those clocks: a match of 4 s
 * in its worker is said as 20. Over 60 s it walks away from where it
 * began and back, farther each time, over new ground at 2 ft a second, and prints the page's parts by the minute.
 * --yard yes gives it a map with one corner, marked at the start, and an earlier walk of real size to be matched to
 * (made up: a long wall and the ground before it), so that the match and its answers run as on a real walk.
 *
 * WHAT IT CANNOT SAY: the app's own time in making a grid (the stand-in's strings are made beforehand; the calls and
 * their size are counted), a phone's graphics, and what a real yard's lidar costs to draw (there is none here).
 * So: one build of the page against another, never a phone's milliseconds.
 */
import http from 'node:http';
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import { join, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i < 0 ? d : process.argv[i + 1]; };
const B = arg('build', join(dirname(fileURLToPath(import.meta.url)), '..', 'build')), SECONDS = +arg('seconds', 20), SLOW = +arg('slow', 4), HURRY = +arg('hurry', 1), YARD = arg('yard', 'no') === 'yes';
const T = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.svg': 'image/svg+xml' };

/* every clock the page has, `hurry` times as fast (the page's own thread only: a worker's stays true) */
function hurryUp(hurry) {
  window.__now = Date.now.bind(Date);
  if (!(hurry > 1)) return;
  const D0 = Date.now(), now = Date.now.bind(Date), pn = performance.now.bind(performance), P0 = pn(), st = window.setTimeout.bind(window), si = window.setInterval.bind(window);
  Date.now = () => Math.round(D0 + (now() - D0) * hurry);
  performance.now = () => P0 + (pn() - P0) * hurry;
  window.setTimeout = (f, ms = 0, ...a) => st(f, ms / hurry, ...a); window.setInterval = (f, ms = 0, ...a) => si(f, ms / hurry, ...a);
}
/* the app, inside the page */
function fakeApp({ hurry, long, yard }) {
  const calls = (window.__calls = {}), parts = (window.__parts = []);
  const count = (n, s = '') => { const c = (calls[n] ||= { n: 0, kb: 0 }); c.n++; c.kb += s.length / 1000; return s; };
  const r3 = (x) => Math.round(x * 1000) / 1000;
  // one yard for every picture: ground 1.5 m under the camera, a wall 6 m ahead, holes and unsure cells here and there
  const grid = (nx, ny, kind, min) => {
    const p = [], d = [], c = [], l = [], lc = [];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const u = 2 * (i + 0.5) / nx - 1, v = 1 - 2 * (j + 0.5) / ny, vy = v / 1.07;
      const z = vy < -0.25 ? 1.5 / -vy : 6, X = Math.floor(((i + 0.5) / nx) * 90), Y = Math.floor(((j + 0.5) / ny) * 160);
      const hole = kind === 'raw' && (X * 7 + Y * 13) % 10 < 5, cf = kind === 'raw' ? (X * 31 + Y * 17) % 256 : 255;
      d.push(hole ? 0 : r3(z)); c.push(cf); l.push(v > 0.4 ? 1 : vy < -0.25 ? 6 : 2); lc.push(220);
      if (hole || cf < min) p.push(null, null, null); else p.push(r3((u / 1.9) * z), r3(vy * z), r3(-z));
    }
    // (the app gives the points in the walk's own frame: on a long walk they move along with the phone, below)
    const yz = []; for (let i = 0; i < p.length; i += 3) yz.push(p[i] == null ? null : `,${p[i + 1]},${p[i + 2]}`);
    return { x: p.filter((_, i) => i % 3 === 0), yz, all: `{"kind":"${kind}","nx":${nx},"ny":${ny},"w":160,"h":90,"t":@T@,"holes":0,"p":${long ? '[@P@]' : JSON.stringify(p)},"d":[${d}],"c":[${c}],"l":[${l}],"lc":[${lc}],"sw":256,"sh":455,"sscreen":true}` };
  };
  const placed = (g) => { let s = ''; for (let i = 0; i < g.x.length; i++) s += (i ? ',' : '') + (g.yz[i] == null ? 'null,null,null' : r3(g.x[i] + depthP[0]) + g.yz[i]); return g.all.replace('@P@', s); };
  const made = new Map(), occ = `90,160,@T@,${btoa(String.fromCharCode(...new Uint8Array(90 * 160).fill(40)))}`;
  const cv = document.createElement('canvas'); cv.width = 480; cv.height = 853; const jpeg = () => cv.toDataURL('image/jpeg', 0.8).split(',')[1];
  const rgba = btoa(String.fromCharCode(...new Uint8Array(60 * 107 * 4).map((_, i) => (i % 4 === 1 ? 140 : 90))));
  const view = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], proj = [1.9, 0, 0, 0, 0, 1.07, 0, 0, 0, 0, -1.002, -1, 0, 0, -0.2, 0];
  let t0 = 0, depthT = 0, picT = 0, run = false, jp = null, picP = [0, 0, 0], depthP = [0, 0, 0];
  // to and fro before the wall, 0.9 m a second at the most: the yard stays in view. A long walk: 0.6 m a second out and back, 15 m farther each time
  let way = 0, to = 15, x = 0, was = 0;
  const at = (t) => {
    if (!long) return [Math.sin(t / 1100), 0, 0];
    x += (way ? -1 : 1) * 0.0006 * (t - was); was = t;
    if (!way && x > to) way = 1; else if (way && x < 0) { way = 0; to += 15; }
    return [x, 0, 0];
  };
  window.__miss = { camera: 0, handed: 0 };
  const answer = {
    info: () => JSON.stringify({ app: 'stand-in', code: 0, bridge: 15, geoKey: false, arcore: 'SUPPORTED_INSTALLED', device: 'none', android: 36 }),
    start: () => { jp ||= jpeg(); run = true; t0 = performance.now(); setTimeout(() => window.LawnARNative_onEvent({ type: 'started', depth: true, semantics: true, image: '640x480', camera: '0', modes: [] }), 50); return 'ok'; },
    stop: () => { if (run) { run = false; setTimeout(() => window.LawnARNative_onEvent({ type: 'end' }), 0); } return 'ok'; },
    setCross: () => {},
    depthGrid: (nx, ny, kind, min) => { const k = `${nx},${ny},${kind},${min}`; if (!made.has(k)) { const a = performance.now(); made.set(k, grid(nx, ny, kind, min)); window.__made = (window.__made || 0) + performance.now() - a; } return count(`depthGrid ${nx}x${ny} ${kind}`, (long ? placed(made.get(k)) : made.get(k).all).replace('@T@', depthT)); },
    occGrid: () => count('occGrid', occ.replace('@T@', depthT)),
    grab: () => count('grab', `{"w":480,"h":853,"t":${picT},"rw":60,"rh":107,"view":${JSON.stringify([...view.slice(0, 12), -picP[0], 0, 0, 1])},"proj":${JSON.stringify(proj)},"rgba":"${rgba}","jpeg":"${jp}"}`),
    // the parts of the walk, as the app would take them to send (bridge 8)
    part: (...a) => { parts.push(String(a[1] ?? a[0])); return 'ok'; },
    anchor: () => -1, dropAnchor: () => {}, restartDepth: () => -1, record: () => {}, pendingRecordings: () => '[]', localRecordings: () => '[]', keepRecordings: () => true, partsPending: () => {},
  };
  window.LawnARNative = new Proxy(answer, { get: (o, k) => (k in o ? o[k] : undefined) });
  // the camera's clock, in a thread of its own: a frame that comes while the page is still busy with one is missed
  const w = new Worker(URL.createObjectURL(new Blob([`setInterval(() => postMessage(Date.now()), ${1000 / 30 / hurry})`])));
  let doneAt = 0;
  w.onmessage = (e) => {
    if (!run || !window.LawnARNative_onFrame) return;
    window.__miss.camera++;
    if (e.data < doneAt) return;   // it came while the page was busy
    const t = Math.round(performance.now() - t0), p = at(t);
    if (t - depthT >= 200) { depthT = t; depthP = p; }
    if (t - picT >= 700) { picT = t; picP = p; }
    window.__miss.handed++;
    window.LawnARNative_onFrame({ t, tracking: 'normal', pose: { p, q: [0, 0, 0, 1] }, view: [...view.slice(0, 12), -p[0], 0, 0, 1], proj, depth: true, hit: { p: [p[0], -1.5, -3], type: 'DEPTH', d: 3.3 } });
    doneAt = window.__now();
  };
}

const srv = http.createServer((q, s) => {
  const u = new URL(q.url, 'http://x');
  if (YARD && q.method === 'GET') {
    const say = (o) => { s.setHeader('Content-Type', 'application/json'); s.end(JSON.stringify(o)); };
    if (u.pathname === '/api/maps/one') return say({ map: { id: 'made-up', lng: 0, lat: 0, at: 1, shapes: [] } });
    if (u.pathname === '/api/scan/marks') return say({ at: '2026', points: [{ id: 'a', name: 'R1', kind: 'ref', map: [0, 3] }] });
    if (u.pathname === '/api/scan/reference') { if (u.searchParams.get('meta')) return say({ at: 1, bytes: EARLIER.length, walk: '1' }); s.setHeader('X-Reference-Walk', '1'); return s.end(EARLIER); }
  }
  if (u.pathname.startsWith('/api/')) {
    const m = u.searchParams.get('part') || u.searchParams.get('name'); let n = 0; const got = [];
    q.on('data', (c) => { n += c.length; got.push(c); }); q.on('end', () => { if (q.method !== 'GET' && m) SENT.push([m, n]); if (m && /^keys-/.test(m)) KEYS.push(...JSON.parse(Buffer.concat(got).toString())); s.setHeader('Content-Type', 'application/json'); s.statusCode = q.method === 'GET' ? 404 : 200; s.end('{"ok":true}'); });
    return;
  }
  const f = join(B, u.pathname === '/' ? 'index.html' : u.pathname);
  if (!f.startsWith(B) || !existsSync(f)) { s.statusCode = 404; return s.end(); }
  s.setHeader('Content-Type', T[extname(f)] || 'application/octet-stream'); s.end(readFileSync(f));
});
const SENT = [], KEYS = [];
/* the earlier walk of the made-up yard: 60,000 standing and 29,000 ground points, as large as the second lot's */
const EARLIER = YARD ? await (async () => {
  const { encodeRef } = await import('../lib/walkref.js');
  let k = 7; const no = () => { k = (k * 16807) % 2147483647; return k / 2147483647; };
  const stand = new Float32Array(180000), ground = new Float32Array(87000);
  for (let i = 0; i < 60000; i++) { const o = i % 3 === 0; stand[3 * i] = no() * 100; stand[3 * i + 1] = o ? 20 + no() * 40 : 6 + no() * 0.1; stand[3 * i + 2] = 0.3 + no() * 3; }
  for (let i = 0; i < 29000; i++) { ground[3 * i] = no() * 100; ground[3 * i + 1] = no() * 6; ground[3 * i + 2] = no() * 0.05; }
  return Buffer.from(encodeRef({ stand, ground, at: Date.now(), P: { theta: 0, tx: 0, ty: 0 }, walks: 5 }));
})() : null;

const { chromium } = await import('playwright').catch(() => createRequire(import.meta.url)('playwright'));
await new Promise((ok) => srv.listen(0, ok));
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const faults = [];
try {
  const pg = await br.newPage({ viewport: { width: 412, height: 780 } });
  pg.on('pageerror', (e) => faults.push(e.message));
  await pg.addInitScript(hurryUp, HURRY); if (YARD) await pg.addInitScript(() => { try { localStorage.setItem('yard-ar-tap-mode', '1'); } catch { /* none */ } }); await pg.addInitScript(fakeApp, { hurry: HURRY, long: SECONDS > 60, yard: YARD });
  await pg.goto(`http://localhost:${srv.address().port}/${YARD ? '?map=made-up' : ''}`); await pg.waitForTimeout(1500);
  await pg.evaluate(() => { const b = [...document.querySelectorAll('#start button')].find((x) => /^Start AR/.test(x.textContent)); if (!b) throw new Error('no Start button'); b.click(); });
  await pg.waitForTimeout(1500);
  // its one corner, marked where the walk begins (twice: the first tap says it is far)
  if (YARD) for (let i = 0; i < 2; i++) { await pg.evaluate(() => document.querySelector('#mark').click()); await pg.waitForTimeout(100); }
  const cdp = await pg.context().newCDPSession(pg);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: SLOW });
  await pg.waitForTimeout((SECONDS * 1000) / HURRY);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  await pg.evaluate(() => window.LawnARNative.stop());
  // until nothing more is being sent (a long walk's parts take a while)
  for (let had = -1, i = 0; i < 90; i++) { await pg.waitForTimeout(2500); const n = SENT.length + await pg.evaluate(() => window.__parts.length); if (n === had) break; had = n; }
  const out = await pg.evaluate(() => ({ calls: window.__calls, miss: window.__miss, parts: window.__parts, copy: (() => { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); try { const v = JSON.parse(localStorage.getItem(k)); const w = Array.isArray(v) ? v.find((x) => x?.perf) : v?.perf ? v : null; if (w) return { ...w.perf, said: (w.errors || []).map((e) => e.what || e) }; } catch { /* another kind */ } } return null; })() }));
  const names = [...SENT.map(([n]) => n), ...out.parts].filter((n) => /key-/.test(n)), of = (e) => names.filter((n) => n.includes(e)).length;
  console.log(`camera frames ${out.miss.camera}, handed to the page ${out.miss.handed}: missed ${(100 * (1 - out.miss.handed / out.miss.camera)).toFixed(0)} in 100`);
  console.log('asked of the app:', Object.entries(out.calls).map(([k, c]) => `${k} x${c.n} ${Math.round(c.kb)} KB`).join('; '));
  console.log(`kept with the walk: pictures ${of('.jpg')}, .depth ${of('.depth')}, .rdepth ${of('.rdepth')}, .sdepth ${of('.sdepth')}, .sem ${of('.sem')}`);
  if (YARD) console.log('said by the page:', (out.copy?.said || []).join(' | ').slice(0, 1500));
  if (SECONDS > 60) { const { perfLines } = await import('../lib/perf.js'); for (const l of perfLines(out.copy)) if (/frames:|by minute|by the minute|where a frame|waits/.test(l)) console.log(l); }
  else console.log('the stopwatch:', JSON.stringify({ ...out.copy, said: undefined }));
  const n = of('.jpg');
  // each picture's key says how its depth was put into the picture's own frame (app.js keyFrame): sent before that is noted, a study reads it wrong
  const mute = KEYS.filter((k) => k.re == null).length, un = KEYS.filter((k) => k.re === 0).length;
  console.log(`keys ${KEYS.length}: ${mute} without the note of their depth's frame, ${KEYS.filter((k) => k.sre == null).length} without their smoothed depth's, ${un} whose depth's frame was not known`);
  if (KEYS.length < n - 1 || mute) faults.push(`${KEYS.length} keys for ${n} pictures, ${mute} without the note of their depth's frame`);
  if (n < 5) faults.push(`only ${n} pictures were kept`);
  for (const e of ['.depth', '.rdepth', '.sdepth', '.sem']) if (Math.abs(of(e) - n) > 1) faults.push(`${of(e)} ${e} for ${n} pictures`);
} finally { await br.close(); srv.close(); }
if (faults.length) { console.log('FAULTS:', faults.join(' | ')); process.exit(1); }
console.log('page walk: ok');
