/**
 * THE GROUND AS ONE SURFACE, LAID OUT FOR THE COUNT OF HOLES (docs/TWIN-TUNING.md 6.124 (7); core session, 2027-01-01). Bench only. What the surface is, and which dot lies on it, is scan/public/ground-sheet.js's to say;
 * here it is written out dot by dot, in the file's order, for wall_looks.py. A map without the truer ground has no such choice on the page, and gets none here. A map made with the walk kept unread
 * (6.118 (8)) is refused, for how sure the other walks' dots are may rest on it.
 *
 *   node scan/tools/clear-view.mjs <folder> <name>=<mapcloud.bin> [...]      -> <name>.z (the height each dot is drawn at, whole cm, Int16) and <name>.on (1: pressed on the surface)
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { groundSheet } from '../public/ground-sheet.js';
import { truerGround } from '../public/together-ground.js';
import { leftWalks, readDots } from './ground-sheet.mjs';

const [dir, ...maps] = process.argv.slice(2);
if (!dir || !maps.length || maps.some((m) => !/^[a-z0-9]{1,20}=./.test(m))) { console.log('clear-view.mjs <folder> <name>=<mapcloud.bin> ...'); process.exit(1); }
mkdirSync(dir, { recursive: true });
for (const m of maps) {
  const name = m.slice(0, m.indexOf('='));
  try {
    const T = readDots(m.slice(m.indexOf('=') + 1)), out = leftWalks(T, []);      // (it refuses the walk kept unread by name)
    if (!truerGround(T.hdr)) { console.log(`  ${name}: made with today's ground, so the page has no one surface for it`); continue; }
    const G = groundSheet(T, { out }), raw = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength); writeFileSync(join(dir, `${name}.z`), raw(G.z)); writeFileSync(join(dir, `${name}.on`), raw(G.on));
    console.log(`  ${name}: the ground as one surface, ${G.on.reduce((s, v) => s + v, 0).toLocaleString('en-US')} dots pressed on it`);
  } catch (e) { console.log(/^(NOT A FILE|REFUSED)/.test(e.message) ? `  ${name}: ${e.message}` : `  ${name}: IT STOPPED (${e.name})`); process.exit(1); }
}
