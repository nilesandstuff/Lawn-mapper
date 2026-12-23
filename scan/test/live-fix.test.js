// How far off a pinned thing was put (tools/live-fix.mjs): on a made-up walk whose phone fix stands 0.3 m from where the walks laid together have it.
import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { offOf, said } from '../tools/live-fix.mjs';

const d = mkdtempSync(join(tmpdir(), 'lf-')), w = join(d, 'raw-1'); mkdirSync(w);
const track = []; for (let i = 0; i < 400; i++) track.push(i / 5, i * 0.2, 0.2 * i, 1.4, -0.1 * i, 0, 0, 0, 1, 0);
writeFileSync(join(w, 'track-0000.bin'), Buffer.from(Float32Array.from(track).buffer));
const T = { theta: 0.3, tx: 2, ty: -1, s: 1 };
writeFileSync(join(w, 'live.json'), JSON.stringify({ marks: [], holds: [], fixes: [], walk: null, prev: { fix: { T: { ...T, tx: 2.3 } } }, pins: [{ name: 'a', kind: 'sprinkler', at: { x: 4, y: 0, z: -2 }, odo: 10 }, { name: 'corner', at: { x: 1, y: 0, z: 1 }, odo: 3 }] }));
const onref = (o) => writeFileSync(join(w, 'onref.json'), JSON.stringify({ v: 1, by: 'the walks together', reachM: 30, windows: [0, 20, 40, 60, 80].map((c) => ({ c, M: T, up: 0 })), ...o }));
onref({});
const r = offOf(w);
assert.deepEqual(Object.keys(r.by), ['earlier'], 'by the earlier walk\'s shape, as the page takes it');
assert.ok(r.by.earlier.length >= 38 && r.by.earlier.every((x) => Math.abs(x - 0.3) < 1e-6), 'a foot off, everywhere');
assert.equal(r.pins.length, 1, 'only what has a kind is a thing placed'); assert.ok(Math.abs(r.pins[0] - 0.3) < 1e-6);
assert.equal(said([0.3]), '11.8 / 11.8 / 11.8 in');
onref({ refused: true }); assert.equal(offOf(w), null, 'today\'s own placing written out by a graph that refused itself judges nothing');
console.log('live-fix (how far off a pinned thing was put): ok');
