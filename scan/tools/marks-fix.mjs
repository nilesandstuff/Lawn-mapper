/**
 * A WALK'S MISTAKEN CORNER MARKS TAKEN OUT (core session, 2026-12-09). The owner: "i accidentally mismarked a corner...
 * I immediately marked the correct corner and went back through the other 2 corners to mark them correctly... we should
 * add such a mechanism if we don't have one". The rule is scan/lib/refkeep.js misMarks: two marks of different corners
 * at one spot, the earlier the mistake. This takes such marks out of the walk's kept state (live.json `marks`) and
 * keeps them beside it (`voidMarks`, with why), so every tool that reads the walk's marks reads the sound ones. The
 * state it replaces is kept as a backup. Run on every walk S4 reads; a walk with no such mark is left untouched.
 *
 *   node scan/tools/marks-fix.mjs <walk> [dir] [dry]      dir: a local copy of the walk whose live.json is put right too
 *
 * Prints corner names, counts and distances only: no places, no map ids.
 */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { BUCKET, readObject, writeObject, walkOk } from './twin-r2.mjs';
import { soundMarks, misMarks, closingOf } from '../lib/refkeep.js';

const IN = 39.3701, FT = 3.28084;
const ftIn = (m) => { const i = Math.round(m * IN); return i < 24 ? `${i} in` : `${Math.floor(i / 12)} ft ${i % 12} in`; };

async function main() {
  const [walk, ...rest] = process.argv.slice(2);
  const dry = rest.includes('dry'), dir = rest.find((x) => x !== 'dry');
  if (!walkOk(walk)) throw new Error('which walk?');
  const key = `twins/${walk}/live.json`, old = await readObject(BUCKET, key).catch(() => null);
  if (!old) { console.log(`  ${walk}: no kept state; its corner marks not looked over.`); return; }
  let live; try { live = JSON.parse(old.toString()); } catch { console.log(`  ${walk}: its kept state does not read.`); return; }
  const mis = misMarks(live.marks || []);
  if (!mis.length) { console.log(`  ${walk}: ${(live.marks || []).length} corner marks, none a wrong corner tapped and put right (${(live.voidMarks || []).length} taken out before).`); return; }
  const before = closingOf(live.marks || [], live.pins || []);
  const s = soundMarks(live.marks);
  const after = closingOf(s.marks, live.pins || []);
  for (const x of mis) console.log(`  ${walk}: THE WRONG CORNER TAPPED: a mark of ${x.id} at ${Math.round((live.marks[x.i].odo || 0) * FT)} ft walked, ${x.odd ? `${ftIn(x.m)} from the nearest of this corner's other marks, which lie within ${ftIn(x.spreadM)} of one another` : x.on ? `${ftIn(x.m)} from where ${x.by} is marked and far from its own other marks` : `and ${x.by} marked ${ftIn(x.m)} from the same spot ${Math.round(x.walkedM * FT)} ft of walking later`} -> the mark of ${x.id} ${dry ? 'WOULD BE taken out' : 'TAKEN OUT'}.`);
  console.log(`    The walk's own closing with it: ${before ? `${ftIn(before.m)} out (${before.by})` : 'no reading'}; without it: ${after ? `${ftIn(after.m)} out (${after.by})` : 'no reading'}. ${s.marks.length} marks stand.`);
  if (dry) { console.log('    A dry run: nothing written.'); return; }
  const next = { ...live, marks: s.marks, voidMarks: [...(live.voidMarks || []), ...s.taken] };
  await writeObject(BUCKET, `twins/${walk}/backup/live-${Date.now()}.json`, old, 'application/json');
  await writeObject(BUCKET, key, Buffer.from(JSON.stringify(next)), 'application/json');
  if (dir && existsSync(join(dir, 'live.json'))) writeFileSync(join(dir, 'live.json'), JSON.stringify(next));
  console.log('    Kept: the walk\'s state without it; the mark is kept beside the others (voidMarks) and the state it replaced as a backup.');
}

if (process.argv[1] && process.argv[1].endsWith('marks-fix.mjs')) main().catch((e) => { console.log(`  Marks: ${e.message}`); });
