/**
 * A model kept in the twin bucket under models/ (model-put.mjs), fetched to a file.
 *   node scan/tools/model-get.mjs <name> <file>      models/<name> -> file
 * Sizes only.
 */
import { writeFileSync } from 'node:fs';
import { BUCKET, readObject } from './twin-r2.mjs';

const [name, file] = process.argv.slice(2);
if (!file || !/^[a-z0-9.-]{1,80}$/.test(name || '')) { console.log('model-get: which name, and what file?'); process.exit(1); }
const b = await readObject(BUCKET, `models/${name}`).catch(() => null);
if (!b) { console.log(`model-get: models/${name} is not there.`); process.exit(1); }
writeFileSync(file, b);
console.log(`Read: models/${name} (${(b.length / 1e6).toFixed(1)} MB).`);
