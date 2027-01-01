// Email, through Resend: the high priority ones and the daily summary.
// Plain text, one message a person, so nobody sees anyone else's address.

import { RELEVANT } from './projects.js';
import { about, day, money, today } from './html.js';

const NAME = 'House Maintenance';

export const mailOn = (env) => Boolean(env.RESEND_API_KEY && env.MAIL_ADDRESS);

/** list: [{ to, subject, text }]. How many went. Throws with Resend's own words if one batch is refused. */
export async function send(env, list) {
  if (!mailOn(env)) throw new Error('email is not set up');
  for (let i = 0; i < list.length; i += 100) {
    const res = await fetch('https://api.resend.com/emails/batch', {
      method: 'POST',
      headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(list.slice(i, i + 100).map((m) => ({ from: `${NAME} <${env.MAIL_ADDRESS}>`, to: [m.to], subject: m.subject, text: m.text }))),
      signal: AbortSignal.timeout(15000),
    });
    if (!res.ok) throw new Error(`Resend ${res.status}: ${(await res.text()).slice(0, 200)}`);
  }
  return list.length;
}

const oneLine = (s) => String(s).replace(/\s+/g, ' ').trim();
const footer = (origin) => `\n\n${origin}\nTo change which emails you get: ${origin}/account`;

/* ---- high priority ---- */

const WORDS = {
  notices: (r) => ({ subject: r.title, lines: [r.body] }),
  polls: (r) => ({ subject: `Poll: ${r.question}`, lines: [r.closes && `Last day to vote is ${day(r.closes)}.`] }),
  chores: (r) => ({ subject: `Chore: ${r.title}`, lines: [r.details, r.due && `Due ${day(r.due)}.`] }),
  problems: (r) => ({ subject: `Problem: ${r.title}`, lines: [r.details] }),
};

/** Who hears about it now: the officers for a problem, whoever a chore is given to, or the house. */
async function audience(env, table, row) {
  const all = (where, ...args) => env.DB.prepare(`SELECT email FROM users WHERE active = 1 AND mail_urgent = 1 AND ${where}`).bind(...args).all();
  if (table === 'problems') return (await all('officer = 1')).results;
  if (row.assignee) return (await all('id = ?', row.assignee)).results;
  return (await (row.house_id ? all('house_id = ?', row.house_id) : all('1'))).results;
}

export async function sendUrgent(env, origin, table, row, author) {
  const { subject, lines } = WORDS[table](row);
  const text = [...lines.filter(Boolean), `${author}\n${origin}/${table}`].join('\n\n') + footer(origin);
  return send(env, (await audience(env, table, row)).map((u) => ({ to: u.email, subject: oneLine(subject), text })));
}

/* ---- the daily summary ---- */

const HOURS = 3600000;
const hourThere = (ms) => Number(new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(ms));

const count = (n, one) => `${n} ${one}${n === 1 ? '' : 's'}`;

