// The projects people want, and everyone's ranked list of them.
//
// A person's list can be as long as they like and has no gaps: when a project
// leaves it (approved, rejected, votes reset), the ones below move up.

import { html, field, area, check, button, errorLine, text, day, when, today, isDay, about, toCents } from './html.js';
import { str, houseName, page, formPage, scope } from './posts.js';

const applies = (user, p) => p.house_id === null || p.house_id === user.house_id;
const mayRank = (user, p) => p.status === 'open' && applies(user, p);

const RESET = {
  price: 'votes reset due to >20% price estimate increase', // the co-op's own wording, kept as it is
  officer: 'votes reset by an officer',
  revised: 'votes reset because it was revised', // from before 2027, when any revision did that
};

/* ---- the list ---- */

/** What is being looked at, out of the address. */
function viewOf(ctx) {
  const q = ctx.url.searchParams;
  const pick = (k, allowed) => (allowed.includes(q.get(k)) ? q.get(k) : allowed[0]);
  return {
    house: pick('house', ['mine', 'all', 'both', ...ctx.houses.map((h) => String(h.id))]),
    sort: pick('sort', ['default', 'newest', 'oldest', 'popular']),
    show: pick('show', ['current', 'completed', 'rejected']),
  };
}
const NONE = { votes: 0, firsts: 0, against: 0, points: 0 };
const query = (v) => `?house=${v.house}&show=${v.show}&sort=${v.sort}`;

/** Everyone's lists: { mine: [project ids in order], tally: Map(id -> votes, firsts, against, points), no: Set of ids this person voted to reject } */
async function ranks(ctx) {
  const { results } = await ctx.env.DB.prepare('SELECT user_id, project_id FROM project_votes ORDER BY user_id, pos').all();
  const lists = new Map();
  for (const v of results) lists.set(v.user_id, [...(lists.get(v.user_id) || []), v.project_id]);
  const tally = new Map();
  for (const list of lists.values()) {
    list.forEach((id, i) => {
      const t = tally.get(id) || NONE;
      tally.set(id, { ...t, votes: t.votes + 1, firsts: t.firsts + (i === 0 ? 1 : 0), points: t.points + 1 / (i + 1) });
    });
  }
  const { results: against } = await ctx.env.DB.prepare('SELECT user_id, project_id FROM project_against WHERE old = 0').all();
  for (const { project_id: id } of against) {
    const t = tally.get(id) || NONE;
    tally.set(id, { ...t, against: t.against + 1, points: t.points - 1 });
  }
  return { mine: lists.get(ctx.user.id) || [], tally, no: new Set(against.filter((a) => a.user_id === ctx.user.id).map((a) => a.project_id)) };
}

function officerButtons(p, go) {
  const no = html`<a href="/projects/${p.id}/reject">Reject</a>`;
  if (p.status === 'open') return html`${button(go('approve'), 'Approve', "Approve this? It comes off everyone's list of votes.")} ${no}`;
  if (p.status === 'approved') return html`<form method="get" action="/projects/${p.id}/complete" class="inline"><button>Mark completed</button></form> ${button(go('reopen'), 'Undo approval')} ${no}`;
  if (p.status === 'done') return button(go('uncomplete'), 'Undo completed');
  return button(go('reopen'), 'Undo rejection');
}

const SHOWN = { current: "p.status IN ('open', 'approved')", completed: "p.status = 'done'", rejected: "p.status = 'rejected'" };
const EMPTY = { current: 'No projects.', completed: 'Nothing completed yet.', rejected: 'Nothing rejected.' };

