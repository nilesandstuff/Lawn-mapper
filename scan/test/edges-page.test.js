/**
 * scan/public/edges-tools.js (the roof edges on the photos, core session, 2026-12-28), and that what the owner draws is
 * never lost to a stale write, through the site's own route (src/twin.js X-If-Version).
 *   node scan/test/edges-page.test.js [<edgelook-undersides.json | edgelook-carry.json | edgelook-missed.json> ..]     (files eave_look.py made, read as the page reads them)
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { KINDS, kindsOf, ownOn, readLook, sayOf, whyOf, lineSay, near, merged, mineOf, countOf, idOf, saveChanges } from '../public/edges-tools.js';
import { twin, checkPart } from '../src/twin.js';

// a tool's file, read with care
{
  assert.equal(readLook(null), null); assert.equal(readLook({ photos: 3 }), null);
  const L = readLook({ v: 1, tool: 'lines', say: 's', photos: [{ key: 'key-0001.jpg', t: 3, why: 'w', shapes: [
    { kind: 'placed', pts: [[0, 0], [1, 1]], ft: 12.34, photos: 3, say: 'x' }, { kind: 'constructor', pts: [[0, 0], [1, 0]] },
    { kind: 'alone', pts: [[0, 0]] }, { kind: 'wall', pts: [[0, 0], [1, 0], [1, 1]] }, { kind: 'mine', pts: [[0, 0], [1, 0], null, [NaN, 1]] }, null] }, null, { why: 'no key' }] });
  assert.equal(L.photos.length, 1);
  assert.deepEqual(L.photos[0].shapes.map((s) => s.kind), ['placed', 'other', 'wall', 'other'], 'a kind not known, or not a tool\'s to give, is another thing\'s; one point is no line');
  assert.deepEqual(L.photos[0].shapes[2].pts[3], [0, 0], 'the wall\'s outline closed');
  assert.equal(L.photos[0].shapes[3].pts.length, 2);
}
// the words
{
  const on = Object.fromEntries(Object.entries(KINDS).map(([k, K]) => [k, K.on]));
  assert.ok(on.placed && on.alone && on.height && on.other && !on.faint && !on.wall && !on.lidar);
  assert.deepEqual(sayOf({ shapes: [] }, on), { none: true, head: 'Nothing found here.', text: '' });
  const f = sayOf({ shapes: [{ kind: 'faint' }, { kind: 'wall' }, { kind: 'lidar' }] }, on);
  assert.ok(f.none && /1 bit of line/.test(f.text), 'thrown away pieces and guides are not a finding');
  assert.match(sayOf({ shapes: [{ kind: 'placed' }] }, { ...on, placed: false }).text, /1 hidden/);
  const c = sayOf({ shapes: [{ kind: 'cable' }, { kind: 'other' }] }, on); assert.ok(c.none && /^No roof edge found/.test(c.head) && /2 lines seen and not used/.test(c.text));
  // pieces are counted, not edges; and one that this photo does not show is not said to be here
  const P = (kind, away = false) => ({ kind, away });
  assert.equal(sayOf({ shapes: [...Array(6).fill(P('placed')), P('alone'), P('height')] }, on).head, 'Sure roof edge here, in 6 pieces, and 2 pieces not sure.');
  assert.equal(sayOf({ shapes: [P('height')] }, on).head, 'Roof edge seen here in 1 piece, none sure.');
  const a = sayOf({ shapes: [P('placed', true), P('placed', true), P('other')] }, on); assert.ok(a.none && a.head === 'The tool saw no roof edge in this photo.' && /^2 pieces that other photos show are drawn thinner/.test(a.text));
  const m = sayOf({ shapes: [P('placed'), P('alone', true)] }, on); assert.ok(!m.none && m.head === 'Sure roof edge here, in 1 piece.' && /^1 more piece that other photos show is drawn thinner/.test(m.text));
  // what edges.py says of a line (edges_look.py draw): nothing twice
  const said = '2.0 ft out from the wall; 17 of 18 photos agree', gone = `${said}; this photo has no piece of it, it is drawn where it should be`;
  assert.deepEqual(readLook({ photos: [{ key: 'k', shapes: [said, gone].map((say) => ({ kind: 'placed', pts: [[0, 0], [1, 1]], say })) }] }).photos[0].shapes.map((s) => s.away), [false, true]);
  assert.equal(lineSay({ kind: 'placed', ft: 17.4, photos: 17, say: said }).text, '2.0 ft out from the wall; 17 of 18 photos agree. About 17 ft from the camera.');
  assert.equal(lineSay({ kind: 'placed', ft: 17.4, photos: 17, say: gone }).text, '2.0 ft out from the wall; 17 of 18 photos agree. About 17 ft from the camera. This photo does not show it: it is drawn where the other photos put it.');
  assert.equal(lineSay({ kind: 'placed', ft: 14.2, photos: 3, say: 'the long eave' }).text, 'The long eave. About 14 ft from the camera. 3 photos agree on it.');
  assert.equal(lineSay({ kind: 'alone', ft: null, photos: 1, say: '' }).text, '1 photo shows it.');
  assert.equal(lineSay({ kind: 'lidar', ft: null, photos: null, say: "The lidar's roof edge, for comparison only." }).text, '');
  assert.deepEqual(whyOf('building wall, 28 ft long; fence wall; and 2 walls more'), { first: 'Building wall, 28 ft long', more: ['Fence wall', 'And 2 walls more'] }); assert.deepEqual(whyOf(''), { first: '', more: [] });
}
// the tool that finds trunks has words of its own (trunk_blind.py draw): no roof edge is spoken of
{
  const on = Object.fromEntries(Object.entries(KINDS).map(([k, K]) => [k, K.on])), away = { kind: 'alone', away: true };
  const a = sayOf({ shapes: [{ kind: 'placed' }, { kind: 'other' }, away] }, on, 'trunks'); assert.ok(!a.none && a.head === '2 upright things found here, 1 by another walk too.' && /^1 that other photos show is drawn thinner/.test(a.text));
  assert.ok(sayOf({ shapes: [] }, on, 'trunks').none && sayOf({ shapes: [away] }, on, 'trunks').none);
  const say = "something upright, about 10 in thick; 7 photos agree, of the 9 that could see it from within 13 ft; of 3 other walks that came near, 1 shows it and 0 look through it; this photo has no piece of it, it is drawn where it should be";
  const l = lineSay({ kind: 'placed', ft: 11.2, photos: 7, say }, 'trunks'); assert.ok(/another walk shows it too|another walk shows too/.test(l.head) && /^Something upright, about 10 in thick; 7 photos agree, .*This photo does not show it/.test(l.text) && l.text.match(/photos agree/g).length === 1 && !/roof/i.test(l.head + l.text));
  assert.equal(kindsOf('lines'), KINDS); assert.ok(!['placed', 'alone', 'other'].some((k) => /roof/i.test(kindsOf('trunks')[k].long)) && !checkPart('w', 'edgelook-trunks.json').error);
  // the finder by the photos alone (trunk_stripes.py draw) says the same three kinds: no word of them may claim that one walk found it, nor say twice how many photos agree
  const by = "something upright, about 9 in thick; 41 photos show it, of the 60 that look its way; found again without this one's help by 3 of the 4 walks asked, and 0 look past it; the photos' own labels call it a tree";
  const L = readLook({ v: 1, tool: 'trunks', photos: [{ key: 'k', shapes: ['placed', 'alone', 'other'].map((kind) => ({ kind, pts: [[0, 0], [1, 1]], ft: 14.2, photos: 41, say: by })) }] }), T = kindsOf(L.tool);
  assert.equal(sayOf(L.photos[0], on, L.tool).head, '3 upright things found here, 1 by another walk too.');
  assert.equal(lineSay(L.photos[0].shapes[0], L.tool).text, "Something upright, about 9 in thick; 41 photos show it, of the 60 that look its way; found again without this one's help by 3 of the 4 walks asked, and 0 look past it; the photos' own labels call it a tree. About 14 ft from the camera.");
  assert.ok(!/only this walk/i.test(T.alone.long) && /not counted/.test(T.other.long) && new Set([T.placed.name, T.alone.name, T.other.name]).size === 3 && T.cable && T.faint);
}
// the finder of undersides (eave_look.py): the same kinds, some of them meaning another thing, and none of a wall, a cable or the lidar
{
  const U = kindsOf('undersides'), on = Object.fromEntries(Object.entries(KINDS).map(([k, K]) => [k, K.on])), F = (n) => ({ shapes: Array(n).fill({ kind: 'faint' }) });
  assert.deepEqual(kindsOf('lines'), KINDS); assert.deepEqual(Object.keys(U), ['placed', 'alone', 'height', 'other', 'mine', 'faint']); assert.equal(U.height.col, KINDS.height.col); assert.equal(KINDS.faint.name, 'Loose bits');
  assert.equal(sayOf(F(1), on, U).text, '1 place where no edge was made out ("No edge" shows it).'); assert.equal(sayOf(F(3), { ...on, faint: true }, U).text, '3 places where no edge was made out.');
  assert.equal(sayOf(F(1), on).text, '1 bit of line that nothing was made of ("Loose bits" shows them).');
  assert.equal(sayOf({ shapes: [{ kind: 'height' }] }, on, U).head, 'No roof edge found here.'); assert.match(sayOf({ shapes: [{ kind: 'height' }] }, on).head, /^Roof edge seen/);   // a building's end with nothing hanging is no roof edge; a height alone, by lines, is one
  const w = lineSay({ kind: 'height', ft: 14.6, photos: 9, say: 'part of a line 9 ft long; past it in the picture: the sky; this photo has no piece of it, it is drawn where it should be' }, U);
  assert.match(w.head, /^The building ends here, but nothing was seen hanging/); assert.equal(w.text, 'Part of a line 9 ft long; past it in the picture: the sky. About 15 ft from the camera. 9 photos agree on it. This photo does not show it: it is drawn where the other photos put it.');
  // the edges carried on (eave_carry.py, docs/TWIN-TUNING.md 6.85): measured, carried, bridged, not measured at all; a stop is a place, not a line that was not used
  const C = kindsOf('carry'), P = (kind, away = false) => ({ kind, away }); assert.deepEqual(Object.keys(C), ['placed', 'alone', 'height', 'cable', 'other', 'mine', 'faint']); assert.ok(!C.cable.aside && C.other.aside && KINDS.cable.aside && new Set(['placed', 'alone', 'height', 'cable'].map((k) => C[k].col)).size === 4 && !checkPart('w', 'edgelook-carry.json').error);
  const c = sayOf({ shapes: [P('placed'), P('alone'), P('cable'), P('other'), P('alone', true)] }, on, 'carry'); assert.equal(c.head, 'Sure roof edge here, in 1 piece, and 2 pieces not sure.'); assert.match(c.text, /1 place where an edge stops\./); assert.ok(!/not used/.test(c.text));
  assert.ok(sayOf({ shapes: [P('other')] }, on, 'carry').none); assert.equal(sayOf(F(1), on, 'carry').text, `1 place at a deck's foot ("Deck's foot" shows it).`);
  assert.equal(lineSay({ kind: 'other', ft: 12.2, photos: null, say: 'past here no photo can tell' }, 'carry').text, 'Past here no photo can tell. About 12 ft from the camera.');
  // the edges it missed (eave_missed.py, 6.88): one walk's has a stroke of its own and is a roof edge not proved; what lies past a corner is shown, pale, and counted as none; no other tool's switches are touched
  const M = kindsOf('missed'); assert.deepEqual(Object.keys(M), ['placed', 'alone', 'height', 'cable', 'other', 'mine', 'faint']); assert.ok(!M.cable.aside && M.cable.dash && M.faint.on && !kindsOf('carry').faint.on && !KINDS.faint.on && !checkPart('w', 'edgelook-missed.json').error);
  assert.deepEqual(ownOn('missed'), { faint: true }); for (const t of ['lines', 'undersides', 'carry', 'trunks', '']) assert.deepEqual(ownOn(t), {});
  const m = sayOf({ shapes: [P('placed'), P('cable'), P('other'), P('faint')] }, { ...on, ...ownOn('missed') }, 'missed'); assert.equal(m.head, 'Sure roof edge here, in 1 piece, and 1 piece not sure.'); assert.match(m.text, /1 corner where an edge stops\./);
  assert.equal(sayOf({ shapes: [P('faint')] }, { ...on, faint: true }, 'missed').text, '1 piece past a corner.'); assert.match(lineSay({ kind: 'cable', ft: 14, photos: 5, say: 'part of an edge 9 ft long that one walk alone saw' }, 'missed').head, /only one walk saw/);
  for (const f of process.argv.slice(2)) {
    const j = JSON.parse(readFileSync(f, 'utf8')), L = readLook(j), U = kindsOf(L?.tool); assert.ok(L && ['undersides', 'carry', 'missed'].includes(L.tool) && L.say && L.photos.length && L.photos.length <= 40);
    L.photos.forEach((p, i) => {
      const was = j.photos[i]; assert.equal(p.shapes.length, was.shapes.length, 'no line of it is lost'); assert.ok(p.why && sayOf(p, on, U).head && whyOf(p.why).first);
      p.shapes.forEach((q, k) => { assert.equal(q.kind, was.shapes[k].kind); assert.ok(U[q.kind] && q.pts.every((v) => v.every((x) => x >= 0 && x <= 1))); const t = lineSay(q, U); assert.ok(t.head && t.text && !/undefined|null|NaN/.test(t.text)); assert.equal(q.away, /does not show it/.test(t.text)); });
    });
    console.log(`  a file of ${L.photos.length} photos and ${L.photos.reduce((n, p) => n + p.shapes.length, 0)} pieces reads`);
  }
}
// a tap: the nearest line first, none out of reach, a line's end is its end
{
  const px = ([u, v]) => [u * 100, v * 100], S = [{ pts: [[0, 0.5], [1, 0.5]] }, { pts: [[0, 0.6], [0.5, 0.6]] }, { pts: [] }];
  assert.deepEqual(near(S, [20, 57], 12, px), [1, 0]); assert.deepEqual(near(S, [90, 60], 8, px), []);
}
// the owner's edges put into what is there
const E = (id, x = 0) => ({ id, at: 't', pts: [[x, 0], [1, 1]] });
{
  const had = { v: 1, more: 'kept', photos: { a: [E('1'), { pts: [[0, 0], [0.5, 0.5]] }], odd: 'not a list' } }, was = JSON.stringify(had);
  const m = merged(had, [{ do: 'add', key: 'a', edge: E('2') }, { do: 'add', key: 'a', edge: E('2') }, { do: 'add', key: 'b', edge: E('3') }, { do: 'take', key: 'a', id: '1' }], 'now');
  assert.equal(JSON.stringify(had), was, 'the one given is not changed');
  assert.deepEqual(m.photos.a.map((e) => e.id), [undefined, '2']); assert.equal(m.more, 'kept'); assert.equal(m.photos.odd, 'not a list'); assert.equal(m.frame, 'photo 0-1');
  assert.equal(mineOf(m, 'a').length, 2); assert.equal(mineOf(m, 'zz').length, 0); assert.equal(countOf(m), 3);
  const n = merged(m, [{ do: 'take', key: 'a', id: idOf(m.photos.a[0]) }, { do: 'take', key: 'b', id: '3' }], 'now');
  assert.equal(countOf(n), 1, 'one with no id is taken by its points'); assert.ok(!('b' in n.photos));
}
// through the route: two pages, both open since before; neither takes the other's away
{
  assert.ok(!checkPart('w', 'edgelook-lines.json').error && !checkPart('w', 'edgelook-undersides.json').error && !checkPart('w', 'owner-edges.json').error);
  assert.ok(checkPart('w', 'edgelook-.json').error && checkPart('w', 'edgelook-a/b.json').error);
  const objs = new Map(); let n = 0;
  const R2 = {
    async put(k, body, o) {
      const c = o?.onlyIf, has = objs.get(k);
      if (c && (typeof c.get === 'function' ? (c.get('If-None-Match') === '*' && has) : c.etagMatches !== has?.etag)) return null;
      const x = { text: new TextDecoder().decode(body), etag: `e${++n}` }; objs.set(k, x); return x;
    },
    get: async (k) => (objs.has(k) ? { body: objs.get(k).text, etag: objs.get(k).etag } : null), delete: async (k) => { objs.delete(k); },
    list: async () => ({ objects: [...objs].map(([key, o]) => ({ key, size: o.text.length, uploaded: '2026-12-28T00:00:00Z' })), truncated: false }),
  };
  const ask = (method, body, h = {}, part = 'owner-edges.json') => { const u = `https://s.example/api/scan/twin?walk=w&part=${part}`; return twin(new Request(u, { method, body, headers: h }), { TWIN: R2 }, new URL(u), { isAdmin: async () => true }); };
  const read = async () => { const r = await ask('GET'); return r.status === 404 ? { file: null, version: 'none' } : { file: await r.json(), version: r.headers.get('X-Version') }; };
  const write = async (b, v) => { const r = await ask('PUT', JSON.stringify(b), { 'X-If-Version': v }); if (r.status === 412) return 'changed'; assert.equal(r.status, 200); return 'ok'; };
  // both read "none", then both write
  let gate; const both = new Promise((ok) => { gate = ok; }); let readers = 0;
  const slow = async () => { const r = await read(); if (++readers === 2) gate(); await both; return r; };
  await Promise.all([saveChanges({ read: slow, write, changes: [{ do: 'add', key: 'a', edge: E('one') }] }), saveChanges({ read: slow, write, changes: [{ do: 'add', key: 'a', edge: E('two') }] })]);
  assert.deepEqual((await read()).file.photos.a.map((e) => e.id).sort(), ['one', 'two']);
  assert.equal((await ask('PUT', '{}', { 'X-If-Version': 'e0' })).status, 412, 'an old copy is refused');
  assert.equal((await ask('GET')).headers.get('Cache-Control'), 'private, no-store');
  // a write that is not answered with yes throws, so the page keeps the change; and one that never gets its turn too
  await assert.rejects(saveChanges({ read, write: async () => { throw new Error('500'); }, changes: [] }), /500/);
  await assert.rejects(saveChanges({ read, write: async () => 'changed', changes: [] }), /keeps writing/);
  // the other parts are written as before, and the start page's list says that there are lines
  assert.equal((await ask('PUT', '{"photos":[]}', {}, 'edgelook-lines.json')).status, 200);
  const l = await twin(new Request('https://s.example/api/scan/twins'), { TWIN: R2 }, new URL('https://s.example/api/scan/twins'), { isAdmin: async () => true });
  assert.equal((await l.json()).twins[0].edges, true);
}
console.log('edges-page: ok');