/** What one person missed since `since`, or null when that is nothing. */
export async function summary(env, user, since, until, origin) {
  const mine = '(t.house_id = ? OR t.house_id IS NULL)';
  const get = async (q, ...args) => (await env.DB.prepare(q).bind(...args).all()).results;
  const fresh = (table, more = '') => get(`SELECT t.* FROM ${table} t WHERE ${mine} AND t.created > ? AND t.created <= ? ${more} ORDER BY t.id`, user.house_id, since, until);
  const notices = await fresh('notices');
  const polls = await fresh('polls', 'AND t.closed = 0');
  const problems = await fresh('problems');
  const purchases = await fresh('purchases');
  const fixed = await get(`SELECT t.* FROM problems t WHERE ${mine} AND t.fixed > ? AND t.fixed <= ? ORDER BY t.fixed`, user.house_id, since, until);
  // The next round of a repeating chore is not news, only the finishing of the last one is.
  const chores = await get(`SELECT t.*, u.name AS who FROM chores t LEFT JOIN users u ON u.id = t.assignee WHERE (${mine} OR t.assignee = ?) AND t.created > ? AND t.created <= ? AND t.done IS NULL
    AND NOT EXISTS (SELECT 1 FROM chores p WHERE p.next_id = t.id) ORDER BY t.id`, user.house_id, user.id, since, until);
  const done = await get(`SELECT t.* FROM chores t WHERE ${mine} AND t.done > ? AND t.done <= ? ORDER BY t.done`, user.house_id, since, until);

  const projects = await fresh('projects');
  const decided = await get(`SELECT t.* FROM projects t WHERE ${mine} AND t.status != 'done' AND t.decided > ? AND t.decided <= ? ORDER BY t.decided`, user.house_id, since, until);
  const finished = await get(`SELECT t.* FROM projects t WHERE ${mine} AND t.done_at > ? AND t.done_at <= ? ORDER BY t.done_at`, user.house_id, since, until);
  const again = user.officer ? await get('SELECT t.title, u.name FROM reconsiders r JOIN projects t ON t.id = r.project_id JOIN users u ON u.id = r.user_id WHERE r.created > ? AND r.created <= ? ORDER BY r.created', since, until) : [];
  // How many, never who: some of these are anonymous.
  const against = user.officer ? await get(`SELECT p.id, p.title, COUNT(*) AS n FROM project_against a JOIN projects p ON p.id = a.project_id
    WHERE ${RELEVANT} AND a.old = 0 AND a.created > ?2 AND a.created <= ?3 GROUP BY p.id ORDER BY p.id`, user.house_id, since, until) : [];
  const projectCount = new Set([...against, ...projects.filter((p) => p.status === 'open'), ...decided, ...finished].map((p) => p.id)).size;

  const part = (title, lines) => (lines.length ? `${title}\n${lines.map((l) => `- ${oneLine(l)}`).join('\n')}` : null);
  const body = [
    part('Notices', notices.map((n) => n.title)),
    part('Polls', polls.map((p) => p.question + (p.closes ? ` (last day ${day(p.closes)})` : ''))),
    part('Chores', [
      ...chores.map((c) => `${c.title} (${[c.assignee === user.id ? 'you' : c.who || 'anyone', c.due && `due ${day(c.due)}`].filter(Boolean).join(', ')})`),
      ...done.map((c) => `Done: ${c.title}`),
    ]),
    part('Projects', [
      ...projects.filter((p) => p.status === 'open').map((p) => `${p.title}, ${about(p.cents)}`),
      ...decided.map((p) => `${p.status === 'approved' ? 'Approved' : 'Rejected'}: ${p.title}`),
      ...finished.map((p) => `Completed: ${p.title} (${p.done_by})`),
      ...against.map((p) => `${count(p.n, 'vote')} to reject as written: ${p.title}`),
      ...again.map((r) => `${r.name} wants this reconsidered: ${r.title}`),
    ]),
    part('Problems', [...problems.map((p) => p.title), ...fixed.map((p) => `Fixed: ${p.title}`)]),
    part('Purchases', purchases.length > 5
      ? [`${purchases.length} things, ${money(purchases.reduce((a, p) => a + p.cents, 0))}`]
      : purchases.map((p) => `${p.item}, ${money(p.cents)}`)),
  ].filter(Boolean);
  if (!body.length) return null;
  const subject = [
    notices.length && count(notices.length, 'notice'), polls.length && count(polls.length, 'poll'),
    chores.length + done.length && count(chores.length + done.length, 'chore'),
    projectCount && count(projectCount, 'project'), !projectCount && again.length && count(again.length, 'project') + ' to reconsider',
    problems.length + fixed.length && count(problems.length + fixed.length, 'problem'), purchases.length && count(purchases.length, 'purchase'),
  ].filter(Boolean).join(', ');
  return { to: user.email, subject, text: body.join('\n\n') + footer(origin) };
}

/**
 * Run every hour. The summary goes at 7 am where the houses are; the hours up
 * to noon are second chances if sending failed. digest_at is how far each
 * person has been told, so nobody gets the same day twice.
 */
export async function daily(env, now = Date.now()) {
  const hour = hourThere(now);
  if (hour < 7 || hour > 11 || !mailOn(env)) return 0;
  const { results } = await env.DB.prepare('SELECT id, email, house_id, officer, digest_at, created FROM users WHERE active = 1 AND mail_daily = 1').all();
  const due = results.filter((u) => today(Math.max(u.digest_at, u.created)) < today(now));
  let sent = 0;
  for (let i = 0; i < due.length; i += 100) {
    const some = due.slice(i, i + 100);
    const mails = [];
    for (const u of some) {
      const m = await summary(env, u, Math.max(u.digest_at, u.created, now - 48 * HOURS), now, env.ORIGIN);
      if (m) mails.push(m);
    }
    if (mails.length) sent += await send(env, mails);
    await env.DB.batch(some.map((u) => env.DB.prepare('UPDATE users SET digest_at = ? WHERE id = ?').bind(now, u.id)));
  }
  return sent;
}