function item(ctx, p, v, r, notes, against) {
  const t = r.tally.get(p.id) || NONE;
  const place = r.mine.indexOf(p.id) + 1;
  const { officer } = ctx.user;
  const go = (what) => `/projects/${p.id}/${what}${query(v)}`;
  const facts = [
    houseName(ctx.houses, p.house_id, 'Both / outside'), `added ${when(p.created)} by ${p.author}`,
    p.status === 'open' && `${t.votes} ${t.votes === 1 ? 'vote' : 'votes'}`,
    t.firsts > 0 && `${t.firsts} as first choice`,
    p.status === 'open' && t.against > 0 && `${t.against} to reject as written`,
    p.status === 'open' && v.sort === 'popular' && `${Number(t.points.toFixed(2))} points`,
  ].filter(Boolean).join(', ');
  return html`<div class="item" id="project${p.id}">
<h3>${p.title}, ${about(p.cents)}</h3>
<p class="small">${facts} ${officer && html`<a href="/projects/${p.id}/edit">Edit</a>`}</p>
${p.status === 'approved' && html`<p><b class="saved">Approved</b> ${when(p.decided)} by ${p.decider}</p>`}
${p.status === 'done' && html`<p><b class="saved">Completed</b> ${day(p.done_on)} by ${p.done_by}</p>`}
${p.status === 'rejected' && html`<p><b class="error">Rejected</b> ${when(p.decided)} by ${p.decider}</p><div class="text">${text(p.reason)}</div>`}
${p.status === 'open' && p.reset && html`<p><b>${RESET[p.reset]}</b></p>`}
${p.details && html`<div class="text">${text(p.details)}</div>`}
${mayRank(ctx.user, p) && r.no.has(p.id) && html`<div class="vote">
<div class="place"><b>You voted to reject this as written</b> ${button(go('unagainst'), 'Remove vote')} <a href="/projects/${p.id}/against">Edit note</a></div>
</div>`}
${mayRank(ctx.user, p) && !r.no.has(p.id) && html`<div class="vote">
${place > 0 && html`<div class="place"><b>Your number ${place} choice</b> ${button(go('unvote'), 'Remove vote')}</div>`}
<form method="post" action="${go('vote')}"><button name="place" value="first">Vote as first choice</button> <button name="place" value="last">Vote as next choice</button></form>
<form method="post" action="${go('vote')}"><button>Vote as</button> <input class="rank" name="place" value="${place || ''}" inputmode="numeric" maxlength="4" autocomplete="off" aria-label="Place on your list"> choice</form>
<form method="get" action="/projects/${p.id}/against"><button>Reject project as written</button></form>
</div>`}
${p.status === 'rejected' && html`<form method="get" action="/projects/${p.id}/reconsider"><p><button>I think this should be reconsidered</button></p></form>`}
${notes.map((n) => html`<div class="text small"><b>${n.name}</b> wants this reconsidered (${when(n.created)})${n.note && html`: ${text(n.note)}`}</div>`)}
${against.map((n) => html`<div class="text small"><b>${n.anon ? 'Anonymous' : n.name}</b> voted to reject this as written${n.old && p.status === 'open' ? ' (before the votes were reset)' : ''}: ${text(n.note)}</div>`)}
${officer && html`<div class="more">${officerButtons(p, go)}</div>`}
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
    WHERE ${s.sql} AND ${SHOWN[v.show]} ORDER BY ${v.show === 'completed' ? 'p.done_on DESC, ' : v.show === 'rejected' ? 'p.decided DESC, ' : ''}p.id DESC`).bind(...s.args).all();
  const { results: notes } = ctx.user.officer && v.show === 'rejected'
    ? await db.prepare('SELECT r.*, u.name FROM reconsiders r JOIN users u ON u.id = r.user_id ORDER BY r.created').all() : { results: [] };
  const against = ctx.user.officer && v.show !== 'completed' ? await notesAgainst(ctx) : [];
  const r = await ranks(ctx);
  const draw = (some) => some.map((p) => item(ctx, p, v, r, notes.filter((n) => n.project_id === p.id), against.filter((n) => n.project_id === p.id)));
  if (!list.length) return html`<p>${EMPTY[v.show]}</p>`;

  if (v.sort === 'default' && v.show === 'current') {
    const approved = list.filter((p) => p.status === 'approved').sort((a, b) => b.decided - a.decided);
    const mine = r.mine.map((id) => list.find((p) => p.id === id)).filter(Boolean);
    const rest = list.filter((p) => p.status === 'open' && !mine.includes(p));
    const part = (title, some) => some.length > 0 && html`<h2>${title}</h2>${draw(some)}`;
    return html`${part('Approved', approved)}${part('Your votes', mine)}${part(mine.length ? 'Not on your list' : 'Up for a vote', rest)}`;
  }
  if (v.sort === 'oldest') list.reverse();
  const popular = v.sort === 'popular' && v.show === 'current';
  if (popular) list.sort((a, b) => (r.tally.get(b.id)?.points || 0) - (r.tally.get(a.id)?.points || 0) || b.id - a.id);
  return html`${popular && html`<p class="small">A first choice is 1 point, a second is 1/2, a third is 1/3, and so on. A vote to reject takes away 1.</p>`}${draw(list)}`;
}

