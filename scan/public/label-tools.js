/**
 * THE LABEL CORRECTOR'S PURE PARTS (core session, 2026-11-28; label-view.js is the page). The owner, on naming the
 * Segment Anything shapes: "it has a lot of deficiencies regarding the things it chooses to segment at all, the things
 * it lumps into one segment, and the things it segments too granularly"; then, to correcting the yard labeller's own
 * guess instead: "I like your idea for correcting the naming. Build all of that. The tap an object in the image to
 * select could be useful too. Or even a content aware select tool like in Photoshop."
 *
 * Everything here works on one photo's LABEL GRID (GW x GH, rows top to bottom), twice the yard labeller's own grid
 * (distill_modal.py teaches on 80 x 176), so a lesson drawn here is never coarser than what is taught.
 *
 * THE FILE KEPT FOR EACH PHOTO, fix-NNNN.png (NNNN the photo's own number, key-NNNN.jpg), one pixel a grid cell:
 *   red    the kind's index + 1 in fix.json's kinds (0: nothing taught here)
 *   green  where it came from: 1 the owner drew it (red 0 with green 1: the owner said "unsure, do not teach"),
 *          2 the labeller's guess, accepted by the owner pressing "the rest is right",
 *          3 the labeller's guess, NOT yet accepted (never taught; kept only so the photo opens as it was left)
 * fix.json: { v: 2, kinds: [...] (red's codes: index + 1, or a GROUP's 200 + n), grid: [GW, GH], labeller, photos: { "key-NNNN.jpg": { done, at, drawn, accepted,
 * unsure } }, at }. Only red > 0 with green 1, or green 2 on a photo marked done, is ever taught (the owner,
 * 2026-11-28: "only do training on labels that I made").
 */
export const GW = 160, GH = 352;
export const IN_W = 320, IN_H = 704;          // the yard labeller's input (ground_labels.py YARD_W, YARD_H)
export const SURE = 0.5;                      // a guess under this is "unsure": shown hatched, never accepted by "the rest is right"
export const DRAWN = 1, ACCEPTED = 2, GUESSED = 3;

/**
 * THE KINDS (the owner, 2026-11-28: "I do want to add concrete, blacktop, gravel, and paving (brick and stone) labels.
 * And evergreen, and plant. And we don't need stairs"). "pavers" is brick and stone, apart from the older "paving",
 * which meant any paved ground; "tree" is now a tree that is not an evergreen.
 * A GROUP is a lesson that says only "one of these" (code 200 + n in the file): what an older list could not tell
 * apart -- the owner's earlier "paving" and "tree", and the yard labeller v2's own guesses of them. The teacher
 * (distill_modal.py) is told only that the answer is one of the group.
 */
export const KINDS = ['other', 'grass', 'mulch', 'bare ground', 'gravel', 'concrete', 'blacktop', 'pavers', 'rock', 'plant', 'shrub',
  'tree', 'evergreen', 'building', 'wall', 'deck', 'pergola', 'fence', 'pool', 'hot tub', 'sky', 'movable', 'snow', 'other solid', 'other open', 'water body', 'window'];
// "window" (the owner, 2026-12-07: "Yea add a window button"): the whole pane, frame to frame, whatever shows in it (a
// reflected tree, the sky, a curtain, plain dark glass). The labeller named reflections for what they showed (the
// owner, 2026-12-05); a window of its own gives it the pane's setting to go by. Building for the maps.
// "water body" (the owner, 2026-12-04: "I suppose we should also have 'water body' label"): a pond, a stream, a lake,
// standing or running water in the ground. Not a pool: nothing stands above the ground to block light or wind.
// "snow", "other solid", "other open" (the owner, 2026-12-04: "Should probably add snow, as a way to measure 'unknown
// ground, and we don't know where the actual ground is'. Also add 'other solid' and other open"). Snow: there is ground
// under it, of no known kind and at no known height. Other solid / other open: a permanent thing that is none of the
// named kinds, by whether it blocks light, wind and rain (solid) or lets them through (open).
// "wall" (the owner, 2026-12-04: "Yea add wall"): a low freestanding wall of stone, brick or concrete, and a built fire
// ring. Its own kind so that upright masonry is not all taught as building; the maps take it as solid, like building.
// "pergola" (2026-12-04, the owner asking "And a pergola type thing?"; added by the core session with the advice, to be
// taken out if the owner says so): open beams or slats overhead with their posts (a pergola, an arbor, a gazebo's frame).
// Open for the maps, like a deck: some light and all the rain come through. Its own kind so that slatted wood overhead
// is not taught as a deck's floor.
// What HOLDS WATER (a fountain's rim and basin) is pool, as an above-ground pool's walls are.
/** ONE KIND FOR A HOUSE AND A SHED (the owner, 2026-12-04: "I think we should just fold 'house' and 'shed' into building.
 * They're the same for our purposes. That also helps lump in more vague things like playsets"). A list saved before
 * that, and the labeller's own kinds until it is taught again, still say house and shed: both are read as building. */
