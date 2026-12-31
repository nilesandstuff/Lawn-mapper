// Accounts: passwords, the sign in cookie, and invite links.

import { html, layout, field, check, errorLine } from './html.js';

const COOKIE = '__Host-coop';
// 400 days is the longest a browser will keep a cookie. It is set again on
// every page, and the server's side of it never runs out.
const COOKIE_AGE = 400 * 86400;
const ROUNDS = 100000; // the most Workers allows
const MIN_PASSWORD = 8;

const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
const unhex = (s) => new Uint8Array(s.match(/../g).map((h) => parseInt(h, 16)));

export const sha = async (s) => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
export const newToken = () => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(24)))).replace(/\+/g, '-').replace(/\//g, '_');

async function derive(password, salt, rounds) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveBits']);
  return hex(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: rounds }, key, 256));
}
export async function hashPassword(password) {
  const salt = crypto.getRandomValues(new Uint8Array(16));
  return `${ROUNDS}:${hex(salt)}:${await derive(password, salt, ROUNDS)}`;
}
export async function checkPassword(password, stored) {
  const [rounds, salt, want] = stored.split(':');
  const got = await derive(password, unhex(salt), Number(rounds));
  let diff = got.length ^ want.length;
  for (let i = 0; i < got.length; i++) diff |= got.charCodeAt(i) ^ want.charCodeAt(i);
  return diff === 0;
}
// Checked when there is no such account, so both take as long.
const NOBODY = `${ROUNDS}:${'00'.repeat(16)}:${'00'.repeat(32)}`;

/* ---- the cookie ---- */

export function token(request) {
  for (const part of (request.headers.get('Cookie') || '').split(';')) {
    const at = part.indexOf('=');
    if (part.slice(0, at).trim() === COOKIE) return part.slice(at + 1).trim();
  }
  return null;
}
export const cookie = (value, age = COOKIE_AGE) => `${COOKIE}=${value}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=${age}`;

export async function currentUser(request, env) {
  const t = token(request);
  if (!t) return null;
  const user = await env.DB.prepare(`SELECT u.id, u.name, u.email, u.house_id, u.officer, u.mail_daily, u.mail_urgent FROM sessions s JOIN users u ON u.id = s.user_id
    WHERE s.hash = ? AND u.active = 1`).bind(await sha(t)).first();
  return user && { ...user, officer: Boolean(user.officer) };
}

async function startSession(env, userId, to = '/') {
  const t = newToken();
  await env.DB.prepare('INSERT INTO sessions (hash, user_id, created) VALUES (?, ?, ?)').bind(await sha(t), userId, Date.now()).run();
  return new Response(null, { status: 303, headers: { Location: to, 'Set-Cookie': cookie(t) } });
}

export async function signOut(request, env) {
  const t = token(request);
  if (t) await env.DB.prepare('DELETE FROM sessions WHERE hash = ?').bind(await sha(t)).run();
  return new Response(null, { status: 303, headers: { Location: '/', 'Set-Cookie': cookie('', 0) } });
}

/* ---- sign in ---- */

/** A path here, never another site. */
const safeNext = (n) => (/^\/(?![/\\])[\w\-/?=&]*$/.test(n || '') ? n : '/');

export const signInPage = ({ email = '', error = '', next = '/' } = {}) => layout({ title: 'Sign in', body: html`<h1>Sign in</h1>
${errorLine(error)}
<form method="post" action="/signin">
<input type="hidden" name="next" value="${safeNext(next)}">
${field('Email', 'email', email, 'type="email" autocomplete="username" required')}
${field('Password', 'password', '', 'type="password" autocomplete="current-password" required')}
<p><button>Sign in</button></p>
</form>
<p class="small">Forgot your password? Ask a maintenance officer for a new link.</p>` });

const WINDOW = 15 * 60 * 1000;

