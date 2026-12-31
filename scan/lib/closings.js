/**
 * WHY THE APP CLOSED BY ITSELF (core session, 2026-12-31; docs/SCAN-PLAN.md 218; the owner, 2026-12-30: "the replay of the 12-18 walk keeps crashing the
 * app when I attempt to play it"). The app (bridge 17, android Closings.kt) keeps why it, or its page, last ended and what it was doing then, and hands over
 * what was not told yet: { app, code, android, device, arcore, list: [entry] }. Here: the plain line of one, what may be kept of it, and whether the
 * next replay of that walk is run lighter. Pure, used by the page, the site (src/closings.js) and the log's print (tools/closings.mjs); tests in
 * scan/test/closings.test.js.
 */

const str = (v, n) => (typeof v === 'string' || typeof v === 'number' ? String(v) : '')
  .slice(0, n * 4).replace(/[\u0000-\u001f\u007f]+/g, ' ').replace(/[a-z]{2,10}:\/\/\S+/gi, '<link>').replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '<mail>')
  .replace(/(?<![\w.])-?\d{1,3}\.\d{4,}/g, '#').trim().slice(0, n);
const num = (v) => (Number.isFinite(v) ? Math.round(v) : null);
const list = (a, n, w) => (Array.isArray(a) ? a.slice(0, n).map((x) => str(x, w)) : []);
const walkId = (v) => (/^[0-9a-zA-Z_-]{1,40}$/.test(String(v ?? '')) ? String(v) : '');

/** One entry as it may be kept and printed: the names below and nothing else, each cut short, no links, no places. Null when it is none. Given what it made
 *  itself, it answers the same: the page cleans, the site cleans, the print cleans. */
export function cleanEntry(e) {
  if (!e || !/^[a-z]\d{10,15}-\d{1,8}$/.test(e.id || '') || !Number.isFinite(e.at) || !(e.at > 1.5e12 && e.at < 4e12)) return null;
  const o = { id: e.id, at: num(e.at), whose: e.whose === 'page' ? 'page' : 'app', reason: str(e.reason, 40), status: num(e.status), said: str(e.said, 160), importance: num(e.importance), pssMb: num(e.pssMb), rssMb: num(e.rssMb), noTrace: str(e.noTrace, 80) };
  const r = e.run, n = e.native, j = e.java;
  if (r && typeof r === 'object') o.run = { what: r.what === 'replay' ? 'replay' : 'walk', walk: walkId(r.walk), light: !!r.light, depth: r.depth !== false, labels: r.labels !== false, street: r.street !== false, grabW: num(r.grabW), file: str(r.file, 200), picture: str(r.picture, 60), arcore: str(r.arcore, 40), status: str(r.status, 20), fault: str(r.fault, 900),
    seconds: num(r.seconds ?? (r.at - r.from) / 1000), frames: num(r.frames), tracked: num(r.tracked), steps: (Array.isArray(r.steps) ? r.steps : []).slice(0, 60).map((s) => [str(s?.[0], 60), num(s?.[1])]),
    caught: (Array.isArray(r.caught) ? r.caught : Object.entries(r.caught || {})).slice(0, 12).map(([k, v]) => [str(k, 80), num(v)]), javaMb: num(r.javaMb), javaMostMb: num(r.javaMostMb), nativeMb: num(r.nativeMb), heldMb: num(r.heldMb), freeMb: num(r.freeMb), low: !!r.low };
  if (n && typeof n === 'object') o.native = { signal: str(n.signal, 60), abort: str(n.abort, 400), cause: str(n.cause, 200), thread: str(n.thread, 40), upS: num(n.upS), frames: list(n.frames, 16, 240) };
  if (j && typeof j === 'object') o.java = { thread: str(j.thread, 40), stack: list(j.stack, 40, 240) };
  if (Array.isArray(e.main)) o.main = list(e.main, 34, 170);
  return o;
}

/** What the app handed over, cleaned; null when there is nothing in it. */
export function cleanClosings(c) {
  const entries = (Array.isArray(c?.list) ? c.list : []).slice(0, 24).map(cleanEntry).filter(Boolean).sort((x, y) => y.at - x.at);   // the newest first: the page says that one
  return entries.length ? { app: str(c.app, 20), code: num(c.code), android: num(c.android), device: str(c.device, 60), arcore: str(c.arcore, 40), list: entries } : null;
}

const WHY = {
  'native crash': 'it crashed inside', 'java crash': 'a fault in the app\'s own code', freeze: 'it stopped answering and the phone closed it', 'low memory': 'the phone ran out of memory', signal: 'the phone ended it', 'did not start': 'it could not start',
  'used too much': 'the phone closed it for using too much', 'something it needed closed': 'something it was using closed first', 'ended itself': 'it ended itself', 'page crash': 'the page crashed', 'page taken back': 'the phone took the page\'s memory back',
};
/** The library a crash was in, by what it is to a person. */
export function where(n) {
  const top = (n?.frames || []).find((f) => !/^(com\.google\.android\.\S+ )?(libc|libbase|liblog|libart|libutils)\.so\b/.test(f)) || n?.frames?.[0] || '';
  if (/com\.google\.ar\.core|arcore/i.test(top)) return 'Google\'s AR software';
  if (/codec|stagefright|media|gralloc|c2/i.test(top)) return 'the phone\'s video player';
  if (/GLES|adreno|mali|vulkan|EGL|hwui/i.test(top)) return 'the phone\'s graphics';
  if (/webview|chrome|monochrome/i.test(top)) return 'the page\'s browser';
  return top ? `the phone's own software (${top.split(' ').find((w) => /\.so$/.test(w)) || top.split(' ')[0]})` : 'some native code';
}
/** What it was at when the last word of it was written. */
export const lastStep = (r) => r?.steps?.length ? r.steps[r.steps.length - 1][0] : '';

