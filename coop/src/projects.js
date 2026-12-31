// The projects people want, and everyone's ranked list of them.
//
// A person's list can be as long as they like and has no gaps: when a project
// leaves it (approved, rejected, revised), the ones below move up.

import { html, field, area, button, errorLine, text, when, about, toCents } from './html.js';
import { str, houseName, page, formPage, scope } from './posts.js';

const applies = (user, p) => p.house_id === null || p.house_id === user.house_id;
const mayRank = (user, p) => p.status === 'open' && applies(user, p);

const RESET = {
  price: 'Votes reset due to >20% price estimate increase',
  revised: 'Votes reset because it was revised',
};

/* ---- the list ---- */

/** What is being looked at, out of the address. */
function viewOf(ctx) {
  const q = ctx.url.searchParams;
  const pick = (k, allowed) => (allowed.includes(q.get(k)) ? q.get(k) : allowed[0]);
  return {
    house: pick('house', ['mine', 'all', 'both', ...ctx.houses.map((h) => String(h.id))]),
    sort: pick('sort', ['default', 'newest', 'oldest', 'popular']),
    show: pick('show', ['current', 'rejected']),
  };
}
const query = (v) => `?house=${v.house}&show=${v.show}&sort=${v.sort}`;

/** Everyone's lists: { mine: [project ids in order], tally: Map(id -> votes, firsts, points) } */
async function ranks(ctx) {
  const { results } = await ctx.env.DB.prepare('SELECT user_id, project_id FROM project_votes ORDER BY user_id, pos').all();
  const lists = new Map();
  for (const v of results) lists.set(v.user_id, [...(lists.get(v.user_id) || []), v.project_id]);
  const tally = new Map();
  for (const list of lists.values()) {
    list.forEach((id, i) => {
      const t = tally.get(id) || { votes: 0, firsts: 0, points: 0 };
      tally.set(id, { votes: t.votes + 1, firsts: t.firsts + (i === 0 ? 1 : 0), points: t.points + 1 / (i + 1) });
    });
  }
  return { mine: lists.get(ctx.user.id) || [], tally };
}

function item(ctx, p, v, r, notes) {
  const t = r.tally.get(p.id) || { votes: 0, firsts: 0, points: 0 };
  const place = r.mine.indexOf(p.id) + 1;
  const { officer } = ctx.user;
  const go = (what) => `/projects/${p.id}/${what}${query(v)}`;
  const facts = [
    houseName(ctx.houses, p.house_id, 'Both / outside'), `added ${when(p.created)} by ${p.author}`,
    p.status === 'open' && `${t.votes} ${t.votes === 1 ? 'vote' : 'votes'}`,
    t.firsts > 0 && `${t.firsts} as first choice`,
    p.status === 'open' && v.sort === 'popular' && `${Number(t.points.toFixed(2))} points`,
  ].filter(Boolean).join(', ');
  return html`<div class="item" id="project${p.id}">
<h3>${p.title}, ${about(p.cents)}</h3>
<p class="small">${facts} ${officer && html`<a href="/projects/${p.id}/edit">Edit</a>`}</p>
${p.status === 'approved' && html`<p><b class="saved">Approved</b> ${when(p.decided)} by ${p.decider}</p>`}
${p.status === 'rejected' && html`<p><b class="error">Rejected</b> ${when(p.decided)} by ${p.decider}</p><div class="text">${text(p.reason)}</div>`}
${p.status === 'open' && p.reset && html`<p><b>${RESET[p.reset]}</b></p>`}
${p.details && html`<div class="text">${text(p.details)}</div>`}
${mayRank(ctx.user, p) && html`<div class="vote">
${place > 0 && html`<div class="place"><b>Your number ${place} choice</b> ${button(go('unvote'), 'Remove vote')}</div>`}
<form method="post" action="${go('vote')}"><button name="place" value="first">Vote as first choice</button> <button name="place" value="last">Vote as last choice</button></form>
<form method="post" action="${go('vote')}"><button>Vote as</button> <input class="rank" name="place" value="${place || ''}" inputmode="numeric" maxlength="4" autocomplete="off" aria-label="Place on your list"> choice</form>
</div>`}
${p.status === 'rejected' && html`<form method="get" action="/projects/${p.id}/reconsider"><p><button>I think this should be reconsidered</button></p></form>`}
${notes.map((n) => html`<div class="text small"><b>${n.name}</b> wants this reconsidered (${when(n.created)})${n.note && html`: ${text(n.note)}`}</div>`)}
${officer && html`<div class="more">${p.status === 'open'
    ? button(go('approve'), 'Approve', 'Approve this? It comes off everyone\'s list of votes.')
    : button(go('reopen'), p.status === 'approved' ? 'Undo approval' : 'Undo rejection')} ${p.status !== 'rejected' && html`<a href="/projects/${p.id}/reject">Reject</a>`}</div>`}
</div>`;
}

