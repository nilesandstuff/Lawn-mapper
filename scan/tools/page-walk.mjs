/**
 * A MADE-UP WALK THROUGH THE BUILT PAGE, TIMED (core session, 2026-12-30; docs/SCAN-PLAN.md 214). The page's speed was
 * only ever known from the owner's own walks: a change to its frame work was a guess until the next one. This stands in
 * for the app (window.LawnARNative: frames thirty a second, depth pictures five a second, a camera picture every 0.7 s,
 * as Bridge.kt and Snapshots.kt give them), walks for a while and ends the walk, with the browser slowed down. It says
 * what the page's own stopwatch said (lib/perf.js), how many camera frames it missed, what it asked of the app, and
 * that every kept picture has all its grids.
 *
 *   node scan/tools/page-walk.mjs [--seconds 20] [--slow 4]      (needs scan/build, made by scan/tools/prepare.mjs)
 *
 * WHAT IT CANNOT SAY: the app's own time in making a grid (the stand-in's strings are made beforehand; the calls and
 * their size are counted), a phone's graphics, and what a real yard's lidar costs to draw (there is no map here).
 * So: one build of the page against another, never a phone's milliseconds.
 */
import http from 'node:http';
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import { join, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i < 0 ? d : process.argv[i + 1]; };
const B = arg('build', join(dirname(fileURLToPath(import.meta.url)), '..', 'build')), SECONDS = +arg('seconds', 20), SLOW = +arg('slow', 4);
const T = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.svg': 'image/svg+xml' };

/* the app, inside the page */
function fakeApp() {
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
    return `{"kind":"${kind}","nx":${nx},"ny":${ny},"w":160,"h":90,"t":@T@,"holes":0,"p":${JSON.stringify(p)},"d":[${d}],"c":[${c}],"l":[${l}],"lc":[${lc}],"sw":256,"sh":455,"sscreen":true}`;
  };
  const made = new Map(), occ = `90,160,@T@,${btoa(String.fromCharCode(...new Uint8Array(90 * 160).fill(40)))}`;
  const cv = document.createElement('canvas'); cv.width = 480; cv.height = 853; const jpeg = () => cv.toDataURL('image/jpeg', 0.8).split(',')[1];
  const rgba = btoa(String.fromCharCode(...new Uint8Array(60 * 107 * 4).map((_, i) => (i % 4 === 1 ? 140 : 90))));
  const view = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], proj = [1.9, 0, 0, 0, 0, 1.07, 0, 0, 0, 0, -1.002, -1, 0, 0, -0.2, 0];
  let t0 = 0, depthT = 0, picT = 0, run = false, jp = null, picP = [0, 0, 0];
  const at = (t) => [Math.sin(t / 1100), 0, 0];   // to and fro before the wall, 0.9 m a second at the most: the yard stays in view
  window.__miss = { camera: 0, handed: 0 };
  const answer = {
    info: () => JSON.stringify({ app: 'stand-in', code: 0, bridge: 15, geoKey: false, arcore: 'SUPPORTED_INSTALLED', device: 'none', android: 36 }),
    start: () => { jp ||= jpeg(); run = true; t0 = performance.now(); setTimeout(() => window.LawnARNative_onEvent({ type: 'started', depth: true, semantics: true, image: '640x480', camera: '0', modes: [] }), 50); return 'ok'; },
    stop: () => { if (run) { run = false; setTimeout(() => window.LawnARNative_onEvent({ type: 'end' }), 0); } return 'ok'; },
    setCross: () => {},
    depthGrid: (nx, ny, kind, min) => { const k = `${nx},${ny},${kind},${min}`; if (!made.has(k)) { const a = performance.now(); made.set(k, grid(nx, ny, kind, min)); window.__made = (window.__made || 0) + performance.now() - a; } return count(`depthGrid ${nx}x${ny} ${kind}`, made.get(k).replace('@T@', depthT)); },
    occGrid: () => count('occGrid', occ.replace('@T@', depthT)),
    grab: () => count('grab', `{"w":480,"h":853,"t":${picT},"rw":60,"rh":107,"view":${JSON.stringify([...view.slice(0, 12), -picP[0], 0, 0, 1])},"proj":${JSON.stringify(proj)},"rgba":"${rgba}","jpeg":"${jp}"}`),
    // the parts of the walk, as the app would take them to send (bridge 8)
    part: (...a) => { parts.push(String(a[1] ?? a[0])); return 'ok'; },
    anchor: () => -1, dropAnchor: () => {}, restartDepth: () => -1, record: () => {}, pendingRecordings: () => '[]', localRecordings: () => '[]', keepRecordings: () => true, partsPending: () => {},
  };
  window.LawnARNative = new Proxy(answer, { get: (o, k) => (k in o ? o[k] : undefined) });
  // the camera's clock, in a thread of its own: a frame that comes while the page is still busy with one is missed
  const w = new Worker(URL.createObjectURL(new Blob(['setInterval(() => postMessage(Date.now()), 1000 / 30)'])));
  let doneAt = 0;
  w.onmessage = (e) => {
    if (!run || !window.LawnARNative_onFrame) return;
    window.__miss.camera++;
    if (e.data < doneAt) return;   // it came while the page was busy
    const t = Math.round(performance.now() - t0), p = at(t);
    if (t - depthT >= 200) depthT = t;
    if (t - picT >= 700) { picT = t; picP = p; }
    window.__miss.handed++;
    window.LawnARNative_onFrame({ t, tracking: 'normal', pose: { p, q: [0, 0, 0, 1] }, view: [...view.slice(0, 12), -p[0], 0, 0, 1], proj, depth: true, hit: { p: [p[0], -1.5, -3], type: 'DEPTH', d: 3.3 } });
    doneAt = Date.now();
  };
}

