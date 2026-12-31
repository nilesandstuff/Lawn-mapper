/**
 * Get the co-op site ready to deploy: its database and photo bucket (made the
 * first time), the schema, the first officer's link, and wrangler.toml.
 *
 *   CUSTOM_DOMAIN=lawnmap.example.com node coop/tools/prepare.mjs   -> coop.example.com
 */
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const NAME = 'coop-maintenance';
const PHOTOS = 'coop-photos';
const coop = join(dirname(fileURLToPath(import.meta.url)), '..');

const wrangler = (...args) => execFileSync('npx', ['wrangler', ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
const why = (err) => String(err.stderr || err.stdout || err.message).trim().split('\n').slice(0, 6).join('\n');

export function domainFor(custom) {
  const parts = String(custom || '').trim().toLowerCase().split('.').filter(Boolean);
  return parts.length >= 3 ? `coop.${parts.slice(1).join('.')}` : null;
}

/** "Lawn Mapper <hello@example.com>" -> hello@example.com */
export const addressIn = (from) => String(from || '').match(/[^\s<>"@]+@[^\s<>"@]+\.[^\s<>"@]+/)?.[0] || '';

/** The statements in a file, comments off first: one may hold a semicolon. */
export const statements = (sql) => sql.replace(/--.*$/gm, '').split(';').map((s) => s.trim()).filter(Boolean);

export const wranglerFor = (domain, dbId, photos, address = '') => `# Written by coop/tools/prepare.mjs at deploy time. Not checked in.
name = "${NAME}"
main = "src/worker.js"
compatibility_date = "2025-09-01"
workers_dev = false
preview_urls = false

[triggers]
crons = ["5 * * * *"]

[vars]
ORIGIN = "https://${domain}"
MAIL_ADDRESS = "${address}"

[assets]
directory = "./public"

[[d1_databases]]
binding = "DB"
database_name = "${NAME}"
database_id = "${dbId}"
${photos ? `
[[r2_buckets]]
binding = "PHOTOS"
bucket_name = "${PHOTOS}"
` : ''}
[[routes]]
pattern = "${domain}"
custom_domain = true
`;

/** The first officer's link, by its hash. Only while there is no officer. */
export const firstInvite = (hash, now = Date.now()) => `INSERT OR IGNORE INTO invites (hash, kind, officer, max_uses, expires, created)
SELECT '${hash}', 'first', 1, 1, ${now + 30 * 86400000}, ${now} WHERE NOT EXISTS (SELECT 1 FROM users WHERE officer = 1);`;

function database() {
  const find = () => {
    const out = wrangler('d1', 'list', '--json');
    return JSON.parse(out.slice(out.indexOf('['), out.lastIndexOf(']') + 1)).find((d) => d.name === NAME)?.uuid;
  };
  let id = find();
  if (!id) { console.log('Making the database.'); wrangler('d1', 'create', NAME); id = find(); }
  if (!id) throw new Error('no database came back');
  return id;
}

function bucket() {
  try { wrangler('r2', 'bucket', 'info', PHOTOS); return true; } catch { /* not there yet */ }
  try { wrangler('r2', 'bucket', 'create', PHOTOS); return true; } catch (err) {
    console.log(`No photo bucket, so the site goes up without photos:\n${why(err)}`);
    return false;
  }
}

function main() {
  const domain = domainFor(process.env.CUSTOM_DOMAIN);
  if (!domain) throw new Error('CUSTOM_DOMAIN is not a subdomain, so there is no domain to use');
  const id = database();
  const photos = bucket();
  writeFileSync(join(coop, 'wrangler.toml'), wranglerFor(domain, id, photos, addressIn(process.env.MAIL_FROM)));
  const conf = ['--config', join(coop, 'wrangler.toml'), '--remote', '--yes'];
  wrangler('d1', 'execute', NAME, ...conf, `--file=${join(coop, 'schema.sql')}`);
  for (const s of statements(readFileSync(join(coop, 'migrations.sql'), 'utf8'))) {
    try { wrangler('d1', 'execute', NAME, ...conf, `--command=${s}`); } catch (err) {
      if (!/duplicate column/i.test(`${err.stderr}${err.stdout}`)) throw err;
    }
  }
  const hash = readFileSync(join(coop, 'first-officer.sha256'), 'utf8').trim();
  if (!/^[0-9a-f]{64}$/.test(hash)) throw new Error('first-officer.sha256 is not a hash');
  wrangler('d1', 'execute', NAME, ...conf, `--command=${firstInvite(hash)}`);
  console.log(`Ready for https://${domain}. Photos: ${photos ? 'on' : 'off'}.`);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  try { main(); } catch (err) { console.log(`Could not get ready to deploy:\n${why(err)}`); process.exit(1); }
}
