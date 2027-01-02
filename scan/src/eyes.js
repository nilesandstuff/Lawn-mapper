/**
 * WHAT IS PUT BEFORE THE OWNER'S EYES (core session, 2026-12-31; docs/SCAN-PLAN.md, the last section). The owner: "In
 * general, use my eyes more." Two things, a lot at a time, private in the scan Worker's own bucket (env.TWIN), under
 * eyes/<lot>/ and beside no walk, so that no walk's deletion touches it and no link holds a walk's id:
 *
 *   trial.json, trial-<id>-a.bin, trial-<id>-b.bin   two maps to switch between (together.html?lot=<lot>&trial=1)
 *   looks.json                                       what the owner said of them
 *   questions.json                                   places asked about on the photos (ask.html)
 *   answers.json                                     what the owner answered
 *   eaves.json, eaves-said.json                      the same two for lines along a roof's edge (the same page; files of their own, so that
 *                                                    neither batch takes the place of the other)
 *   lines.json, lines-said.json                      and for lines the map shows today (docs/TWIN-TUNING.md 6.121)
 *   pines.json, pines-said.json                      and for crowns: which are evergreens (6.125)
 *   walls.json, walls-<id>.bin, walls-said.json      one map with its walls drawn as faces (walls.html?lot=second; 6.127 (10)), and what was said of it; named in no list of what waits
 *
 *   GET /api/scan/eyes                    what waits, a lot at a time (the start page); a trial too small to see is not told
 *   GET /api/scan/eyes?lot=&file=         one file
 *   PUT /api/scan/eyes?lot=&file=         looks.json, answers.json, eaves-said.json, lines-said.json, pines-said.json or walls-said.json alone; the rest is the bench's (scan/tools/eyes-r2.mjs)
 *
 * NOTHING THE OWNER SAID IS EVER LOST. The server itself holds to it, whatever a page thinks: X-If-Version is wanted (the
 * X-Version its reading gave, or "none"; 412 when it changed since), a file that lacks or alters any entry of the kept
 * one is refused (409), the one replaced is copied to eyes-backup/ first, and nothing here is ever deleted.
 * The admin only, every method.
 */
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

export const LOTS = ['second', 'first'];
export const FILE = /^(trial|looks|questions|answers|eaves|eaves-said|lines|lines-said|pines|pines-said|walls|walls-said)\.json$|^trial-[a-z0-9]{1,40}-[ab]\.bin$|^walls-[a-z0-9]{1,40}\.bin$/;
/** The files the page writes, and the name of the list in each. */
export const SAID = { 'looks.json': 'looks', 'answers.json': 'answers', 'eaves-said.json': 'answers', 'lines-said.json': 'answers', 'pines-said.json': 'answers', 'walls-said.json': 'answers' };
export const MAX_SAID = 2 * 1024 * 1024;
export const keyOf = (lot, file) => `eyes/${lot}/${file}`;

/** The same entry, whatever order its fields come in. */
export const same = (a, b) => {
  if (a === b) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
  const k = Object.keys(a);
  return k.length === Object.keys(b).length && k.every((x) => Object.hasOwn(b, x) && same(a[x], b[x]));
};
/** The entries of a list, by their ids; null when one has none or two share one. */
const byId = (l) => { const m = new Map(); for (const e of Array.isArray(l) ? l : [null]) { if (!e || typeof e.id !== 'string' || !e.id || m.has(e.id)) return null; m.set(e.id, e); } return m; };
/** Why a new file may not take the kept one's place; '' when it may. */
export function whyNot(kept, sent, list) {
  const now = byId(sent?.[list]);
  if (!now) return 'not a list of entries with ids of their own';
  for (const e of Array.isArray(kept?.[list]) ? kept[list] : []) if (!same(e, now.get(e?.id))) return 'something said earlier is missing or altered';
  return '';
}
/** What was said and not taken back. */
export const standing = (l) => { const gone = new Set((l || []).filter((e) => e?.undo).map((e) => e.undo)); return (l || []).filter((e) => e && !e.undo && !gone.has(e.id)); };

