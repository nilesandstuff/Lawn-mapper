/**
 * THE LIVE GROUND RULE, RUN AS IT IS FOR THE TUNING (core session, 2026-12-23; docs/TWIN-TUNING.md M4). tune_ground.py must
 * judge what ships and not a copy of it, so it hands the walks' passes here and public/lib/walk-ground.js answers:
 *
 *   node scan/tools/tune-ground.mjs <job.json> <out.json>
 *
 * job: { w, h, lidar, runs: [{ name, walks: [{ k, z, sk, sz }], opts }           today's rule: poolPasses, then fuseGround
 *                          | { name, ground, trust }] }                          another rule's ground, through fuseGround alone
 * (fuse: fuseGround's own options, { feather, hold }, for that run; none = its defaults)
 * out: { runs: { <name>: { ground, trust, fused, from, passed, twice, believed } } }
 * Arrays are base64 of their little-endian bytes: k, sk Int32; z, sz, lidar, ground, fused Float32; trust, from Uint8.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { poolPasses, fuseGround } from '../../public/lib/walk-ground.js';
import { AGREE_M } from './ground-fix.mjs';

const read = (s, T) => { const b = Buffer.from(s, 'base64'); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
const write = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64');

const [jobFile, outFile] = process.argv.slice(2);
if (!jobFile || !outFile) { console.log('tune-ground: <job.json> <out.json>'); process.exit(1); }
const job = JSON.parse(readFileSync(jobFile, 'utf8')), { w, h } = job, lidar = read(job.lidar, Float32Array), runs = {};
if (lidar.length !== w * h) throw new Error('the lidar is not on these squares');
for (const r of job.runs) {
  const p = r.walks
    ? poolPasses(r.walks.map((d) => ({ k: read(d.k, Int32Array), z: read(d.z, Float32Array), ...(d.sk ? { sk: read(d.sk, Int32Array), sz: read(d.sz, Float32Array) } : {}) })), lidar, w, h, { agreeM: AGREE_M, ...(r.opts || {}) })
    : { ground: read(r.ground, Float32Array), trust: read(r.trust, Uint8Array) };
  const f = fuseGround(p.ground, lidar, w, h, { ok: true, offsetM: 0, believed: true }, { trust: p.trust, ...(r.fuse || {}) });
  runs[r.name] = { ground: write(p.ground), trust: write(p.trust), fused: write(f.ground), from: write(f.from), passed: p.passed, twice: p.twice, believed: p.believed };
}
writeFileSync(outFile, JSON.stringify({ runs }));
