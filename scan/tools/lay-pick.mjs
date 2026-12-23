/**
 * WHICH OF THE WALKS' PLACINGS IS TAKEN, OR NONE (core session, 2026-12-23; lay-walks.sh, docs/TWIN-TUNING.md 6.23). walk_graph.py solves a map's walks
 * more than one way; each says whether it believes itself, and how far apart the held-out photo ties, which that solve never saw,
 * still stand. Of the believed ones whose every walk has a file that can be read (a walk it leaves out says so in it), the one whose held-out ties stand nearest on 80% (the
 * halves of the lot, where there were too few ties to hold out) is copied to <work>/graph. None: exit 1, and nothing is there.
 *
 *   node scan/tools/lay-pick.mjs <work> <name>,<name> <walk>...
 */
import { cpSync, existsSync, readFileSync } from 'node:fs';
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
  const h = g.held_out_photos, off = h?.n >= 60 ? h.after?.[1] : null, by = Number.isFinite(off) ? 'held-out photo ties' : 'the halves of the lot';
  return { ok: true, off: Number.isFinite(off) ? off : g.halves_in?.[0] ?? Infinity, by };
}
/** the names in order -> the one to take, or null. (One judged by held-out ties goes before one that could not be.) */
export function pick(solves) {
  const ok = solves.filter((s) => s.ok), tied = ok.filter((s) => s.by === 'held-out photo ties'), of = tied.length ? tied : ok;
  return of.reduce((a, s) => (!a || s.off < a.off ? s : a), null);
}
if (process.argv[1]?.endsWith('lay-pick.mjs')) {
  const [work, names, ...walks] = process.argv.slice(2), all = names.split(',').map((name) => ({ name, ...solveOf(join(work, `graph-${name}`), walks) })), got = pick(all);
  const say = all.map((s) => `${s.name}: ${s.ok ? `${s.off.toFixed(1)} in by ${s.by}` : s.why}`).join('; ');
  if (!got) { console.log(`THE WALKS LAID ON ONE ANOTHER: not believed (${say}); left as the map has them.`); process.exit(1); }
  cpSync(join(work, `graph-${got.name}`), join(work, 'graph'), { recursive: true });
  console.log(`THE WALKS LAID ON ONE ANOTHER: ${got.name} is taken (${say}).`);
  if (!existsSync(join(work, 'graph', 'graph.json'))) process.exit(1);
}
