/**
 * WHAT IS WRITING TO R2 (core session, 2026-12-15). The owner's Cloudflare bill: "R2 Storage Class A Operations...
 * $9, 1.3M of billable usage". Class A is every write and every listing (a read is Class B). Cloudflare's own
 * analytics say which bucket and which kind of operation, day by day; this asks them (the deploy's token) and prints
 * counts only.
 *
 *   CLOUDFLARE_API_TOKEN=... node tools/r2-usage.mjs [days=35]
 */
const API = 'https://api.cloudflare.com/client/v4';
// developers.cloudflare.com/r2/pricing: Class A operations
const CLASS_A = new Set(['ListBuckets', 'PutBucket', 'ListObjects', 'PutObject', 'CopyObject', 'CompleteMultipartUpload', 'CreateMultipartUpload', 'LifecycleStorageTierTransition',
  'ListMultipartUploads', 'UploadPart', 'UploadPartCopy', 'ListParts', 'PutBucketEncryption', 'PutBucketCors', 'PutBucketLifecycleConfiguration']);
const token = process.env.CLOUDFLARE_API_TOKEN;
const days = Math.min(90, Number((process.argv[2] || '').replace('days=', '')) || 35);
const H = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

let account = process.env.CLOUDFLARE_ACCOUNT_ID;
if (!account) account = (await (await fetch(`${API}/accounts?per_page=5`, { headers: H })).json()).result?.[0]?.id;
if (!account) { console.log('No account for the token.'); process.exit(1); }

const gql = async (query, variables) => {
  const r = await fetch(`${API}/graphql`, { method: 'POST', headers: H, body: JSON.stringify({ query, variables }) });
  const j = await r.json().catch(() => null);
  if (!j || j.errors?.length) throw new Error((j?.errors || []).map((e) => e.message).join('; ').slice(0, 300) || `http ${r.status}`);
  return j.data.viewer.accounts[0];
};
const n = (x) => Math.round(x).toLocaleString('en-US');
const day = (d) => d.toISOString().slice(0, 10);
const now = new Date(), rows = [];
// a week at a time: the analytics answer a bounded span a question
for (let back = days; back > 0; back -= 7) {
  const from = new Date(now - back * 864e5), to = new Date(now - Math.max(0, back - 7) * 864e5);
  try {
    const a = await gql(`query($a: String!, $f: Time!, $t: Time!) { viewer { accounts(filter: { accountTag: $a }) {
      r2OperationsAdaptiveGroups(limit: 10000, filter: { datetime_geq: $f, datetime_lt: $t }) { sum { requests } dimensions { date actionType bucketName } } } } }`,
    { a: account, f: from.toISOString(), t: to.toISOString() });
    for (const g of a.r2OperationsAdaptiveGroups) rows.push({ date: g.dimensions.date, act: g.dimensions.actionType, bucket: g.dimensions.bucketName || '(none)', n: g.sum.requests });
  } catch (e) { console.log(`  ${day(from)} to ${day(to)}: not answered (${e.message})`); }
}
if (!rows.length) { console.log('Nothing answered: the token may not read the account\'s analytics.'); process.exit(0); }
const sum = (f) => rows.filter(f).reduce((s, r) => s + r.n, 0);
const A = (r) => CLASS_A.has(r.act);
console.log(`R2, THE LAST ${days} DAYS: Class A (writes and listings) ${n(sum(A))}; everything else (reads, deletes, heads) ${n(sum((r) => !A(r)))}. A month's first 1,000,000 Class A are free; after that $4.50 a million.`);
const by = (key, f) => { const m = new Map(); for (const r of rows.filter(f)) m.set(key(r), (m.get(key(r)) || 0) + r.n); return [...m].sort((x, y) => y[1] - x[1]); };
console.log('\nCLASS A BY BUCKET AND KIND:');
for (const [k, v] of by((r) => `${r.bucket}  ${r.act}`, A).slice(0, 25)) console.log(`  ${n(v).padStart(12)}  ${k}`);
console.log('\nCLASS A BY CALENDAR MONTH (the bill\'s own span) AND BUCKET:');
for (const [k, v] of by((r) => `${r.date.slice(0, 7)}  ${r.bucket}`, A).sort((x, y) => (x[0] < y[0] ? -1 : 1))) console.log(`  ${n(v).padStart(12)}  ${k}`);
console.log('\nCLASS A BY DAY (all buckets; the largest bucket that day):');
const days_ = by((r) => r.date, A).sort((x, y) => (x[0] < y[0] ? -1 : 1));
for (const [d, v] of days_) { const top = by((r) => r.bucket, (r) => A(r) && r.date === d)[0]; console.log(`  ${d}  ${n(v).padStart(10)}  ${top ? `${top[0]} ${n(top[1])}` : ''}`); }
console.log('\nEVERYTHING ELSE BY BUCKET AND KIND (Class B reads: 10,000,000 a month free):');
for (const [k, v] of by((r) => `${r.bucket}  ${r.act}`, (r) => !A(r)).slice(0, 12)) console.log(`  ${n(v).padStart(12)}  ${k}`);
