/**
 * THE WALK'S OWN STOPWATCH (owner, 2026-11-12: "should we set up some sort of in-house analytics so we can
 * measure the lag/jitter/load times/etc." -- "yes build it but I want you to be able to read the data").
 *
 * The first walk with roof corners was "pretty slow to open the first time", "laggy and jittery", shapes "would
 * sway, sometimes take awhile to render", and its upload did not finish before dark. None of that was measured, so
 * every fix would have been a guess. This counts, on the phone, and the numbers ride in the walk's summary
 * (scan/src/walks.js; task `walks` prints them): times, sizes and counts only -- no positions, no addresses, no
 * URLs (a request is counted under a group's name, never its own).
 *
 *   OPENING   stage(name): seconds since the page began, for the map, the lidar, the earlier walk, the AR
 *             session and its first frame; resources(entries): what was downloaded, by group.
 *   FRAMES    frame(start, end): the gap between frames (what the eye sees as lag) and how long the page's own
 *             work on a frame took (whether the lag is ours).
 *   JITTER    pose(position, seconds): how far the camera's place moves from frame to frame WHILE THE PHONE IS
 *             HELD STILL (a still phone whose place moves is a shape that sways), and the jumps (ARCore
 *             correcting itself in one frame).
 *   WAITS     time(name, ms): one-off waits worth a line (building the lidar's shapes, a fix's answer).
 *   GROWTH    pace(ms), match(ms), and the four largest parts by the minute (2026-12-31): whether a walk that slows down
 *             does more work as it goes, or the phone does the same work slower.
 *   UPLOAD    part(ms, bytes, outcome): each part's own send; uploadOpen()/uploadDone(): first part kept to the
 *             last one gone.
 *
 * Pure: the clock is handed in. summary() is plain numbers.
 */

const STILL_MPS = 0.05;      // slower than this for STILL_FOR_S: held still
const STILL_FOR_S = 0.7;
const JUMP_M = 0.05;         // further than this in one frame (under JUMP_DT_S apart): a jump
const JUMP_DT_S = 0.12;
const LONG_MS = 50;          // a frame gap past this is one the eye catches (under 20 a second)
const STALL_MS = 250;        // and past this the picture stood still
const STALL_LOG = 40;        // the longest stalls kept one by one
/* A JUMP OF THE PHONE'S TRACKING, on the camera's own clock (2026-12-07). The count above ("over 5 cm in one frame")
   is mostly walking: 5 cm in a 36 ms frame is 1.4 m/s. This one is a step no walker makes: over 15 cm between two
   camera frames under half a second apart, at over 3 m/s by ARCore's frame times, so a stall of the page (a late
   frame, far from the last) is not counted as one. */
const TJUMP_M = 0.15, TJUMP_MPS = 3, TJUMP_DT_S = 0.5, TJUMP_AFTER_MS = 2000;

/** A histogram of whole units up to `top`; percentiles without keeping every sample. */
export function hist(top) {
  const b = new Uint32Array(top + 1);
  let n = 0, max = 0, sum = 0;
  return {
    add(v) { if (!Number.isFinite(v) || v < 0) return; b[Math.min(top, Math.round(v))]++; n++; sum += v; if (v > max) max = v; },
    n: () => n,
    max: () => max,
    mean: () => (n ? sum / n : null),
    q(p) { if (!n) return null; let want = Math.max(1, Math.ceil(p * n)), i = 0; for (; i <= top; i++) { want -= b[i]; if (want <= 0) break; } return Math.min(i, top); },
  };
}

const r1 = (v) => (v == null ? null : +Number(v).toFixed(1));
const r2 = (v) => (v == null ? null : +Number(v).toFixed(2));

/* GROWN OR SLOWED (2026-12-31; docs/SCAN-PLAN.md 214). On the walk of 2026-12-30 every part of the page took twice as long
   from minute 6 on, and nothing kept could say whether there was more to do or the phone did it slower. So once a second
   the page does this one sum, always the same, and times it. If its middle time goes up as the walk goes on, the phone runs
   slower (heat, a power rule); if it does not and one part of a frame does, that part has grown. If it does not and every
   part goes up in step, something else has the processor: the sum is too short to be interrupted often, and stood still in
   the made-up walk (tools/page-walk.mjs) while every part took 1.6 times as long, on a computer shared with other work. About 1 ms a second. */
