/**
 * DRAWING OVER THE CAMERA, IN PLAIN WEBGL (core session, docs/SCAN-PLAN.md phases 1-2).
 *
 * Both engines hand over a GL context, a view matrix and a projection; this draws with them and puts the GL state
 * back (the 8th Wall engine shares its context with us). three.js comes in with the viewer (phase 4), not before.
 *
 *   items    small things rebuilt each frame: { kind: 'pin' | 'dot' | 'mark', at: {x, y, z}, color }
 *   dots     many small discs in one draw: { points: [{x, y, z}], color, r }
 *   statics  big meshes built once (the lot's lidar, SCAN-H2), each drawn through its own model matrix:
 *            { mesh (from makeMesh), model: Float32Array(16) | null, color, through: true } -- `through` draws it
 *            translucent and without writing depth, so it never hides the pins or the dots
 */
import { multiply } from './frames.js';

const VS = 'attribute vec3 p; uniform mat4 mvp; void main(){ gl_Position = mvp * vec4(p, 1.0); }';
const FS = 'precision mediump float; uniform vec4 c; void main(){ gl_FragColor = c; }';
/* THE LIDAR'S OWN SHADERS (2026-11-07, the owner: real physical objects should hide the shapes): each fragment's
   distance along the camera's axis against the phone's own depth at that spot of the screen (occ, OCC_RANGE metres
   per 255, 0 = no depth there); a fragment farther than the real surface by OCC_MARGIN is not drawn */
/* (2026-11-10, the owner: "arcore has a native occlusion feature that works with depth api") ARCore's guide has no
   switch for it: the depth picture goes to the shader, each drawn pixel is compared with it and faded over a soft
   ramp. So here: the depth read between its four nearest cells (cells with no depth left out, so a hole never reads
   as "something very near"), and a fragment fades out from a little behind the real surface (10 cm and 3% of the
   distance, the depth's own error growing with it) to two and a half times that, where it is gone. The picture is the
   app's smoothed one at its own size every frame (bridge 5, OCC_RANGE_FULL metres per 255) or, before that, 24 x 42
   samples of the page's own depth four times a second (OCC_RANGE). */
/* TWO FEET OF SLACK (the owner, 2026-11-12, after a walk whose AR walls sat "nearly perfectly lined with real walls,
   which meant that if arcore budged even a couple inches, the ar walls would be hidden": "a decently big offset...
   Maybe 2 feet. So only hide the ar if it sits 2 feet beyond the actual depth"). A fragment is drawn in full until it
   is OCC_SLACK_M (plus 3% of the distance, the depth's own error) behind the real surface, and is gone OCC_FADE_M
   further on. It was 10 cm. */
