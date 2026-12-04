/**
 * THE PUBLIC PICTURES THE OWNER GOES THROUGH FOR THE YARD LABELLER (core session, 2026-12-04; scan/tools/
 * lessons_fetch.py picks them, public/lessons.html shows them, lib/lessons.js reads a decision). Kept in the twin
 * bucket under lessons/: index.json, img/<id>.jpg, mask/<id>.png (written by workflow S7) and state.json (the owner's
 * decisions, written here). The admin only.
 *
 *   GET /api/scan/lessons            { index, state } ({ none: true } before the first fetch)
 *   GET /api/scan/lessons?img=<id>   the picture
 *   GET /api/scan/lessons?mask=<id>  its source's labels (a grey PNG: a pixel's value is its class's place in the set's list)
 *   PUT /api/scan/lessons            the owner's decisions (lib/lessons.js cleanState); the day's first write keeps the
 *                                    state before it under lessons/backup/
 */
import { cleanState, emptyState, STATE_MAX_BYTES } from '../lib/lessons.js';

const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const ID = /^[a-z0-9-]{1,40}$/;

export async function lessons(request, env, url, { isAdmin }) {
  if (url.pathname !== '/api/scan/lessons') return null;
  if (!(await isAdmin(request, env))) return json({ error: 'Not found' }, 404);
  if (!env.TWIN) return json({ error: 'no-bucket' }, 503);
  if (request.method === 'GET') {
    for (const [what, ext, type] of [['img', 'jpg', 'image/jpeg'], ['mask', 'png', 'image/png']]) {
      const id = url.searchParams.get(what);
      if (id === null) continue;
      if (!ID.test(id)) return json({ error: 'which picture?' }, 400);
      const o = await env.TWIN.get(`lessons/${what}/${id}.${ext}`);
      if (!o) return json({ error: 'Not found' }, 404);
      // a picture never changes under its id (the id is its source's name, hashed)
      return new Response(o.body, { headers: { 'Content-Type': type, 'Cache-Control': 'private, max-age=604800, immutable' } });
    }
    const [i, s] = await Promise.all([env.TWIN.get('lessons/index.json'), env.TWIN.get('lessons/state.json')]);
    if (!i) return json({ none: true });
    let state = null;
    try { state = s ? cleanState(await s.json()) : null; } catch { state = null; }
    return json({ index: await i.json(), state: state || emptyState() });
  }
  if (request.method === 'PUT') {
    const text = await request.text();
    if (text.length > STATE_MAX_BYTES) return json({ error: `at most ${STATE_MAX_BYTES} bytes` }, 413);
    let j = null;
    try { j = cleanState(JSON.parse(text)); } catch { j = null; }
    if (!j) return json({ error: 'not a set of decisions' }, 400);
    j.at = new Date().toISOString();
    try {
      const day = `lessons/backup/state-${j.at.slice(0, 10)}.json`;
      if (!(await env.TWIN.head(day))) { const old = await env.TWIN.get('lessons/state.json'); if (old) await env.TWIN.put(day, old.body); }
    } catch { /* the new decisions are kept either way */ }
    await env.TWIN.put('lessons/state.json', JSON.stringify(j), { httpMetadata: { contentType: 'application/json' } });
    return json({ ok: true, at: j.at, pictures: Object.keys(j.pics).length });
  }
  return json({ error: 'method' }, 405);
}
