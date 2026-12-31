/**
 * WHY THE APP CLOSED BY ITSELF, PRINTED (core session, 2026-12-31; docs/SCAN-PLAN.md 218): the last few the phone sent (scan/src/closings.js), newest first.
 * The log is public: reasons, steps, seconds, memory, library and function names; lib/closings.js took everything else out before it was kept, and does again here.
 *
 *   node scan/tools/closings.mjs        the last 12          N=3 node scan/tools/closings.mjs        the last 3
 */
import { cleanClosings, printed } from '../lib/closings.js';
import { BUCKET, API, account, list, readObject } from './twin-r2.mjs';

export const newest = (keys, n) => keys.filter((k) => /^closings\/\d+-[a-z]\d+-\d+\.json$/.test(k)).sort((a, b) => +b.split('/')[1].split('-')[0] - +a.split('/')[1].split('-')[0]).slice(0, n);

export function linesOf(text) {
  const { entry, ...of } = JSON.parse(text), c = cleanClosings({ ...of, list: [entry] });
  return c ? printed({ ...c, entry: c.list[0] }) : [];
}

if (process.argv[1]?.endsWith('closings.mjs')) {
  // never the reason the walks' own print fails
  try {
    const token = process.env.CLOUDFLARE_API_TOKEN, base = `${API}/accounts/${await account(token)}/r2/buckets/${BUCKET}`;
    const keys = (await list(base, token, 'closings/')).map((o) => o.key), last = newest(keys, Math.min(50, +process.env.N || 12));
    console.log(`\nWHY THE APP CLOSED BY ITSELF: ${keys.length} kept${keys.length > last.length ? `, the last ${last.length}` : ''}`);
    for (const k of last) for (const l of linesOf((await readObject(BUCKET, k)).toString())) console.log(l);
  } catch (e) { console.log(`why the app closed: could not be read (${e.message})`); }
}
