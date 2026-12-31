/**
 * scan.<home domain> -- THE YARD AR TOOL'S WORKER (core session, docs/SCAN-PLAN.md).
 *
 * The page and its modules are static (scan/public, scan/lib and the vendored
 * engine, put together by scan/tools/prepare.mjs). Everything about accounts
 * and maps comes from Lawn Mapper's Worker over a service binding (LAWNMAP),
 * addressed to its own host (LAWNMAP_HOST), the way the water tool and the
 * home page's dashboard do it (water/src/index.js, home/src/index.js;
 * docs/MAPS.md): same-origin calls, the shared sign-in cookie travels.
 *
 * ADMIN ONLY while phase 1 (does the tracking hold on both phones) is
 * measured: with ADMIN_ONLY "1" every request but /api/auth/* first asks
 * Lawn Mapper who this is, and anyone but the admin gets a "not open yet"
 * page (404) and no data. It fails closed.
 */

import { afterWalks } from './after.js';
import { walks } from './walks.js';
import { lessons } from './lessons.js';
import { twin, reference, warp, things, plants, marks, surfaces, edits, model } from './twin.js';
import { recording } from './recording.js';
import { closings } from './closings.js';
import { thermal, noteWalk } from './thermal.js';
import { noteSnap } from './thermal-snap.js';
import { app, appCookieUpgrade } from './app.js';
import { eyes } from './eyes.js';

/** GETs passed on to Lawn Mapper for the page's own use (the photo and the lidar come in phase 2). */
export const PROXIED = ['/api/imagery', '/api/parcel', '/api/shade/lidar', '/api/lidar/tiles'];

/** The account routes, as home/src/index.js FORWARDED names them. */
export const ACCOUNT = (p) => p === '/api/maps' || p.startsWith('/api/maps/') || p === '/api/tools' || p.startsWith('/api/auth/');

/** Where a request goes on Lawn Mapper, or null when it is not passed on. */
export function upstreamFor(url, lawnmapHost, method = 'GET') {
  if (!lawnmapHost) return null;
  const pass = ACCOUNT(url.pathname) || (method === 'GET' && PROXIED.includes(url.pathname));
  return pass ? `https://${lawnmapHost}${url.pathname}${url.search}` : null;
}

/** Is this request from the admin? Asked of Lawn Mapper with the visitor's cookie; any failure is no. */
export async function isAdmin(request, env) {
  if (!env.LAWNMAP || !env.LAWNMAP_HOST) return false;
  try {
    const res = await env.LAWNMAP.fetch(new Request(`https://${env.LAWNMAP_HOST}/api/auth/me`, {
      headers: { Cookie: request.headers.get('Cookie') || '', Accept: 'application/json' },
    }));
    if (!res.ok) return false;
    return (await res.json())?.user?.admin === true;
  } catch {
    return false;
  }
}

export const homeOf = (lawnmapHost) => (lawnmapHost || '').split('.').slice(1).join('.');