export async function signIn(request, env, form) {
  const email = (form.get('email') || '').trim().toLowerCase();
  const password = form.get('password') || '';
  const next = safeNext(form.get('next'));
  const now = Date.now();
  const ip = request.headers.get('CF-Connecting-IP') || 'none';
  // Hashed so the list of failed tries holds no addresses.
  const keys = [[await sha(`ip ${ip}`), 40], [await sha(`both ${ip} ${email}`), 8]];
  for (const [who, most] of keys) {
    const { n } = await env.DB.prepare('SELECT COUNT(*) AS n FROM attempts WHERE who = ? AND at > ?').bind(who, now - WINDOW).first();
    if (n >= most) return { status: 429, page: signInPage({ email, next, error: 'Too many tries. Wait 15 minutes.' }) };
  }
  const user = await env.DB.prepare('SELECT id, pass FROM users WHERE email = ? AND active = 1').bind(email).first();
  const ok = await checkPassword(password, user?.pass || NOBODY);
  if (!user || !ok) {
    await env.DB.batch([
      env.DB.prepare('DELETE FROM attempts WHERE at < ?').bind(now - WINDOW),
      ...keys.map(([who]) => env.DB.prepare('INSERT INTO attempts (who, at) VALUES (?, ?)').bind(who, now)),
    ]);
    return { status: 401, page: signInPage({ email, next, error: 'Wrong email or password.' }) };
  }
  return startSession(env, user.id, next);
}

/* ---- invite links ---- */

export const findInvite = async (env, t) => env.DB.prepare(`SELECT i.*, h.name AS house, u.name AS user_name, u.email AS user_email FROM invites i
  LEFT JOIN houses h ON h.id = i.house_id LEFT JOIN users u ON u.id = i.user_id
  WHERE i.hash = ? AND i.expires > ? AND (i.max_uses IS NULL OR i.uses < i.max_uses)`).bind(await sha(t), Date.now()).first();

export const deadInvite = () => layout({ title: 'Link expired', body: html`<h1>This link doesn't work anymore</h1>
<p>It may be expired or already used. Ask for a new one.</p>
<p><a href="/">Sign in</a></p>` });

export function joinPage(invite, v = {}, error = '') {
  const reset = invite.kind === 'reset';
  return layout({ title: reset ? 'New password' : 'Create account', body: html`<h1>${reset ? 'New password' : 'Create account'}</h1>
${reset ? html`<p>For ${invite.user_name} (${invite.user_email})</p>` : invite.house && html`<p>${invite.house}</p>`}
${errorLine(error)}
<form method="post">
${!reset && html`${field('Name', 'name', v.name, 'autocomplete="name" maxlength="60" required')}
${field('Email', 'email', v.email, 'type="email" autocomplete="username" maxlength="200" required')}`}
${field(`Password (at least ${MIN_PASSWORD} characters)`, 'password', '', `type="password" autocomplete="new-password" minlength="${MIN_PASSWORD}" required`)}
${invite.kind === 'first' && html`${field("Your house's name", 'house1', v.house1, 'maxlength="60" required')}
${field("The other house's name", 'house2', v.house2, 'maxlength="60" required')}`}
<p><button>${reset ? 'Save' : 'Create account'}</button></p>
</form>
${!reset && html`<p class="small">Already have an account? <a href="/">Sign in</a></p>`}` });
}

export const looksLikeEmail = (s) => /^[^\s@]+@[^\s@.]+\.[^\s@]{2,}$/.test(s) && s.length <= 200;
export const badPassword = (p) => (p.length < MIN_PASSWORD ? `Password has to be at least ${MIN_PASSWORD} characters.` : p.length > 200 ? 'Password is too long.' : '');

/** One use of the link, or false if someone else got the last one. */
async function spend(env, invite) {
  const r = await env.DB.prepare('UPDATE invites SET uses = uses + 1 WHERE id = ? AND expires > ? AND (max_uses IS NULL OR uses < max_uses)').bind(invite.id, Date.now()).run();
  return r.meta.changes === 1;
}

