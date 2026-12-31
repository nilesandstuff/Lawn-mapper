/**
 * THE REPLAY OF A CAPTURE (core session, 2026-12-29; docs/SCAN-PLAN.md 200): a video capture ("Capture only") run through the whole app afterwards, on the phone
 * left alone. What the page says of one and when it may start: pure, tests in scan/test/recording.test.js.
 */
export const OF_CAPTURE = 'replay of a capture';   // its name in the walks list (summary.kind) and in its twin's meta.json

/** Is this walk (its summary) a video capture? */
export const isCapture = (s) => !!s?.captureOnly;

const gb = (bytes) => `${(bytes / 1e9).toFixed(1)} GB`;

/** What the replay list says of a capture. walks: the site's list ({ id, summary }), for the replays already made of it.
 *  apart: this app brings recordings by themselves (bridge 16), so whether it is here is said by a button of its own. */
export function captureRow(rec, s, walks, onPhone, apart = false) {
  const ended = (x) => (x.summary.errors || []).some((e) => /^replay ended: FINISHED/.test(e)) && !x.summary.leftFront;
  const again = (walks || []).filter((x) => String(x.summary?.replayOf || '') === String(rec.walk));
  const been = again.some(ended) ? 'replayed already, to its end' : again.length ? 'a replay was begun but cut short or left' : (walks || []).some((x) => x.id === rec.walk) ? 'not replayed yet' : null;
  return ['video capture', s.seconds ? `${Math.max(1, Math.round(s.seconds / 60))} min` : null, apart ? gb(rec.bytes) : onPhone ? `${gb(rec.bytes)}, on this phone` : `NOT on this phone: ${gb(rec.bytes)} are fetched first, over wifi`, been].filter(Boolean).join(', ');
}

/* BROUGHT TO THE PHONE BY ITSELF (bridge 16, 2026-12-30; docs/SCAN-PLAN.md 216; the owner, of downloading one from the site: "yes I do need to do that. I don't
   have any of the long video walks saved on my phone"). A long recording gets a button that only downloads it, and says how far it is; the phone may be left
   meanwhile, and what has come is never lost. A small one is fetched as it is tapped, as before. */
export const BY_ITSELF = 500e6;   // bytes: every capture, and an ordinary recording from here up, is downloaded first and replayed after

/** The download button of one that is not on this phone. d: what the app says of it ({ got, total, state, error }), or null when it knows nothing of it; keep: recordings are kept on the phone.
 *  -> { text, note, can (it may be tapped), pause, drop (what has come may be thrown away) } */
export function downloadRow(bytes, d, keep = true) {
  const total = d?.total || bytes, got = d?.got || 0, pct = Math.min(99, Math.floor((got / total) * 100)), far = `${pct}%, ${(got / 1e9).toFixed(1)} of ${gb(total)}`;
  const goes = 'It goes on with the screen off or this app left, and a notice shows how far it is.';
  if (d?.state === 'going') return { text: got ? far : 'Starting…', note: `Downloading to this phone. ${goes} Away from wifi it goes on over your mobile data: Pause stops it.`, can: false, pause: true, drop: false };
  if (d?.state === 'waiting') return { text: got ? `Waiting its turn at ${far}` : 'Waiting its turn', note: 'It begins by itself when the one before it is here.', can: false, pause: true, drop: false };
  if (got || d?.error) return { text: got ? `Stopped at ${far}: tap to carry on` : 'Not begun: tap to try again', note: `${d.error ? `${got ? `It stopped because ${d.error}` : d.error[0].toUpperCase() + d.error.slice(1)}. ` : ''}${got ? 'What has come is kept on this phone, and it carries on from there. Wifi is best.' : 'Wifi is best.'}`, warn: !!d.error, can: true, pause: false, drop: got > 0 };
  return { text: `Download to this phone (${gb(bytes)})`, note: `Not on this phone yet. Wifi is best: it is big. ${goes} If it is cut off, what has come is kept and one tap carries on.${keep ? '' : ' "Keep recordings on this phone" is off above, so it leaves the phone again after its replay.'}`, can: true, pause: false, drop: false };
}

/* A LIGHTER COPY (2026-12-31, docs/SCAN-PLAN.md 219): a capture whose replay ran the phone out of memory has one on the site ({ slim, bytes, whole }: src/recording.js).
   The big one on the phone is then no longer offered for a replay, but to be changed for it. */
/** Is the phone's copy of this recording the big one, with a lighter one waiting on the site? here: what the app says of its copy ({ bytes, sent }) */
export const isOld = (rec, here) => !!(rec?.slim && here && here.sent && here.bytes !== rec.bytes);
/** What to say of one with a lighter copy, before it is here. */
export const slimLine = (rec, here) => (isOld(rec, here) ? `This phone's copy (${gb(here.bytes)}) is too big for a replay: it runs the phone out of memory. A lighter one is ready (${gb(rec.bytes)}). The full one stays on the site. ` : `This is a lighter copy, made for replays; the full one (${gb(rec.whole)}) stays on the site. `);

/** Why a recording may not be replayed yet, or null. A capture never falls to whatever map is open. none: the site answered that it has no results of the walk (replayed as it always was), rather than not answering. */
export function notReady({ summary, none = false, map = null, openMap = null }) {
  if (!summary) return none ? null : 'The site could not say how this walk was recorded, so it was not started. Check the signal and tap it again.';
  if (!isCapture(summary)) return null;
  if (!map) return 'The map this capture belongs to could not be read, so it was not started. Check the signal and tap it again.';
  if (openMap !== map) return 'This capture\'s map could not be opened, so it was not started. Check the signal and tap it again.';
  return null;
}

/** Over the picture while it runs: how far, and to leave it alone. */
export const runningLine = (atMs, ofS) => `Replay of a capture: ${Math.floor(atMs / 60000)}${ofS ? ` of about ${Math.max(1, Math.round(ofS / 60))}` : ''} min. Leave the phone plugged in with this screen open; it stops by itself.`;

/** After it: what to do. end: { status, left, lost (parts the phone would not keep) }; waiting: parts still on the page (not yet the app's); byApp: the app sends for itself. -> { text, warn } */
export function endLine({ status, left = 0, lost = 0 }, waiting, byApp) {
  const over = waiting ? `Keep this app open and in front: ${waiting.toLocaleString('en-US')} part${waiting === 1 ? '' : 's'} still to ${byApp ? 'hand over' : 'send'}.` : byApp ? 'Nothing more to do: the app sends the rest by itself, and may be left.' : 'Nothing more to do: everything is sent.';
  if (status !== 'FINISHED') return { warn: true, text: `The replay stopped before the capture's end${status ? ` (${status})` : ''}, so it has to be run again. ${over}` };
  if (lost) return { warn: true, text: `The replay reached the capture's end, but ${lost.toLocaleString('en-US')} of its parts could not be kept on this phone (is it full?), so it has to be run again once there is room. ${over}` };
  if (left) return { warn: true, text: `The replay reached the capture's end, but the app was left ${left === 1 ? 'once' : `${left} times`} while it ran, so it may have a gap and is best run again. ${over}` };
  return { warn: false, text: `The replay ran to the capture's end. ${over}` };
}