export const PACE_EVERY = 1000, PACE_TURNS = 200000;
export function paceSum(turns = PACE_TURNS) { let x = 88172645; for (let i = 0; i < turns; i++) { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; } return x; }
const PARTS_KEPT = 4;

/** A request's group: a name, never the URL. */
export function groupOf(name) {
  let path = '';
  try { path = new URL(name, 'https://x').pathname; } catch { return 'other'; }
  if (path.startsWith('/vendor/')) return 'engine';
  if (path.startsWith('/api/maps/model')) return 'lidar model';
  if (path.startsWith('/api/shade/lidar') || path.startsWith('/api/lidar')) return 'lidar';
  if (path.startsWith('/api/imagery')) return 'photo';
  if (path.startsWith('/api/scan/reference')) return 'earlier walk';
  if (path.startsWith('/api/scan/twin')) return 'upload';
  if (path.startsWith('/api/')) return 'api';
  if (/\.(js|mjs|html|css|wasm)$/.test(path) || path === '/') return 'page';
  return 'other';
}

/** PerformanceResourceTiming entries by group: how many, bytes over the air, how many came from the cache, the time. */
export function resources(entries) {
  const out = {};
  for (const e of entries || []) {
    const g = groupOf(e.name);
    if (g === 'upload') continue; // counted by part()
    const o = out[g] || (out[g] = { n: 0, kb: 0, cached: 0, ms: 0, slowestMs: 0 });
    o.n++;
    const bytes = Number(e.transferSize) || 0;
    o.kb += bytes / 1000;
    if (!bytes && (Number(e.decodedBodySize) || 0) > 0) o.cached++;
    const d = Number(e.duration) || 0;
    o.ms += d;
    if (d > o.slowestMs) o.slowestMs = d;
  }
  for (const o of Object.values(out)) { o.kb = Math.round(o.kb); o.ms = Math.round(o.ms); o.slowestMs = Math.round(o.slowestMs); }
  return out;
}

