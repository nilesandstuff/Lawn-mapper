/** One line on the first page when something waits for the owner's eyes (scan/src/eyes.js; core session, 2026-12-31). Nobody else is told anything, and a page that cannot ask shows nothing. */
const YARD = { second: 'the new property', first: 'the old property' };
/** What waits, as [words, link] -> the questions in one, and each lot's two maps until something was said of them */
export function waiting(j) {
  const lots = (Array.isArray(j?.lots) ? j.lots : []).filter((l) => YARD[l?.lot]), n = lots.reduce((s, l) => s + (l.asks > 0 ? l.asks : 0), 0);
  return [...(n ? [[`${n === 1 ? 'one place' : `${n} places`} on your photos to put a name to`, '/ask.html']] : []),
    ...lots.filter((l) => l.trial && !l.trial.said).map((l) => [`two maps of ${YARD[l.lot]} to compare in 3D`, `/together.html?lot=${l.lot}&trial=1`])];
}
if (globalThis.document) {
  const box = document.querySelector('#eyes-wait'), r = await fetch('/api/scan/eyes', { credentials: 'same-origin', cache: 'no-store' }).catch(() => null), l = r?.ok ? waiting(await r.json().catch(() => null)) : [];
  if (box && l.length) {
    const b = document.createElement('strong'); b.textContent = 'Waiting for your eyes: '; box.append(b);
    l.forEach(([t, u], i) => { const a = document.createElement('a'); a.href = u; a.textContent = t; if (i) box.append(' · '); box.append(a); }); box.hidden = false;
  }
}
