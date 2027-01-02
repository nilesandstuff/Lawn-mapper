/**
 * THE PAGE THAT ASKS THE OWNER ABOUT PLACES ON THEIR PHOTOS (scan/public/ask.html, ask-view.js, photo-stage.js; core
 * session, 2026-12-31): how a photo first stands, and that the page says nothing it must not. (The page itself was driven in
 * a browser at a phone's size on made-up photos: docs/SCAN-PLAN.md, the last section.) node scan/test/ask-page.test.js
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { restAt, held } from '../public/photo-stage.js';
import { ANSWERS, ASKED } from '../public/eyes-tools.js';

const stage = [344, 340], photo = [480, 1067], sq = (x0, y0, x1, y1) => [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]];
const where = (L, [u, v]) => [stage[0] / 2 + (u - L.cx) * photo[0] * L.s, stage[1] / 2 + (v - L.cy) * photo[1] * L.s];
for (const [say, o] of [['a small place in the middle', sq(.4, .5, .5, .55)], ['one in a corner', sq(.9, .95, .99, 1)], ['one as wide as the picture', sq(-1, .3, 2, .9)], ['a tall one', sq(.3, .05, .6, .95)], ['a sliver', sq(.5, .5, .5001, .5001)]]) {
  const L = restAt(stage, photo, o), w = photo[0] * L.s, all = o.flat().map(([u, v]) => where(L, [Math.min(1, Math.max(0, u)), Math.min(1, Math.max(0, v))]));
  assert.ok(all.every(([x, y]) => x > -1 && x < stage[0] + 1 && y > -1 && y < stage[1] + 1), `${say}: all of it that is on the photo can be seen at once`);
  assert.ok(w <= 3 * stage[0] + 1, `${say}: not so near that the owner cannot tell where it is`); if (w >= stage[0]) { const [l] = where(L, [0, 0]), [r] = where(L, [1, 1]); assert.ok(l <= 1e-6 && r >= stage[0] - 1e-6, `${say}: no empty edge where the photo could fill it`); }
}
assert.ok(restAt(stage, photo, sq(.4, .5, .5, .55)).s * photo[0] > 2 * stage[0], 'a small place is brought near');
assert.deepEqual(held(stage, photo, { s: 1e-3, cx: 3, cy: -1 }), { s: 1e-3, cx: 0.5, cy: 0.5 }, 'a photo smaller than the stage stands in its middle');

const read = (f) => readFileSync(new URL(`../public/${f}`, import.meta.url), 'utf8'), page = read('ask.html'), js = read('ask-view.js');
assert.match(page, /id="after" hidden/); assert.ok(!/map has|on trial/i.test(page.replace(/<!--.*?-->/gs, '')), 'what the maps have is told after the answer, never on the page before it');
for (const id of js.matchAll(/\$\('#([a-z-]+)'\)/g)) assert.ok(page.includes(`id="${id[1]}"`), `the page has #${id[1]}`);
assert.deepEqual(ANSWERS.floor.map(([k]) => k), ['deck', 'paving', 'lawn', 'loose', 'steps', 'thing', 'mixed', 'either', 'cant'], 'the same words in the same order, as the bench reads them (scan/tools/owner_truth.py)');
assert.match(read('../tools/owner_truth.py'), /WORD = dict\(deck=YES, paving=NO, lawn=NO, loose=NO, thing=NO\)/);
assert.deepEqual(ANSWERS.eave.map(([k]) => k), ['here', 'off', 'none', 'cant'], 'as the bench reads them (scan/tools/owner_eaves.py)'); assert.match(read('../tools/owner_eaves.py'), /SAYS = dict\(here="yes, here", off="yes, but off the line", none="no roof edge here", cant="can't tell"\)/);
assert.deepEqual(Object.keys(ASKED), Object.keys(ANSWERS)); assert.equal(ASKED.floor({}).q, 'What is the ground or floor in the outline?'); assert.match(ASKED.eave({ doubt: 9.4 }).more, /9 in each way.*may be wrong/);
assert.deepEqual(ANSWERS.line, ANSWERS.eave, 'the same question of the lines the map shows (6.121)'); assert.match(read('../tools/owner_lines.py'), /from owner_eaves import .*SAYS/); { const m = (doubts) => ASKED.line({ doubts, doubt: 7 }).more; assert.match(m([9, 5]), /\(5 to 9 in each way\).*inside them counts as here.*one or two perhaps on purpose/); assert.match(m([3, 3]), /\(3 in each way\).*up to 2 ft away, as off the line; farther, as no edge/); assert.match(m([20, 31]), /up to 3 ft/, 'never less than the dashes'); assert.match(m(undefined), /\(7 in/); assert.equal(ASKED.line({ doubts: [3, 3], cls: 'planted' }).more, m([3, 3]), 'which is never told'); assert.ok(!/planted|cls/.test(js + page)); }
{ const line = [[.4, .3], [.6, .3]], a = restAt(stage, photo, [line], 2.2); assert.ok(a.s * photo[0] <= 2.2 * stage[0] + 1e-6 && a.s * photo[0] > stage[0], 'a line is brought near, with the wall about it'); }
// the trees (6.125): the bench's own words, in any order; what the page and the log may say of why a crown was picked is nothing
{ const py = read('../tools/owner_pines.py'), TO = [...py.match(/^TO = dict\((.*?)\)/m)[1].matchAll(/(\w+)="/g)].map((x) => x[1]); assert.deepEqual([...ANSWERS.pine.map(([k]) => k), 'outline'].sort(), TO.sort()); assert.equal(ASKED.pine({}).mark, 'outline'); assert.equal(ASKED.pine({}).q, 'What is the outlined tree?'); { const a = { photos: [{ ft: 15.4 }, { ft: 28 }] }; assert.match(ASKED.pine(a).more, /about 15 ft from the phone\. Green showing through from behind it does not count/); assert.match(ASKED.pine(a, a.photos[1]).more, /about 28 ft/, 'the photo on show has its own distance'); assert.match(ASKED.pine({}).more, /^The nearest tree/); } assert.ok(!/labeller|group/.test(js + page)); assert.ok(ANSWERS.pine.every(([, t]) => t.length < 28), 'short enough for three in a row on a phone'); }
{ const a = restAt(stage, photo, sq(.4, .5, .56, .57), 4); assert.ok(a.s * photo[0] > 3.2 * stage[0], 'the nearer look is nearer than any outline opens'); }
const two = read('together.html'), tj = read('together-trial.js'); for (const id of tj.matchAll(/\$\('#([a-z-]+)'\)/g)) assert.ok(two.includes(`id="${id[1]}"`), `the switch's page has #${id[1]}`);
assert.ok(read('index.html').includes('id="eyes-wait" hidden') && read('index.html').includes('/eyes-wait.js'));
console.log('the page of questions: ok');