export async function projectsPage(ctx) {
  const v = viewOf(ctx);
  const waiting = ctx.user.officer ? await toReconsider(ctx) : 0;
  const pick = (name, options) => html`<select name="${name}" aria-label="${name}" data-go>${options.map(([k, l]) => html`<option value="${k}"${v[name] === String(k) ? html` selected` : ''}>${l}</option>`)}</select> `;
  return page(ctx, 'Projects', '/projects', html`<h1>Projects</h1>
<p class="tools"><a href="/projects/new">Add a project</a>${waiting > 0 && html` | <a href="/projects?house=all&show=rejected">${waiting} to reconsider</a>`}</p>
<p class="tabs">${[['current', 'Current'], ['completed', 'Completed'], ['rejected', 'Rejected']].map(([k, l]) => html`<a href="/projects${query({ house: v.house, show: k, sort: 'default' })}"${v.show === k ? html` class="here"` : ''}>${l}</a>`)}</p>
<form method="get" action="/projects" class="filter">
<input type="hidden" name="show" value="${v.show}">
${pick('house', [['mine', 'For my house'], ...ctx.houses.map((h) => [h.id, `${h.name} only`]), ['both', 'Both / outside only'], ['all', 'All']])}
${pick('sort', v.show === 'current' ? [['default', 'My votes first'], ['newest', 'Newest'], ['oldest', 'Oldest'], ['popular', 'Popular']] : [['default', 'Newest'], ['oldest', 'Oldest']])}
<noscript><button>Show</button></noscript>
</form>
${ctx.url.searchParams.has('sent') && html`<p class="saved">Sent to the officers.</p>`}
<div id="live">${await projectList(ctx)}</div>`);
}

/** How many rejected projects someone wants looked at again. */
export async function toReconsider(ctx) {
  return (await ctx.env.DB.prepare("SELECT COUNT(DISTINCT r.project_id) AS n FROM reconsiders r JOIN projects p ON p.id = r.project_id WHERE p.status = 'rejected'").first()).n;
}

/**
 * Whose notes an officer may read: those on projects for their own house or for
 * both. A house with no officer of its own has its notes read by all of them.
 */
export const RELEVANT = `(p.house_id IS NULL OR p.house_id = ?1 OR NOT EXISTS (SELECT 1 FROM users o WHERE o.officer = 1 AND o.active = 1 AND o.house_id = p.house_id))`;

/** Only ever for an officer. An anonymous one comes without its name. */
const notesAgainst = async (ctx) => (await ctx.env.DB.prepare(`SELECT a.project_id, a.note, a.anon, a.old, CASE WHEN a.anon = 1 THEN NULL ELSE u.name END AS name
  FROM project_against a JOIN projects p ON p.id = a.project_id JOIN users u ON u.id = a.user_id WHERE ${RELEVANT} ORDER BY a.created`).bind(ctx.user.house_id).all()).results;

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
    db.prepare('DELETE FROM project_against WHERE user_id = ? AND project_id = ?').bind(ctx.user.id, p.id),
    ...list.map((id, i) => db.prepare("INSERT INTO project_votes (user_id, project_id, pos) SELECT ?, id, ? FROM projects WHERE id = ? AND status = 'open'").bind(ctx.user.id, i + 1, id)),
  ]);
}

export const unrank = (ctx, p) => ctx.env.DB.prepare('DELETE FROM project_votes WHERE user_id = ? AND project_id = ?').bind(ctx.user.id, p.id).run();

const unagainst = (ctx, p) => ctx.env.DB.prepare('DELETE FROM project_against WHERE user_id = ? AND project_id = ?').bind(ctx.user.id, p.id).run();

