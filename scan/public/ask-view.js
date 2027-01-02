/**
 * PLACES THE OWNER IS ASKED ABOUT (core session, 2026-12-31; ask.html; docs/SCAN-PLAN.md, the last section). The owner:
 * "Things like that should get my eyes, you can't tell if the deck your comparing with should count as deck in the first
 * place."
 *
 * One place at a time, outlined on the walks' own photos (scan/tools/eyes_ask.py chose them), and after all of those the lines
 * along a roof's edge (scan/tools/eyes_eaves.py; ?ask=eaves shows these alone), then those the map shows today (eyes_lines.py; ?ask=lines), then crowns (eyes_pines.py; ?ask=pines: which are evergreens); one tap answers, is kept, and
 * goes on. What the maps have there is told AFTER the answer and never before it. (Of a roof's edge nothing is told: what each place was drawn for would lean on the next.) Left and opened again, the page goes on at
 * the first place without an answer. No answer is taken before a photo of the place was on the stage, and a place can be
 * skipped (its photos may not come): that is no answer, and it is asked again another time. Nothing said is ever written over (eyes-tools.js keeper).
 */
import { ANSWERS, ASKED, answerOf, keeper, latest, readAsks, standing } from '/eyes-tools.js';
import { photoStage } from '/photo-stage.js';

const $ = (s) => document.querySelector(s), P_ = new URLSearchParams(location.search), only = P_.get('lot');
/** The batches, in the order they are asked; each in files of its own, so that neither takes the place of the other. */
const SETS = [{ ask: 'floor', file: 'questions.json', said: 'answers.json', name: 'eyes-answers' }, { ask: 'eaves', file: 'eaves.json', said: 'eaves-said.json', name: 'eyes-eaves-said' }, { ask: 'lines', file: 'lines.json', said: 'lines-said.json', name: 'eyes-lines-said' }, { ask: 'pines', file: 'pines.json', said: 'pines-said.json', name: 'eyes-pines-said' }];
const YARD = { second: 'the new property', first: 'the old property' }, SHOWN_MS = 3500;
const L = [];                               // the lots: { lot, file, asks, keep }
const all = () => L.flatMap((l) => l.asks.map((ask) => ({ l, ask })));
const said = (l) => latest(l.keep.entries(), (e) => e.ask);
const S = { cur: null, photo: 0, token: 0, after: 0, mine: [], note: '', mark: 'outline', skipped: new Set() };

/* ---- the photos, the next place's read ahead ---- */
const blobs = new Map(), key = (p) => `/api/scan/twin?walk=${encodeURIComponent(p.walk)}&part=${encodeURIComponent(p.key)}`;
const read = (p) => { const k = key(p); if (!blobs.has(k)) { const b = fetch(k, { credentials: 'same-origin' }).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.blob(); }); blobs.set(k, b); b.catch(() => blobs.delete(k)); while (blobs.size > 9) blobs.delete(blobs.keys().next().value); } return blobs.get(k); };
const stage = photoStage($('#stage'), { next: (d) => { const n = S.photo + d; if (S.cur && n >= 0 && n < S.cur.ask.photos.length) show(n); } });
async function show(n) {
  const t = ++S.token, P = S.cur.ask.photos; S.photo = n;
  $('#photos').querySelectorAll('button').forEach((b, i) => { b.classList.toggle('on', i === n); b.setAttribute('aria-pressed', String(i === n)); });
  $('#more').textContent = ASKED[S.cur.ask.kind](S.cur.ask, P[n]).more;      // (a tree's distance is the photo's)
  stage.clear(); $('#stage-say').hidden = false; $('#stage-say').textContent = 'Reading…';
  try {
    const bmp = await createImageBitmap(await read(P[n])); if (t !== S.token) return;
    if (P[n].line) stage.show(bmp, [P[n].band], P[n].line); else stage.show(bmp, P[n].out, null, S.cur.ask.kind === 'pine' ? { near: P[n].near, light: true } : {}); $('#stage-say').hidden = true; if (!S.after) free(true);
  } catch (e) {
    if (t !== S.token) return;
    $('#stage-say').textContent = /fetch|network|load failed/i.test(e.message) ? 'No signal. Tap here to try again.' : 'This photo could not be read. Tap here to try again, or skip this place.';
  }
}
$('#stage-say').addEventListener('click', () => { if (/Tap here/.test($('#stage-say').textContent)) show(S.photo); });
/** The answers can be tapped: only once a photo of the place was seen, and not after one was given. */
const free = (on) => { document.querySelectorAll('#answers button, #wrong').forEach((b) => { b.disabled = !on; }); };
const bare = (on) => { stage.bare(on); $('#hide').textContent = `${on ? 'Show' : 'Hide'} the ${S.mark}`; $('#hide').setAttribute('aria-pressed', String(on)); };
$('#hide').addEventListener('click', () => bare($('#hide').getAttribute('aria-pressed') !== 'true'));

