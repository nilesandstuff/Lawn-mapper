/**
 * WHAT THE OWNER RUBBED OUT OF A VIEW, AS IT IS KEPT (the twin part erased-reference-<made>.json; core session,
 * 2026-12-23). The points themselves, cm in the walk's own frame, three Int32 a point, so the rubbing out outlives the
 * view's file being made again.
 *
 *   v 1  { v: 1, made, n, cm }   the triplets as they are, base64. 16 letters a point: 468,000 points filled the
 *                                 8 MB a part may be, and past that a stroke was not kept at all.
 *   v 2  { v: 2, made, n, z }    each triplet less the one before it, gzipped, base64. Points rubbed out together
 *                                 stand together, so the differences are small and pack to a few bytes a point.
 *
 * Both are read; v 2 is written. scan/tools/video_ref.py and video_dense_modal.py read the same two (erased_cm).
 * Pure but for the platform's own gzip (CompressionStream: every browser the page runs in, and Node).
 */
const b64 = (u8) => { let s = ''; for (let o = 0; o < u8.length; o += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(o, o + 0x8000)); return btoa(s); };
const unb64 = (s) => { const bin = atob(s), u = new Uint8Array(bin.length); for (let k = 0; k < bin.length; k++) u[k] = bin.charCodeAt(k); return u; };
const through = async (u8, stream) => new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(stream)).arrayBuffer());

/** Int32 triplets (cm, the walk's frame) -> the part to keep. */
export async function packErased(triplets, made) {
  const n = Math.floor(triplets.length / 3), d = new Int32Array(n * 3);
  for (let k = 0; k < n * 3; k++) d[k] = triplets[k] - (k >= 3 ? triplets[k - 3] : 0);
  const z = await through(new Uint8Array(d.buffer), new CompressionStream('gzip'));
  return { v: 2, made, n, z: b64(z) };
}

/** A kept part (either version) -> Int32 triplets. Nothing readable: none. */
export async function unpackErased(j) {
  if (j && typeof j.z === 'string') {
    const u = await through(unb64(j.z), new DecompressionStream('gzip'));
    const a = new Int32Array(u.buffer, 0, Math.floor(u.byteLength / 12) * 3);
    for (let k = 3; k < a.length; k++) a[k] += a[k - 3];
    return a;
  }
  if (j && typeof j.cm === 'string') { const u = unb64(j.cm); return new Int32Array(u.buffer, 0, Math.floor(u.byteLength / 12) * 3); }
  return new Int32Array(0);
}
