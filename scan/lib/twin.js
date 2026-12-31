/**
 * THE DIGITAL TWIN OF A WALK (core session, 2026-11-03; owner: "Can you start saving the outputs of the digital twin
 * that is being constructed? I want to see how it lines up with reality.").
 *
 * What the phone builds while it walks, kept so it can be laid over the photo and the lidar afterwards (/twin.html):
 *
 *   cloud-NNNN.bin  the depth points, in the session's own frame: Float32 records [t, odo, x, y, z, ground], t in
 *                   seconds from the walk's start, ground the height the page took for the ground under it then
 *                   (the column's floor, locate.js groundUnder; before 2026-11-04 the crosshair's average).
 *                   One point per 5 cm cube for the whole walk, so standing still adds nothing.
 *   labels-NNNN.bin what ARCore said of each record of cloud-NNNN.bin, in the same order (the app, since 2026-11-08):
 *                   Uint8 quads [semantic label + 1 (0 = none; LABELS), its confidence x 255, the depth's own
 *                   confidence x 255 (0 = not given), flags (1: a spike, spikes.js; 2: Geospatial Depth, Google's
 *                   Streetscape Geometry past 25 m, not measured by the camera)]. Only written when a point of
 *                   that part had any of them; a reader takes a missing or short part as none. (Triples on the
 *                   walks of the evening of 2026-11-08 before the flags.)
 *   weak-NNNN.bin   (the app, since 2026-11-19) depth points under the live confidence cut, in the cloud's format,
 *                   with weaklabels-NNNN.bin in the labels' format (flag 4). Kept apart so nothing that reads the
 *                   cloud sees them: a study counts one only when it was seen again from another place.
 *   track-NNNN.bin  the camera, five times a second: Float32 [t, odo, x, y, z, qx, qy, qz, qw, tracking 0|1|2].
 *   key-NNNN.jpg    camera pictures (WebXR's camera-access), at most one a second and only after moving 0.3 m or
 *                   turning 10 degrees, each with its pose and projection in keys-NNNN.json: what a later Gaussian
 *                   splat or photogrammetry pass would need (none is run; that would want a paid GPU, asked first).
 *   live.json       the fixes (lidar and references), the marks, the pins and the checks so far; overwritten at each
 *                   flush and at the end, so a walk cut short keeps what it had.
 *   meta.json       the walk's id, the map's id, the engine, the start, the camera picture's size.
 *
 * No coordinates in degrees and no address: everything is in the session's metres or the map's local metres (east
 * and north of the map's own point, which only the map record holds). Admin only on the site (src/twin.js).
 * Pure: the page hands parts to an uploader; tests in scan/test/twin.test.js.
 */

import { newLocate, fitFor, refFit, nearestFix, FIX_REACH } from './locate.js';
import { apply } from './align.js';

export const VOXEL = 0.05;           // m: one point kept per cube this size
export const VOXEL_MAX = 3e6;        // cubes remembered; past this every point is kept
/* A SECOND LOOK IS KEPT (2026-11-19; docs/SCAN-PLAN.md 31). One point a cube for the whole walk meant a spot seen again
   exactly where it was first seen left nothing in the file, so "was this seen from more than one place" was
   undercounted, and that is what tells a real thing from the depth's clustered noise (the owner: it "can be seen
   past with a change of position"). A cube's point is now kept AGAIN when the camera stands in another LOOK_MOVE
   cube than at its last keeping, LOOKS_MAX times at most, flagged 8. Standing still still adds nothing. */
export const LOOKS_MAX = 3, LOOK_MOVE = 1.5;
export const POSE_EVERY = 200;       // ms between camera poses
export const KEY_EVERY = 1000;       // ms at least between pictures
export const KEY_MOVE = 0.3, KEY_TURN = 10; // m, degrees: what counts as having moved for a new picture
export const KEY_MAX = 900;          // pictures per walk at most (15 minutes of one a second)
export const KEY_MAX_REPLAY = 1800;  // a replay's: nobody waits on it, and a capture of 24 minutes ran past 900 (2026-12-23, docs/TWIN-TUNING.md)
export const CLOUD_REC = 6, TRACK_REC = 10, LABEL_REC = 4;
/** ARCore's Scene Semantics labels (track.js SEM_LABELS), in its order; stored as index + 1, 0 for none. */
export const LABELS = ['unlabeled', 'sky', 'building', 'tree', 'road', 'sidewalk', 'terrain', 'structure', 'object', 'vehicle', 'person', 'water'];
export const FLUSH_EVERY = 15000;    // ms between uploads of what has piled up