export function notOpenYet(home) {
  const dash = home ? `https://${home}/dashboard` : '/';
  return new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Yard AR</title>
<meta name="robots" content="noindex"><style>body{font:16px/1.5 system-ui,sans-serif;max-width:560px;margin:0 auto;padding:32px 16px;background:#f6f8f7;color:#17201c}@media (prefers-color-scheme:dark){body{background:#101513;color:#e7eeea}a{color:#6aa8ff}}</style></head>
<body><h1>Yard AR isn't open yet</h1><p>It's being tested. <a href="${dash}">Back to your maps</a></p></body></html>`, {
    status: 404, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}

const notFound = () => new Response(JSON.stringify({ error: 'Not found' }), { status: 404, headers: { 'Content-Type': 'application/json' } });

/** The static answer, never cached where a non-admin could be served it; the engine's big files may sit in the phone's own cache. */
function privately(res, path) {
  const out = new Response(res.body, res);
  out.headers.set('Cache-Control', path.startsWith('/vendor/') ? 'private, max-age=86400' : 'private, no-store');
  out.headers.set('X-Robots-Tag', 'noindex');
  return out;
}

export default {
  // every 20 minutes (scan/wrangler.toml [triggers], prepare.mjs): start S3 when a walk is due (src/after.js)
  async scheduled(event, env, ctx) {
    ctx.waitUntil(afterWalks(env).then((r) => console.log(`after a walk: ${JSON.stringify(r)}`), (e) => console.log(`after a walk: ${e.message}`)));
  },
  async fetch(request, env) {
    const url = new URL(request.url);
    // the app's pairing (src/app.js) is a sign-in too: it carries its own one-time proof
    const signIn = url.pathname.startsWith('/api/auth/') || url.pathname === '/api/app/claim';
    const home = homeOf(env.LAWNMAP_HOST);
    if (env.ADMIN_ONLY === '1' && !signIn && !(await isAdmin(request, env))) {
      return url.pathname.startsWith('/api/') ? notFound() : notOpenYet(home);
    }
    if (!url.pathname.startsWith('/api/')) {
      const res = await env.ASSETS.fetch(request);
      const out = env.ADMIN_ONLY === '1' ? privately(res, url.pathname) : new Response(res.body, res);
      // the app's sign-in, for the whole home domain (src/app.js appCookieUpgrade: the readings page, bridge 7)
      const up = appCookieUpgrade(request, url);
      if (up) out.headers.append('Set-Cookie', up);
      return out;
    }
    // the Android app (src/app.js): its build, its download and its pairing
    const appRoute = await app(request, env, url);
    if (appRoute) return appRoute;
    // the walks kept on the site (src/walks.js): the admin only, whether or not the site is open
    const kept = await walks(request, env, url, { isAdmin });
    if (kept) return kept;
    // the map's reference walk (src/twin.js reference): the admin only, the same way
    const referred = await reference(request, env, url, { isAdmin });
    if (referred) return referred;
    // the things placed on the map (src/twin.js things; lib/things.js): the admin only
    const placed = await things(request, env, url, { isAdmin });
    if (placed) return placed;
    // the marks placed on the map, kept with it (src/twin.js marks): the admin only
    const marked = await marks(request, env, url, { isAdmin });
    if (marked) return marked;
    // what the owner erased on the map (src/twin.js edits): the admin only
    const edited = await edits(request, env, url, { isAdmin });
    if (edited) return edited;
    // a walk's ground on the map (src/twin.js surfaces; scan/tools/surfaces.py): the admin only, read only
    const ground = await surfaces(request, env, url, { isAdmin });
    if (ground) return ground;
    // a walk's plants on the map (src/twin.js plants; scan/tools/plants.py): the admin only, read only
    const grown = await plants(request, env, url, { isAdmin });
    if (grown) return grown;
    // the map's photo stretched onto the lidar (src/twin.js warp): the admin only
    const warped = await warp(request, env, url, { isAdmin });
    if (warped) return warped;
    // the models the phone runs itself (src/twin.js model; the label corrector): the admin only
    const modelled = await model(request, env, url, { isAdmin });
    if (modelled) return modelled;
    // the public pictures the owner goes through for the labeller (src/lessons.js): the admin only
    const taught = await lessons(request, env, url, { isAdmin });
    if (taught) return taught;
    // what is put before the owner's eyes, and what they said of it (src/eyes.js): the admin only
    const looked = await eyes(request, env, url, { isAdmin });
    if (looked) return looked;
    // the walks' twins (src/twin.js): the admin only, the same way
    // DEV ONLY: a map's thermal walks, for the water map (src/thermal.js): the admin only
    const heat = await thermal(request, env, url, { isAdmin });
    if (heat) return heat;
    const twinned = await twin(request, env, url, { isAdmin, noteThermal: noteWalk, noteSnap });
    if (twinned) return twinned;
    // a walk's ARCore recording, for replay (src/recording.js): the admin only, the same way
    const recorded = await recording(request, env, url, { isAdmin });
    if (recorded) return recorded;
    // why the app closed by itself (src/closings.js): the admin only
    const closed = await closings(request, env, url, { isAdmin });
    if (closed) return closed;
    const up = upstreamFor(url, env.LAWNMAP_HOST, request.method);
    if (!up) return notFound();
    if (env.LAWNMAP) return env.LAWNMAP.fetch(new Request(up, request));
    return new Response(JSON.stringify({ error: 'no-lawnmap' }), { status: 503, headers: { 'Content-Type': 'application/json' } });
  },
};