/* ---- one place ---- */
function open(q) {
  clearTimeout(S.after); S.after = 0; S.cur = q; $('#after').hidden = true; $('#note-box').hidden = true; S.note = draft(q);
  const Q = all(), done = !q;
  $('#work').hidden = done; $('#end').hidden = !done; $('#end-undo').hidden = !done || !last(); $('#end-skipped').hidden = !done || !S.skipped.size;
  if (done) {
    const n = Q.filter((x) => said(x.l).has(x.ask.id)).length; $('#which').textContent = ''; $('#yard').textContent = ''; stage.clear();
    $('#end').textContent = Q.length ? `That was all. Thank you. ${n === 1 ? 'One place' : `${n} places`} answered${n < Q.length ? `, ${Q.length - n} left for another time` : ''}.` : 'Nothing is waiting to be asked.'; return;
  }
  $('#which').textContent = `Place ${Q.findIndex((x) => x.ask === q.ask) + 1} of ${Q.length}`; $('#yard').textContent = new Set(L.map((l) => l.lot)).size > 1 ? YARD[q.l.lot] || '' : '';
  const A = ASKED[q.ask.kind](q.ask); S.mark = A.mark; $('#ask').textContent = A.q; $('#more').textContent = A.more; $('#more').hidden = !A.more; $('#wrong').hidden = A.mark !== 'outline';
  const box = $('#answers'); box.textContent = ''; box.classList.toggle('few', ANSWERS[q.ask.kind].length < 5);
  for (const [k, t] of ANSWERS[q.ask.kind]) { const b = document.createElement('button'); b.type = 'button'; b.dataset.say = k; b.textContent = t; b.addEventListener('click', () => answer(k)); box.append(b); }
  const ph = $('#photos'); ph.textContent = '';
  q.ask.photos.forEach((p, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = p.near ? 'Closer' : p.far ? 'Farther back' : `Photo ${q.ask.photos.slice(0, i + 1).filter((x) => !x.near).length}`; b.addEventListener('click', () => show(i)); ph.append(b); }); ph.hidden = q.ask.photos.length < 2;
  free(false); $('#skip').disabled = false; $('#undo').disabled = !last(); $('#note-open').textContent = S.note ? 'Your note' : 'Add a note';
  bare(false); show(0);
  const then = Q.find((x) => x.ask !== q.ask && !said(x.l).has(x.ask.id) && !S.skipped.has(x.ask.id)); Promise.allSettled([...q.ask.photos, ...(then ? then.ask.photos : [])].map(read));
}
/** The first place without an answer, those after the last one first. */
function next() {
  noted();
  const Q = all(), at = S.cur ? Q.findIndex((x) => x.ask === S.cur.ask) : -1, open_ = (x) => !said(x.l).has(x.ask.id) && !S.skipped.has(x.ask.id);
  open(Q.slice(at + 1).find(open_) || Q.find(open_) || null);
}
/** One word on the place, with its note. */
function give(k) { const { l, ask } = S.cur; S.mine.push({ l, id: l.keep.add(answerOf(l.file, ask, k, S.note)).id, ask }); S.given = { k, note: S.note }; draft(S.cur, ''); }
/** A note written after the answer: the same word once more, with the note. */
function noted() { if (S.after && S.cur && S.given && S.note && S.note !== S.given.note) give(S.given.k); }
function answer(k) {
  if (S.after || !S.cur) return;
  give(k);
  free(false); $('#skip').disabled = true; $('#answers').querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.say === k)); $('#undo').disabled = false; $('#note-box').hidden = true;
  $('#after').textContent = k === 'outline' ? 'Thank you. This place is left out.' : S.cur.ask.after || 'Thank you.'; $('#after').hidden = false;
  S.after = setTimeout(next, SHOWN_MS);
}
$('#after').addEventListener('click', next); $('#wrong').addEventListener('click', () => answer('outline'));
$('#skip').addEventListener('click', () => { if (S.after || !S.cur) return; S.skipped.add(S.cur.ask.id); next(); });
$('#end-skipped').addEventListener('click', () => { S.skipped.clear(); S.cur = null; next(); });