export function newTwin({ walk, map = null, engine = null, started = Date.now(), replayOf = null, kind = null, without = null } = {}) {
  return { walk: String(walk), map, engine, started, replayOf: replayOf ? String(replayOf) : null, kind, without, cloud: [], labels: [], labelled: false, weak: [], weakLabels: [], track: [], keys: [], vox: new Map(), seq: { cloud: 0, track: 0, key: 0 }, lastPose: -Infinity, lastKey: null, flushedAt: started, counts: { points: 0, poses: 0, keys: 0, parts: 0, failed: 0 }, camera: null };
}

const sec = (tw, now) => (now - tw.started) / 1000;

/** Depth points ({x, y, z} in the session frame) seen at `now`, `odo` metres into the walk, over ground height gy,
 *  from where the camera stood (cam {x, y, z}; without it a cube is kept once, as before 2026-11-19). */
export function addPoints(tw, now, odo, pts, gy = NaN, cam = null) {
  let n = 0;
  const t = sec(tw, now), full = tw.vox.size >= VOXEL_MAX;
  const LOOK = 1048576; // a cube's value: looks x LOOK + the camera's cube at the last look (20 bits)
  const camCell = cam && Number.isFinite(cam.x) ? (((Math.floor(cam.x / LOOK_MOVE) * 73856093) ^ (Math.floor(cam.y / LOOK_MOVE) * 19349663) ^ (Math.floor(cam.z / LOOK_MOVE) * 83492791)) >>> 0) % LOOK : -1;
  for (const p of pts) {
    if (!p || !Number.isFinite(p.x)) continue;
    let again = false;
    if (!full) {
      const k = `${p.weak ? 'w' : ''}${Math.floor(p.x / VOXEL)},${Math.floor(p.y / VOXEL)},${Math.floor(p.z / VOXEL)}`;
      const was = tw.vox.get(k);
      if (was !== undefined) {
        // seen before: again only from another place, and never Google's street shapes (not the camera's)
        if (camCell < 0 || p.geoDepth || was >= LOOKS_MAX * LOOK || was % LOOK === camCell) continue;
        tw.vox.set(k, (Math.floor(was / LOOK) + 1) * LOOK + camCell);
        again = true; tw.counts.again = (tw.counts.again || 0) + 1;
      } else tw.vox.set(k, LOOK + Math.max(0, camCell));
    }
    const li = p.label ? LABELS.indexOf(p.label) : -1;
    const byte = (v) => (Number.isFinite(v) ? Math.max(0, Math.min(255, Math.round(v * 255))) : 0);
    const flags = (p.spike ? 1 : 0) | (p.geoDepth ? 2 : 0) | (p.weak ? 4 : 0) | (again ? 8 : 0);
    if (p.weak) {
      // WEAK DEPTH (under the live confidence cut) goes to parts of its own, weak-NNNN.bin and weaklabels-NNNN.bin,
      // in the cloud's and the labels' formats: nothing that reads the cloud (the fixes, the references, the twin
      // page) sees it; only a study that asks for it does, and counts a weak point when it was seen again
      tw.weak.push(t, odo, p.x, p.y, p.z, p.g ?? gy ?? NaN);
      tw.weakLabels.push(li + 1, li >= 0 ? byte(p.lconf) : 0, byte(p.dconf), flags);
      tw.counts.weak = (tw.counts.weak || 0) + 1;
      continue;
    }
    tw.cloud.push(t, odo, p.x, p.y, p.z, p.g ?? gy ?? NaN); n++; // p.g: the ground the page took under it (locate.js addDepth)
    tw.labels.push(li + 1, li >= 0 ? byte(p.lconf) : 0, byte(p.dconf), flags);
    if (li >= 0 || Number.isFinite(p.dconf) || p.spike || p.geoDepth || again) tw.labelled = true;
  }
  tw.counts.points += n;
  return n;
}