const srv = http.createServer((q, s) => {
  const u = new URL(q.url, 'http://x');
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

const { chromium } = await import('playwright').catch(() => createRequire(import.meta.url)('playwright'));
await new Promise((ok) => srv.listen(0, ok));
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const faults = [];
try {
  const pg = await br.newPage({ viewport: { width: 412, height: 780 } });
  pg.on('pageerror', (e) => faults.push(e.message));
  await pg.addInitScript(fakeApp);
  await pg.goto(`http://localhost:${srv.address().port}/`); await pg.waitForTimeout(1500);
  await pg.evaluate(() => { const b = [...document.querySelectorAll('#start button')].find((x) => /^Start AR/.test(x.textContent)); if (!b) throw new Error('no Start button'); b.click(); });
  await pg.waitForTimeout(1500);
  const cdp = await pg.context().newCDPSession(pg);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: SLOW });
  await pg.waitForTimeout(SECONDS * 1000);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  await pg.evaluate(() => window.LawnARNative.stop()); await pg.waitForTimeout(2500);
  const out = await pg.evaluate(() => ({ calls: window.__calls, miss: window.__miss, parts: window.__parts, copy: (() => { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); try { const v = JSON.parse(localStorage.getItem(k)); const w = Array.isArray(v) ? v.find((x) => x?.perf) : v?.perf ? v : null; if (w) return w.perf; } catch { /* another kind */ } } return null; })() }));
  const names = [...SENT.map(([n]) => n), ...out.parts].filter((n) => /key-/.test(n)), of = (e) => names.filter((n) => n.includes(e)).length;
  console.log(`camera frames ${out.miss.camera}, handed to the page ${out.miss.handed}: missed ${(100 * (1 - out.miss.handed / out.miss.camera)).toFixed(0)} in 100`);
  console.log('asked of the app:', Object.entries(out.calls).map(([k, c]) => `${k} x${c.n} ${Math.round(c.kb)} KB`).join('; '));
  console.log(`kept with the walk: pictures ${of('.jpg')}, .depth ${of('.depth')}, .rdepth ${of('.rdepth')}, .sdepth ${of('.sdepth')}, .sem ${of('.sem')}`);
  console.log('the stopwatch:', JSON.stringify(out.copy));
  const n = of('.jpg');
  // each picture's key says how its depth was put into the picture's own frame (app.js keyFrame): sent before that is noted, a study reads it wrong
  const mute = KEYS.filter((k) => k.re == null).length, un = KEYS.filter((k) => k.re === 0).length;
  console.log(`keys ${KEYS.length}: ${mute} without the note of their depth's frame, ${un} whose depth's frame was not known`);
  if (KEYS.length < n - 1 || mute) faults.push(`${KEYS.length} keys for ${n} pictures, ${mute} without the note of their depth's frame`);
  if (n < 5) faults.push(`only ${n} pictures were kept`);
  for (const e of ['.depth', '.rdepth', '.sdepth', '.sem']) if (Math.abs(of(e) - n) > 1) faults.push(`${of(e)} ${e} for ${n} pictures`);
} finally { await br.close(); srv.close(); }
if (faults.length) { console.log('FAULTS:', faults.join(' | ')); process.exit(1); }
console.log('page walk: ok');
