/**
 * Print the walks kept on the site (scan/src/walks.js) to the workflow's log, newest first, so the session
 * reads them there and nobody copies and pastes (owner, 2026-11-01). Each walk: one line of what it measured,
 * then its JSON with the event list cut to the last 30. Distances and counts only, as kept.
 *
 *   node scan/tools/walks.mjs            the last 12
 *   N=3 node scan/tools/walks.mjs        the last 3
 */
import { execFileSync } from 'node:child_process';
import { DB_NAME, parseList } from './d1.mjs';
import { perfLines } from '../lib/perf.js';

const FT = 3.28084;
const ftIn = (m) => { const inch = Math.round(m * FT * 12); return inch < 12 ? `${inch} in` : `${Math.floor(inch / 12)} ft ${inch % 12} in`; };

/** One line per walk: engine, when, the walk, the pins' checks. */
export function headline(s) {
  const x = s.stats || {};
  const pins = (s.pins || []).map((p) => `${p.name}${p.anchored ? '*' : ''}:${(p.checks || []).map((c) => `${ftIn(c.offLevelM)}${c.offAnchorLevelM != null ? `/${ftIn(c.offAnchorLevelM)}` : ''}@${Math.round(c.walkedSinceM || 0)}m`).join(',') || '-'}`).join(' ');
  const tapes = (s.measures || []).filter((m) => m.shortBy != null).map((m) => `${(m.shortBy * 100).toFixed(1)}% short`).join(' ');
  const checks = (s.checks || []).map((c) => `${c.name}:${ftIn(c.errorM)} by ${c.by}${c.errorRefsM != null ? ` (refs ${ftIn(c.errorRefsM)})` : ''}`).join(' ');
  const fx = s.fix ? ` | fixes ${s.fix.fixes}/${s.fix.asks}` : '';
  const dt = s.depthType ? ` | depth ${s.depthType}` : '';
  return `${s.engine} ${s.when} ${Math.round((s.seconds || 0) / 60)} min, walked ${Math.round((x.walkedM || 0) * FT)} ft, losses ${x.losses}, resets ${x.resets}, fast turns ${x.fastTurns}${s.failed ? `, DID NOT START: ${s.failed}` : ''} | pins (as placed/anchored @ m walked since): ${pins || 'none'}${tapes ? ` | tape: ${tapes}` : ''}${checks ? ` | checks: ${checks}` : ''}${fx}${dt}`;
}

/**
 * A walk in a few lines (BRIEF=1, 2026-11-05: the owner's usage credits; the session reads these, not the 25,000-line
 * JSON). Counts and distances only, as kept.
 */