const TRACKING = { normal: 0, limited: 1, lost: 2 };
/** The camera's pose, at most every POSE_EVERY ms. -> true when kept */
export function addPose(tw, now, odo, pos, quat, tracking = 'normal') {
  if (!pos || !quat || now - tw.lastPose < POSE_EVERY) return false;
  tw.lastPose = now;
  tw.track.push(sec(tw, now), odo, pos.x, pos.y, pos.z, quat.x, quat.y, quat.z, quat.w, TRACKING[tracking] ?? 2);
  tw.counts.poses++;
  return true;
}

/** The angle between two orientations, degrees. */
export function turnDeg(a, b) {
  const d = Math.abs(a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w);
  return (2 * Math.acos(Math.min(1, d)) * 180) / Math.PI;
}
/** Is it time for a camera picture? */
export function wantKey(tw, now, pos, quat) {
  if (!pos || !quat || tw.counts.keys >= (tw.replayOf ? KEY_MAX_REPLAY : KEY_MAX)) return false;
  const k = tw.lastKey;
  if (!k) return true;
  if (now - k.now < KEY_EVERY) return false;
  return Math.hypot(pos.x - k.pos.x, pos.y - k.pos.y, pos.z - k.pos.z) >= KEY_MOVE || turnDeg(quat, k.quat) >= KEY_TURN;
}
/** A camera picture taken: its blob goes up as key-NNNN.jpg; its pose waits for the next keys-NNNN.json. */
export function addKey(tw, now, odo, pos, quat, { w, h, proj, view, t: ft = null }) {
  const name = `key-${String(tw.counts.keys).padStart(4, '0')}.jpg`;
  tw.lastKey = { now, pos: { ...pos }, quat: { ...quat } };
  // ft (2026-12-16): the camera frame's own time (ARCore's, ms), which the picture and its pose share exactly; `t` is the
  // page's clock when it kept the picture, a third of a second later in the middle. A recording's video runs on ft's
  // clock, so a picture can be found in it without searching (scan/tools/video_ref.py)
  tw.keys.push({ name, t: +sec(tw, now).toFixed(3), ...(ft != null ? { ft: +(+ft).toFixed(2) } : {}), odo: +odo.toFixed(3), w, h, proj: Array.from(proj, (v) => +v.toFixed(6)), view: Array.from(view, (v) => +v.toFixed(6)) });
  tw.camera = { w, h };
  tw.counts.keys++;
  return name;
}

/** Is it time to send what has piled up? */
export const flushDue = (tw, now) => now - tw.flushedAt >= FLUSH_EVERY && (tw.cloud.length || tw.track.length || tw.keys.length || tw.weak.length);

/** What has piled up, as parts to upload: [{ name, type, body }]; the piles are emptied. `live` is the state so far. */
export function flush(tw, now, live = null) {
  const out = [], pad = (n) => String(n).padStart(4, '0');
  if (tw.seq.cloud === 0 && tw.seq.track === 0 && !tw.metaSent) {
    out.push({ name: 'meta.json', type: 'application/json', body: JSON.stringify(metaOf(tw)) });
    tw.metaSent = true;
  }
  if (tw.cloud.length) {
    const k = pad(tw.seq.cloud++);
    out.push({ name: `cloud-${k}.bin`, type: 'application/octet-stream', body: Float32Array.from(tw.cloud).buffer });
    if (tw.labelled) out.push({ name: `labels-${k}.bin`, type: 'application/octet-stream', body: Uint8Array.from(tw.labels).buffer });
    tw.cloud = []; tw.labels = []; tw.labelled = false;
  }
  if (tw.weak.length) {
    const k = pad((tw.seq.weak = (tw.seq.weak || 0) + 1) - 1);
    out.push({ name: `weak-${k}.bin`, type: 'application/octet-stream', body: Float32Array.from(tw.weak).buffer });
    out.push({ name: `weaklabels-${k}.bin`, type: 'application/octet-stream', body: Uint8Array.from(tw.weakLabels).buffer });
    tw.weak = []; tw.weakLabels = [];
  }
  if (tw.track.length) { out.push({ name: `track-${pad(tw.seq.track++)}.bin`, type: 'application/octet-stream', body: Float32Array.from(tw.track).buffer }); tw.track = []; }
  if (tw.keys.length) { out.push({ name: `keys-${pad(tw.seq.key++)}.json`, type: 'application/json', body: JSON.stringify(tw.keys) }); tw.keys = []; }
  if (live) out.push({ name: 'live.json', type: 'application/json', body: JSON.stringify(live) });
  if (tw.camera && !tw.metaCamera) { out.push({ name: 'meta.json', type: 'application/json', body: JSON.stringify(metaOf(tw)) }); tw.metaCamera = true; }
  tw.flushedAt = now;
  tw.counts.parts += out.length;
  return out;
}
export const metaOf = (tw) => ({ walk: tw.walk, map: tw.map, ...(tw.replayOf ? { replayOf: tw.replayOf } : {}), ...(tw.kind ? { kind: tw.kind } : {}), ...(tw.without ? { without: tw.without } : {}), engine: tw.engine, depthType: tw.depthType || null, started: new Date(tw.started).toISOString(), camera: tw.camera, voxelM: VOXEL, cloudRecord: ['t', 'odo', 'x', 'y', 'z', 'ground'], labelRecord: ['label + 1 (0 none)', 'label confidence x 255', 'depth confidence x 255 (0 not given)', 'flags (1 spike, 2 geospatial depth, 4 weak: depth under the live confidence cut, 8 seen again from another place)'], labels: LABELS, trackRecord: ['t', 'odo', 'x', 'y', 'z', 'qx', 'qy', 'qz', 'qw', 'tracking'] });

