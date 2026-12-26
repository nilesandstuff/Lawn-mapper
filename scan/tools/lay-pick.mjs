/**
 * WHICH OF THE WALKS' PLACINGS IS TAKEN, OR NONE (core session, 2026-12-23; lay-walks.sh, docs/TWIN-TUNING.md 6.23). walk_graph.py solves a map's walks
 * more than one way; each says whether it believes itself, and how far apart the held-out photo ties, which that solve never saw,
 * still stand. Of the believed ones whose every walk has a file that can be read (a walk it leaves out says so in it), the one is taken that
 * leaves the map's walks nearest one another on 80%: its held-out ties for the share of the walking it moves, today's for the rest (the
 * halves of the lot, where there were too few ties to hold out). It is copied to <work>/graph. None: exit 1, and nothing is there.
 *
 *   node scan/tools/lay-pick.mjs <work> <name>,<name> <walk>...
 *   node scan/tools/lay-pick.mjs --take <walk dir> <graph dir> <walk>     the graph's placing of one walk put in its folder (onref.json; the reference's own
 *                                 kept beside it, onref-map.json). exit 0: the walk stands by a laid placing over tonight's zero; 3: it does not
 *   node scan/tools/lay-pick.mjs --one-zero <laid.txt> <walk dir>...      of the walks laid on earlier nights, only those whose heights are over
 *                                 ONE zero, the most of them, are left in the list: the ground and the phone's reference take the list's walks as one
 */
