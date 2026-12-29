/**
 * THE REPLAY OF A CAPTURE (core session, 2026-12-29; docs/SCAN-PLAN.md 200): a video capture ("Capture only") run through the whole app afterwards, on the phone
 * left alone. What the page says of one and when it may start: pure, tests in scan/test/recording.test.js.
 */
export const OF_CAPTURE = 'replay of a capture';   // its name in the walks list (summary.kind) and in its twin's meta.json

/** Is this walk (its summary) a video capture? */
export const isCapture = (s) => !!s?.captureOnly;

const gb = (bytes) => `${(bytes / 1e9).toFixed(1)} GB`;

/** What the replay list says of a capture. walks: the site's list ({ id, summary }), for the replays already made of it. */
export function captureRow(rec, s, walks, onPhone) {
  const ended = (x) => (x.summary.errors || []).some((e) => /^replay ended: FINISHED/.test(e)) && !x.summary.leftFront;
  const again = (walks || []).filter((x) => String(x.summary?.replayOf || '') === String(rec.walk));
  const been = again.some(ended) ? 'replayed already, to its end' : again.length ? 'a replay was begun but cut short or left' : (walks || []).some((x) => x.id === rec.walk) ? 'not replayed yet' : null;
  return ['video capture', s.seconds ? `${Math.max(1, Math.round(s.seconds / 60))} min` : null, onPhone ? `${gb(rec.bytes)}, on this phone` : `NOT on this phone: ${gb(rec.bytes)} are fetched first, over wifi`, been].filter(Boolean).join(', ');
}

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
