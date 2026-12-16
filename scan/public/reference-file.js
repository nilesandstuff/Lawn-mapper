/**
 * THE FILE OF A WALK'S VIDEO SOLVED TOGETHER, BESIDE THE APP'S OWN POINTS (scan/tools/video_ref.py write_view; core
 * session, 2026-12-16), unzipped: 'RFV1', the header's length (u32), the header (JSON: layers [{ name, kind, say, n }],
 * middle, numbers), then every layer's points in the header's order: Int16 x, y, z in cm from the middle (y up), then
 * Uint8 r, g, b and one more byte (for the app's layers: the distance to the video's nearest point, 2 cm a step).
 * Each part on a 4-byte boundary. Pure: the page and its test read it the same way.
 */
const up4 = (n) => n + ((4 - (n % 4)) % 4);

export function parseReference(buf) {
  const u8 = new Uint8Array(buf);
  if (String.fromCharCode(u8[0], u8[1], u8[2], u8[3]) !== 'RFV1') throw new Error('not a reference file');
  const hl = new DataView(buf).getUint32(4, true);
  const hdr = JSON.parse(new TextDecoder().decode(u8.subarray(8, 8 + hl)));
  const n = hdr.n;
  let o = up4(8 + hl);
  const pos = new Int16Array(buf, o, n * 3); o = up4(o + n * 6);
  const col = new Uint8Array(buf, o, n * 4);
  let at = 0;
  const layers = hdr.layers.map((l) => { const r = { ...l, start: at }; at += l.n; return r; });
  return { hdr, layers, pos, col };
}

export async function readReference(res, onBytes) {
  const total = Number(res.headers.get('Content-Length')) || 0;
  let got = 0;
  const counted = res.body.pipeThrough(new TransformStream({ transform(chunk, ctl) { got += chunk.byteLength; onBytes?.(got, total); ctl.enqueue(chunk); } }));
  return new Response(counted.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
