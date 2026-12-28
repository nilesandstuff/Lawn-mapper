/**
 * THE STUDIES, AT THE BOTTOM OF THE START PAGE (core session, 2026-11-18). The owner: "Could you make a new section on
 * the ar page, at the very bottom, that links to these studies. I'm not sure which walks specifically you studied...
 * The page only displays time stamps, not location." So each studied walk is listed with its time AND the name of the
 * map it was walked on, and links to its twin page at the study. Admin only (the routes answer nobody else); the
 * map's name is read from the site and shown here, never kept anywhere else.
 *
 * A study is found by what it left beside the walk's twin: today the segment trial's sheets (segments-*.jpg,
 * docs/SCAN-PLAN.md section 30), counted by /api/scan/twins.
 */
import { mapLabel } from '/lib/maps-pick.js';

const get = async (u) => { const r = await fetch(u, { credentials: 'same-origin' }); if (!r.ok) throw new Error(String(r.status)); return r.json(); };
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* THE LIST IS KEPT ON THIS DEVICE AND DRAWN AT ONCE (the owner, 2026-12-20: the section "takes a long time to load...
   It's especially annoying that if I look at a view, then hit the back button, then it has to reload again"). Making
   it meant listing every part of every walk in the bucket and then asking twice more for each walk's map. So: what
   was drawn last is kept here (localStorage) and drawn first; it is made again only when it is more than ten minutes
   old or "Refresh" is pressed; a walk's map, once read, is not asked for again; and the site keeps the bucket's
   listing too (src/twin.js). */
const KEPT = 'scan-studies-v1', OLD = 10 * 60 * 1000;
const kept = () => { try { const j = JSON.parse(localStorage.getItem(KEPT) || 'null'); return j && Array.isArray(j.rows) ? j : null; } catch { return null; } };
let busy = false;
function age(at, note = '') {
  let el = document.getElementById('lists-age');
  if (!el) { el = document.createElement('p'); el.id = 'lists-age'; el.className = 'dim'; el.style.fontSize = '.88rem'; document.getElementById('studies').before(el); }
  const min = Math.round((Date.now() - at) / 60000);
  el.textContent = `${note || `The lists below were made ${min < 1 ? 'just now' : min < 90 ? `${min} min ago` : `${Math.round(min / 60)} h ago`}.`} `;
  const a = document.createElement('a'); a.href = '#'; a.textContent = 'Refresh';
  a.addEventListener('click', (e) => { e.preventDefault(); if (!busy) studies(true).catch(() => age(at, 'The lists could not be made again just now.')); });
  if (!note || !/again…$/.test(note)) el.append(a);
}

async function studies(fresh = false) {
  busy = true;
  const before = kept();
  if (before) age(before.at, 'Making the lists again…');
  const { twins } = await get(`/api/scan/twins${fresh ? '?fresh=1' : ''}`).finally(() => { busy = false; });
  const places = new Map(fresh ? [] : (before?.rows || []).filter((r) => r.place && !/could not be read/.test(r.place)).map((r) => [r.t.walk, r.place]));
  // A WALK MADE READY FOR THE 3D VIEW IS LISTED TOO (2026-11-21). The list showed only walks with a study or a cut
  // kept beside them; the walk of 2026-11-20 had neither, so it was not here, and the owner, sent to "today's walk",
  // opened the newest one that was: the day before's. An evening of a wrong viewer was the right viewer on the
  // wrong walk.
  // (and every walk with photos, 2026-12-02: a new property's first walk had no study and no 3D view made yet, so
  // it was not listed, and its "correct the labeller" link with it; the label page needs only the photos)
  const studied = (twins || []).filter((t) => t.segments > 0 || t.studies > 0 || t.viewable || t.keys > 0 || t.references?.length);
  if (!studied.length) return;
  const walks = await get('/api/scan/walks').catch(() => ({ walks: [] }));
  const when = new Map((walks.walks || []).map((w) => [w.id, w]));
  const rows = await Promise.all(studied.map(async (t) => {
    let place = 'no map';
    if (places.has(t.walk)) return { t, place: places.get(t.walk), at: when.get(t.walk)?.at ?? (/^\d{12,14}$/.test(t.walk) ? Number(t.walk) : null) };
    try {
      const meta = await get(`/api/scan/twin?walk=${encodeURIComponent(t.walk)}&part=meta.json`);
      if (meta.map) { const j = await get(`/api/maps/one?id=${encodeURIComponent(meta.map)}`); place = mapLabel(j?.map || j); }
    } catch { place = 'its map could not be read'; }
    const at = when.get(t.walk)?.at ?? (/^\d{12,14}$/.test(t.walk) ? Number(t.walk) : null);
    return { t, place, at };
  }));
  rows.sort((a, b) => (b.at || 0) - (a.at || 0));
  try { localStorage.setItem(KEPT, JSON.stringify({ at: Date.now(), rows })); } catch { /* a full store: the list is only made again next time */ }
  draw(rows);
  age(Date.now());
}

function draw(rows) {
  document.getElementById('studies-list').innerHTML = rows.map(({ t, place, at }) =>
    `<li style="margin:.35rem 0"><a href="/twin.html?walk=${encodeURIComponent(t.walk)}${t.studies ? '#studies' : t.segments ? '#segments' : ''}">${t.studies ? `${t.studies} stud${t.studies === 1 ? 'y' : 'ies'}` : t.segments ? 'Cut into things' : 'Its twin'}</a>${t.viewable ? ` &middot; <a href="/cloud.html?walk=${encodeURIComponent(t.walk)}">every point in 3D</a>` : ''}${t.nameable ? ` &middot; <a href="/name.html?walk=${encodeURIComponent(t.walk)}">name the things</a>` : ''}${t.keys ? ` &middot; <a href="/label.html?walk=${encodeURIComponent(t.walk)}">${t.corrected ? 'correcting the labeller' : 'correct the labeller'}</a>` : ''}${t.edges ? ` &middot; <a href="/edges.html?walk=${encodeURIComponent(t.walk)}">roof edges on the photos</a>` : ''} <span class="dim">: ${esc(place)}, walked ${at ? esc(new Date(at).toLocaleString()) : esc(t.walk)}${t.keys ? `, ${t.keys} photos` : ''}</span></li>`).join('');
  document.getElementById('studies').hidden = false;
  references(rows);
}

/* THE WALKS' VIDEOS SOLVED IN 3D, IN A SECTION OF THEIR OWN BELOW (the owner, 2026-12-17: "Could you post the links to
   these twins in a new section on the ar page, at the bottom?"). One line a version (reference-<made>.bin beside the
   walk, scan/tools/video_ref.py; reference.html shows it), under its walk and the map it was walked on. What a
   version IS comes from the name it was made under; a name not known here is shown as it is. */
const MADE = [
  [/^locked/, 'THE LOCKED REFERENCE: the best version, with what was rubbed out gone for good'],
  [/^tsdfk/, 'dense, Depth Anything 3 fused as one surface, from the agreed depth only'],
  [/^tsdf/, 'dense, Depth Anything 3 fused as one surface'],
  [/^da3app$/, 'a trial, not the reference: the video\'s depth on the app\'s path'],
  [/^da3/, 'dense, by Depth Anything 3'],
  [/^ma(-|$)/, 'dense, by MapAnything'],
  [/^colmap$/, 'the matched points only (no dense depth)'],
  [/^glofocal$/, 'the matched points only, by the all-at-once solver'],
  [/^glo$/, 'the matched points only, by the all-at-once solver: it did NOT hold together (kept for the record)'],
  [/^replay$/, 'the matched points only, laid on this replay of the walk'],
];
const MORE = [
  [/-fixed$/, 'layers and sky fixed'],
  [/-sky$/, 'layers fixed, sky taken out harder'],
];
export function madeSay(made) {
  const a = MADE.find(([re]) => re.test(made))?.[1];
  const b = MORE.find(([re]) => re.test(made))?.[1];
  return a ? (b ? `${a}; ${b}` : a) : `made as "${made}"`;
}
function references(rows) {
  const have = rows.filter((r) => r.t.references?.length);
  if (!have.length) return;
  document.getElementById('references-list').innerHTML = have.map(({ t, place, at }) => {
    const refs = [...t.references].sort((a, b) => b.at - a.at);
    return `<li style="margin:.5rem 0">${esc(place)}, walked ${at ? esc(new Date(at).toLocaleString()) : esc(t.walk)}<ul style="padding-left:1.1rem">${refs.map((r) =>
      `<li style="margin:.25rem 0"><a href="/reference.html?walk=${encodeURIComponent(t.walk)}&amp;made=${encodeURIComponent(r.made)}">${esc(madeSay(r.made))}</a> <span class="dim">: ${(r.bytes / 1e6).toFixed(1)} MB${r.at ? `, made ${esc(new Date(r.at).toLocaleString())}` : ''}</span></li>`).join('')}</ul></li>`;
  }).join('');
  document.getElementById('references').hidden = false;
}
{
  const k = kept();
  if (k) { try { draw(k.rows); age(k.at); } catch { /* an old shape: made again below */ } }
  if (!k || Date.now() - k.at > OLD) studies().catch(() => { if (k) age(k.at); });
}