/** The line on the start page. when: how the page says a time. */
export function closingLine(e, when = (ms) => new Date(ms).toLocaleString()) {
  const r = e.run, page = e.whose === 'page';
  const at = r ? ` while ${r.what === 'replay' ? `replaying${r.walk && +r.walk > 1e12 ? ` the walk of ${when(+r.walk)}` : ' a walk'}` : 'a walk was under way'}, ${r.seconds > 0 ? `about ${r.seconds < 120 ? `${r.seconds} s` : `${Math.round(r.seconds / 60)} min`} in` : 'at its start'}` : '';
  const why = e.reason === 'native crash' ? `${WHY[e.reason]} ${where(e.native)}` : WHY[e.reason] || 'the phone did not say why';
  return `${page ? 'The app\'s page stopped' : 'The app closed'} by itself${at} (${when(e.at)}): ${why}.`;
}

/* A LIGHTER REPLAY, AFTER ONE THAT CLOSED THE APP. The crashes reported inside ARCore's playback come under load, and most often with its scene labels on
   (SCAN-PLAN 218). So once a replay of a walk has closed the app, the next replay of THAT walk runs without ARCore's own labels and without Street View's
   place; everything the replays are for (depth, pictures, points, planes, the ground under the feet, the path) is asked for as before. It says so on the page and in what is kept
   (WITHOUT). A replay that closed for the app's own fault, or whose page went, or that
   Android ended while the app was left behind another (importance 300 and up), is not of that kind and changes nothing. */
export const WITHOUT = ['semantics', 'geospatial'];
const OF_LOAD = new Set(['native crash', 'freeze', 'low memory', 'signal', 'used too much']);
/** memo: { walks: { id: n }, ids: [] } or null, kept on the phone. -> the same with these entries counted, each once. */
export function noteDied(memo, entries) {
  const walks = { ...(memo?.walks || {}) }, ids = [...(memo?.ids || [])];
  for (const e of entries) {
    if (ids.includes(e.id)) continue;
    ids.push(e.id);
    if (e.whose === 'app' && e.run?.what === 'replay' && e.run.walk && OF_LOAD.has(e.reason) && !(e.importance >= 300)) walks[e.run.walk] = (walks[e.run.walk] || 0) + 1;
  }
  return { walks, ids: ids.slice(-64) };
}
/** Is the next replay of this walk to be the lighter one? */
export const isLight = (memo, walk) => (memo?.walks?.[String(walk)] || 0) > 0;
/** A replay that reached its end with everything on: nothing is held against that walk any more. */
export function noteEnded(memo, walk, light) {
  if (light || !memo?.walks?.[String(walk)]) return memo;
  const walks = { ...memo.walks }; delete walks[String(walk)];
  return { ...memo, walks };
}
/** Beside it in the list. */
export const lightLine = (memo, walk) => {
  const n = memo?.walks?.[String(walk)] || 0;
  return n ? `Its replay closed the app ${n === 1 ? 'once' : `${n} times`}, so it runs lighter now: without Google's own names for what is in view and without Street View's place. Depth, pictures and points are kept as before.${n > 1 ? ' If it closes again, leave it: the reports are on the site.' : ''}` : '';
};

/** For the workflow's log (public): reasons, steps, seconds, memory, library and function names. */
export function printed(k) {
  const e = k.entry, r = e.run, out = [`${new Date(e.at).toISOString().slice(0, 19)}Z ${e.whose} ${e.reason}${e.status ? ` (${e.status})` : ''} | app ${k.app}, Android ${k.android}, ARCore ${r?.arcore || k.arcore} | importance ${e.importance}, held ${e.pssMb} MB${e.rssMb ? ` (${e.rssMb} resident)` : ''}${e.said ? ` | ${e.said}` : ''}`];
  if (r) {
    out.push(`  ${r.what}${r.walk ? ` ${r.walk}` : ''}${r.light ? ' LIGHT' : ''}: last written ${r.seconds} s in, ${r.frames} frames, ${r.tracked} tracked${r.status ? `, playback ${r.status}` : ''}; depth ${r.depth ? 'on' : 'off'}, labels ${r.labels ? 'on' : 'off'}, Street View ${r.street ? 'on' : 'off'}; java ${r.javaMb} of ${r.javaMostMb} MB, native ${r.nativeMb}, resident ${r.heldMb}, free on the phone ${r.freeMb}${r.low ? ' LOW' : ''}`);
    if (r.file) out.push(`  file: ${r.file}${r.picture ? `; picture ${r.picture}` : ''}`);
    out.push(`  steps (ms): ${r.steps.map(([s, ms]) => `${s} ${ms}`).join('; ')}`);
    if (r.caught.length) out.push(`  caught and gone on after: ${r.caught.map(([s, n]) => `${s} x${n}`).join('; ')}${r.fault ? ` | ${r.fault}` : ''}`);
  }
  if (e.native) out.push(`  ${e.native.signal} in thread ${e.native.thread}, ${e.native.upS} s after the app began${e.native.cause ? `; ${e.native.cause}` : ''}${e.native.abort ? `; it said: ${e.native.abort}` : ''}`, ...e.native.frames.map((f, i) => `    #${i} ${f}`));
  if (e.noTrace) out.push(`  no trace: ${e.noTrace}`);
  if (e.java) out.push(`  in thread ${e.java.thread}`, ...e.java.stack.map((f) => `    ${f}`));
  if (e.main?.length) out.push('  what its main thread was at:', ...e.main.map((f) => `    ${f}`));
  return out;
}
