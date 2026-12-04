// The label corrector's pure parts (scan/public/label-tools.js; core session, 2026-11-28).
import assert from 'node:assert/strict';
import { GW, GH, IN_W, IN_H, SURE, toInput, guessOf, regionOf, wandOf, stroke, maskToGrid, encodeFix, decodeFix, lessonsOf, DRAWN, ACCEPTED, GUESSED, KINDS, GROUPS, codeOf, nameOfCode } from '../public/label-tools.js';

const N = GW * GH;
// the input: ImageNet's normalisation, channels apart
{
  const px = new Uint8ClampedArray(IN_W * IN_H * 4).fill(255);
  const x = toInput(px);
  assert.equal(x.length, 3 * IN_W * IN_H);
  assert.ok(Math.abs(x[0] - (1 - 0.485) / 0.229) < 1e-5 && Math.abs(x[2 * IN_W * IN_H] - (1 - 0.406) / 0.225) < 1e-5, 'normalised per channel');
}
// the guess: kind 1 on the left half, kind 2 on the right, spread to the grid; sure where the scores differ a lot
{
  const C = 3, h = 4, w = 4, s = new Float32Array(C * h * w);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { s[(x < 2 ? 1 : 2) * h * w + y * w + x] = 10; }
  const g = guessOf(s, C, h, w);
  assert.equal(g.code[0], 2); assert.equal(g.code[GW - 1], 3);
  const g2 = guessOf(s, C, h, w, Uint8Array.from([0, 201, 7]));
  assert.equal(g2.code[0], 201, 'the labeller\'s kind through a lut (an older kind to a group)');
  assert.ok(g.sure[0] > 0.99, 'sure far from the edge');
  assert.ok(g.sure[GW / 2] < 0.9, 'less sure on the edge between them');
}
// a region: the patch tapped, not the one beside it
{
  const grid = new Uint8Array(N); for (let i = 0; i < N; i++) grid[i] = (i % GW) < 40 ? 1 : 2;
  const m = regionOf(grid, 5, 5);
  assert.equal(m.reduce((a, v) => a + v, 0), 40 * GH);
}
// the magic wand: a red square on grey stops at its edge; a wider tolerance does not take the grey
{
  const rgb = new Uint8Array(N * 3).fill(128);
  for (let y = 100; y < 130; y++) for (let x = 50; x < 80; x++) { const i = y * GW + x; rgb[i * 3] = 220; rgb[i * 3 + 1] = 40; rgb[i * 3 + 2] = 40; }
  const m = wandOf(rgb, 60, 110, 40);
  assert.equal(m.reduce((a, v) => a + v, 0), 900, 'the square, all of it and nothing else');
  const m2 = wandOf(rgb, 60, 110, 120);
  assert.equal(m2.reduce((a, v) => a + v, 0), 900, 'an edge stops it even when alike enough');
}
// the brush
{
  const m = stroke(new Uint8Array(N), 10, 10, 30, 10, 2);
  assert.ok(m[10 * GW + 20] && m[12 * GW + 20] && !m[13 * GW + 20] && !m[10 * GW + 33]);
}
// an outline at the photo's size onto the grid
{
  const W = GW * 4, H = GH * 4, src = new Uint8Array(W * H);
  for (let y = 0; y < H / 2; y++) for (let x = 0; x < W; x++) src[y * W + x] = 1;
  const m = maskToGrid(src, W, H);
  assert.ok(m[0] && m[(GH / 2 - 1) * GW] && !m[(GH / 2) * GW]);
}
// the file: drawn, unsure, an unsure guess, a sure guess; only drawn and (when done) accepted are taught
{
  const paint = new Uint8Array(N), code = new Uint8Array(N).fill(5), sure = new Float32Array(N).fill(0.9);
  paint[0] = 3; paint[1] = 255; sure[2] = SURE - 0.1;
  for (const done of [false, true]) {
    const { rgba, tally } = encodeFix(paint, { code, sure }, done);
    assert.deepEqual([rgba[0], rgba[1]], [3, DRAWN]);
    assert.deepEqual([rgba[4], rgba[5]], [0, DRAWN], 'unsure: drawn, nothing taught');
    assert.deepEqual([rgba[8], rgba[9]], [0, 0], 'an unsure guess is not kept');
    assert.deepEqual([rgba[12], rgba[13]], [5, done ? ACCEPTED : GUESSED]);
    assert.equal(tally.drawn, 1); assert.equal(tally.unsure, 1); assert.equal(tally.accepted, done ? N - 3 : 0);
    const t = lessonsOf(rgba, done);
    assert.equal(t[0], 3); assert.equal(t[1], 0); assert.equal(t[2], 0); assert.equal(t[3], done ? 5 : 0, 'the guess taught only once the photo is done');
    const d = decodeFix(rgba);
    assert.equal(d.paint[0], 3); assert.equal(d.paint[1], 255); assert.equal(d.paint[3], 0);
    assert.equal(d.kept[3], done ? 5 : 0);
  }
}
// the kinds: the older "paving" and "tree" are groups when the list that said them had no finer kinds; stairs is gone
{
  const old = ['other', 'grass', 'paving', 'tree', 'stairs'];
  assert.equal(codeOf('paving', old), 201); assert.equal(codeOf('tree', old), 202); assert.equal(codeOf('stairs', old), 0);
  assert.equal(codeOf('tree', KINDS), KINDS.indexOf('tree') + 1, 'a list that has evergreen: tree is tree');
  assert.equal(codeOf('grass', old), KINDS.indexOf('grass') + 1);
  // a house and a shed are one kind, building (the owner, 2026-12-04); older lists that say either are read as it
  assert.ok(KINDS.includes('building') && !KINDS.includes('house') && !KINDS.includes('shed'));
  assert.equal(codeOf('house', old), KINDS.indexOf('building') + 1); assert.equal(codeOf('shed', old), KINDS.indexOf('building') + 1);
  assert.ok(!KINDS.includes('stairs') && ['concrete', 'blacktop', 'gravel', 'pavers', 'evergreen', 'plant'].every((k) => KINDS.includes(k)));
  assert.ok(GROUPS[201].of.every((k) => KINDS.includes(k)) && GROUPS[202].of.every((k) => KINDS.includes(k)));
  assert.equal(nameOfCode(201), 'paved (which kind?)');
}
console.log('label tools: ok');