/** The list alone. This is also what a live vote gets back. */
export async function projectList(ctx) {
  const db = ctx.env.DB;
  const v = viewOf(ctx);
  const s = v.house === 'all' ? { sql: '1', args: [] }
    : v.house === 'mine' ? scope(ctx.user, false, 'p.house_id')
      : v.house === 'both' ? { sql: 'p.house_id IS NULL', args: [] } : { sql: 'p.house_id = ?', args: [Number(v.house)] };
  const { results: list } = await db.prepare(`SELECT p.*, u.name AS author, d.name AS decider FROM projects p JOIN users u ON u.id = p.user_id LEFT JOIN users d ON d.id = p.decided_by
    WHERE ${s.sql} AND p.status ${v.show === 'rejected' ? '=' : '!='} 'rejected' ORDER BY p.id DESC`).bind(...s.args).all();
  const { results: notes } = ctx.user.officer && v.show === 'rejected'
    ? await db.prepare('SELECT r.*, u.name FROM reconsiders r JOIN users u ON u.id = r.user_id ORDER BY r.created').all() : { results: [] };
  const r = await ranks(ctx);
  const draw = (some) => some.map((p) => item(ctx, p, v, r, notes.filter((n) => n.project_id === p.id)));
  if (!list.length) return html`<p>${v.show === 'rejected' ? 'Nothing rejected.' : 'No projects.'}</p>`;

  if (v.sort === 'default' && v.show === 'current') {
    const approved = list.filter((p) => p.status === 'approved').sort((a, b) => b.decided - a.decided);
    const mine = r.mine.map((id) => list.find((p) => p.id === id)).filter(Boolean);
    const rest = list.filter((p) => p.status === 'open' && !mine.includes(p));
    const part = (title, some) => some.length > 0 && html`<h2>${title}</h2>${draw(some)}`;
    return html`${part('Approved', approved)}${part('Your votes', mine)}${part(mine.length ? 'Not on your list' : 'Up for a vote', rest)}`;
  }
  if (v.sort === 'oldest') list.reverse();
  if (v.sort === 'popular') list.sort((a, b) => (r.tally.get(b.id)?.points || 0) - (r.tally.get(a.id)?.points || 0) || b.id - a.id);
  return html`${v.sort === 'popular' && html`<p class="small">A first choice is 1 point, a second is 1/2, a third is 1/3, and so on.</p>`}${draw(list)}`;
}

export async function projectsPage(ctx) {
  const v = viewOf(ctx);
  const waiting = ctx.user.officer ? await toReconsider(ctx) : 0;
  const pick = (name, options) => html`<select name="${name}" aria-label="${name}" data-go>${options.map(([k, l]) => html`<option value="${k}"${v[name] === String(k) ? html` selected` : ''}>${l}</option>`)}</select> `;
  return page(ctx, 'Projects', '/projects', html`<h1>Projects</h1>
<p class="tools"><a href="/projects/new">Add a project</a>${waiting > 0 && html` | <a href="/projects?house=all&show=rejected">${waiting} to reconsider</a>`}</p>
<form method="get" action="/projects" class="filter">
${pick('house', [['mine', 'For my house'], ...ctx.houses.map((h) => [h.id, `${h.name} only`]), ['both', 'Both / outside only'], ['all', 'All']])}
${pick('show', [['current', 'Current'], ['rejected', 'Rejected']])}
${pick('sort', [['default', 'My votes first'], ['newest', 'Newest'], ['oldest', 'Oldest'], ['popular', 'Popular']])}
<noscript><button>Show</button></noscript>
</form>
${ctx.url.searchParams.has('sent') && html`<p class="saved">Sent to the officers.</p>`}
<div id="live">${await projectList(ctx)}</div>`);
}

