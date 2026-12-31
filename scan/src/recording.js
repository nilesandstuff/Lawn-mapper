/**
 * A WALK'S ARCORE RECORDING, FOR REPLAY (core session, 2026-11-08; the owner: "let's do it so I don't have to keep
 * doing the same walks over and over"). The app records ARCore's own input -- the camera, the motion sensors, the
 * Geospatial readings -- to an MP4 while it walks (ARCore Recording & Playback), sends it here in pieces, and can
 * fetch it back to run the walk again through ARCore and the page, as though it were walked again. Kept beside the
 * walk's twin in the private bucket, as twins/<walk>/recording.mp4.
 *
 *   POST /api/scan/recording/start?walk=           -> { upload }          (an R2 multipart upload)
 *   PUT  /api/scan/recording/part?walk=&upload=&n=  one piece (PIECE bytes, the last one fewer) -> { n, etag }
 *   POST /api/scan/recording/done?walk=&upload=     body { parts: [{ n, etag }] } -> { ok, bytes }
 *   GET  /api/scan/recording?walk=                  the MP4; with "Range: bytes=a-b" or "bytes=a-", that piece of it
 *   GET  /api/scan/recordings                       the walks that have one, newest first: [{ walk, bytes, at }]
 *
 *   POST /api/scan/recording/abandon?walk=          a recording NOT WANTED (the owner, 2026-12-18: "A recording is
 *        uploading, but i messed up and the recording is not good. Can you abort the upload and give a way to delete
 *        the recording"): the one on the site is deleted, and a mark is kept (gone/<walk>) by which start, part and
 *        done refuse that walk from then on with a 404, ending the unfinished upload R2 holds when its id is given.
 *        The app, sending in the background from a file it already has open, meets the 404 at its next piece and
 *        stops (Recorder.kt send: a 404 drops its notes of the upload); the page takes the file off the phone.
 *        -> { ok, deleted (bytes of the one on the site, or 0) }
 *
 * A SECOND FILE BESIDE IT (2026-11-15; DEV ONLY, the thermal camera: android/app/src/dev/README.md): start, part and
 * done take &file=thermal and write twins/<walk>/thermal.bin the same way (GET /api/scan/recording?walk=&file=thermal
 * reads it back). Nothing else may be named.
 *
 * A PIECE OF IT (2026-12-30; the owner, of the long captures, 5.4 GB each: "I don't have any of the long video walks
 * saved on my phone"): the app fetches a recording in pieces (Fetch.kt), so a break of the wifi costs a piece and not
 * the whole. One range, "bytes=a-b" or "bytes=a-": 206 with Content-Range, and the ETag by which the app knows that the
 * piece it holds and the next are of the same recording. Any other range, or one that begins past the end: 416, with
 * the size. Asked without Range the answer is what it always was.
 *
 * A LIGHTER COPY (2026-12-31, docs/SCAN-PLAN.md 219; the owner: "Crashed on the lighter version"): ARCore's playback of a 5.4 GB capture took all
 * the phone's memory. Workflow S13 leaves a copy beside it, twins/<walk>/recording-slim.mp4, its 1920x1080 stream pressed smaller and all else the same
 * bytes. Where there is one, the GET above answers with IT and the list gives its size, with { slim: true, whole: <the original's bytes> }; "&whole=1"
 * asks for the original, which is never changed (the video solve reads it from the bucket).
 *
 * The admin only, every method (the app sends the page's own sign-in cookie). Never printed by any workflow: the
 * recording is the yard on video, with its Geospatial position.
 */
import { WALK } from './twin.js';

export const PIECE = 8 * 1024 * 1024;   // R2: every piece but the last the same size, 5 MiB at least
export const NAME = 'recording.mp4';
export const SLIM = 'recording-slim.mp4';
export const slimOf = (walk) => `twins/${walk}/${SLIM}`;
/** The files this route may write beside a walk: the recording, and (dev only) the thermal camera's frames. */
export const FILES = { recording: { name: NAME, type: 'video/mp4' }, thermal: { name: 'thermal.bin', type: 'application/octet-stream' } };
export const keyOf = (walk, file = 'recording') => `twins/${walk}/${FILES[file].name}`;
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

/** The piece a Range header asks of a file of `size` bytes: { from, to } (to: the last byte, cut to the file's end), or
 *  null for one that is not answered (two ranges, "the last n bytes", nonsense, or a start past the end). */
export function pieceOf(header, size) {
  const m = /^\s*bytes\s*=\s*(\d{1,15})\s*-\s*(\d{1,15})?\s*$/i.exec(header || '');
  if (!m) return null;
  const from = Number(m[1]), to = Math.min(m[2] == null ? Infinity : Number(m[2]), size - 1);
  return from < size && to >= from ? { from, to } : null;
}