export async function join(env, invite, form) {
  const v = Object.fromEntries(['name', 'email', 'house1', 'house2'].map((k) => [k, (form.get(k) || '').trim()]));
  const password = form.get('password') || '';
  const again = (error) => ({ status: 400, page: joinPage(invite, v, error) });
  const weak = badPassword(password);

  if (invite.kind === 'reset') {
    if (weak) return again(weak);
    const pass = await hashPassword(password);
    if (!await spend(env, invite)) return { status: 404, page: deadInvite() };
    await env.DB.batch([
      env.DB.prepare('UPDATE users SET pass = ? WHERE id = ?').bind(pass, invite.user_id),
      env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(invite.user_id),
    ]);
    return startSession(env, invite.user_id);
  }

  if (!v.name) return again('Name is missing.');
  if (!looksLikeEmail(v.email)) return again("That email doesn't look right.");
  if (weak) return again(weak);
  if (invite.kind === 'first' && (!v.house1 || !v.house2)) return again('Both houses need a name.');
  const old = await env.DB.prepare('SELECT id, active FROM users WHERE email = ?').bind(v.email).first();
  if (old?.active) return again('There is already an account with that email.');
  const pass = await hashPassword(password);
  if (!await spend(env, invite)) return { status: 404, page: deadInvite() };
  const house = invite.house_id || 1;
  const args = [v.name.slice(0, 60), pass, house, invite.officer];
  // Someone who was removed and has been invited back keeps their old row.
  const row = old
    ? await env.DB.prepare('UPDATE users SET name = ?, pass = ?, house_id = ?, officer = ?, active = 1 WHERE id = ? RETURNING id').bind(...args, old.id).first()
    : await env.DB.prepare('INSERT INTO users (name, pass, house_id, officer, email, created) VALUES (?, ?, ?, ?, ?, ?) RETURNING id').bind(...args, v.email.toLowerCase(), Date.now()).first();
  if (invite.kind === 'first') {
    await env.DB.batch([v.house1, v.house2].map((n, i) => env.DB.prepare('UPDATE houses SET name = ? WHERE id = ?').bind(n.slice(0, 60), i + 1)));
  }
  return startSession(env, row.id);
}

/* ---- your own account ---- */

export const accountPage = (user, { error = '', saved = false, v = user } = {}) => layout({ user, title: 'Account', path: '/account', body: html`<h1>Account</h1>
${errorLine(error)}${saved && html`<p class="saved">Saved.</p>`}
<form method="post" action="/account">
${field('Name', 'name', v.name, 'maxlength="60" required')}
${field('Email', 'email', v.email, 'type="email" maxlength="200" required')}
${check('Email me a daily summary', 'mail_daily', v.mail_daily)}
${check('Email me high priority posts', 'mail_urgent', v.mail_urgent)}
${field('New password (leave blank to keep the old one)', 'password', '', 'type="password" autocomplete="new-password"')}
${field('Current password (only needed to change your email or password)', 'current', '', 'type="password" autocomplete="current-password"')}
<p><button>Save</button></p>
</form>
<form method="post" action="/signout"><p><button>Sign out</button></p></form>` });

export async function saveAccount(request, env, user, form) {
  const v = { name: (form.get('name') || '').trim(), email: (form.get('email') || '').trim().toLowerCase(), mail_daily: form.get('mail_daily') ? 1 : 0, mail_urgent: form.get('mail_urgent') ? 1 : 0 };
  const password = form.get('password') || '';
  const again = (error) => ({ status: 400, page: accountPage(user, { error, v }) });
  if (!v.name) return again('Name is missing.');
  if (!looksLikeEmail(v.email)) return again("That email doesn't look right.");
  if (password && badPassword(password)) return again(badPassword(password));
  if (password || v.email !== user.email) {
    const { pass } = await env.DB.prepare('SELECT pass FROM users WHERE id = ?').bind(user.id).first();
    if (!await checkPassword(form.get('current') || '', pass)) return again('Current password is wrong.');
    if (await env.DB.prepare('SELECT 1 FROM users WHERE email = ? AND id != ?').bind(v.email, user.id).first()) return again('There is already an account with that email.');
  }
  await env.DB.prepare('UPDATE users SET name = ?, email = ?, mail_daily = ?, mail_urgent = ? WHERE id = ?').bind(v.name.slice(0, 60), v.email, v.mail_daily, v.mail_urgent, user.id).run();
  if (password) {
    await env.DB.batch([
      env.DB.prepare('UPDATE users SET pass = ? WHERE id = ?').bind(await hashPassword(password), user.id),
      env.DB.prepare('DELETE FROM sessions WHERE user_id = ? AND hash != ?').bind(user.id, await sha(token(request))),
    ]);
  }
  return new Response(null, { status: 303, headers: { Location: '/account?saved=1' } });
}