/** How many rejected projects someone wants looked at again. */
export async function toReconsider(ctx) {
  return (await ctx.env.DB.prepare("SELECT COUNT(DISTINCT r.project_id) AS n FROM reconsiders r JOIN projects p ON p.id = r.project_id WHERE p.status = 'rejected'").first()).n;
}

/* ---- voting ---- */

/** Put a project at a place on this person's list. What was there, and all after it, moves down one. */
export async function rank(ctx, p, place) {
  if (!mayRank(ctx.user, p)) return;
  const db = ctx.env.DB;
  const { results } = await db.prepare('SELECT project_id FROM project_votes WHERE user_id = ? ORDER BY pos').bind(ctx.user.id).all();
  const list = results.map((r) => r.project_id).filter((id) => id !== p.id);
  const t = String(place || '').trim();
  let at;
  if (t === 'first') at = 0;
  else if (t === 'last') at = list.length;
  else if (/^[1-9]\d{0,3}$/.test(t)) at = Math.min(Number(t) - 1, list.length);
  else return;
  list.splice(at, 0, p.id);
  // Only while it is still up for a vote, in case an officer got there first.
  await db.batch([
    db.prepare('DELETE FROM project_votes WHERE user_id = ?').bind(ctx.user.id),
    ...list.map((id, i) => db.prepare("INSERT INTO project_votes (user_id, project_id, pos) SELECT ?, id, ? FROM projects WHERE id = ? AND status = 'open'").bind(ctx.user.id, i + 1, id)),
  ]);
}

export const unrank = (ctx, p) => ctx.env.DB.prepare('DELETE FROM project_votes WHERE user_id = ? AND project_id = ?').bind(ctx.user.id, p.id).run();

const clearVotes = (db, p) => db.prepare('DELETE FROM project_votes WHERE project_id = ?').bind(p.id);

/* ---- adding and revising ---- */

export const projectForm = (ctx, v, id, error) => formPage(ctx, { title: id ? 'Edit project' : 'Add a project', path: '/projects', id, error, body: html`
${field('Project', 'title', v.title, 'maxlength="150" required')}
${field('Estimated cost', 'cost', v.cost ?? (v.cents === undefined ? '' : (v.cents / 100).toFixed(2)), 'inputmode="decimal" class="short" required')}
<p><label for="house">Which house</label><br>
<select id="house" name="house" required>${[['', 'Pick one'], ...ctx.houses.map((h) => [h.id, h.name]), ['both', 'Both / outside']]
    .map(([k, l]) => html`<option value="${k}"${String(k) === String(v.house ?? (v.house_id === null ? 'both' : v.house_id ?? '')) ? html` selected` : ''}>${l}</option>`)}</select></p>
${area('Details', 'details', v.details, 5)}
${id && html`<p class="small">Changing the name, house or details clears its votes. So does raising the cost by more than 20%.</p>`}` });