/**
 * The state worth keeping as it stands: the lidar's kept fixes and the references' marks (each with its moment of
 * the walk), the pins and checks. From locate.js's L and walk.js's walk. Map places are the map's local metres.
 */
export function liveOf(L, w, extra = {}) {
  const r = (v) => (Number.isFinite(v) ? +v.toFixed(4) : null), xyz = (p) => (p ? { x: r(p.x), y: r(p.y), z: r(p.z) } : null);
  return {
    fixes: (L?.fixes || []).map((f) => ({ odo: r(f.odo), T: { theta: r(f.T.theta), tx: r(f.T.tx), ty: r(f.T.ty), s: r(f.T.s ?? 1) }, hits: r(f.hits), from: f.from || null })),
    holds: (L?.holds || []).map((h) => ({ odo0: r(h.odo0), odo1: r(h.odo1), T: { theta: r(h.T.theta), tx: r(h.T.tx), ty: r(h.T.ty), s: r(h.T.s ?? 1) }, vouched: h.vouched })),
    marks: (L?.marks || []).map((m) => ({ id: m.id, kind: m.kind, map: m.map, ar: m.ar, y: r(m.y), odo: r(m.odo), aim: r(m.aim), by: m.by || null, ...(m.w != null ? { w: m.w } : {}) })),   // aim, by: how far the crosshair was and what it hit (2026-11-09)
    pins: (w?.pins || []).map((p) => ({ name: p.name, kind: p.kind || null, at: xyz(p.at), anchorAt: xyz(p.anchorAt), odo: r(p.odo) })),   // kind: lib/things.js, what the pin is
    checks: (w?.checks || []).length,
    // where GPS put the phone, as the page took it (map metres, the phone's level position then, accuracy): the
    // after-the-walk fix's start when no references were marked; kept in the private twin bucket, never printed
    gps: L?.gps?.at ? { at: L.gps.at.map(r), phone: (L.gps.phone || []).map(r), acc: r(L.gps.acc) } : null,
    odo: r(w?.odo ?? 0),
    ...extra,
  };
}

/** A cloud part back as records: [{ t, odo, x, y, z, ground }]. */
export function readCloud(buf) {
  const f = new Float32Array(buf), out = [];
  for (let i = 0; i + CLOUD_REC <= f.length; i += CLOUD_REC) out.push({ t: f[i], odo: f[i + 1], x: f[i + 2], y: f[i + 3], z: f[i + 4], ground: f[i + 5] });
  return out;
}
/** A labels part back, beside its cloud part's records: [{ label, conf, depthConf, spike }] (null where none), or
 *  null when the part does not hold one quad per record. */
