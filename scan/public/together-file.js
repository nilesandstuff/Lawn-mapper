/**
 * THE FILE OF EVERY WALK TOGETHER (scan/tools/surfaces.py write_cloud; core session, 2026-11-29), unzipped: 'MCL1',
 * the header's length (u32), the header (JSON), then, sorted by walk, Int16 east, north, height in cm from the
 * header's middle, Uint8 r, g, b and the second labeller's kind, Uint8 what the map used it for, then the map's
 * squares and the lidar's kinds, one byte a square each, each part on a 4-byte boundary. Pure: the page and its test
 * read it the same way. Views into the one buffer, nothing copied: the page hands them to the graphics card as they are.
 */
const up4 = (n) => n + ((4 - (n % 4)) % 4);
const DRAWN = [0, 255, 200];      // a level on its own line of sight, as the share it is drawn like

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
  const lidar = new Uint8Array(buf, o, Math.min(gw * gh, buf.byteLength - o)); o = up4(o + gw * gh);
  // v2 (2026-11-29): the points stand on the ground's own rise and fall, and each one's height over the ground is kept
  // apart, a byte in tenths of a metre (for "hide above"); a v1 file's heights were over the ground already
  let over;
  if (hdr.over && o + n <= buf.byteLength) { over = new Uint8Array(buf, o, n); o = up4(o + n); } else { over = new Uint8Array(n); for (let i = 0; i < n; i++) over[i] = Math.max(0, Math.min(255, Math.round(pos[i * 3 + 2] / 10))); }
  // v3 (2026-11-30): how many pictures, of every walk, put a point in each point's 1 ft block (255 for 255 or more);
  // an older file's points all count as seen enough
  let seen;
  if (hdr.seen && o + n <= buf.byteLength) seen = new Uint8Array(buf, o, n);
  else seen = new Uint8Array(n).fill(255);
  o = up4(o + n);
  // v4 (2026-12-25, scan/tools/asked.py): of the other looks at a point's place, how many in 200 agree it is there; 255 where nobody else looked, and in an older file
  let asked = hdr.asked && o + n <= buf.byteLength ? new Uint8Array(buf, o, n) : new Uint8Array(n).fill(255);
  // v5 (2027-01-01, scan/tools/own_line.py; the study word own-line): how each dot of ground or built stands on its own line of sight: 0 faint, 1 half way, 2 full, 3 not asked. Turned into the byte the page draws by
  // (under 100 faint, 255 half way, else full), so that nothing that reads `asked` needs to know; the file's own share is left as it lies
  if (hdr.asked) o = up4(o + n);
  if (hdr.line && o + n <= buf.byteLength) { const line = new Uint8Array(buf, o, n); asked = asked.slice(); for (let i = 0; i < n; i++) if (line[i] < 3) asked[i] = DRAWN[line[i]]; }
  // where each walk's points start: they are sorted by walk, in the header's order
  let at = 0;
  const walks = hdr.walks.map((w) => { const r = { ...w, start: at }; at += w.n; return r; });
  return { hdr, walks, pos, col, used, grid, lidar, over, seen, asked };
}

/** Unzip as it arrives, saying how far it has got (bytes of the zipped file). */
export async function readTogether(res, onBytes) {
  const total = Number(res.headers.get('Content-Length')) || 0;
  let got = 0;
  const counted = res.body.pipeThrough(new TransformStream({ transform(chunk, ctl) { got += chunk.byteLength; onBytes?.(got, total); ctl.enqueue(chunk); } }));
  return new Response(counted.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