import { cpSync, existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const read = (f) => { try { return JSON.parse(readFileSync(f, 'utf8')); } catch { return null; } };
/** -> { ok, why, off: inches } of one solve in its folder */
export function solveOf(dir, walks) {
  const g = read(join(dir, 'graph.json')); if (!g) return { ok: false, why: 'it did not finish' };
  if (g.believe !== true) return { ok: false, why: 'not believed' };
  let laid = 0;
  for (const w of walks) {
    const o = read(join(dir, `graph-${w}.json`));
    if (!o || !(o.windows || []).every((x) => [x.c, x.M?.theta, x.M?.tx, x.M?.ty, x.M?.s ?? 1, x.up ?? 0].every(Number.isFinite))) return { ok: false, why: `walk ${w} has no placing that can be read` };
    if (o.by === 'the walks together' && !o.out && !o.refused && o.windows?.length) laid++;      // ("out", "refused": this walk stays where the map has it)
  }
  if (!laid) return { ok: false, why: 'it places no walk' };
  // what the MAP would then have: the share of the walking it moves stands as its held-out ties do, the rest as today's (2026-12-23: by the ties
  // alone the loose solve was a hair better, and moved a third of the second lot's walking where the stiff one moved nine tenths)
  // (THE WORD join, 2026-12-25: `share` then counts what an earlier night laid and the solve let stand, `stands` says how much that is, and the solve has reckoned itself what the map would have, tie by tie: `would`)
  const stands = Number.isFinite(g.stands_in) ? Math.min(1, Math.max(0, g.stands_in)) : 0, h = g.held_out_photos, tied = h?.n >= 60 && Number.isFinite(h.after?.[1]) && Number.isFinite(h.maps?.[1]), part = Number.isFinite(g.share_in) ? Math.min(1, Math.max(0, g.share_in)) : 1;
  return { ok: true, share: part, stands, by: tied ? 'held-out photo ties' : 'the halves of the lot', off: tied ? (stands && Number.isFinite(h.would?.[1]) ? h.would[1] : part * h.after[1] + (1 - part) * h.maps[1]) : g.halves_in?.[0] ?? Infinity };
}
/** the names in order -> the one to take, or null. (One judged by held-out ties goes before one that could not be.) */
export function pick(solves) {
  const ok = solves.filter((s) => s.ok), tied = ok.filter((s) => s.by === 'held-out photo ties'), of = tied.length ? tied : ok;
  return of.reduce((a, s) => (!a || s.off < a.off ? s : a), null);
}
const LAID = 'the walks together', VOTE = "its photos, from the phone's own trail";      // (trail_start.py)
/** One walk's file from the graph, put where the move reads it. -> true when the walk then stands by a laid placing over the graph's zero */
export function take(dir, graphDir, walk) {
  const f = (n) => join(dir, n), o = read(f('onref.json')) || {}, m = read(f('onref-map.json')) || {}, n = read(join(graphDir, `graph-${walk}.json`)) || {}, zero = (read(join(graphDir, 'graph.json')) || {}).zero;
  // (A WALK STARTED BY THE PHOTOS' VOTE, none of it sure enough to be called laid, 2026-12-26, walk_graph.py by_vote: it goes where the solve has it with the others it is tied to, and is not counted among the laid)
  if (n.by === VOTE && o.by === VOTE && !n.out && !n.refused && n.windows?.length && n.zero === zero) { writeFileSync(f('onref.json'), JSON.stringify(n)); return false; }
  // (a walk the graph left out keeps today's: laid only when that is an earlier night's, over the same zero)
  if (n.by !== LAID || n.refused || !n.windows?.length || (n.zero ?? 0) !== (zero ?? 0)) return false;
  if (!n.out) {
    if (o.by !== LAID) writeFileSync(f('onref-map.json'), JSON.stringify(o));
    writeFileSync(f('onref.json'), JSON.stringify({ ...n, n: o.n ?? m.n, worstM: o.worstM ?? m.worstM, closing: o.closing ?? m.closing ?? null, ...(o.photos ? { photos: o.photos } : {}) }));      // (photos: it came by its photos, photo_place.py: what no laying takes of it has no place, walk_graph.py as_today)
  }
  return true;
}
/** [{ id, zero }] -> the ids over the zero most of them are over */
export const oneZero = (walks) => { const by = new Map(); for (const w of walks) by.set(w.zero ?? 0, [...(by.get(w.zero ?? 0) || []), w.id]); return [...by.values()].sort((a, b) => b.length - a.length)[0] || []; };

if (process.argv[1]?.endsWith('lay-pick.mjs') && process.argv[2] === '--take') process.exit(take(...process.argv.slice(3, 6)) ? 0 : 3);
else if (process.argv[1]?.endsWith('lay-pick.mjs') && process.argv[2] === '--one-zero') {
  const [file, ...dirs] = process.argv.slice(3), ids = readFileSync(file, 'utf8').split(/\s+/).filter(Boolean), at = (id) => read(join(dirs.find((d) => d.endsWith(`-${id}`)) || '.', 'onref.json')) || {};
  const keep = oneZero(ids.map((id) => ({ id, zero: at(id).zero })));
  if (keep.length < ids.length) console.log(`  ${ids.length - keep.length} of the ${ids.length} walks laid on earlier nights stand over another height than the rest: not taken as one with them.`);
  writeFileSync(file, keep.length ? `${keep.join('\n')}\n` : '');
} else if (process.argv[1]?.endsWith('lay-pick.mjs')) {
  const [work, names, ...walks] = process.argv.slice(2), all = names.split(',').map((name) => ({ name, ...solveOf(join(work, `graph-${name}`), walks) })), got = pick(all);
  const say = all.map((s) => `${s.name}: ${s.ok ? `${s.off.toFixed(1)} in by ${s.by}, ${s.stands ? `${Math.round(100 * s.stands)}% of the walking stands where an earlier night laid it and ${Math.round(100 * (s.share - s.stands))}% is laid on it` : `${Math.round(100 * s.share)}% of the walking moved`}` : s.why}`).join('; ');
  if (!got) { console.log(`THE WALKS LAID ON ONE ANOTHER: not believed (${say}); left as the map has them.`); process.exit(1); }
  cpSync(join(work, `graph-${got.name}`), join(work, 'graph'), { recursive: true });
  console.log(`THE WALKS LAID ON ONE ANOTHER: ${got.name} is taken (${say}).`);
  if (!existsSync(join(work, 'graph', 'graph.json'))) process.exit(1);
}