export function digest(s) {
  const x = s.stats || {}, f = s.fix || {}, L = f.asksLog || [];
  const med = (a) => { const b = a.filter(Number.isFinite).sort((p, q) => p - q); return b.length ? +b[b.length >> 1].toFixed(2) : null; };
  const top = (o, n = 4) => Object.entries(o || {}).sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, v]) => `${v} ${k}`).join('; ');
  const kept = L.filter((e) => e.kept), held = L.reduce((a, e) => { if (e.held) a[e.held] = (a[e.held] || 0) + 1; return a; }, {});
  const moves = L.map((e, i) => ({ e, i })).filter(({ e }) => e.held === 'moved' || e.held === 'first').map(({ e }) => `${e.held} at ${Math.round(e.odo)} m${e.agreeM != null ? ` (${e.agreeM} m from refs)` : ''}`);
  return [
    `id ${s.id} | ${s.recordOnly ? 'RECORD ONLY | ' : ''}tracked ${Math.round((x.trackedShare ?? 0) * 100)}% of ${x.frames ?? '?'} frames, limited ${x.limitedS ?? 0} s | depth ${s.depthType || '-'}`,
    `lidar: ${s.lidar?.error ? `ERROR ${s.lidar.error}` : `${s.lidar?.rule || 'none'}`}`,
    `fix: ${f.asks ?? 0} asks, ${f.fixes ?? 0} fixes, holds ${f.holds ?? '-'} (vouched ${f.holdsVouched ?? '-'}), what fixes did: ${JSON.stringify(held)}; refused: ${top(f.refused)}`,
    `asks: median standing ${med(L.map((e) => e.stand))}, high ${med(L.map((e) => e.high))}, ground ${med(L.map((e) => e.ground))}; kept fixes' distance from refs median ${med(kept.map((e) => e.agreeM))} m`,
    `hold changes: ${moves.join(', ') || 'none'}`,
    `marks: ${(s.references || []).map((r) => `${r.name}x${r.marks}`).join(' ') || 'no references'}; checks ${(s.checks || []).length}; pins ${(s.pins || []).length}: ${(s.pins || []).map((p) => p.name).join(' ')}`,
    `depth asked: ${s.rawAsked ? 'raw only' : 'raw, then smooth'}; got ${s.depthType || '-'}; holes ${s.depthFill ? `${Math.round(s.depthFill.holes * 100)}% of samples (past 8 m ${Math.round(s.depthFill.past8m * 100)}%${s.depthFill.weak != null ? `; under confidence ${s.depthFill.minConf}, dropped: ${Math.round(s.depthFill.weak * 100)}%` : ''}) over ${s.depthFill.frames} frames` : 'not measured'}`,
    `street view: ${s.geo ? `${s.geo.n} readings${s.geo.n ? `, ARCore's accuracy median ${s.geo.hacc} m (best ${s.geo.bestHacc ?? '-'}), heading median ${s.geo.yawAcc} deg (best ${s.geo.bestYawAcc ?? '-'})` : ''}${s.geo.firstS != null ? `; first after ${s.geo.firstS} s` : ''}${s.geo.waiting ? `; ${s.geo.waiting} frames waiting (${Object.entries(s.geo.states || {}).map(([k, v]) => `${k} ${v}`).join(', ')})` : ''}${s.geo.used != null ? `; searches started from it: ${s.geo.used}` : ''}` : 'none'}`,
    `semantics: ${s.semantics ? (s.semantics.on ? `on; ${s.semantics.cells ?? 0} depth cells labelled, ${Math.round((s.semantics.sure ?? 0) * 100)}% sure: ${Object.entries(s.semantics.by || {}).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${Math.round(v * 100)}%`).join(', ') || '-'}; sky cells with near depth ${s.semantics.skyWithNearDepth != null ? `${Math.round(s.semantics.skyWithNearDepth * 100)}%` : '-'} (high = the labels sit wrong, or sky through bare branches); grass points on the ground ${s.semantics.terrainOnGround != null ? `${Math.round(s.semantics.terrainOnGround * 100)}%` : '-'}, building points standing ${s.semantics.buildingStanding != null ? `${Math.round(s.semantics.buildingStanding * 100)}%` : '-'} (both high = the labels sit right); people/cars points dropped ${s.semantics.dropped ?? 0}${s.semantics.dims ? `; label image ${s.semantics.dims.w}x${s.semantics.dims.h} against depth ${s.semantics.dims.depthW}x${s.semantics.dims.depthH}, read by ${s.semantics.dims.byScreen ? 'screen position' : "the depth's frame"}` : ''}` : 'not on this phone or app') : 'not asked (Chrome, or an app before bridge 2)'}`,
    `app camera: ${s.app?.modes ? `camera ${s.app.camera}, ${s.app.image}${s.app.grabW ? `, pictures ${s.app.grabW} wide` : ''}; ARCore offers ${s.app.modes.length} modes (${s.app.modes.map((m) => `camera ${m.camera} ${m.image} / ${m.texture} at ${m.fps} fps${m.stereo && m.stereo !== 'DO_NOT_USE' ? `, stereo ${m.stereo}` : ''}`).join('; ')}); Geospatial Depth ${s.app.streetscape ? `on (${s.app.geoDepthPoints || 0} points past 25 m)` : `off${s.app.streetError ? ` (${s.app.streetError})` : ''}`}; ARCore recording ${s.app.recording ? 'on' : `off${s.app.recordError ? ` (${s.app.recordError})` : ''}`}${s.replayOf ? `; a ${s.kind || 'replay'}, walk ${s.replayOf}${s.without ? ` (the lighter run: without ${s.without.join(' and ')})` : ''}` : ''}` : 'not reported (app before 1.9)'}`,
    `depth spikes (one spot read near on a surface read far; recorded only): ${s.depthSpikes ? `${s.depthSpikes.flagged} of ${s.depthSpikes.cells} readings (${(s.depthSpikes.share * 100).toFixed(2)}%) in ${s.depthSpikes.pictures} pictures` : 'not kept'}`,
    `whole walk at once: ${s.walkFix ? `${s.walkFix.asks} tries, ${s.walkFix.ok} used${s.walkFix.firstOkM != null ? `, first at ${Math.round(s.walkFix.firstOkM * 3.281)} ft walked` : ''}${s.walkFix.share != null ? `; last ${Math.round(s.walkFix.share * 100)}% of the ground on the lidar's, margin ${(s.walkFix.margin * 100).toFixed(1)}%, over ${Math.round(s.walkFix.walkedM * 3.281)} ft` : ''}${s.walkFix.lastWhy ? `; last refusal: ${s.walkFix.lastWhy}` : ''}` : 'not tried'}`,
    `drift log: ${s.crumbs ? `${s.crumbs.n} anchors (${s.crumbs.held} held, ${s.crumbs.lost} lost, ${s.crumbs.refused} refused); ARCore moved them median ${s.crumbs.medianM} m, most ${s.crumbs.maxM} m (level ${s.crumbs.maxLevelM} m) at ${s.crumbs.worstOdo} m walked` : 'none'}`,
    `views: ${s.anchors ? `skyline in ${s.anchors.views.sky} and pavement in ${s.anchors.views.pave} of ${s.anchors.views.frames} pictures read; nudges ${s.anchors.nudges.sky} skyline, ${s.anchors.nudges.pave} pavement` : 'not kept'}`,
    `twin: ${s.twin ? `${s.twin.points} points, ${s.twin.keys} pictures, ${s.twin.poses} poses${s.twin.off ? `, OFF ${s.twin.off}` : ''}` : 'none'}`,
    ...(s.extras?.thermal ? [`thermal (dev only): ${s.extras.thermal.frames} frames, ${s.extras.thermal.poses ?? '-'} poses, ${s.extras.thermal.mb} MB, ${s.extras.thermal.references} references, ${s.extras.thermal.dropped} lost; setup ${s.extras.thermal.setup || '-'}; sky shots ${(s.extras.thermal.sky || []).join(', ') || 'none'}; sweeps ${s.extras.thermal.sweeps ?? 0}`] : []),
    ...(s.roofSights?.length ? [`roof sightings: ${sightLine(s.roofSights)}`] : []),
    ...(s.reference ? [`reference: ${s.reference}`] : []),
    ...(s.pointKinds ? [`points on the map: ${s.pointKinds}`] : []),
    ...perfLines(s.perf),
    `messages: ${(s.errors || []).slice(-12).join(' | ')}`,
  ];
}

