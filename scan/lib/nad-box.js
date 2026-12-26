/**
 * THE BOX TO ASK MICROSOFT'S COPY OF NAIP FOR (core session, 2026-12-26; docs/TWIN-TUNING.md 6.77). A NAIP frame is kept in NAD83 (UTM). Microsoft's Planetary Computer puts it on the web map with no change of datum, so its picture stands 1.0 to 1.3 m from the ground it shows; the USGS service of the
 * same frame makes the change. HARD: the two laid on each other at five state capitols (0.85 to 0.98 alike) differ by the published NAD83 move to 0.2-0.5 m. So the content of a true place is found in Microsoft's picture at that place LESS the move: that box is asked for, and drawn as the true one.
 * bbox: EPSG:3857 [w, s, e, n]; move: public/shade/datum.js nad83Correction(lat, lng, year), real metres east and north.
 */
export function nadBox(bbox, lat, move) {
  const k = Math.cos((lat * Math.PI) / 180), dx = move.east / k, dy = move.north / k;
  return [bbox[0] - dx, bbox[1] - dy, bbox[2] - dx, bbox[3] - dy];
}
/** '2022-08-12' -> 2022.6 */
export const yearOf = (day) => { const t = Date.parse(day), y = new Date(t).getUTCFullYear(); return Number.isFinite(t) ? y + (t - Date.UTC(y, 0, 1)) / 31557600000 : 2015.5; };