async function againstPage(ctx, p, error = '') {
  const old = await ctx.env.DB.prepare('SELECT note, anon FROM project_against WHERE user_id = ? AND project_id = ?').bind(ctx.user.id, p.id).first();
  const { n } = p.house_id === null ? { n: 0 } : await ctx.env.DB.prepare('SELECT COUNT(*) AS n FROM users WHERE officer = 1 AND active = 1 AND house_id = ?').bind(p.house_id).first();
  const who = n ? `${houseName(ctx.houses, p.house_id)}'s ${n === 1 ? 'officer' : 'officers'}` : 'the officers';
  return page(ctx, 'Reject project as written', '/projects', html`<h1>Reject project as written</h1>
<p>${p.title}, ${about(p.cents)}</p>
${errorLine(error)}
<form method="post">
<p><label for="note">Why? Only ${who} can see this.</label><br>
<textarea id="note" name="note" rows="4" required>${old?.note || ''}</textarea></p>
${check("Make this note anonymous (officers won't see your name)", 'anon', old?.anon)}
<p><button>Save</button> <a href="/projects">Cancel</a></p>
</form>`);
}

/** One each, in place of a spot on their list. */
async function voteAgainst(ctx, p, form) {
  const note = str(form, 'note', 2000);
  if (!note) return againstPage(ctx, p, 'An explanation is required.');
  const db = ctx.env.DB;
  await db.batch([
    db.prepare('DELETE FROM project_votes WHERE user_id = ? AND project_id = ?').bind(ctx.user.id, p.id),
    db.prepare("INSERT OR REPLACE INTO project_against (project_id, user_id, note, anon, created) SELECT id, ?, ?, ?, ? FROM projects WHERE id = ? AND status = 'open'")
      .bind(ctx.user.id, note, form.get('anon') ? 1 : 0, Date.now(), p.id),
  ]);
  return null;
}

/** Everyone's votes off one project. The notes against it stay for the officers, uncounted. */
const clearVotes = (db, p) => [
  db.prepare('DELETE FROM project_votes WHERE project_id = ?').bind(p.id),
  db.prepare('UPDATE project_against SET old = 1 WHERE project_id = ?').bind(p.id),
];

/* ---- adding and revising ---- */

export const projectForm = (ctx, v, id, error) => formPage(ctx, { title: id ? 'Edit project' : 'Add a project', path: '/projects', id, error, body: html`
${field('Project', 'title', v.title, 'maxlength="150" required')}
${field('Estimated cost', 'cost', v.cost ?? (v.cents === undefined ? '' : (v.cents / 100).toFixed(2)), 'inputmode="decimal" class="short" required')}
<p><label for="house">Which house</label><br>
<select id="house" name="house" required>${[['', 'Pick one'], ...ctx.houses.map((h) => [h.id, h.name]), ['both', 'Both / outside']]
    .map(([k, l]) => html`<option value="${k}"${String(k) === String(v.house ?? (v.house_id === null ? 'both' : v.house_id ?? '')) ? html` selected` : ''}>${l}</option>`)}</select></p>
${area('Details', 'details', v.details, 5)}
${id && v.status === 'open' && html`<p class="small">Raising the cost by more than 20% resets the votes.</p>
<p><label><input type="checkbox" name="reset" value="1" data-ask="Are you sure you want to reset the votes?"> Reset the votes</label></p>`}` });

export async function saveProject(ctx, form, old) {
  const db = ctx.env.DB;
  const house = form.get('house');
  const row = { title: str(form, 'title', 150), details: str(form, 'details', 5000), cents: toCents(form.get('cost')), house_id: house === 'both' ? null : ctx.houses.find((h) => h.id === Number(house))?.id };
  const again = (e) => projectForm(ctx, { ...row, house, cost: str(form, 'cost', 20), status: old?.status }, old?.id, e);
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
  const reset = old.status === 'open' && (dearer ? 'price' : form.get('reset') ? 'officer' : '');
  await db.batch([
    db.prepare('UPDATE projects SET title = ?, details = ?, cents = ?, low_cents = ?, house_id = ?, reset = ? WHERE id = ?')
      .bind(row.title, row.details, row.cents, reset ? row.cents : Math.min(old.low_cents, row.cents), row.house_id, reset || old.reset, old.id),
    ...(reset ? clearVotes(db, old) : []),
    // Given to one house: the other one can't vote on it anymore.
    db.prepare('DELETE FROM project_votes WHERE project_id = ?1 AND ?2 IS NOT NULL AND user_id IN (SELECT id FROM users WHERE house_id != ?2)').bind(old.id, row.house_id),
    db.prepare('UPDATE project_against SET old = 1 WHERE project_id = ?1 AND ?2 IS NOT NULL AND user_id IN (SELECT id FROM users WHERE house_id != ?2)').bind(old.id, row.house_id),
  ]);
  return { saved: true };
}

