/**
 * THE FILE OF EVERY WALK TOGETHER (scan/tools/surfaces.py write_cloud; core session, 2026-11-29), unzipped: 'MCL1',
 * the header's length (u32), the header (JSON), then, sorted by walk, Int16 east, north, height in cm from the
 * header's middle, Uint8 r, g, b and the second labeller's kind, Uint8 what the map used it for, then the map's
 * squares and the lidar's kinds, one byte a square each, each part on a 4-byte boundary. Pure: the page and its test
 * read it the same way. Views into the one buffer, nothing copied: the page hands them to the graphics card as they are.
 */
const up4 = (n) => n + ((4 - (n % 4)) % 4);

export function parseTogether(buf) {
  const u8 = new Uint8Array(buf);
  if (String.fromCharCode(u8[0], u8[1], u8[2], u8[3]) !== 'MCL1') throw new Error('not the file of every walk together');
  const hl = new DataView(buf).getUint32(4, true);
  const hdr = JSON.parse(new TextDecoder().decode(u8.subarray(8, 8 + hl)));
  const n = hdr.n, gw = hdr.grid.w, gh = hdr.grid.h;
  let o = up4(8 + hl);
  const pos = new Int16Array(buf, o, n * 3); o = up4(o + n * 6);
  const col = new Uint8Array(buf, o, n * 4); o = up4(o + n * 4);
  const used = new Uint8Array(buf, o, n); o = up4(o + n);
  const grid = new Uint8Array(buf, o, gw * gh); o = up4(o + gw * gh);
  const lidar = new Uint8Array(buf, o, Math.min(gw * gh, buf.byteLength - o));
  // where each walk's points start: they are sorted by walk, in the header's order
  let at = 0;
  const walks = hdr.walks.map((w) => { const r = { ...w, start: at }; at += w.n; return r; });
  return { hdr, walks, pos, col, used, grid, lidar };
}

/** Unzip as it arrives, saying how far it has got (bytes of the zipped file). */
export async function readTogether(res, onBytes) {
  const total = Number(res.headers.get('Content-Length')) || 0;
  let got = 0;
  const counted = res.body.pipeThrough(new TransformStream({ transform(chunk, ctl) { got += chunk.byteLength; onBytes?.(got, total); ctl.enqueue(chunk); } }));
  return new Response(counted.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