export const ALIAS = { house: 'building', shed: 'building' };
// "tree" is just tree (the owner, 2026-12-04: "the evergreen label is only given when there's a segment composed of only
// evergreens, so 'tree' could mean a row of deciduous trees with an evergreen in it")
export const SHOWN = { pavers: 'pavers (brick, stone)', plant: 'plant (low)', wall: 'wall (low, masonry)', pergola: 'pergola (open overhead)' };
export const GROUPS = { 201: { name: 'paved (which kind?)', of: ['concrete', 'blacktop', 'pavers'], colour: [150, 160, 175] },
  202: { name: 'a tree (evergreen or not?)', of: ['tree', 'evergreen'], colour: [16, 80, 40] } };
/** A kind's name as a list saved it -> its code now: index + 1, a group's code, or 0 (no longer a kind: stairs). */
export function codeOf(name, saved = KINDS) {
  if (name === 'paving' && !saved.includes('concrete')) return 201;
  if (name === 'tree' && !saved.includes('evergreen')) return 202;
  const i = KINDS.indexOf(ALIAS[name] || name);
  return i >= 0 ? i + 1 : 0;
}
/** A code's name and colour. */
export const nameOfCode = (c) => (GROUPS[c] ? GROUPS[c].name : SHOWN[KINDS[c - 1]] || KINDS[c - 1] || '?');
export const colourOfCode = (c) => (GROUPS[c] ? GROUPS[c].colour : colourOf(KINDS[c - 1] || 'other'));

/** One colour a kind, by name (unknown names a stable grey-ish colour). */
const COLOURS = {
  other: [148, 163, 184], grass: [74, 222, 128], mulch: [161, 98, 7], 'bare ground': [217, 160, 102], paving: [203, 213, 225],
  rock: [120, 113, 108], shrub: [21, 128, 61], tree: [5, 46, 22], house: [167, 139, 250], building: [167, 139, 250], wall: [217, 119, 87], pergola: [250, 204, 21], snow: [240, 249, 255], 'water body': [8, 145, 178], window: [56, 189, 248], 'other solid': [109, 40, 217], 'other open': [202, 138, 4], deck: [251, 191, 36], stairs: [249, 115, 22],
  fence: [244, 114, 182], pool: [37, 99, 235], 'hot tub': [14, 165, 233], shed: [124, 58, 237], sky: [125, 211, 252], movable: [239, 68, 68],
  gravel: [168, 162, 158], concrete: [226, 232, 240], blacktop: [51, 65, 85], pavers: [194, 65, 12], plant: [190, 242, 100], evergreen: [6, 95, 70],
};
export function colourOf(name) {
  if (COLOURS[name]) return COLOURS[name];
  let x = 0; for (const ch of String(name)) x = (x * 31 + ch.charCodeAt(0)) >>> 0;
  return [90 + (x & 127), 90 + ((x >> 8) & 127), 90 + ((x >> 16) & 127)];
}