/* ---- approving, rejecting, completing ---- */

export async function decide(ctx, p, status, reason = '') {
  const db = ctx.env.DB;
  const open = status === 'open';
  await db.batch([
    db.prepare("UPDATE projects SET status = ?, reason = ?, decided = ?, decided_by = ?, low_cents = cents, reset = '' WHERE id = ?").bind(status, reason, open ? null : Date.now(), open ? null : ctx.user.id, p.id),
    ...clearVotes(db, p),
    db.prepare('DELETE FROM reconsiders WHERE project_id = ?').bind(p.id),
  ]);
}

export async function completePage(ctx, p, v = {}, error = '') {
  const { results: folks } = await ctx.env.DB.prepare('SELECT id, name FROM users WHERE active = 1 ORDER BY name COLLATE NOCASE').all();
  return page(ctx, 'Mark completed', '/projects', html`<h1>Mark completed</h1>
<p>${p.title}</p>
${errorLine(error)}
<form method="post">
<p><label for="who">Who completed it</label><br>
<select id="who" name="who"><option value="">Pick one</option>${folks.map((u) => html`<option value="${u.id}"${String(u.id) === v.who ? html` selected` : ''}>${u.name}</option>`)}</select></p>
${field('Anyone else, or someone not listed', 'others', v.others, 'maxlength="150"')}
${field('Date completed', 'on', v.on ?? today(), 'type="date" class="short" required')}
<p><button>Save</button> <a href="/projects">Cancel</a></p>
</form>`);
}

async function complete(ctx, p, form) {
  const v = { who: str(form, 'who', 20), others: str(form, 'others', 150), on: str(form, 'on', 10) };
  const person = v.who && await ctx.env.DB.prepare('SELECT name FROM users WHERE id = ? AND active = 1').bind(Number(v.who)).first();
  const names = [person?.name, v.others].filter(Boolean).join(', ');
  if (!names) return completePage(ctx, p, v, 'Who completed it?');
  if (!isDay(v.on) || v.on > today()) return completePage(ctx, p, v, "That date doesn't look right.");
  await ctx.env.DB.prepare("UPDATE projects SET status = 'done', done_at = ?, done_on = ?, done_by = ? WHERE id = ? AND status = 'approved'").bind(Date.now(), v.on, names, p.id).run();
  return null;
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
  if (post && what === 'unagainst') { await unagainst(ctx, p); return { ...list(), live: true, at: p.id }; }
  if (what === 'against' && mayRank(ctx.user, p)) {
    const again = post ? await voteAgainst(ctx, p, form) : await againstPage(ctx, p);
    return again ? { page: again, status: post ? 400 : 200 } : { to: '/projects', at: p.id };
  }
  if (what === 'reconsider' && p.status === 'rejected') {
    if (!post) return { page: reconsiderPage(ctx, p) };
    await reconsider(ctx, p, form);
    return { to: '/projects?house=all&show=rejected&sent=1' };
  }
  if (!officer) return null;
  if (post && what === 'approve' && p.status === 'open') { await decide(ctx, p, 'approved'); return list(); }
  if (post && what === 'reopen' && ['approved', 'rejected'].includes(p.status)) { await decide(ctx, p, 'open'); return list(); }
  if (post && what === 'uncomplete' && p.status === 'done') {
    await ctx.env.DB.prepare("UPDATE projects SET status = 'approved', done_at = NULL, done_on = NULL, done_by = '' WHERE id = ?").bind(p.id).run();
    return { to: '/projects' };
  }
  if (what === 'complete' && p.status === 'approved') {
    const again = post ? await complete(ctx, p, form) : await completePage(ctx, p);
    return again ? { page: again, status: post ? 400 : 200 } : { to: '/projects?show=completed' };
  }
  if (what === 'reject' && ['open', 'approved'].includes(p.status)) {
    const again = post ? await reject(ctx, p, form) : rejectPage(ctx, p);
    return again ? { page: again, status: post ? 400 : 200 } : { to: '/projects' };
  }
  return null;
}
