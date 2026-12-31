// node scan/test/perf.test.js
import assert from 'node:assert/strict';
import { newPerf, hist, groupOf, resources, perfLines, paceSum } from '../lib/perf.js';

let failures = 0;
const check = (name, ok, detail = '') => { console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${ok || !detail ? '' : `\n      ${detail}`}`); if (!ok) failures++; };

{
  const h = hist(100);
  for (let i = 1; i <= 100; i++) h.add(i);
  check('a histogram gives the median and the 95th', h.q(0.5) === 50 && h.q(0.95) === 95 && h.max() === 100 && h.n() === 100);
  h.add(5000);
  check('a value past the top is kept as the top, and as the worst', h.q(1) === 100 && h.max() === 5000);
}
{
  let t = 0;
  const p = newPerf({ now: () => t });
  t = 1500; p.stage('map'); t = 4000; p.stage('lidar'); t = 9000; p.stage('map'); // said twice: the first stands
  // 100 frames 33 ms apart, each 5 ms of work; then one stall of 400 ms; then 10 at 80 ms
  let at = 10000;
  for (let i = 0; i < 100; i++) { p.frame(at, at + 5); at += 33; }
  at += 400; p.frame(at, at + 30);
  for (let i = 0; i < 10; i++) { at += 80; p.frame(at, at + 5); }
  t = at;
  // held still 2 s with 1 mm of noise a frame, then a 12 cm jump, then walking
  let s = 0;
  for (let i = 0; i < 60; i++) { p.pose([i % 2 ? 0.001 : 0, 1.5, 0], s); s += 1 / 30; }
  p.pose([0.12, 1.5, 0], s); s += 1 / 30;
  for (let i = 0; i < 30; i++) { p.pose([0.12 + i * 0.04, 1.5, 0], s); s += 1 / 30; }
  p.time('lidar shapes', 800); p.time('lidar shapes', 200);
  p.time('frame: drawing', 30); p.time('frame: drawing', 10); p.time('frame: top box', 60);
  p.uploadOpen();
  for (let i = 0; i < 9; i++) p.part(900, 30000, 'ok');
  p.part(5000, 30000, 'retry');
  t += 20000; p.uploadDone();
  const out = p.summary({ device: { cores: 8, memoryGb: 8, net: '4g' }, resources: {} });
  check('stages are seconds since the page began, the first saying kept', out.stagesS.map === 1.5 && out.stagesS.lidar === 4);
  check('frames: the usual gap, and the long ones counted', out.frames.n === 111 && out.frames.gapMs.median === 33 && out.frames.stalls === 1 && out.frames.gapMs.worst === 433 && Math.abs(out.frames.longShare - 11 / 110) < 0.01, JSON.stringify(out.frames));
  check('frames: the page\'s own work', out.frames.workMs.median === 5 && out.frames.workMs.worst === 30);
  check('jitter: a still phone\'s place, a millimetre a frame', out.jitter.stillMmPerFrame?.median === 1 && out.jitter.stillS >= 1, JSON.stringify(out.jitter));
  check('jitter: the jump is counted, walking is not', out.jitter.jumps === 1 && out.jitter.jumpWorstCm === 12, JSON.stringify(out.jitter));
  check('waits are counted with their longest', out.waits['lidar shapes'].n === 2 && out.waits['lidar shapes'].ms === 1000 && out.waits['lidar shapes'].longestMs === 800);
  check('upload: sends, what was taken, the time inside and from first to last', out.upload.sends === 10 && out.upload.ok === 9 && out.upload.retried === 1 && out.upload.kb === 270 && out.upload.wallS === 20 && out.upload.finished && out.upload.sendMs.median === 900, JSON.stringify(out.upload));
  const text = JSON.stringify(out);
  check('nothing in it the site would refuse (no coordinates, no addresses)', !/"(lng|lat|latitude|longitude|address)"/.test(text));
  const lines = perfLines(out);
  check('the lines say it in words', lines.length >= 8 && /median 33 ms/.test(lines[2]) && /1 jumps/.test(lines[3]) && /10 sends/.test(lines[6]), lines.join('\n'));
  check('a frame\'s parts are shared out, the biggest first', /top box 60% \(60\.0 ms a time x1, worst 60 ms\); drawing 40%/.test(lines[4]) && !/frame:/.test(lines[5]), lines[4]);
  check('an older walk says it was not measured', /not measured/.test(perfLines(null)[0]));
}
{
  check('a request is counted under a group, never its own name', groupOf('https://x.test/api/imagery?lng=1&lat=2') === 'photo' && groupOf('/vendor/a.wasm') === 'engine' && groupOf('/lib/perf.js') === 'page'
    && groupOf('/api/maps/model?id=5%20main%20st') === 'lidar model' && groupOf('/api/scan/twin?walk=1') === 'upload');
  const r = resources([
    { name: 'https://x.test/api/maps/model?id=secret', transferSize: 2_500_000, decodedBodySize: 2_500_000, duration: 4200 },
    { name: 'https://x.test/vendor/big.js', transferSize: 0, decodedBodySize: 900000, duration: 12 },
    { name: 'https://x.test/api/scan/twin?walk=1&part=a', transferSize: 300, duration: 900 },
  ]);
  check('downloads by group: size, time, and what the phone already had', r['lidar model'].kb === 2500 && r['lidar model'].slowestMs === 4200 && r.engine.cached === 1 && !r.upload && !JSON.stringify(r).includes('secret'), JSON.stringify(r));
}
// minute by minute: a walk that slows as it goes says so
{
  const P = newPerf({ now: () => 0 });
  let t = 0;
  for (; t < 60000; t += 33) P.frame(t, t + 10);            // minute 1: smooth, 10 ms of work
  for (; t < 120000; t += 400) P.frame(t, t + 30);          // minute 2: a stall every frame, 30 ms of work
  const f = P.summary().frames, m = f.byMinute;
  check('minute by minute: two minutes, the second all stalls', m.length === 2 && m[0].stalls === 0 && m[0].workMs === 10 && m[1].stalls > 100 && m[1].workMs === 30, JSON.stringify(m));
  check('and a line for it', perfLines(P.summary()).some((l) => l.startsWith('speed, minute by minute') && l.includes('2: ')), '');
}
// grown or slowed (2026-12-31): the four largest parts, the same four every minute, beside one fixed sum, the match's own thread, the app's parts and its heat
{
  const walk = (slowed, grown, heat) => {
    const P = newPerf({ now: () => 0 }); let t = 0;
    for (let m = 1; m <= 2; m++) {
      const k = m === 2 ? slowed : 1, g = m === 2 ? grown : 1;
      for (; t < m * 60000; t += 40) {
        for (const [part, ms] of [['a', 4 * k * g], ['b', 3 * k], ['c', 2 * k], ['d', 1 * k], ['e', 0.1 * k]]) P.time(`frame: ${part}`, ms);
        P.frame(t, t + 10 * k);
        if (t % 1000 === 0) P.pace(t % 7000 === 0 ? 90 : 1.2 * k);
        if (t % 5000 === 0) P.loop({ s: 5, n: 300, ms: { update: [300, 9000 * k, 9], depth: [20, 800 * k, 9], feet: [5, 100, 9], points: [5, 90, 9], geo: [5, 1, 0] }, ...(heat ? { heat: m, warm: 0.6 + 0.2 * m } : {}) }, t);
      }
      P.match(m === 2 ? 20000 : 4000);
    }
    return P.summary();
  };
  const one = (s, re) => perfLines(s).filter((l) => re.test(l)), slowed = walk(2, 1, true), grown = walk(1, 3, false), F = slowed.frames;
  check('the same four parts every minute, the largest of the whole walk first', F.partNames.join() === 'a,b,c,d' && F.byMinute[0].parts.join() === '4,3,2,1' && F.byMinute[1].parts.join() === '8,6,4,2', JSON.stringify(F.byMinute));
  check('a phone that slows: the fixed sum goes up with the parts, and one odd time does not show', F.byMinute[0].pace === 1.2 && F.byMinute[1].pace === 2.4 && F.byMinute[1].loop.each.join() === '6,8,2,1.8' && F.byMinute[1].matchS === 20 && F.byMinute[1].loop.heat === 2 && F.byMinute[1].loop.warm === 1, JSON.stringify(F.byMinute[1]));
  check('a part that grows: the sum stands', grown.frames.byMinute[1].parts.join() === '12,3,2,1' && grown.frames.byMinute[1].pace === 1.2);
  check('the lines for both', one(slowed, /four largest parts by the minute \(ms a frame: a \/ b \/ c \/ d\): 1: 4\/3\/2\/1; 2: 8\/6\/4\/2$/).length === 1 && one(slowed, /grown or slowed.*update \/ depth \/ feet \/ points; HEAT.*: 1: 1\.2; 4; 3\/4\/2\/1\.8; 1, 0\.8 \| 2: 2\.4; 20; 6\/8\/2\/1\.8; 2, 1$/).length === 1 && one(slowed, /two largest parts of a frame/).length === 0, one(slowed, /by the minute/).join('\n'));
  check('no heat said by an app that does not', one(grown, /grown or slowed/).length === 1 && !one(grown, /HEAT/).length);
  // a walk kept before this: its two largest parts, as they were printed
  const old = structuredClone(grown); delete old.frames.partNames; delete old.frames.loopNames; for (const b of old.frames.byMinute) { delete b.parts; delete b.pace; delete b.matchS; delete b.loop.each; }
  check('an older walk reads as it did', one(old, /two largest parts of a frame by the minute \(ms a frame\): 1: a 4 \+ b 3; 2: a 12 \+ b 3$/).length === 1 && !one(old, /grown or slowed/).length, one(old, /by the minute/).join('\n'));
  check('the sum is always the same sum', paceSum(1000) === paceSum(1000) && paceSum(1000) !== paceSum(1001));
}
// the stalls one by one, the tracking's jumps by the camera's clock, and the app's own loop (2026-12-07)
{
  const P = newPerf({ now: () => 0 });
  let t = 0;
  const fr = (gapBefore, work, part) => { t += gapBefore; P.time(`frame: ${part}`, work); P.frame(t, t + work); };
  fr(0, 10, 'drawing'); fr(33, 10, 'drawing');
  fr(33, 300, 'depth picture to points');   // a long frame
  fr(320, 10, 'drawing');                   // ...and the stall after it is the page's own frame work
  fr(33, 10, 'drawing');
  P.longTask(t + 12, 400);                  // the page busy with something else
  fr(450, 10, 'drawing');
  fr(33, 10, 'drawing');
  fr(900, 10, 'drawing');                   // nothing of the page's in it: the frame came late
  const f = P.summary().frames;
  check('three stalls, one of each kind', f.stalls === 3 && f.stallsBy.frame === 1 && f.stallsBy.other === 1 && f.stallsBy.idle === 1, JSON.stringify(f.stallsBy));
  check('each kept with what came before it', f.stallLog.length === 3 && f.stallLog[0].top === 'depth picture to points' && f.stallLog[0].workMs === 300 && f.stallLog[1].otherMs === 400 && f.stallLog[2].idleMs > 850, JSON.stringify(f.stallLog));
  check('the minute says its largest parts', f.byMinute[0].top[0][0] === 'depth picture to points', JSON.stringify(f.byMinute[0].top));
  // the camera's clock: walking 1.4 m/s is no jump, however late the page takes the frame; half a metre in 33 ms is
  P.cameraPose([0, 0, 0], 1000, t); P.cameraPose([0.05, 0, 0], 1033, t + 33); P.cameraPose([1.4, 0, 0], 2000, t + 1000);
  P.cameraPose([1.45, 0, 0], 2033, t + 1033); P.cameraPose([1.95, 0, 0], 2066, t + 1066);
  P.cameraPose(null, 2100, t + 1100); P.cameraPose([9, 0, 0], 2133, t + 1133);   // tracking lost between: nothing said
  const j = P.summary().jitter?.tracking;
  P.pose([0, 0, 0], 1);
  const j2 = P.summary().jitter.tracking;
  check('one jump by the camera\'s clock, and it came within 2 s of a stall', j2.jumps === 1 && j2.worstCm === 50 && j2.afterStall === 1, JSON.stringify(j2 || j));
  P.loop({ s: 5, n: 140, gap: [35, 180], over: [20, 3, 0], cam: [138, 99, 4, 2], sent: 120, busy: 18, ms: { update: [140, 14000, 40], depth: [25, 5000, 62] }, jumps: [[2066, 50, 33, 180]], jumpsAll: 1 }, t);
  P.loop({ s: 5, n: 150, gap: [33, 60], over: [2, 0, 0], cam: [150, 40, 0, 0], sent: 150, busy: 0, ms: { update: [150, 12000, 20] } }, t);
  const L = P.summary().loop;
  check('the app\'s loop adds up', L.n === 290 && L.perS === 29 && L.gapMax === 180 && L.over100 === 3 && L.camOver50 === 4 && L.busy === 18 && L.ms.update.ms === 2600 && L.ms.depth.longestMs === 62 && L.jumps[0].loopGapBeforeMs === 180, JSON.stringify(L));
  const lines = perfLines(P.summary());
  check('lines for all of it', lines.some((l) => /THE PAGE IDLE, the frame late from the app 1/.test(l)) && lines.some((l) => /the tracking's jumps .*: 1, the largest 50 cm; 1 within 2 s/.test(l)) && lines.some((l) => /THE APP'S OWN LOOP \(bridge 15\): 290 turns/.test(l)) && lines.some((l) => /50\/33 after 180/.test(l)), lines.slice(-8).join('\n'));
  check('nothing in it the site would refuse', !/"(lng|lat|latitude|longitude|address)"/.test(JSON.stringify(P.summary())));
}
console.log(failures ? `\n${failures} FAILED` : '\nperf: ok');
process.exit(failures ? 1 : 0);