/** RGBA pixels at IN_W x IN_H -> the labeller's input, NCHW, ImageNet's normalisation (ground_labels.py's). */
export function toInput(rgba) {
  const n = IN_W * IN_H, out = new Float32Array(3 * n);
  const M = [0.485, 0.456, 0.406], S = [0.229, 0.224, 0.225];
  for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) out[c * n + i] = (rgba[i * 4 + c] / 255 - M[c]) / S[c];
  return out;
}

/** The labeller's scores (C x h x w, one image) -> on the label grid: the likeliest kind's code (lut: the labeller's
 * kind -> a code here; none given, index + 1) and how sure (softmax), the scores spread bilinearly so the edges are not
 * the coarse grid's steps. */
export function guessOf(scores, C, h, w, lut = null, gw = GW, gh = GH) {
  const kind = new Uint8Array(gw * gh), sure = new Float32Array(gw * gh), v = new Float32Array(C);
  for (let y = 0; y < gh; y++) {
    const fy = Math.min(h - 1, Math.max(0, ((y + 0.5) / gh) * h - 0.5)), y0 = Math.floor(fy), y1 = Math.min(h - 1, y0 + 1), ty = fy - y0;
    for (let x = 0; x < gw; x++) {
      const fx = Math.min(w - 1, Math.max(0, ((x + 0.5) / gw) * w - 0.5)), x0 = Math.floor(fx), x1 = Math.min(w - 1, x0 + 1), tx = fx - x0;
      let best = 0, top = -Infinity;
      for (let c = 0; c < C; c++) {
        const b = c * h * w;
        const s = (scores[b + y0 * w + x0] * (1 - tx) + scores[b + y0 * w + x1] * tx) * (1 - ty) + (scores[b + y1 * w + x0] * (1 - tx) + scores[b + y1 * w + x1] * tx) * ty;
        v[c] = s; if (s > top) { top = s; best = c; }
      }
      let z = 0; for (let c = 0; c < C; c++) z += Math.exp(v[c] - top);
      kind[y * gw + x] = lut ? lut[best] : best + 1; sure[y * gw + x] = 1 / z;
    }
  }
  return { code: kind, sure };
}

/** The cells joined to (x, y), 4-way, whose value in `grid` equals its own. -> Uint8Array mask */
export function regionOf(grid, x, y, gw = GW, gh = GH) {
  const m = new Uint8Array(gw * gh), want = grid[y * gw + x], st = [y * gw + x];
  m[st[0]] = 1;
  while (st.length) {
    const i = st.pop(), cx = i % gw, cy = (i - cx) / gw;
    for (const [nx, ny] of [[cx + 1, cy], [cx - 1, cy], [cx, cy + 1], [cx, cy - 1]]) {
      if (nx < 0 || ny < 0 || nx >= gw || ny >= gh) continue;
      const j = ny * gw + nx;
      if (!m[j] && grid[j] === want) { m[j] = 1; st.push(j); }
    }
  }
  return m;
}

/** THE MAGIC WAND (a content-aware select, the owner's "like in Photoshop"): the cells joined to (x, y) whose colour
 * (rgb, 3 a cell, on the grid) lies within `tol` of the colour there, and that do not cross a strong edge. tol is in
 * colour distance 0-441. -> Uint8Array mask */
export function wandOf(rgb, x, y, tol, gw = GW, gh = GH) {
  const m = new Uint8Array(gw * gh), s = y * gw + x, r0 = rgb[s * 3], g0 = rgb[s * 3 + 1], b0 = rgb[s * 3 + 2], t2 = tol * tol, st = [s];
  const d2 = (j, r, g, b) => (rgb[j * 3] - r) ** 2 + (rgb[j * 3 + 1] - g) ** 2 + (rgb[j * 3 + 2] - b) ** 2;
  m[s] = 1;
  while (st.length) {
    const i = st.pop(), cx = i % gw, cy = (i - cx) / gw;
    for (const [nx, ny] of [[cx + 1, cy], [cx - 1, cy], [cx, cy + 1], [cx, cy - 1]]) {
      if (nx < 0 || ny < 0 || nx >= gw || ny >= gh) continue;
      const j = ny * gw + nx;
      // near the seed's colour, and no jump from its neighbour bigger than the tolerance (an edge)
      if (!m[j] && d2(j, r0, g0, b0) <= t2 && d2(j, rgb[i * 3], rgb[i * 3 + 1], rgb[i * 3 + 2]) <= t2 / 4) { m[j] = 1; st.push(j); }
    }
  }
  return m;
}