export async function saveProject(ctx, form, old) {
  const db = ctx.env.DB;
  const house = form.get('house');
  const row = { title: str(form, 'title', 150), details: str(form, 'details', 5000), cents: toCents(form.get('cost')), house_id: house === 'both' ? null : ctx.houses.find((h) => h.id === Number(house))?.id };
  const again = (e) => projectForm(ctx, { ...row, house, cost: str(form, 'cost', 20) }, old?.id, e);
  if (!row.title) return again('What is the project?');
  if (!row.cents) return again('Estimated cost has to be a number, like 250.');
  if (row.house_id === undefined) return again('Pick which house it is for.');
  if (!old) {
    await db.prepare('INSERT INTO projects (title, details, cents, low_cents, house_id, user_id, created) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .bind(row.title, row.details, row.cents, row.cents, row.house_id, ctx.user.id, Date.now()).run();
    return { saved: true };
  }

  // Against the lowest price since the votes began, so several small raises count as one.
  const dearer = row.cents > old.cents && row.cents * 5 > old.low_cents * 6;
  const revised = row.title !== old.title || row.details !== old.details || row.house_id !== old.house_id;
  const { n } = await db.prepare('SELECT COUNT(*) AS n FROM project_votes WHERE project_id = ?').bind(old.id).first();
  const reset = old.status === 'open' && (dearer ? 'price' : revised ? 'revised' : '');
  const note = reset === 'price' || (reset && n) ? reset : old.reset;
  await db.batch([
    db.prepare('UPDATE projects SET title = ?, details = ?, cents = ?, low_cents = ?, house_id = ?, reset = ? WHERE id = ?')
      .bind(row.title, row.details, row.cents, reset ? row.cents : Math.min(old.low_cents, row.cents), row.house_id, note, old.id),
    ...(reset ? [clearVotes(db, old)] : []),
  ]);
  return { saved: true };
}

/* ---- approving and rejecting ---- */

export async function decide(ctx, p, status, reason = '') {
  const db = ctx.env.DB;
  const open = status === 'open';
  await db.batch([
    db.prepare("UPDATE projects SET status = ?, reason = ?, decided = ?, decided_by = ?, low_cents = cents, reset = '' WHERE id = ?").bind(status, reason, open ? null : Date.now(), open ? null : ctx.user.id, p.id),
    clearVotes(db, p),
    db.prepare('DELETE FROM reconsiders WHERE project_id = ?').bind(p.id),
  ]);
}

const askPage = (ctx, p, title, label, name, submit, error) => page(ctx, title, '/projects', html`<h1>${title}</h1>
<p>${p.title}, ${about(p.cents)}</p>
${errorLine(error)}
<form method="post">
${area(label, name, '', 4)}
<p><button>${submit}</button> <a href="/projects">Cancel</a></p>
</form>`);

export const rejectPage = (ctx, p, error) => askPage(ctx, p, 'Reject project', 'Reason (everyone can see this)', 'reason', 'Reject', error);
export const reconsiderPage = (ctx, p) => askPage(ctx, p, 'Reconsider', 'Note (only officers can see this)', 'note', 'Send');

export async function reject(ctx, p, form) {
  const reason = str(form, 'reason', 2000);
  if (!reason) return rejectPage(ctx, p, 'Give a reason.');
  await decide(ctx, p, 'rejected', reason);
  return null;
}

/** One each. Sending another replaces it. */
export const reconsider = (ctx, p, form) => ctx.env.DB.prepare('INSERT OR REPLACE INTO reconsiders (project_id, user_id, note, created) VALUES (?, ?, ?, ?)')
  .bind(p.id, ctx.user.id, str(form, 'note', 2000), Date.now()).run();

/** Every /projects/<id>/<what> but editing and deleting. Null when it isn't one of them. */
export async function projectAction(ctx, p, what, post, form) {
  const { officer } = ctx.user;
  const list = (v = viewOf(ctx)) => ({ to: `/projects${query(v)}` });
  if (post && what === 'vote') { await rank(ctx, p, form.get('place')); return { ...list(), live: true, at: p.id }; }
  if (post && what === 'unvote') { await unrank(ctx, p); return { ...list(), live: true, at: p.id }; }
  if (what === 'reconsider' && p.status === 'rejected') {
    if (!post) return { page: reconsiderPage(ctx, p) };
    await reconsider(ctx, p, form);
    return { to: '/projects?house=all&show=rejected&sent=1' };
  }
  if (!officer) return null;
  if (post && what === 'approve') { await decide(ctx, p, 'approved'); return list(); }
  if (post && what === 'reopen') { await decide(ctx, p, 'open'); return list(); }
  if (what === 'reject' && p.status !== 'rejected') {
    const again = post ? await reject(ctx, p, form) : rejectPage(ctx, p);
    return again ? { page: again, status: post ? 400 : 200 } : { to: '/projects' };
  }
  return null;
}
