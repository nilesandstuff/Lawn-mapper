/**
 * WHAT THE BENCH PUTS BEFORE THE OWNER'S EYES (core session, 2026-12-31; scan/src/eyes.js, docs/SCAN-PLAN.md, the last
 * section): private files under eyes/<lot>/ in the twin bucket.
 *
 *   node scan/tools/eyes-r2.mjs put <first|second> <file>...    trial.json with its two maps, or walls.json with its one (docs/TWIN-TUNING.md 6.127 (10)), or questions.json, eaves.json, lines.json, pines.json
 *   node scan/tools/eyes-r2.mjs get <first|second> <dir> <name>...    (one that is not there is said, and no error)
 *   node scan/tools/eyes-r2.mjs drop <first|second> [walls]     the two maps on trial, and nothing else; or the map with its walls drawn, and nothing else
 *
 * WHAT THE OWNER SAID (looks.json, answers.json, eaves-said.json, lines-said.json, pines-said.json, walls-said.json) CAN BE READ HERE AND NEITHER WRITTEN NOR TAKEN AWAY.
 * Counts and sizes only are printed.
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';

const LOTS = ['first', 'second'], MAP = /^trial-[a-z0-9]{1,40}-[ab]\.bin$/, WALLS = /^walls-[a-z0-9]{1,40}\.bin$/;
export const mayPut = (n) => /^(trial|walls|questions|eaves|lines|pines)\.json$/.test(n) || MAP.test(n) || WALLS.test(n);
export const mayDrop = (n, walls = false) => (walls ? n === 'walls.json' || WALLS.test(n) : n === 'trial.json' || MAP.test(n));

/** store: { list(prefix) -> [names], read(key) -> bytes or null, write(key, bytes), drop(key) } */
export async function run([cmd, lot, ...rest], store, say = console.log) {
  if (!LOTS.includes(lot)) throw new Error('which lot: first or second');
  const pre = `eyes/${lot}/`, have = async () => (await store.list(pre)).map((k) => k.slice(pre.length));
  if (cmd === 'put') {
    const names = rest.map((f) => basename(f)); let bytes = 0;
    for (const n of names) if (!mayPut(n)) throw new Error(`${/^(looks|answers|eaves-said|lines-said|pines-said|walls-said)/.test(n) ? 'what the owner said is never written from here' : 'not a file of these'}: ${n}`);
    const at = names.indexOf('trial.json'), T = at < 0 ? null : JSON.parse(readFileSync(rest[at], 'utf8'));
    if (names.some((n) => MAP.test(n)) && !T) throw new Error('two maps go with their trial.json');
    if (T) for (const k of ['a', 'b']) if (!names.includes(T[k]?.file)) throw new Error('trial.json names a map that is not put with it');
    const w = names.indexOf('walls.json'), V = w < 0 ? null : JSON.parse(readFileSync(rest[w], 'utf8')); if (names.some((n) => WALLS.test(n)) !== !!V || (V && !(WALLS.test(V.file) && names.includes(V.file)))) throw new Error('walls.json and the map it names go together');
    // (the file that names the others goes last: a page opened in between finds the old pair whole)
    for (const f of [...rest].sort((a, b) => basename(a).endsWith('.json') - basename(b).endsWith('.json'))) {
      const b = readFileSync(f), n = basename(f);
      if (/^(questions|eaves|lines|pines)\.json$/.test(n)) { const was = await store.read(pre + n); if (was) await store.write(`eyes-backup/${lot}/${n.slice(0, -5)}-${Date.now()}.json`, was); }
      await store.write(pre + n, b); bytes += b.length;
    }
    if (T) for (const n of await have()) if (MAP.test(n) && !names.includes(n)) await store.drop(pre + n);
    if (V) for (const n of await have()) if (WALLS.test(n) && !names.includes(n)) await store.drop(pre + n);
    say(`Put before the owner's eyes, lot ${lot}: ${rest.length} files, ${(bytes / 1e6).toFixed(1)} MB.`);
  } else if (cmd === 'get') {
    const [dir, ...names] = rest; mkdirSync(dir, { recursive: true }); let got = 0;
    for (const n of names) { const b = await store.read(pre + n); if (b) { writeFileSync(join(dir, n), b); got++; } else say(`  not there: ${n}`); }
    say(`Read, lot ${lot}: ${got} of ${names.length} files.`);
  } else if (cmd === 'drop') {
    const walls = rest[0] === 'walls'; if (rest.length && !walls) throw new Error('drop <lot> [walls]');
    const gone = (await have()).filter((n) => mayDrop(n, walls)).sort((a, b) => b.endsWith('.json') - a.endsWith('.json')); for (const n of gone) await store.drop(pre + n);
    say(`${walls ? 'The map with its walls drawn' : 'The two maps on trial'} taken away, lot ${lot}: ${gone.length} files. What the owner said of ${walls ? 'it' : 'them'} is kept.`);
  } else throw new Error('eyes-r2: put|get|drop');
}

if (process.argv[1] && process.argv[1].endsWith('eyes-r2.mjs')) {
  const { API, BUCKET, account, deleteObject, list, readObject, writeObject } = await import('./twin-r2.mjs'), token = process.env.CLOUDFLARE_API_TOKEN;
  const store = { list: async (p) => (await list(`${API}/accounts/${await account(token)}/r2/buckets/${BUCKET}`, token, p)).map((o) => o.key), read: (k) => readObject(BUCKET, k), write: (k, b) => writeObject(BUCKET, k, b, /json$/.test(k) ? 'application/json' : 'application/octet-stream'), drop: (k) => deleteObject(BUCKET, k) };
  await run(process.argv.slice(2), store).catch((e) => { console.log(`eyes-r2: ${e.message}`); process.exit(1); });
}