/**
 * Each roof corner's sighting as the page logged it (app.js roofSights): every aim taken (how far up, and how far off
 * level its line reached the eave's height), then how the aims met. Distances and angles only.
 */
export function sightLine(rs) {
  return rs.map((r) => {
    const aims = (r.steps || []).filter((x) => x.upDeg != null).map((x) => `${x.upDeg} deg up, eave reached ${x.levelM} m off`).join(', ');
    const meets = (r.steps || []).filter((x) => x.sights != null).map((x) => `${x.sights} aims ${x.turnDeg} deg apart, lines ${x.missM} m apart, ${x.eaveOffM} m off the eave${x.why ? ` (${x.why})` : ''}`).join('; ');
    return `${r.name} ${r.ok ? 'marked' : `NOT marked (${r.why})`}: aims ${aims || '-'}; met ${meets || '-'}`;
  }).join(' | ');
}

/** The rows out of `wrangler d1 execute --json`. */
export function rowsOf(stdout) {
  const out = parseList(stdout);
  return out?.[0]?.results || [];
}

function main() {
  const n = Math.max(1, Math.min(50, Number(process.env.N) || 12));
  let stdout;
  try {
    stdout = execFileSync('npx', ['wrangler', 'd1', 'execute', DB_NAME, '--remote', '--json', `--command=SELECT id, at, engine, phone, json FROM walks ORDER BY at DESC LIMIT ${n}`], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  } catch (err) {
    console.log(`Could not read the walks (${String(err.stderr || err.message).split('\n')[0]}).`);
    process.exit(1);
  }
  const rows = rowsOf(stdout);
  console.log(`${rows.length} walk${rows.length === 1 ? '' : 's'} kept on the site (newest first).`);
  for (const r of rows) {
    let s = null; try { s = JSON.parse(r.json); } catch { /* raw */ }
    console.log('\n==============================================================');
    if (!s) { console.log(`${r.id}: unreadable JSON`); continue; }
    console.log(headline(s));
    if (process.env.BRIEF) { for (const line of digest(s)) console.log(`  ${line}`); continue; }
    console.log(JSON.stringify({ ...s, events: (s.events || []).slice(-30) }, null, 1));
  }
}

if (process.argv[1] && process.argv[1].endsWith('walks.mjs')) main();
