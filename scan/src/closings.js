/**
 * WHY THE APP CLOSED BY ITSELF, KEPT (core session, 2026-12-31; docs/SCAN-PLAN.md 218; lib/closings.js). The app cannot be read from here and the phone has no
 * terminal: its page sends what the app says of its own ends, and workflow "S. Yard AR tool", task `walks`, prints them (tools/closings.mjs).
 *
 *   POST /api/scan/closings   body: what the app hands over ({ app, code, android, device, arcore, list }) -> { ok, kept: [ids] }
 *
 * The admin only. Each entry is a small object of its own in the private bucket, closings/<when>-<id>.json, written over if it is sent twice; only the
 * fields lib/closings.js names are kept, each cut short.
 */
import { cleanClosings } from '../lib/closings.js';

export const CLOSINGS = 'closings/';
export const MOST = 256 * 1024;
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

export async function closings(request, env, url, { isAdmin }) {
  if (url.pathname !== '/api/scan/closings') return null;
  if (!(await isAdmin(request, env))) return json({ error: 'Not found' }, 404);
  if (request.method !== 'POST') return json({ error: 'method' }, 405);
  if (!env.TWIN) return json({ error: 'no-bucket' }, 503);
  const text = await request.text();
  if (text.length > MOST) return json({ error: 'too-big' }, 413);
  let got = null;
  try { got = cleanClosings(JSON.parse(text)); } catch { return json({ error: 'not-json' }, 400); }
  if (!got) return json({ ok: true, kept: [] });
  const { list, ...of } = got;
  for (const entry of list) await env.TWIN.put(`${CLOSINGS}${entry.at}-${entry.id}.json`, JSON.stringify({ ...of, entry }), { httpMetadata: { contentType: 'application/json' } });
  return json({ ok: true, kept: list.map((e) => e.id) });
}