export async function eyes(request, env, url, { isAdmin }) {
  if (url.pathname !== '/api/scan/eyes') return null;
  if (!(await isAdmin(request, env))) return json({ error: 'Not found' }, 404);
  if (!env.TWIN) return json({ error: 'no-bucket' }, 503);
  const lot = url.searchParams.get('lot'), file = url.searchParams.get('file');
  const read = async (l, f) => { const o = await env.TWIN.get(keyOf(l, f)); if (!o) return null; try { return JSON.parse(await new Response(o.body).text()); } catch { return null; } };
  if (request.method === 'GET' && lot === null) {
    const lots = await Promise.all(LOTS.map(async (l) => {
      const [t, k, ...qa] = await Promise.all(['trial.json', 'looks.json', 'questions.json', 'answers.json', 'eaves.json', 'eaves-said.json', 'lines.json', 'lines-said.json', 'pines.json', 'pines-said.json'].map((f) => read(l, f)));
      const open = (q, a) => { const done = new Set(standing(a?.answers).map((e) => e.ask)); return (Array.isArray(q?.asks) ? q.asks : []).filter((x) => x?.photos?.length && !done.has(x.id)).length; };
      return { lot: l, trial: t?.id && !t.hard ? { id: t.id, said: standing(k?.looks).filter((e) => e.trial === t.id).length } : null, asks: open(qa[0], qa[1]) + open(qa[2], qa[3]) + open(qa[4], qa[5]) + open(qa[6], qa[7]) };
    }));
    return json({ lots });
  }
  if (!LOTS.includes(lot) || !FILE.test(file || '')) return json({ error: 'which lot and file?' }, 400);
  if (request.method === 'GET') {
    const o = await env.TWIN.get(keyOf(lot, file));
    if (!o) return json({ error: 'not made yet' }, 404);      // (not the words of a visitor who is signed out)
    // (a map's own file has its trial's id in its name, so the phone may keep it)
    if (file.endsWith('.bin')) return new Response(o.body, { headers: { 'Content-Type': 'application/octet-stream', 'Content-Length': String(o.size), 'Cache-Control': 'private, max-age=604800' } });
    return new Response(o.body, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'private, no-store', ...(o.etag ? { 'X-Version': o.etag } : {}) } });
  }
  if (request.method !== 'PUT') return json({ error: 'method' }, 405);
  const list = SAID[file];
  if (!list) return json({ error: 'not written from a page' }, 403);
  const over = request.headers.get('X-If-Version');
  if (!over) return json({ error: 'say which version was read' }, 428);
  const body = await request.arrayBuffer();
  if (body.byteLength > MAX_SAID) return json({ error: `at most ${MAX_SAID} bytes` }, 413);
  let sent; try { sent = JSON.parse(new TextDecoder().decode(body)); } catch { return json({ error: 'not JSON' }, 400); }
  const had = await env.TWIN.get(keyOf(lot, file));
  if ((had ? had.etag : 'none') !== over) return json({ error: 'changed since it was read' }, 412);
  let bytes = null, kept = null;
  if (had) {
    bytes = await new Response(had.body).arrayBuffer();
    try { kept = JSON.parse(new TextDecoder().decode(bytes)); } catch { return json({ error: 'the kept file is damaged, and is left as it is' }, 409); }
  }
  const why = whyNot(kept, sent, list);
  if (why) return json({ error: why }, 409);
  if (bytes) await env.TWIN.put(`eyes-backup/${lot}/${file.replace('.json', '')}-${Date.now()}.json`, bytes, { httpMetadata: { contentType: 'application/json' } });
  const put = await env.TWIN.put(keyOf(lot, file), body, { httpMetadata: { contentType: 'application/json' }, onlyIf: had ? { etagMatches: had.etag } : new Headers({ 'If-None-Match': '*' }) });
  if (!put) return json({ error: 'changed since it was read' }, 412);
  return json({ ok: true, entries: sent[list].length });
}
