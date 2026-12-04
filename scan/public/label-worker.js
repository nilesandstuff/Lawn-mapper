/**
 * THE LABEL CORRECTOR'S MODELS, OFF THE PAGE'S THREAD (core session, 2026-11-29; label-view.js is the page). The owner:
 * "When going to the next pic, the entire page freezes for 5-15 seconds. Sometimes its literally the entire page, and
 * sometimes its just that none of the buttons work". The yard labeller (onnxruntime-web) and the outliner (SlimSAM,
 * transformers.js) each took seconds of the page's own thread for every photo, and the next photo's were made while
 * the owner worked; here they run in a module worker instead (the page makes two, one a model, so a guess never waits
 * behind an outline).
 *
 * In (each with an id, answered with the same id, or { id, error }):
 *   { op: 'load', model }                          the labeller's .onnx (a same-origin path)      -> { id }
 *   { op: 'guess', model, rgba, lut }              IN_W x IN_H RGBA, the labeller's kinds -> codes -> { id, code, sure }
 *   { op: 'sam' }                                  load the outliner                              -> { id }
 *   { op: 'embed', name, blob }                    a photo's look for the outliner, kept          -> { id }
 *   { op: 'mask', name, blob, x, y }               the object at (x, y), 0-1 across the photo     -> { id, mask, iou }
 *   { op: 'drop', name }                           a look no longer wanted (no answer)
 */
import { IN_W, IN_H, toInput, guessOf, maskToGrid } from '/label-tools.js';

const ORT = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/';
const HF = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.1.2/dist/transformers.min.js';
const SAM_MODEL = 'Xenova/slimsam-77-uniform';
const KEEP = 2;                                    // the looks kept in EACH of the two outliners (this photo or the next, and a step back)

let lab = null, sam = null;
const looks = new Map();

function labeller(model) {
  if (!lab) {
    lab = (async () => {
      const ort = await import(`${ORT}ort.wasm.min.mjs`);
      ort.env.wasm.wasmPaths = ORT;
      const m = await fetch(model, { credentials: 'same-origin' });
      if (!m.ok) throw new Error(`the model: ${m.status}`);
      return { ort, sess: await ort.InferenceSession.create(await m.arrayBuffer(), { executionProviders: ['wasm'] }) };
    })();
    lab.catch(() => { lab = null; });
  }
  return lab;
}
function outliner() {
  if (!sam) {
    sam = (async () => {
      const T = await import(HF);
      T.env.allowLocalModels = false;
      const [model, processor] = await Promise.all([T.SamModel.from_pretrained(SAM_MODEL), T.AutoProcessor.from_pretrained(SAM_MODEL)]);
      return { T, model, processor };
    })();
    sam.catch(() => { sam = null; });
  }
  return sam;
}
function lookOf(name, blob) {
  if (!looks.has(name)) {
    const pr = outliner().then(async (s) => {
      const inputs = await s.processor(await s.T.RawImage.fromBlob(blob));
      return { inputs, emb: await s.model.get_image_embeddings(inputs) };
    });
    pr.catch(() => looks.delete(name));
    looks.set(name, pr);
  } else {                                         // used again: the newest
    const pr = looks.get(name); looks.delete(name); looks.set(name, pr);
  }
  while (looks.size > KEEP) looks.delete(looks.keys().next().value);
  return looks.get(name);
}

/** One job at a time in this worker, in the order asked. */
let q = Promise.resolve();
self.onmessage = ({ data }) => {
  if (data.op === 'drop') { looks.delete(data.name); return; }
  q = q.then(() => run(data)).then(
    ([out, tr]) => self.postMessage({ id: data.id, ...out }, tr || []),
    (e) => self.postMessage({ id: data.id, error: String(e?.message || e) }),
  );
};
async function run(d) {
  if (d.op === 'load') { await labeller(d.model); return [{}]; }
  if (d.op === 'guess') {
    const { ort, sess } = await labeller(d.model);
    const x = new ort.Tensor('float32', toInput(new Uint8ClampedArray(d.rgba)), [1, 3, IN_H, IN_W]);
    const t = (await sess.run({ pixels: x })).kinds, [, C, h, w] = t.dims;
    const g = guessOf(t.data, C, h, w, d.lut ? new Uint8Array(d.lut) : null);
    return [{ code: g.code, sure: g.sure }, [g.code.buffer, g.sure.buffer]];
  }
  if (d.op === 'sam') { await outliner(); return [{}]; }
  if (d.op === 'embed') { await lookOf(d.name, d.blob); return [{}]; }
  if (d.op === 'mask') {
    const s = await outliner(), { inputs, emb } = await lookOf(d.name, d.blob);
    const [rh, rw] = inputs.reshaped_input_sizes[0];
    const input_points = new s.T.Tensor('float32', [d.x * rw, d.y * rh], [1, 1, 1, 2]);
    const input_labels = new s.T.Tensor('int64', BigInt64Array.from([1n]), [1, 1, 1]);
    const out = await s.model({ ...emb, input_points, input_labels });
    const masks = await s.processor.post_process_masks(out.pred_masks, inputs.original_sizes, inputs.reshaped_input_sizes);
    const m = masks[0][0], [n, H, W] = m.dims, iou = out.iou_scores.data;
    let best = 0; for (let i = 1; i < n; i++) if (iou[i] > iou[best]) best = i;
    const mask = maskToGrid(m.data.subarray(best * H * W, (best + 1) * H * W), W, H);
    return [{ mask, iou: Number(iou[best]) }, [mask.buffer]];
  }
  throw new Error(`no such job: ${d.op}`);
}