export const OCC_SLACK_M = 0.61, OCC_FADE_M = 0.25;
export const OCC_RANGE = 20, OCC_MARGIN = 0.3, OCC_RANGE_FULL = 51;
const VS_L = 'attribute vec3 p; uniform mat4 mvp; uniform mat4 mv; varying float ez; void main(){ ez = -(mv * vec4(p, 1.0)).z; gl_Position = mvp * vec4(p, 1.0); }';
const FS_L = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform vec4 c; uniform sampler2D occ; uniform float useOcc; uniform vec4 vpr; uniform vec2 occSize; uniform float occRange; varying float ez;
void main(){
  float vis = 1.0;
  if (useOcc > 0.5) {
    vec2 uv = vec2((gl_FragCoord.x - vpr.x) / vpr.z, 1.0 - (gl_FragCoord.y - vpr.y) / vpr.w);
    vec2 p = uv * occSize - 0.5, f = fract(p), s = 1.0 / occSize, b = (floor(p) + 0.5) * s;
    float d00 = texture2D(occ, b).r, d10 = texture2D(occ, b + vec2(s.x, 0.0)).r, d01 = texture2D(occ, b + vec2(0.0, s.y)).r, d11 = texture2D(occ, b + s).r;
    float w00 = (1.0 - f.x) * (1.0 - f.y) * step(0.002, d00), w10 = f.x * (1.0 - f.y) * step(0.002, d10), w01 = (1.0 - f.x) * f.y * step(0.002, d01), w11 = f.x * f.y * step(0.002, d11);
    float w = w00 + w10 + w01 + w11;
    if (w > 0.0) {
      float d = (d00 * w00 + d10 * w10 + d01 * w01 + d11 * w11) / w * occRange;
      float m = ${OCC_SLACK_M.toFixed(2)} + 0.03 * d;
      vis = 1.0 - smoothstep(d + m, d + m + ${OCC_FADE_M.toFixed(2)}, ez);
    }
  }
  if (vis < 0.02) discard;
  gl_FragColor = vec4(c.rgb, c.a * vis);
}`;

function compile(gl, type, src) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || 'shader');
  return s;
}

/** A flat ring in the x/z plane, radii r0..r1, as triangles. */
export function ring(at, r0, r1, n = 24, y = 0, out = []) {
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2, b = ((i + 1) / n) * Math.PI * 2;
    const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
    out.push(at.x + r0 * ca, at.y + y, at.z + r0 * sa, at.x + r1 * ca, at.y + y, at.z + r1 * sa, at.x + r1 * cb, at.y + y, at.z + r1 * sb);
    out.push(at.x + r0 * ca, at.y + y, at.z + r0 * sa, at.x + r1 * cb, at.y + y, at.z + r1 * sb, at.x + r0 * cb, at.y + y, at.z + r0 * sb);
  }
  return out;
}
/** A thin upright post: two crossed quads, so it shows from any side. */
function post(at, w, h) {
  const v = [], x = at.x, y = at.y, z = at.z, a = w / 2;
  const quad = (x0, z0, x1, z1) => v.push(x0, y, z0, x1, y, z1, x1, y + h, z1, x0, y, z0, x1, y + h, z1, x0, y + h, z0);
  quad(x - a, z, x + a, z); quad(x, z - a, x, z + a);
  return v;
}
/** An axis-aligned box from (x0, y0, z0) to (x1, y1, z1), 12 triangles, pushed onto out. */
export function box(out, x0, y0, z0, x1, y1, z1) {
  const q = (a, b, c, d) => out.push(...a, ...b, ...c, ...a, ...c, ...d);
  const A = [x0, y0, z0], B = [x1, y0, z0], C = [x1, y0, z1], D = [x0, y0, z1], E = [x0, y1, z0], F = [x1, y1, z0], G = [x1, y1, z1], H = [x0, y1, z1];
  q(A, B, C, D); q(E, F, G, H); q(A, B, F, E); q(B, C, G, F); q(C, D, H, G); q(D, A, E, H);
  return out;
}

export function makeDrawer(gl) {
  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl, gl.VERTEX_SHADER, VS));
  gl.attachShader(prog, compile(gl, gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog) || 'program');
  const aP = gl.getAttribLocation(prog, 'p'), uMvp = gl.getUniformLocation(prog, 'mvp'), uC = gl.getUniformLocation(prog, 'c');
  const buf = gl.createBuffer();
  const progL = gl.createProgram();
  gl.attachShader(progL, compile(gl, gl.VERTEX_SHADER, VS_L));
  gl.attachShader(progL, compile(gl, gl.FRAGMENT_SHADER, FS_L));
  gl.linkProgram(progL);
  if (!gl.getProgramParameter(progL, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(progL) || 'program');
  const L = { aP: gl.getAttribLocation(progL, 'p'), mvp: gl.getUniformLocation(progL, 'mvp'), mv: gl.getUniformLocation(progL, 'mv'), c: gl.getUniformLocation(progL, 'c'), occ: gl.getUniformLocation(progL, 'occ'), size: gl.getUniformLocation(progL, 'occSize'), range: gl.getUniformLocation(progL, 'occRange'), use: gl.getUniformLocation(progL, 'useOcc'), vpr: gl.getUniformLocation(progL, 'vpr') };
  const occTex = gl.createTexture();
  let occFor = null;

  function geometry(item) {
    const at = item.at;
    if (item.kind === 'dot') return [ring(at, 0, 0.05, 20, 0.005), ring(at, 0.09, 0.11, 24, 0.005)];
    if (item.kind === 'mark') return [ring(at, 0, 0.04, 16, 0.005), post(at, 0.015, 0.25)];
    return [ring(at, 0.07, 0.11, 24, 0.005), post(at, 0.02, 0.4), ring({ x: at.x, y: at.y + 0.4, z: at.z }, 0, 0.05, 16, 0)];
  }

  /** A mesh kept on the GPU: verts a flat array of x, y, z triangles. */
  function makeMesh(verts) {
    const b = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, b);
    gl.bufferData(gl.ARRAY_BUFFER, verts instanceof Float32Array ? verts : new Float32Array(verts), gl.STATIC_DRAW);
    return { buf: b, n: verts.length / 3, free: () => gl.deleteBuffer(b) };
  }

  /** Draw with this frame's matrices. Leaves the GL state as found. */
  /** occlusion: { w, h, data: Uint8Array w*h, rows from the screen's top, range (default OCC_RANGE) m per 255 } or null */
  const dotBufs = new WeakMap(), dotLive = [];
  /* THE DEPTH MASK IS NOT ASKED FOR (2026-12-30; docs/SCAN-PLAN.md 214). Of the eleven settings read here so they can be
     put back, the browser knows ten by itself; for DEPTH_WRITEMASK it asks the graphics process and WAITS until that has
     done everything handed to it, on every frame. Nobody else changes it: it is put back to what it always is, true. */
  function draw({ view, proj, viewport, framebuffer = null, items = [], dots = [], statics = [], occlusion = null }) {
    if (!view || !proj || (!items.length && !dots.length && !statics.length)) return;
    const was = {
      prog: gl.getParameter(gl.CURRENT_PROGRAM), buf: gl.getParameter(gl.ARRAY_BUFFER_BINDING), fb: gl.getParameter(gl.FRAMEBUFFER_BINDING),
      depth: gl.isEnabled(gl.DEPTH_TEST), blend: gl.isEnabled(gl.BLEND), cull: gl.isEnabled(gl.CULL_FACE), vp: gl.getParameter(gl.VIEWPORT),
      unit: gl.getParameter(gl.ACTIVE_TEXTURE),
    };
    gl.bindFramebuffer(gl.FRAMEBUFFER, framebuffer);
    if (viewport) gl.viewport(viewport.x, viewport.y, viewport.w, viewport.h);
    gl.useProgram(prog);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.disable(gl.CULL_FACE);
    const vp = multiply(proj, view);
    gl.enableVertexAttribArray(aP);
    /* (2026-11-07, the owner: "neither real world objects or lidar objects block the rendered lidar, but in real life
       they do") the see-through meshes first fill the depth buffer alone, so each pixel then shows only the nearest
       lidar surface, tinted, and the far side of the house or the shape behind it no longer shows through; and with the
       phone's depth (occlusion) a lidar surface behind a real one is not drawn at all */
    const lit = statics.filter((x) => x.mesh?.n);
    if (lit.length) {
      gl.disableVertexAttribArray(aP);
      gl.useProgram(progL);
      gl.enableVertexAttribArray(L.aP);
      gl.activeTexture(gl.TEXTURE0);
      const wasTex = gl.getParameter(gl.TEXTURE_BINDING_2D);
      gl.bindTexture(gl.TEXTURE_2D, occTex);
      const useOcc = !!(occlusion && occlusion.data && occlusion.w && occlusion.h);
      if (useOcc && occFor !== occlusion) {
        gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, occlusion.w, occlusion.h, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, occlusion.data);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        occFor = occlusion;
      }
      const vpNow = viewport || { x: 0, y: 0, w: gl.drawingBufferWidth, h: gl.drawingBufferHeight };
      if (useOcc) { gl.uniform2f(L.size, occlusion.w, occlusion.h); gl.uniform1f(L.range, occlusion.range || OCC_RANGE); }
      gl.uniform1i(L.occ, 0); gl.uniform1f(L.use, useOcc ? 1 : 0); gl.uniform4f(L.vpr, vpNow.x, vpNow.y, vpNow.w, vpNow.h);
      const pass = (colour) => {
        for (const s of lit) {
          gl.uniformMatrix4fv(L.mvp, false, s.model ? multiply(vp, s.model) : vp);
          gl.uniformMatrix4fv(L.mv, false, s.model ? multiply(view, s.model) : view);
          gl.uniform4fv(L.c, s.color || [1, 1, 1, 0.2]);
          gl.depthMask(colour ? !s.through : true);
          gl.bindBuffer(gl.ARRAY_BUFFER, s.mesh.buf);
          gl.vertexAttribPointer(L.aP, 3, gl.FLOAT, false, 0, 0);
          gl.drawArrays(gl.TRIANGLES, 0, s.mesh.n);
        }
      };
      gl.colorMask(false, false, false, false); pass(false); gl.colorMask(true, true, true, true);
      // then tinted, only where each is the nearest (LEQUAL against the depth just written)
      pass(true);
      gl.bindTexture(gl.TEXTURE_2D, wasTex);
      gl.disableVertexAttribArray(L.aP);
      gl.useProgram(prog);
      gl.enableVertexAttribArray(aP);
    }
    gl.depthMask(true);
    // the pins, marks and dots stay in view whatever lidar stands before them (it may be placed wrong)
    if (statics.length) gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.uniformMatrix4fv(uMvp, false, vp);
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.vertexAttribPointer(aP, 3, gl.FLOAT, false, 0, 0);
    /* the dots' discs are made once for each list of points and kept on the GPU while the list is the same one
       (2026-11-27): the page hands a new list a few times a second, and the frames between drew the same discs made
       again, a thousand points and more */
    for (const d of dots) {
      if (!d.points?.length) continue;
      let k = dotBufs.get(d.points);
      if (!k || k.r !== (d.r || 0.03)) {
        if (k) gl.deleteBuffer(k.buf);
        const v = [];
        for (const p of d.points) ring(p, 0, d.r || 0.03, 8, 0, v);
        k = { buf: gl.createBuffer(), n: v.length / 3, r: d.r || 0.03 };
        gl.bindBuffer(gl.ARRAY_BUFFER, k.buf);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
        dotBufs.set(d.points, k);
        dotLive.push([d.points, k]);
      }
      gl.uniform4fv(uC, d.color || [0, 0, 0, 1]);
      gl.bindBuffer(gl.ARRAY_BUFFER, k.buf);
      gl.vertexAttribPointer(aP, 3, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, k.n);
    }
    // the lists no longer drawn give their buffers back
    for (let i = dotLive.length - 1; i >= 0; i--) if (!dots.some((d) => d.points === dotLive[i][0])) { gl.deleteBuffer(dotLive[i][1].buf); dotBufs.delete(dotLive[i][0]); dotLive.splice(i, 1); }
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.vertexAttribPointer(aP, 3, gl.FLOAT, false, 0, 0);
    for (const item of items) {
      gl.uniform4fv(uC, item.color || [1, 1, 1, 1]);
      for (const part of geometry(item)) {
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(part), gl.DYNAMIC_DRAW);
        gl.drawArrays(gl.TRIANGLES, 0, part.length / 3);
      }
    }
    gl.disableVertexAttribArray(aP);
    gl.bindBuffer(gl.ARRAY_BUFFER, was.buf);
    gl.activeTexture(was.unit);
    gl.useProgram(was.prog);
    gl.bindFramebuffer(gl.FRAMEBUFFER, was.fb);
    gl.depthMask(true);
    if (!was.depth) gl.disable(gl.DEPTH_TEST);
    if (!was.blend) gl.disable(gl.BLEND);
    if (was.cull) gl.enable(gl.CULL_FACE);
    if (was.vp) gl.viewport(was.vp[0], was.vp[1], was.vp[2], was.vp[3]);
  }
  return { draw, makeMesh };
}

/**
 * THE LOT'S LIDAR AS A MESH, in map coordinates (e, height, n), from what the worker sends (scan/public/lidar-worker.js
 * overlay): solids [e, n, z0, z1] per 0.25 m cell (walls, fences, trunks, shrubs: what the match matches against) and
 * tall [e, n, z0, z1, roof] per shade-map column (overlay.tallCell m on a side; canopy, or a roof). Returns { solids: verts, canopy: verts, roofs: verts }.
 */
export function lidarMeshes(overlay) {
  const solids = [], canopy = [], roofs = [];
  const s = overlay.solids || [], c = overlay.cell || 0.25;
  for (let i = 0; i + 3 < s.length; i += 4) box(solids, s[i], s[i + 2], s[i + 1], s[i] + c, s[i + 3], s[i + 1] + c);
  const t = overlay.tall || [], tc = overlay.tallCell || 1;
  for (let i = 0; i + 4 < t.length; i += 5) box(t[i + 4] ? roofs : canopy, t[i], t[i + 2], t[i + 1], t[i] + tc, t[i + 3], t[i + 1] + tc);
  // the straightened roofs: [e0, n0, e1, n1, z0, z1] per run along a row of the match's grid
  const R = overlay.roofRuns || [];
  for (let i = 0; i + 5 < R.length; i += 6) box(roofs, R[i], R[i + 4], R[i + 1], R[i + 2], R[i + 5], R[i + 3]);
  return { solids, canopy, roofs };
}
