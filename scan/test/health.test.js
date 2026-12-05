import assert from 'node:assert/strict';
import { newHealth, noteHealth, healthSummary } from '../lib/health.js';

// a walk run at four depth pictures a second; fn(i, seconds) -> { holes, tracking }
function run(h, seconds, fn, t0 = 0) {
  const said = [];
  for (let i = 0; i <= seconds * 4; i++) { const r = noteHealth(h, { t: t0 + i * 250, ...fn(i, i / 4) }); if (r) said.push([Math.round(i / 4), r.kind]); }
  return said;
}

// a good walk says nothing at all, ever
{ const h = newHealth(); assert.deepEqual(run(h, 600, () => ({ holes: 0.07, tracking: true })), []); assert.equal(healthSummary(h).depthShare, 1); assert.equal(healthSummary(h).worst, 'ok'); }

// depth gone for a few seconds (a look at the sky) says nothing; gone for 15 s on end says so, once; back for 3 s takes it away
{
  const h = newHealth();
  const said = run(h, 120, (i, s) => ({ holes: (s >= 20 && s < 26) || (s >= 60 && s < 90) ? 1 : 0.1, tracking: true }));
  assert.deepEqual(said, [[75, 'depth'], [93, 'ok']]);
}

// THE DUSK WALK: depth for six seconds, then none. Told at 21 s how to get it back; told at two minutes it cannot be mapped
{
  const h = newHealth();
  const said = run(h, 300, (i, s) => ({ holes: s < 6 ? 0.1 : 1, tracking: true }));
  assert.deepEqual(said, [[21, 'depth'], [120, 'wasted']]);
  const sum = healthSummary(h); assert.ok(sum.depthShare < 0.05); assert.equal(sum.worst, 'wasted');
}

// a walk that lost its depth late, after minutes of good depth, is NOT called wasted: only told there is none now
{
  const h = newHealth();
  const said = run(h, 600, (i, s) => ({ holes: s < 400 ? 0.1 : 1, tracking: true }));
  assert.deepEqual(said, [[415, 'depth']]);
}

// tracking lost for 10 s on end is said; a blink is not; it goes when the phone finds its place
{
  const h = newHealth();
  const said = run(h, 100, (i, s) => ({ holes: 0.1, tracking: !((s >= 10 && s < 13) || (s >= 40 && s < 60)) }));
  assert.deepEqual(said, [[50, 'lost'], [60, 'ok']]);
  assert.equal(healthSummary(h).lostS, 23);
}

// moments with no new depth picture count for nothing; a long pause is not two minutes without depth
{
  const h = newHealth();
  noteHealth(h, { t: 0, holes: 0.1 }); noteHealth(h, { t: 250, holes: null }); noteHealth(h, { t: 500000, holes: 1 });
  assert.ok(h.without <= 2 && h.noDepthRun <= 2);
}
console.log('health: ok');