export async function recording(request, env, url, { isAdmin }) {
  const p = url.pathname;
  if (p !== '/api/scan/recordings' && p !== '/api/scan/recording' && !p.startsWith('/api/scan/recording/')) return null;
  if (!(await isAdmin(request, env))) return json({ error: 'Not found' }, 404);
  if (!env.TWIN) return json({ error: 'no-bucket' }, 503);
  if (p === '/api/scan/recordings') {
    const out = [], slim = new Map();
    let cursor;
    do {
      const page = await env.TWIN.list({ prefix: 'twins/', cursor, limit: 1000 });
      for (const o of page.objects) if (o.key.endsWith(`/${SLIM}`)) slim.set(o.key.split('/')[1], o.size); else if (o.key.endsWith(`/${NAME}`)) out.push({ walk: o.key.split('/')[1], bytes: o.size, at: o.uploaded });
      cursor = page.truncated ? page.cursor : undefined;
    } while (cursor);
    for (const x of out) if (slim.has(x.walk)) { x.whole = x.bytes; x.bytes = slim.get(x.walk); x.slim = true; }
    return json({ recordings: out.sort((a, b) => (Date.parse(b.at) || 0) - (Date.parse(a.at) || 0)) });
  }
  const walk = url.searchParams.get('walk');
  if (!WALK.test(walk || '')) return json({ error: 'which walk?' }, 400);
  const file = url.searchParams.get('file') || 'recording';
  if (!Object.hasOwn(FILES, file)) return json({ error: 'which file?' }, 400);
  let key = keyOf(walk, file);
  const goneKey = `gone/${walk}`;
  if (p === '/api/scan/recording/abandon') {
    if (request.method !== 'POST') return json({ error: 'method' }, 405);
    await env.TWIN.put(goneKey, new Date().toISOString(), { httpMetadata: { contentType: 'text/plain' } });
    const had = await env.TWIN.head(key).catch(() => null);
    if (had) await env.TWIN.delete(key);
    await env.TWIN.delete(slimOf(walk));   // and its lighter copy, if it has one
    return json({ ok: true, walk, deleted: had?.size ?? 0 });
  }
  if (p === '/api/scan/recording') {
    if (request.method !== 'GET') return json({ error: 'method' }, 405);
    if (file === 'recording' && url.searchParams.get('whole') !== '1' && (await env.TWIN.head(slimOf(walk)))) key = slimOf(walk);
    const range = request.headers.get('Range');
    if (range != null) {
      const size = (await env.TWIN.head(key))?.size;
      if (size == null) return json({ error: 'Not found' }, 404);
      const p2 = pieceOf(range, size);
      if (!p2) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}`, 'Accept-Ranges': 'bytes', 'Cache-Control': 'private, no-store' } });
      const length = p2.to - p2.from + 1, part = await env.TWIN.get(key, { range: { offset: p2.from, length } });
      if (!part) return json({ error: 'Not found' }, 404);
      return new Response(part.body, { status: 206, headers: { 'Content-Type': FILES[file].type, 'Content-Length': String(length), 'Content-Range': `bytes ${p2.from}-${p2.to}/${part.size}`, 'Accept-Ranges': 'bytes', ETag: part.httpEtag, 'Cache-Control': 'private, no-store' } });
    }
    const o = await env.TWIN.get(key);
    if (!o) return json({ error: 'Not found' }, 404);
    return new Response(o.body, { headers: { 'Content-Type': FILES[file].type, 'Content-Length': String(o.size ?? ''), 'Cache-Control': 'private, no-store' } });
  }
  const upload = url.searchParams.get('upload');
  // not wanted any more (abandon, above): nothing of it is taken, and what R2 holds of the unfinished upload is let go
  if (file === 'recording' && (await env.TWIN.head(goneKey).catch(() => null))) {
    if (upload) { try { await env.TWIN.resumeMultipartUpload(key, upload).abort(); } catch { /* already gone */ } }
    return json({ error: 'no such upload', detail: 'this recording was abandoned' }, 404);
  }
  if (p === '/api/scan/recording/start' && request.method === 'POST') {
    const mp = await env.TWIN.createMultipartUpload(key, { httpMetadata: { contentType: FILES[file].type } });
    return json({ upload: mp.uploadId, piece: PIECE });
  }
  if (!upload) return json({ error: 'which upload?' }, 400);
  const mp = env.TWIN.resumeMultipartUpload(key, upload);
  if (p === '/api/scan/recording/part' && request.method === 'PUT') {
    const n = Number(url.searchParams.get('n'));
    if (!Number.isInteger(n) || n < 1 || n > 10000) return json({ error: 'which piece?' }, 400);
    const body = await request.arrayBuffer();
    if (body.byteLength > PIECE) return json({ error: `a piece is at most ${PIECE} bytes` }, 413);
    // an upload R2 no longer knows (expired, or finished) answers 404: the app starts that recording afresh
    try { const part = await mp.uploadPart(n, body); return json({ n, etag: part.etag }); } catch (e) { return json({ error: 'no such upload', detail: String(e?.message || e).slice(0, 120) }, 404); }
  }
  if (p === '/api/scan/recording/done' && request.method === 'POST') {
    const b = await request.json().catch(() => null);
    const parts = (b?.parts || []).filter((x) => Number.isInteger(x?.n) && typeof x?.etag === 'string').sort((a, c) => a.n - c.n).map((x) => ({ partNumber: x.n, etag: x.etag }));
    if (!parts.length) return json({ error: 'no pieces' }, 400);
    try { const o = await mp.complete(parts); return json({ ok: true, walk, bytes: o?.size ?? null }); } catch (e) { return json({ error: 'no such upload', detail: String(e?.message || e).slice(0, 120) }, 404); }
  }
  return json({ error: 'method' }, 405);
}