export function readLabels(buf, records) {
  const u = new Uint8Array(buf);
  if (u.length !== records * LABEL_REC) return null;
  const out = [];
  for (let i = 0; i < u.length; i += LABEL_REC) out.push({ label: u[i] ? LABELS[u[i] - 1] ?? null : null, conf: u[i] ? u[i + 1] / 255 : null, depthConf: u[i + 2] ? u[i + 2] / 255 : null, spike: !!(u[i + 3] & 1), geoDepth: !!(u[i + 3] & 2), weak: !!(u[i + 3] & 4), again: !!(u[i + 3] & 8) });
  return out;
}
/** A track part back as records: [{ t, odo, pos, quat, tracking }]. */
export function readTrack(buf) {
  const f = new Float32Array(buf), out = [];
  for (let i = 0; i + TRACK_REC <= f.length; i += TRACK_REC) out.push({ t: f[i], odo: f[i + 1], pos: { x: f[i + 2], y: f[i + 3], z: f[i + 4] }, quat: { x: f[i + 5], y: f[i + 6], z: f[i + 7], w: f[i + 8] }, tracking: ['normal', 'limited', 'lost'][f[i + 9]] || 'lost' });
  return out;
}

/* ------------------------------------------------------------ the viewer */


/**
 * How a moment of the walk goes onto the map, from what live.json kept: 'both' as the walk did it (the lidar fix
 * nearest in the walk, within FIX_REACH, else the references), 'refs' the references alone, 'fixes' the fixes alone.
 * -> (odo) => T or null
 */
export function placer(live, mode = 'both') {
  const L = newLocate();
  L.marks = (live?.marks || []).map((m) => ({ ...m }));
  L.fixes = (live?.fixes || []).map((f) => ({ ...f }));
  L.holds = (live?.holds || []).map((h) => ({ ...h }));
  L.legacy = !Array.isArray(live?.holds); // a walk saved before holds: placed by the nearest fix, as the page drew it then
  if (mode === 'refs') return (odo) => refFit(L, odo);
  if (mode === 'fixes') return (odo) => { const f = nearestFix(L, odo); return f && Math.abs(f.odo - odo) <= FIX_REACH ? f.T : null; };
  return (odo) => fitFor(L, odo);
}

/** What a point is, by its height over the ground the page took under it: the same bands as the match (locate.js). */
export const kindOf = (h) => (!Number.isFinite(h) ? 'other' : Math.abs(h) < 0.2 ? 'ground' : h > 0.4 && h < 2.4 ? 'stand' : h >= 2.4 && h < 12 ? 'high' : 'other');

/** The cloud on the map. -> { pts: Float32Array [e, n, h, kind 0 ground|1 stand|2 high|3 other] x N, placed, unplaced } */
export function placeCloud(records, place) {
  const out = new Float32Array(records.length * 4), K = { ground: 0, stand: 1, high: 2, other: 3 };
  let n = 0, unplaced = 0, lastOdo = NaN, T = null;
  for (const r of records) {
    if (r.odo !== lastOdo) { T = place(r.odo); lastOdo = r.odo; }
    if (!T) { unplaced++; continue; }
    const [e, nn] = apply(T, [r.x, -r.z]), h = r.y - r.ground;
    out[n * 4] = e; out[n * 4 + 1] = nn; out[n * 4 + 2] = h; out[n * 4 + 3] = K[kindOf(h)]; n++;
  }
  return { pts: out.subarray(0, n * 4), placed: n, unplaced };
}

/**
 * How well the phone's standing points line up with the lidar's solid cells: the share within 0.3 m and the median
 * distance. dist: { box, cell, W, H, data } (the worker's overlay.dist).
 */
export function lineUp(pts, dist) {
  const ds = [];
  for (let i = 0; i < pts.length; i += 4) {
    if (pts[i + 3] !== 1) continue;
    const c = Math.floor((pts[i] - dist.box[0]) / dist.cell), r = Math.floor((dist.box[3] - pts[i + 1]) / dist.cell);
    if (c < 0 || r < 0 || c >= dist.W || r >= dist.H) continue;
    ds.push(dist.data[r * dist.W + c]);
  }
  if (!ds.length) return { n: 0, within30cm: null, medianM: null };
  ds.sort((a, b) => a - b);
  return { n: ds.length, within30cm: ds.filter((d) => d <= 0.3).length / ds.length, medianM: ds[ds.length >> 1] };
}
