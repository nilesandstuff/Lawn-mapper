/**
 * THE NEWEST WALKS IN THE TWIN BUCKET, BY ID (core session, 2026-12-05): for a study that is asked for "the walk just
 * sent" (workflow S8 with walk "latest"). Prints, newest first, each walk begun in the last two days with how many
 * parts it holds, its pictures and its near-ground files, and whether it has said it ended; the last line is the
 * newest walk's id alone. Walk ids and counts only: the log is public.
 *
 *   node scan/tools/twin-latest.mjs
 */
import { API, BUCKET, account, list } from './twin-r2.mjs';
import { prefixesOf } from '../lib/afterplan.js';

const token = process.env.CLOUDFLARE_API_TOKEN;
const base = `${API}/accounts/${await account(token)}/r2/buckets/${BUCKET}`;
const now = Date.now(), lo = now - 2 * 86400 * 1000, walks = new Map();
for (const p of prefixesOf(lo, now)) for (const o of await list(base, token, `twins/${p}`)) {
  const m = /^twins\/(\d{13})\/(.+)$/.exec(o.key); if (!m || Number(m[1]) < lo) continue;
  const w = walks.get(m[1]) || { parts: 0, keys: 0, near: 0, ended: false, last: 0 };
  w.parts++; if (/^key-\d+\.jpg$/.test(m[2])) w.keys++; if (/^near-\d+\.json$/.test(m[2])) w.near++; if (m[2] === 'end.json') w.ended = true;
  w.last = Math.max(w.last, new Date(o.last_modified || o.uploaded || 0).getTime());
  walks.set(m[1], w);
}
const ids = [...walks.keys()].sort((a, b) => Number(b) - Number(a));
for (const id of ids) { const w = walks.get(id); console.log(`walk ${id}: ${w.parts} parts, ${w.keys} pictures, ${w.near} near-ground files, last kept ${Math.round((now - w.last) / 60000)} min ago`); }
console.log(ids[0] || 'none');