export function newPerf({ now = () => performance.now() } = {}) {
  const t0 = now();
  const stages = {};
  const gap = hist(1000), work = hist(500), still = hist(200), partMs = hist(60000);
  const times = {};
  let lastStart = null, frames = 0, long = 0, stalls = 0, firstFrameAt = null, lastFrameAt = null;
  let lastPos = null, lastT = null, stillFor = 0, jumps = 0, jumpMax = 0, stillS = 0;
  const up = { parts: 0, ok: 0, retry: 0, dropped: 0, bytes: 0, ms: 0, openedAt: null, doneAt: null };
  const bySend = { on: { gap: hist(1000), n: 0, stalls: 0, ms: 0 }, off: { gap: hist(1000), n: 0, stalls: 0, ms: 0 } };
  /* MINUTE BY MINUTE (2026-11-26; the owner: the stutters "seemed to have gotten worse as the walk progressed"): the
     frames, stalls and the page's own work in each minute of the walk, so a walk says whether it slows as it goes. */
  const MIN_TOP = 90, byMin = [];
  /* EACH STALL BY ITSELF (2026-12-07; the owner: "a decent amount of the jumps and drift are due to stutters"). The
     walks of December have stalls the page's frame work does not explain (work under 38 ms 19 times in 20, stalls of
     a second). For each gap over 250 ms: how long, how long the page worked on the frame BEFORE it and on what most,
     and how much of the gap the page was busy with something that is not a frame (a "long task" seen by the browser:
     a part made ready, a worker's answer, the collector). What is left of the gap the page sat idle: the frame came
     late from the app. The longest are kept one by one; all are counted by which of the three was the largest. */
  const stallLog = [], stallBy = { frame: 0, other: 0, idle: 0 };
  let prevWork = 0, prevTop = null, frameTop = null, frameTopMs = 0, longTasks = [];
  /* THE APP'S OWN LOOP (bridge 15, android LoopWatch.kt): its counts every 5 s, kept by the minute and in all. */
  const loopAll = { s: 0, n: 0, gapMax: 0, over: [0, 0, 0], cam: 0, camGapMax: 0, camOver50: 0, camSame: 0, sent: 0, busy: 0, ms: {}, jumps: [], jumpsAll: 0 };
  const tj = { n: 0, worst: 0, afterStall: 0, lastStallAt: null, lastT: null, lastP: null, list: [] };
  const minOf = (t) => { const m = Math.min(MIN_TOP - 1, Math.max(0, Math.floor((t - (firstFrameAt ?? t)) / 60000))); return byMin[m] || (byMin[m] = { n: 0, stalls: 0, workMs: 0, parts: {}, loop: null, tjumps: 0, pace: [], matchMs: 0 }); };
  const largest = (o, of) => Object.entries(o).sort((x, y) => of(y[1]) - of(x[1])).slice(0, PARTS_KEPT).map(([k]) => k);
  return {
    /** Seconds since the page began, kept under `name` the first time it is said. */
    stage(name) { if (stages[name] == null) stages[name] = r1((now() - t0) / 1000); },
    /** One frame: when the page began work on it and when it finished. */
    frame(start, end, sending = null) {
      frames++;
      if (firstFrameAt == null) firstFrameAt = start;
      if (lastStart != null) {
        const g = start - lastStart; gap.add(g); if (g > LONG_MS) long++; if (g > STALL_MS) stalls++;
        if (g > STALL_MS) {
          // the page's other work inside this gap: the long tasks that began after the last frame's work ended
          let other = 0;
          for (const [at, ms] of longTasks) if (at >= lastFrameAt - 1 && at < start) other += Math.min(ms, start - at);
          const idle = Math.max(0, g - prevWork - other);
          const why = prevWork >= other && prevWork >= idle ? 'frame' : other >= idle ? 'other' : 'idle';
          stallBy[why]++; tj.lastStallAt = start;
          const row = { atS: Math.round((start - firstFrameAt) / 1000), ms: Math.round(g), workMs: Math.round(prevWork), top: prevTop, otherMs: Math.round(other), idleMs: Math.round(idle) };
          if (stallLog.length < STALL_LOG) stallLog.push(row);
          else { let k = 0; for (let i = 1; i < stallLog.length; i++) if (stallLog[i].ms < stallLog[k].ms) k = i; if (stallLog[k].ms < row.ms) stallLog[k] = row; }
        }
        longTasks = longTasks.filter(([at, ms]) => at + ms > start - 100);
        /* WHILE A PART WAS ON ITS WAY, OR NOT (2026-11-24; the owner: "I'm wonder if the continuous upload during the
           walks is part of the problem with stuttering and jumps"): the same gaps, split by whether the outbox was
           sending when the frame began. A send is not the page's work on a frame, so the split is the only way to see it. */
        if (sending != null) { const b = sending ? bySend.on : bySend.off; b.gap.add(g); b.n++; if (g > STALL_MS) b.stalls++; b.ms += g; }
      }
      const mb = minOf(start); mb.n++; mb.workMs += end - start;
      if (lastStart != null && start - lastStart > STALL_MS) mb.stalls++;
      lastStart = start; lastFrameAt = end;
      work.add(end - start);
      prevWork = end - start; prevTop = frameTop; frameTop = null; frameTopMs = 0;
    },
    /** A task of the page's that is not a frame's work and held its thread (the browser's "long task": over 50 ms). */
    longTask(at, ms) { if (Number.isFinite(at) && Number.isFinite(ms)) { longTasks.push([at, ms]); if (longTasks.length > 200) longTasks.shift(); } },
    /** The camera's place by ARCore's own frame time (ms): the jumps no walker makes, and whether a stall came just before. */
    cameraPose(pos, tMs, nowMs) {
      if (!pos || !Number.isFinite(tMs)) { tj.lastP = null; return; }
      const p = Array.isArray(pos) ? pos : [pos.x, pos.y, pos.z];
      if (tj.lastP && tMs > tj.lastT) {
        const dt = (tMs - tj.lastT) / 1000, d = Math.hypot(p[0] - tj.lastP[0], p[1] - tj.lastP[1], p[2] - tj.lastP[2]);
        if (dt < TJUMP_DT_S && d > TJUMP_M && d / dt > TJUMP_MPS) {
          tj.n++; if (d > tj.worst) tj.worst = d;
          const after = tj.lastStallAt != null && nowMs - tj.lastStallAt <= TJUMP_AFTER_MS;
          if (after) tj.afterStall++;
          if (firstFrameAt != null) { minOf(nowMs).tjumps++; if (tj.list.length < 30) tj.list.push({ atS: Math.round((nowMs - firstFrameAt) / 1000), cm: Math.round(d * 100), dtMs: Math.round(dt * 1000), afterStall: after }); }
        }
      }
      tj.lastP = p; tj.lastT = tMs;
    },
    /** The app's own loop, timed by itself over the last few seconds (bridge 15). */
    loop(r, nowMs) {
      if (!r || !Number.isFinite(r.n)) return;
      const add = (o) => {
        o.s += r.s || 0; o.n += r.n; o.gapMax = Math.max(o.gapMax, r.gap?.[1] || 0);
        for (let i = 0; i < 3; i++) o.over[i] += r.over?.[i] || 0;
        o.cam += r.cam?.[0] || 0; o.camGapMax = Math.max(o.camGapMax, r.cam?.[1] || 0); o.camOver50 += r.cam?.[2] || 0; o.camSame += r.cam?.[3] || 0;
        o.sent += r.sent || 0; o.busy += r.busy || 0; o.jumpsAll += r.jumpsAll || 0;
        if (Number.isFinite(r.heat)) o.heat = Math.max(o.heat ?? 0, r.heat); if (Number.isFinite(r.warm)) o.warm = Math.max(o.warm ?? 0, r.warm);      // (bridge 15 of a later app: how hot the phone says it is)
        for (const [k, v] of Object.entries(r.ms || {})) { const m = o.ms[k] || (o.ms[k] = [0, 0, 0]); m[0] += v[0]; m[1] += v[1] / 10; m[2] = Math.max(m[2], v[2]); }
      };
      add(loopAll);
      for (const j of r.jumps || []) if (loopAll.jumps.length < 40) loopAll.jumps.push({ tMs: j[0], cm: j[1], dtMs: j[2], loopGapBeforeMs: j[3] });
      if (firstFrameAt != null) { const mb = minOf(nowMs); add(mb.loop || (mb.loop = { s: 0, n: 0, gapMax: 0, over: [0, 0, 0], cam: 0, camGapMax: 0, camOver50: 0, camSame: 0, sent: 0, busy: 0, ms: {}, jumpsAll: 0 })); }
    },
    /** How long the one fixed sum (paceSum) took just now, ms. */
    pace(ms) { if (Number.isFinite(ms) && firstFrameAt != null) minOf(lastStart).pace.push(ms); },
    /** The match to the earlier walk came back from its own thread after `ms`: a wait like the others, and by the minute it ended in. */
    match(ms) { if (!Number.isFinite(ms)) return; this.time('the match to the earlier walk, in a thread of its own', ms); if (firstFrameAt != null) minOf(lastStart).matchMs += ms; },
    /** The camera's place this frame ([x, y, z] metres, seconds). */
    pose(pos, t) {
      if (!pos || !Number.isFinite(t)) return;
      const p = Array.isArray(pos) ? pos : [pos.x, pos.y, pos.z];
      if (lastPos && t > lastT) {
        const dt = t - lastT, d = Math.hypot(p[0] - lastPos[0], p[1] - lastPos[1], p[2] - lastPos[2]);
        if (dt < JUMP_DT_S && d > JUMP_M) { jumps++; if (d > jumpMax) jumpMax = d; stillFor = 0; }
        else if (dt < 0.5 && d / dt < STILL_MPS) { stillFor += dt; if (stillFor >= STILL_FOR_S) { still.add(d * 1000); stillS += dt; } }
        else stillFor = 0;
      }
      lastPos = p; lastT = t;
    },
    /** A one-off wait: the count, the total and the longest under `name`. */
    time(name, ms) {
      if (!Number.isFinite(ms)) return; const o = times[name] || (times[name] = { n: 0, ms: 0, longestMs: 0 }); o.n++; o.ms += ms; if (ms > o.longestMs) o.longestMs = ms;
      // a frame's part: also by the minute (what grows as a walk goes on), and the largest of this frame (what a stall was)
      if (name.startsWith('frame: ') && firstFrameAt != null) {
        const k = name.slice(7), mb = minOf(lastStart ?? firstFrameAt); mb.parts[k] = (mb.parts[k] || 0) + ms;
        if (ms > frameTopMs) { frameTopMs = ms; frameTop = k; }
      }
    },
    uploadOpen() { if (up.openedAt == null) up.openedAt = now(); up.doneAt = null; },
    uploadDone() { if (up.openedAt != null && up.doneAt == null) up.doneAt = now(); },
    /** One part's own send. */
    part(ms, bytes, outcome) {
      up.parts++; up.ms += ms; partMs.add(ms);
      if (outcome === 'ok') { up.ok++; up.bytes += bytes || 0; } else if (outcome === 'drop') up.dropped++; else up.retry++;
    },
    summary(extra = {}) {
      const walkS = firstFrameAt != null && lastFrameAt != null ? (lastFrameAt - firstFrameAt) / 1000 : 0;
      const wall = up.openedAt != null ? ((up.doneAt ?? now()) - up.openedAt) / 1000 : null;
      // the four parts that took the most in the whole walk, the same four every minute: the page's own, and the app's loop's
      const mine = {}; for (const [k, o] of Object.entries(times)) if (k.startsWith('frame: ')) mine[k.slice(7)] = o.ms;
      const partNames = largest(mine, (v) => v), loopNames = largest(loopAll.ms, (v) => v[1]), mid = (a) => (a.length ? r2(a.slice().sort((x, y) => x - y)[a.length >> 1]) : null);
      return {
        stagesS: { ...stages },
        frames: frames ? {
          n: frames, perS: walkS > 0 ? r1(frames / walkS) : null,
          gapMs: { median: gap.q(0.5), p95: gap.q(0.95), p99: gap.q(0.99), worst: Math.round(gap.max()) },
          longShare: gap.n() ? +(long / gap.n()).toFixed(3) : null, stalls,
          workMs: { median: work.q(0.5), p95: work.q(0.95), worst: Math.round(work.max()) },
          partNames, loopNames,
          byMinute: Array.from(byMin, (b) => (b ? { n: b.n, stalls: b.stalls, workMs: r1(b.workMs / Math.max(1, b.n)), tjumps: b.tjumps || 0,
            // the two largest parts of the page's frame work this minute, ms a frame
            top: Object.entries(b.parts || {}).sort((x, y) => y[1] - x[1]).slice(0, 2).map(([k, v]) => [k, r1(v / Math.max(1, b.n))]),
            parts: partNames.map((k) => r1((b.parts[k] || 0) / Math.max(1, b.n))), pace: mid(b.pace), ...(b.matchMs ? { matchS: r1(b.matchMs / 1000) } : {}),
            loop: b.loop ? { n: b.loop.n, perS: b.loop.s > 0 ? r1(b.loop.n / b.loop.s) : null, gapMax: b.loop.gapMax, over100: b.loop.over[1], cam: b.loop.cam, camOver50: b.loop.camOver50, camGapMax: b.loop.camGapMax, busy: b.loop.busy, jumps: b.loop.jumpsAll,
              top: Object.entries(b.loop.ms).sort((x, y) => y[1][1] - x[1][1]).slice(0, 2).map(([k, v]) => [k, r1(v[1] / Math.max(1, b.loop.n)), v[2]]),
              each: loopNames.map((k) => (b.loop.ms[k]?.[0] ? r1(b.loop.ms[k][1] / b.loop.ms[k][0]) : null)), ...(b.loop.heat != null ? { heat: b.loop.heat } : {}), ...(b.loop.warm != null ? { warm: r2(b.loop.warm) } : {}) } : null,
          } : { n: 0, stalls: 0, workMs: null })),
          stallsBy: stalls ? { ...stallBy } : null,
          stallLog: stallLog.slice().sort((x, y) => x.atS - y.atS),
          workShare: walkS > 0 && work.n() ? +((work.mean() * work.n()) / (walkS * 1000)).toFixed(2) : null,
          bySend: bySend.on.n + bySend.off.n ? Object.fromEntries(['on', 'off'].map((k) => [k, { n: bySend[k].n, s: Math.round(bySend[k].ms / 1000), gapMedian: bySend[k].gap.q(0.5), gapP95: bySend[k].gap.q(0.95), stallsPerMin: bySend[k].ms > 0 ? r1(bySend[k].stalls / (bySend[k].ms / 60000)) : null }])) : null,
        } : null,
        jitter: lastPos ? {
          stillS: Math.round(stillS), stillMmPerFrame: still.n() ? { median: still.q(0.5), p95: still.q(0.95), worst: Math.round(still.max()) } : null,
          jumps, jumpWorstCm: jumps ? Math.round(jumpMax * 100) : null,
          // by the camera's own clock: steps no walker makes
          tracking: tj.lastT != null ? { jumps: tj.n, worstCm: tj.n ? Math.round(tj.worst * 100) : null, afterStall: tj.afterStall, list: tj.list } : null,
        } : null,
        loop: loopAll.n ? {
          s: Math.round(loopAll.s), n: loopAll.n, perS: loopAll.s > 0 ? r1(loopAll.n / loopAll.s) : null, gapMax: loopAll.gapMax, over50: loopAll.over[0], over100: loopAll.over[1], over250: loopAll.over[2],
          cam: loopAll.cam, camPerS: loopAll.s > 0 ? r1(loopAll.cam / loopAll.s) : null, camGapMax: loopAll.camGapMax, camOver50: loopAll.camOver50, camSame: loopAll.camSame,
          sent: loopAll.sent, busy: loopAll.busy,
          ms: Object.fromEntries(Object.entries(loopAll.ms).map(([k, v]) => [k, { n: v[0], ms: Math.round(v[1]), longestMs: v[2] }])),
          jumpsAll: loopAll.jumpsAll, jumps: loopAll.jumps,
        } : null,
        waits: Object.fromEntries(Object.entries(times).map(([k, o]) => [k, { n: o.n, ms: Math.round(o.ms), longestMs: Math.round(o.longestMs) }])),
        upload: up.parts ? {
          sends: up.parts, ok: up.ok, retried: up.retry, refused: up.dropped, kb: Math.round(up.bytes / 1000),
          sendMs: { median: partMs.q(0.5), p95: partMs.q(0.95), worst: Math.round(partMs.max()) },
          inSendsS: Math.round(up.ms / 1000), wallS: wall == null ? null : Math.round(wall), finished: up.doneAt != null,
          kbPerS: up.ms > 0 ? r1(up.bytes / up.ms) : null,
        } : null,
        ...extra,
      };
    },
  };
}

