/**
 * The ground as one surface, worked out off the page's thread (core session, 2027-01-01; docs/TWIN-TUNING.md 6.122 (14)): some 75 MB of
 * working arrays and the file's own 54 for a second or two, all of them gone with the worker.
 * In: what the file holds, as together-file.js reads it; or { url }, where it is to be read again (the trial's two maps are on the graphics
 * card and nowhere else; the phone kept the file by its name, so this costs no download as a rule). Out: { begun } at once, then together-ground.js `laid`, or { error }.
 */
import { parseTogether, readTogether } from '/together-file.js';
import { laid } from '/together-ground.js';

self.onmessage = async ({ data }) => {
  try {
    let T = data;
    if (data.url) {
      const r = await fetch(data.url, { credentials: 'same-origin', cache: 'force-cache' }).catch(() => null);
      if (!r?.ok) throw new Error(r ? `the file could not be read again: ${r.status}` : 'no signal');
      T = parseTogether(await readTogether(r));
    }
    const o = laid(T); self.postMessage(o, [o.lay, o.loose, o.at, o.tint, o.seen, o.sure].map((a) => a.buffer));
  } catch (e) { self.postMessage({ error: String(e?.message || e) }); }
};
self.postMessage({ begun: true });      // (its files have come: what goes wrong from here on is not the signal's doing)