/* ---- taking back: the last thing said in this page, or else the last that stands of these questions ---- */
function last() {
  const it = S.mine.at(-1); if (it) return it;
  const e = all().map(({ l, ask }) => ({ l, ask, e: said(l).get(ask.id) })).filter((x) => x.e).sort((a, b) => (a.e.at < b.e.at ? 1 : -1))[0]; return e ? { l: e.l, id: e.e.id, ask: e.ask } : null;
}
function back() {
  noted(); const it = last(); if (!it) return; S.mine = S.mine.filter((x) => x.id !== it.id); draft(it, it.l.keep.entries().find((e) => e.id === it.id)?.note || '');
  // (two pages may each have answered this place: every word that stands on it is taken back, or it would count as answered and be left again at once)
  for (const e of standing(it.l.keep.entries()).filter((x) => x.ask === it.ask.id)) it.l.keep.add({ undo: e.id });
  S.skipped.delete(it.ask.id); open({ l: it.l, ask: it.ask });
}
$('#undo').addEventListener('click', back); $('#end-undo').addEventListener('click', back);

/* ---- a note goes with the answer; until there is one it waits on the phone ---- */
function draft(q, v) {
  if (!q) return ''; const n = `eyes-note:${q.ask.id}`;
  try { if (v === undefined) return localStorage.getItem(n) || ''; if (v) localStorage.setItem(n, v); else localStorage.removeItem(n); } catch { /* it lives in this page alone */ } return v || '';
}
// (what is typed is the note, letter by letter: an answer tapped before `Keep the note`, or the page closed, loses nothing. Opened after an answer, the page waits for it)
$('#note').addEventListener('input', () => { S.note = $('#note').value.trim(); if (!S.after) draft(S.cur, S.note); });
$('#note-open').addEventListener('click', () => { const b = $('#note-box'); b.hidden = !b.hidden; if (S.after) clearTimeout(S.after); if (!b.hidden) { $('#note').value = S.note; $('#note').focus(); b.scrollIntoView({ block: 'end' }); } });
$('#note-keep').addEventListener('click', () => { if (S.after) { next(); return; } $('#note-box').hidden = true; $('#note-open').textContent = S.note ? 'Your note' : 'Add a note'; });

/* ---- the lots ---- */
const tell = (t, bad = false) => { $('#kept').textContent = t; $('#kept').classList.toggle('bad', bad); };
const at = (lot, file, init) => fetch(`/api/scan/eyes?lot=${lot}&file=${file}`, { credentials: 'same-origin', ...init });
async function begin() {
  try {
    const w = await fetch('/api/scan/eyes', { credentials: 'same-origin', cache: 'no-store' }); if (!w.ok) throw new Error(w.status === 404 ? 'out' : String(w.status));
    const lots = (await w.json()).lots.map((l) => l.lot).filter((l) => !only || l === only);
    for (const [set, lot] of SETS.filter((s) => !P_.get('ask') || s.ask === P_.get('ask')).flatMap((s) => lots.map((l) => [s, l]))) {
      try {
        const r = await at(lot, set.file, { cache: 'no-store' }); if (r.status === 404) continue; if (!r.ok) throw new Error(String(r.status));
        const file = await r.json(), l = { lot, file, asks: readAsks(file) };
        // (another page of this phone, or another phone, may have answered the place shown)
        l.keep = keeper({ name: `${set.name}:${lot}`, list: 'answers', fetchIt: (init) => at(lot, set.said, init), tell, changed: () => { if (S.cur?.l === l && !S.after && said(l).has(S.cur.ask.id)) next(); } });
        await l.keep.open(); L.push(l);       // (what was said before has to be known first, or a place would be asked twice)
      } catch (e) { if (set.ask !== 'floor' && all().length) { tell('Some more places could not be read. Open this page again for them.', true); continue; } throw e; }      // (a batch does not wait for one after it)
    }
    next();
  } catch (e) {
    $('#end').textContent = e.message === 'out' ? 'Sign in on the first page, then open this again.' : /fetch|network|load failed/i.test(e.message) ? 'No signal. Try again in a moment.' : `It could not be read (${e.message}).`;
    const b = document.createElement('button'); b.type = 'button'; b.textContent = 'Try again'; b.style.cssText = 'display:block;min-height:44px;margin-top:12px;padding:8px 16px'; b.addEventListener('click', () => location.reload()); $('#end').append(b);
  }
}
addEventListener('online', () => L.forEach((l) => l.keep.save())); document.addEventListener('visibilitychange', () => L.forEach((l) => l.keep.save()));
begin();