/** The stalls one by one, the tracking's jumps, and the app's own loop (2026-12-07): lines for the log. */
export function stallLines(p) {
  const f = p?.frames, out = [];
  if (f?.stallsBy) {
    const b = f.stallsBy;
    out.push(`speed, the stalls by what the larger part of each was: the page's work on the frame before ${b.frame}, the page's other work (not a frame) ${b.other}, THE PAGE IDLE, the frame late from the app ${b.idle}`);
    const log = (f.stallLog || []).slice().sort((x, y) => y.ms - x.ms).slice(0, 12);
    if (log.length) out.push(`speed, the longest stalls (at min:s, ms; the frame before ms and its largest part; other work ms; idle ms): ${log.map((r) => `${Math.floor(r.atS / 60)}:${String(r.atS % 60).padStart(2, '0')} ${r.ms} (${r.workMs}${r.top ? ` ${r.top}` : ''}; ${r.otherMs}; ${r.idleMs})`).join(', ')}`);
  }
  if (f?.partNames?.length) {
    out.push(`speed, the page's four largest parts by the minute (ms a frame: ${f.partNames.join(' / ')}): ${f.byMinute.map((b, i) => `${i + 1}: ${b.parts ? b.parts.map((v) => v ?? '-').join('/') : '-'}`).join('; ')}`);
    const M = f.byMinute, hot = M.some((b) => b.loop?.heat != null || b.loop?.warm != null), matched = M.some((b) => b.matchS), app = f.loopNames?.length > 0;
    out.push(`speed, grown or slowed, by the minute (ms for ONE FIXED SUM: up, the phone runs slower; not up but every part above is, something else has the processor; one part alone is, that part has grown${matched ? '; s of matching to the earlier walk in its own thread' : ''}${app ? `; the app's own four largest, ms a time: ${f.loopNames.join(' / ')}` : ''}${hot ? '; HEAT, 0 none to 6, and the phone\'s own share of where it slows itself, 1 = there' : ''}): ${M.map((b, i) => `${i + 1}: ${b.pace ?? '-'}${matched ? `; ${b.matchS ?? 0}` : ''}${app ? `; ${b.loop?.each ? b.loop.each.map((v) => v ?? '-').join('/') : '-'}` : ''}${hot ? `; ${b.loop?.heat ?? '-'}, ${b.loop?.warm ?? '-'}` : ''}`).join(' | ')}`);
  } else if (f?.byMinute?.some((b) => b.top?.length)) out.push(`speed, the page's two largest parts of a frame by the minute (ms a frame): ${f.byMinute.map((b, i) => `${i + 1}: ${(b.top || []).map(([k, v]) => `${k} ${v}`).join(' + ') || '-'}`).join('; ')}`);
  const t = p?.jitter?.tracking;
  if (t) out.push(`speed, the tracking's jumps (over 15 cm between two camera frames at over 3 m/s by the camera's own clock): ${t.jumps}${t.jumps ? `, the largest ${t.worstCm} cm; ${t.afterStall} within 2 s after a stall of the page${t.list?.length ? `; (min:s cm): ${t.list.slice(0, 20).map((j) => `${Math.floor(j.atS / 60)}:${String(j.atS % 60).padStart(2, '0')} ${j.cm}${j.afterStall ? '*' : ''}`).join(', ')}` : ''}` : ''}`);
  const L = p?.loop;
  if (L) {
    const parts = Object.entries(L.ms || {}).sort((a, b) => b[1].ms - a[1].ms);
    out.push(`speed, THE APP'S OWN LOOP (bridge 15): ${L.n} turns in ${L.s} s, ${L.perS ?? '?'} a second; turns over 50 ms apart ${L.over50}, over 100 ms ${L.over100}, over 250 ms ${L.over250}, the longest ${L.gapMax} ms; the camera's own frames ${L.cam} (${L.camPerS ?? '?'} a second), over 50 ms apart ${L.camOver50}, the longest ${L.camGapMax} ms; a turn with no new camera frame ${L.camSame}; frames handed to the page ${L.sent}, not handed because the page still had the last ${L.busy}`);
    out.push(`speed, where the app's loop goes (ms a time x times, longest): ${parts.map(([k, o]) => `${k} ${(o.ms / Math.max(1, o.n)).toFixed(1)} x${o.n}, ${o.longestMs}`).join('; ')}`);
    if (f?.byMinute?.some((b) => b.loop)) out.push(`speed, the app's loop by the minute (turns a second / turns over 100 ms apart / the camera's frames over 50 ms apart / the longest camera gap ms / jumps; its two largest parts ms a turn): ${f.byMinute.map((b, i) => (b.loop ? `${i + 1}: ${b.loop.perS ?? '?'}/${b.loop.over100}/${b.loop.camOver50}/${b.loop.camGapMax}/${b.loop.jumps}${(b.loop.top || []).slice(0, 2).map(([k, v]) => ` ${k} ${v}`).join(' +')}` : `${i + 1}: -`)).join('; ')}`);
    out.push(`speed, the app's own count of jumps (every camera frame): ${L.jumpsAll}${L.jumps?.length ? `; cm over ms, and the loop's longest gap in the 2 s before (ms, 0 none over 100): ${L.jumps.slice(0, 20).map((j) => `${j.cm}/${j.dtMs} after ${j.loopGapBeforeMs}`).join(', ')}` : ''}`);
  }
  return out;
}

/** The numbers in a few lines, for the walk's card and the workflow's log. */
export function perfLines(p) {
  if (!p) return ['speed: not measured (a walk from before 2026-11-12)'];
  const s = p.stagesS || {}, f = p.frames, j = p.jitter, u = p.upload, d = p.device || {};
  const res = Object.entries(p.resources || {}).map(([k, o]) => `${k} ${o.n} files ${o.kb} KB${o.cached ? ` (${o.cached} from the phone's cache)` : ''} ${(o.ms / 1000).toFixed(1)} s, slowest ${(o.slowestMs / 1000).toFixed(1)} s`).join('; ');
  // the frame's parts (keys "frame: ..."): each one's share of the page's work, its usual cost and its worst
  const parts = Object.entries(p.waits || {}).filter(([k]) => k.startsWith('frame: ')).sort((a, b) => b[1].ms - a[1].ms);
  const partsMs = parts.reduce((t, [, o]) => t + o.ms, 0);
  const where = parts.map(([k, o]) => `${k.slice(7)} ${partsMs ? Math.round((100 * o.ms) / partsMs) : 0}% (${(o.ms / Math.max(1, o.n)).toFixed(1)} ms a time x${o.n}, worst ${o.longestMs} ms)`).join('; ');
  const waits = Object.entries(p.waits || {}).filter(([k]) => !k.startsWith('frame: ')).map(([k, o]) => `${k} x${o.n} ${(o.ms / 1000).toFixed(1)} s (longest ${(o.longestMs / 1000).toFixed(1)} s)`).join('; ');
  return [
    `speed, opening (seconds after the page began): ${Object.entries(s).map(([k, v]) => `${k} ${v}`).join(', ') || 'nothing marked'}`,
    `speed, downloads: ${res || 'none seen'}`,
    `speed, frames: ${f ? `${f.n} at ${f.perS ?? '?'} a second; gap between frames median ${f.gapMs.median} ms, 95% under ${f.gapMs.p95}, 99% under ${f.gapMs.p99}, worst ${f.gapMs.worst}; ${Math.round((f.longShare || 0) * 100)}% of gaps over ${LONG_MS} ms, ${f.stalls} stalls over ${STALL_MS} ms; the page's own work a frame median ${f.workMs.median} ms, 95% under ${f.workMs.p95}, worst ${f.workMs.worst} (${Math.round((f.workShare || 0) * 100)}% of the walk's time)` : 'no frames'}`,
    ...(f?.bySend ? [`speed, frames while a part was being sent / while none was: ${['on', 'off'].map((k) => { const b = f.bySend[k]; return b.n ? `${b.s} s, gap median ${b.gapMedian} ms, 95% under ${b.gapP95}, ${b.stallsPerMin} stalls over ${STALL_MS} ms a minute` : 'none'; }).join(' / ')}`] : []),
    ...(f?.byMinute?.length > 1 ? [`speed, minute by minute (frames / stalls / the page's work a frame, ms): ${f.byMinute.map((b, i) => `${i + 1}: ${b.n}/${b.stalls}/${b.workMs ?? '-'}`).join(', ')}`] : []),
    `speed, jitter: ${j ? `${j.stillMmPerFrame ? `held still ${j.stillS} s, its place moved median ${j.stillMmPerFrame.median} mm a frame, 95% under ${j.stillMmPerFrame.p95}, worst ${j.stillMmPerFrame.worst}` : 'never held still long enough to say'}; ${j.jumps} jumps over ${JUMP_M * 100} cm in one frame${j.jumps ? ` (worst ${j.jumpWorstCm} cm)` : ''}` : 'no poses'}`,
    `speed, where a frame's time goes: ${where || 'not timed'}`,
    `speed, waits: ${waits || 'none timed'}`,
    `speed, upload${p.uploadsHeld ? ' (HELD until the walk ended, as asked)' : ''}: ${u ? `${u.sends} sends (${u.ok} taken, ${u.retried} to try again, ${u.refused} refused), ${u.kb} KB; a send median ${u.sendMs.median} ms, 95% under ${u.sendMs.p95}, worst ${u.sendMs.worst}; ${u.inSendsS} s inside sends${u.wallS != null ? `, ${u.wallS} s from the first part kept to ${u.finished ? 'the last gone' : 'now (NOT finished)'}` : ''}; ${u.kbPerS ?? '?'} KB a second while sending` : p.uploadsByApp ? 'handed to the app, which sends it in the background (not timed here)' : 'nothing sent'}`,
    `speed, phone: ${d.cores ?? '?'} cores, ${d.memoryGb ?? '?'} GB, connection ${d.net ?? '?'}${d.downMbps != null ? ` ${d.downMbps} Mbps` : ''}${d.heapMb != null ? `, page memory ${d.heapMb} MB` : ''}`,
    ...stallLines(p),
  ];
}