/** A brush's stroke from (x0, y0) to (x1, y1), radius r cells, added into mask m. */
export function stroke(m, x0, y0, x1, y1, r, gw = GW, gh = GH) {
  const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / Math.max(0.5, r / 2)));
  for (let k = 0; k <= n; k++) {
    const cx = x0 + ((x1 - x0) * k) / n, cy = y0 + ((y1 - y0) * k) / n;
    for (let y = Math.max(0, Math.floor(cy - r)); y <= Math.min(gh - 1, Math.ceil(cy + r)); y++)
      for (let x = Math.max(0, Math.floor(cx - r)); x <= Math.min(gw - 1, Math.ceil(cx + r)); x++)
        if ((x - cx) ** 2 + (y - cy) ** 2 <= r * r) m[y * gw + x] = 1;
  }
  return m;
}

/** A mask at another size (an object's outline at the photo's size) -> the label grid, a cell in when half of it is. */
export function maskToGrid(src, w, h, gw = GW, gh = GH) {
  const m = new Uint8Array(gw * gh);
  for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
    const ya = Math.floor((y / gh) * h), yb = Math.max(ya + 1, Math.floor(((y + 1) / gh) * h)), xa = Math.floor((x / gw) * w), xb = Math.max(xa + 1, Math.floor(((x + 1) / gw) * w));
    let on = 0, all = 0;
    for (let yy = ya; yy < yb; yy++) for (let xx = xa; xx < xb; xx++) { all++; if (src[yy * w + xx]) on++; }
    m[y * gw + x] = 2 * on >= all ? 1 : 0;
  }
  return m;
}

/**
 * One photo's state -> the file's pixels (RGBA, GW x GH). paint: 0 not drawn, 255 drawn "unsure", else a code (kind +
 * 1), drawn by the owner; guess: { code, sure } or null (code 0: no kind); done: the owner said the rest is right.
 */
export function encodeFix(paint, guess, done, gw = GW, gh = GH) {
  const o = new Uint8ClampedArray(gw * gh * 4), tally = { drawn: 0, accepted: 0, unsure: 0 };
  for (let i = 0; i < gw * gh; i++) {
    const p = paint[i];
    let r = 0, g = 0;
    if (p === 255) { g = DRAWN; tally.unsure++; }
    else if (p) { r = p; g = DRAWN; tally.drawn++; }
    else if (guess && guess.code[i] && guess.sure[i] >= SURE) { r = guess.code[i]; g = done ? ACCEPTED : GUESSED; if (done) tally.accepted++; }
    o[i * 4] = r; o[i * 4 + 1] = g; o[i * 4 + 3] = 255;
  }
  return { rgba: o, tally };
}

/** The file's pixels -> { paint, kept } where kept holds the accepted guess of a photo done before (kind + 1, 0 none),
 * so a photo opens as it was left even when the labeller has changed since. */
export function decodeFix(rgba, gw = GW, gh = GH) {
  const paint = new Uint8Array(gw * gh), kept = new Uint8Array(gw * gh);
  for (let i = 0; i < gw * gh; i++) {
    const r = rgba[i * 4], g = rgba[i * 4 + 1];
    if (g === DRAWN) paint[i] = r ? r : 255;
    else if (g === ACCEPTED && r) kept[i] = r;
  }
  return { paint, kept };
}

/** What is taught from a photo's file (the same rule the teacher's prep reads in Python): -> Uint8Array, kind + 1 or 0. */
export function lessonsOf(rgba, done, gw = GW, gh = GH) {
  const t = new Uint8Array(gw * gh);
  for (let i = 0; i < gw * gh; i++) {
    const r = rgba[i * 4], g = rgba[i * 4 + 1];
    if (r && (g === DRAWN || (done && g === ACCEPTED))) t[i] = r;
  }
  return t;
}
