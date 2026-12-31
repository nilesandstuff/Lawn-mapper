// The co-op maintenance site. Every page but signing in and an invite link
// needs an account; only officers can add, change or delete, except that anyone can
// report a problem or add a project.

import { layout, html } from './html.js';
import * as auth from './auth.js';
import * as people from './people.js';
import * as posts from './posts.js';
import * as projects from './projects.js';
import { daily } from './mail.js';

const HEADERS = {
  'Content-Security-Policy': "default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self' blob:; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
  'X-Content-Type-Options': 'nosniff',
  // not no-referrer: that makes browsers send "Origin: null" with a form
  'Referrer-Policy': 'same-origin',
  'Strict-Transport-Security': 'max-age=31536000',
  'X-Robots-Tag': 'noindex, nofollow',
};
const BODY_MAX = 12 * 1024 * 1024;

const show = (page, status = 200) => new Response(String(page), { status, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
const go = (to) => new Response(null, { status: 303, headers: { Location: to } });
const answer = (r) => (r instanceof Response ? r : show(r.page, r.status));
const plain = (user, title, line, status) => show(layout({ user, title, body: html`<h1>${title}</h1><p>${line}</p><p><a href="/">Home</a></p>` }), status);
const missing = (user) => plain(user, 'Not found', "That page doesn't exist, or was deleted.", 404);

const KINDS = {
  notices: { list: posts.noticesPage, form: posts.noticeForm, save: posts.saveNotice },
  purchases: { list: posts.purchasesPage, form: posts.purchaseForm, save: posts.savePurchase },
  chores: { list: posts.choresPage, form: posts.choreForm, save: posts.saveChore },
  polls: { list: posts.pollsPage, form: posts.pollForm, save: posts.savePoll },
  problems: { list: posts.problemsPage, form: posts.problemForm, save: posts.saveProblem },
  projects: { list: projects.projectsPage, form: projects.projectForm, save: projects.saveProject },
};

async function handle(request, env) {
  const url = new URL(request.url);
  const path = url.pathname;
  const post = request.method === 'POST';
  if (path === '/robots.txt') return new Response('User-agent: *\nDisallow: /\n', { headers: { 'Content-Type': 'text/plain' } });
  if (!post && request.method !== 'GET' && request.method !== 'HEAD') return new Response(null, { status: 405 });

  let form = null;
  if (post) {
    // Only forms on this site. The other nilesandstuff.com sites count as the
    // same site to a cookie, so SameSite alone doesn't cover this.
    if (request.headers.get('Origin') !== url.origin) return plain(null, "That didn't work", 'Go back and try again.', 403);
    if (Number(request.headers.get('Content-Length') || 0) > BODY_MAX) return plain(null, 'Too big', 'That photo is too big (10 MB at most).', 413);
    try { form = await request.formData(); } catch { form = new FormData(); }
  }

  const invited = path.match(/^\/join\/([\w-]{20,64})$/);
  if (invited) {
    const invite = await auth.findInvite(env, invited[1]);
    if (!invite) return show(auth.deadInvite(), 404);
    return post ? answer(await auth.join(env, invite, form)) : show(auth.joinPage(invite));
  }
  if (path === '/signin' && post) return answer(await auth.signIn(request, env, form));

  const user = await auth.currentUser(request, env);
  if (!user) return post ? go('/') : show(auth.signInPage({ next: path + url.search }));
  if (path === '/signin') return go('/');
  if (path === '/signout' && post) return auth.signOut(request, env);

  const { results: houses } = await env.DB.prepare('SELECT id, name FROM houses ORDER BY id').all();
  const ctx = { env, user, houses, url, all: url.searchParams.get('all') === '1' };

  if (path === '/') return show(await posts.homePage(ctx));
  if (path === '/account') {
    return post ? answer(await auth.saveAccount(request, env, user, form)) : show(auth.accountPage(user, { saved: url.searchParams.has('saved') }));
  }
  const pic = path.match(/^\/photo\/([0-9a-f-]{36})$/);
  if (pic) return await posts.photo(ctx, pic[1]) || missing(user);

  const cancel = path.match(/^\/people\/invite\/(\d+)\/cancel$/);
  if (cancel && post && user.officer) {
    await people.cancelInvite(env, Number(cancel[1]));
    return go('/people');
  }

  const [, top, a, b, extra] = path.split('/');
  if (extra !== undefined) return missing(user);
  if (top === 'people') return user.officer ? handlePeople(ctx, a, b, post, form) : missing(user);

  const kind = Object.hasOwn(KINDS, top) ? KINDS[top] : null;
  if (!kind) return missing(user);
  if (!a && !post) return show(await kind.list(ctx));

  // What anyone may do to one: finish a chore, vote.
  const row = /^\d+$/.test(a || '') ? await posts.getRow(ctx, top, Number(a)) : null;
  if (post && row && top === 'chores' && b === 'done') {
    if (posts.mayFinish(user, row)) await posts.finishChore(ctx, row);
    return go(back(request, url, '/chores'));
  }
  if (post && row && top === 'chores' && b === 'undo') {
    if (row.done && (user.officer || row.done_by === user.id)) await posts.undoChore(ctx, row);
    return go(back(request, url, '/chores'));
  }
  if (post && row && top === 'polls' && b === 'vote') {
    await posts.vote(ctx, row, form);
    return go(form.get('back') === '/' ? `/polls#poll${row.id}` : `${back(request, url, '/polls')}#poll${row.id}`);
  }

  if (row && top === 'projects' && b) {
    const r = await projects.projectAction(ctx, row, b, post, form);
    if (r?.page) return show(r.page, r.status);
    // site.js votes without leaving the page, and wants only the list back.
    if (r?.live && request.headers.get('X-Live')) return show(await projects.projectList(ctx));
    if (r) return go(r.to + (r.at ? `#project${r.at}` : ''));
  }

  const own = (top === 'projects' && !row && (!a || a === 'new')) || (top === 'problems' && (row ? posts.mayEditProblem(user, row) && !['fix', 'unfix'].includes(b) : !a || a === 'new'));
  if (!user.officer && !own) return missing(user);
  const saved = async (old) => {
    const done = await kind.save(ctx, form, old);
    if (!done.saved) return show(done, 400); // the form again, saying what was wrong
    return go(done.mail ? `/${top}?mail=${done.mail}` : `/${top}`);
  };
  if (!post && a === 'new' && !b) return show(await kind.form(ctx, top === 'projects' ? {} : { house_id: user.house_id }));
  if (post && !a) return saved(null);
  if (!row) return missing(user);
  if (!post && b === 'edit') return show(await kind.form(ctx, row, row.id));
  if (post && !b) return saved(row);
  if (post && b === 'delete') { await posts.removeRow(ctx, top, row); return go(`/${top}`); }
  if (post && top === 'polls' && (b === 'close' || b === 'reopen')) { await posts.closePoll(ctx, row, b === 'close' ? 1 : 0); return go('/polls'); }
  if (post && top === 'problems' && (b === 'fix' || b === 'unfix')) { await posts.fixProblem(ctx, row, b === 'fix'); return go(back(request, url, '/problems')); }
  return missing(user);
}

/** The page the button was on, if it was one of ours; ?change= is dropped so a vote shows its results. */
function back(request, url, otherwise) {
  try {
    const from = new URL(request.headers.get('Referer'));
    if (from.origin !== url.origin) return otherwise;
    from.searchParams.delete('change');
    from.searchParams.delete('mail');
    return from.pathname + from.search;
  } catch { return otherwise; }
}

async function handlePeople(ctx, a, b, post, form) {
  const { env, user, houses, url } = ctx;
  if (!a) return post ? missing(user) : show(await people.peoplePage(env, user, houses));
  if (a === 'invite' && post && !b) {
    const page = await people.invite(env, user, houses, form, url.origin);
    return page ? show(page) : go('/people');
  }
  if (a === 'houses' && post) { await people.saveHouses(env, houses, form); return go('/people'); }
  const p = /^\d+$/.test(a) ? await people.getPerson(env, Number(a)) : null;
  if (!p) return missing(user);
  if (!post && !b) return show(people.personPage(user, houses, p));
  if (post && !b) { await people.savePerson(env, user, houses, p, form); return go('/people'); }
  if (post && b === 'reset') return show(await people.resetLink(env, user, p, url.origin));
  if (post && b === 'remove') { await people.removePerson(env, user, p); return go('/people'); }
  return missing(user);
}

export default {
  async scheduled(event, env) {
    const n = await daily(env, event.scheduledTime);
    if (n) console.log(`daily summary: ${n} sent`);
  },

  async fetch(request, env) {
    let res;
    try {
      res = await handle(request, env);
    } catch (err) {
      console.error(err.stack || String(err));
      res = plain(null, 'Something broke', 'Try again in a minute.', 500);
    }
    res = new Response(res.body, res);
    for (const [k, v] of Object.entries(HEADERS)) res.headers.set(k, v);
    if (!res.headers.has('Cache-Control')) res.headers.set('Cache-Control', 'no-store');
    // Push the cookie's end date out again, so nobody who visits gets signed out.
    const t = auth.token(request);
    if (t && request.method === 'GET' && !res.headers.has('Set-Cookie') && (res.headers.get('Content-Type') || '').startsWith('text/html')) res.headers.append('Set-Cookie', auth.cookie(t));
    return res;
  },
};
