// Notices, purchases, chores and polls: what they look like and how they are saved.

import { html, layout, field, area, select, check, button, errorLine, text, day, when, month, money, toCents, today, isDay } from './html.js';
import { toReconsider } from './projects.js';
import { mailOn, sendUrgent } from './mail.js';

export const str = (form, k, max = 200) => String(form.get(k) || '').replace(/\r\n/g, '\n').trim().slice(0, max);

/* ---- which house ---- */

/** Your house and anything for both, or everything. */
export const scope = (user, all, col = 'house_id') => (all ? { sql: '1', args: [] } : { sql: `(${col} = ? OR ${col} IS NULL)`, args: [user.house_id] });

export const houseName = (houses, id, both = 'Both houses') => houses.find((h) => h.id === id)?.name || both;

const houseSelect = (houses, value) => select('House', 'house', [...houses.map((h) => [h.id, h.name]), ['', 'Both']], value);

/** undefined when what came in is not a house. */
function houseFrom(houses, form) {
  const v = form.get('house');
  if (v === '') return null;
  return houses.find((h) => h.id === Number(v))?.id;
}

/** What became of the email, after a save. */
function flash(ctx) {
  const m = ctx.url.searchParams.get('mail');
  if (m === 'failed') return html`<p class="error">Saved, but the email didn't go out. To try again, edit it and tick high priority.</p>`;
  return /^\d{1,4}$/.test(m || '') && html`<p class="saved">Saved. Emailed ${m} ${m === '1' ? 'person' : 'people'}.</p>`;
}

const urgentBox = (ctx, v, who) => mailOn(ctx.env) && check(`High priority (emails ${who} right away)`, 'urgent', v.urgent);
const urgentMark = (r) => Boolean(r.urgent) && html`<span class="late">High priority</span>, `;

const heading = (ctx, title, path, add) => {
  const q = ctx.all ? '' : '?all=1';
  return html`<h1>${title}</h1>
${flash(ctx)}
<p class="tools">${ctx.user.officer || path === '/problems' ? html`<a href="${path}/new">${add}</a> | ` : ''}${ctx.all ? html`<a href="${path}">Only ${houseName(ctx.houses, ctx.user.house_id)}</a>` : html`<a href="${path}${q}">Show both houses</a>`}</p>`;
};

const editLink = (ctx, path, id) => ctx.user.officer && html`<a href="${path}/${id}/edit">Edit</a>`;

const photoField = (ctx, v, label) => ctx.env.PHOTOS && html`<p><label for="photo">${v.photo ? `Replace ${label.toLowerCase()}` : label}</label><br>
<input type="file" id="photo" name="photo" accept="image/*"></p>
${v.photo && check(`Take off the current ${label.toLowerCase()}`, 'nophoto', false)}`;

export const page = (ctx, title, path, body) => layout({ user: ctx.user, title, path, body });

export const formPage = (ctx, { title, path, id, error, body, extra }) => page(ctx, title, path, html`<h1>${title}</h1>
${errorLine(error)}
<form method="post" action="${id ? `${path}/${id}` : path}" enctype="multipart/form-data">
${body}
<p><button>Save</button> <a href="${path}">Cancel</a></p>
</form>
${id && html`<div class="more">${extra} ${button(`${path}/${id}/delete`, 'Delete', 'Delete this?')}</div>`}`);

/* ---- photos ---- */

const KINDS = [['image/jpeg', [0xff, 0xd8, 0xff]], ['image/png', [0x89, 0x50, 0x4e, 0x47]], ['image/gif', [0x47, 0x49, 0x46, 0x38]], ['image/webp', [0x52, 0x49, 0x46, 0x46]]];
const PHOTO_MAX = 10 * 1024 * 1024;

/** The photo's key after this save: a new one, none, or the old one. */
async function savePhoto(ctx, form, old) {
  const f = form.get('photo');
  if (ctx.env.PHOTOS && f && typeof f === 'object' && f.size > 0) {
    if (f.size > PHOTO_MAX) return { error: 'That photo is too big (10 MB at most).' };
    const bytes = new Uint8Array(await f.arrayBuffer());
    const kind = KINDS.find(([, sig]) => sig.every((b, i) => bytes[i] === b))?.[0];
    if (!kind) return { error: "That file isn't a photo this site can use (JPG, PNG, GIF or WebP)." };
    const key = crypto.randomUUID();
    await ctx.env.PHOTOS.put(key, bytes, { httpMetadata: { contentType: kind } });
    return { key };
  }
  return { key: form.get('nophoto') ? null : old || null };
}
const dropPhoto = (ctx, key) => key && ctx.env.PHOTOS && ctx.env.PHOTOS.delete(key);

export async function photo(ctx, key) {
  const o = ctx.env.PHOTOS && await ctx.env.PHOTOS.get(key);
  if (!o) return null;
  return new Response(o.body, { headers: { 'Content-Type': o.httpMetadata?.contentType || 'application/octet-stream', 'Cache-Control': 'private, max-age=31536000' } });
}

/**
 * Save a row, tidy up the photo it had before, and send the email when it has
 * just been marked high priority. Returns what to put after ?mail=, if anything.
 */
async function store(ctx, table, id, row, old) {
  const db = ctx.env.DB;
  const cols = Object.keys(row);
  const vals = Object.values(row);
  if (id) await db.prepare(`UPDATE ${table} SET ${cols.map((c) => `${c} = ?`).join(', ')} WHERE id = ?`).bind(...vals, id).run();
  else {
    id = (await db.prepare(`INSERT INTO ${table} (${[...cols, 'user_id', 'created'].join(', ')}) VALUES (${[...cols, 1, 1].map(() => '?').join(', ')}) RETURNING id`)
      .bind(...vals, ctx.user.id, Date.now()).first()).id;
  }
  if (old?.photo && old.photo !== row.photo) await dropPhoto(ctx, old.photo);
  return row.urgent && !old?.urgent ? tell(ctx, table, id, row) : null;
}

async function tell(ctx, table, id, row) {
  try {
    return String(await sendUrgent(ctx.env, ctx.url.origin, table, row, ctx.user.name));
  } catch (err) {
    console.error(`high priority email: ${err.message}`);
    // Unmarked, so ticking it again sends it again.
    await ctx.env.DB.prepare(`UPDATE ${table} SET urgent = 0 WHERE id = ?`).bind(id).run();
    return 'failed';
  }
}
const urgentFrom = (form) => (form.get('urgent') ? 1 : 0);

export const getRow = (ctx, table, id) => ctx.env.DB.prepare(`SELECT * FROM ${table} WHERE id = ?`).bind(id).first();

export async function removeRow(ctx, table, row) {
  const db = ctx.env.DB;
  if (table === 'polls') {
    await db.batch(['votes', 'poll_options'].map((t) => db.prepare(`DELETE FROM ${t} WHERE poll_id = ?`).bind(row.id)));
  }
  if (table === 'projects') {
    await db.batch(['project_votes', 'project_against', 'reconsiders'].map((t) => db.prepare(`DELETE FROM ${t} WHERE project_id = ?`).bind(row.id)));
  }
  await db.prepare(`DELETE FROM ${table} WHERE id = ?`).bind(row.id).run();
  await dropPhoto(ctx, row.photo);
}

/* ---- notices ---- */

async function notices(ctx, limit, offset = 0) {
  const s = scope(ctx.user, ctx.all, 'n.house_id');
  return (await ctx.env.DB.prepare(`SELECT n.*, u.name AS author FROM notices n JOIN users u ON u.id = n.user_id WHERE ${s.sql} ORDER BY n.pinned DESC, n.id DESC LIMIT ? OFFSET ?`)
    .bind(...s.args, limit, offset).all()).results;
}

const noticeItem = (ctx, n, edit) => html`<div class="item">
<h3>${n.title}</h3>
<p class="small">${urgentMark(n)}${when(n.created)}, ${n.author}, ${houseName(ctx.houses, n.house_id)}${n.pinned ? ', pinned' : ''} ${edit && editLink(ctx, '/notices', n.id)}</p>
${n.body && html`<div class="text">${text(n.body)}</div>`}
${n.photo && html`<p><a href="/photo/${n.photo}"><img src="/photo/${n.photo}" alt="" loading="lazy"></a></p>`}
</div>`;

const PER_PAGE = 20;
export async function noticesPage(ctx) {
  const from = Math.max(0, Number(ctx.url.searchParams.get('from')) || 0);
  const list = await notices(ctx, PER_PAGE + 1, from);
  const more = (n, label) => html`<a href="/notices?from=${n}${ctx.all ? '&all=1' : ''}">${label}</a>`;
  return page(ctx, 'Notices', '/notices', html`${heading(ctx, 'Notices', '/notices', 'Add a notice')}
${list.length ? list.slice(0, PER_PAGE).map((n) => noticeItem(ctx, n, true)) : html`<p>No notices.</p>`}
<p>${from > 0 && more(Math.max(0, from - PER_PAGE), 'Newer')} ${list.length > PER_PAGE && more(from + PER_PAGE, 'Older')}</p>`);
}

export const noticeForm = (ctx, v, id, error) => formPage(ctx, { title: id ? 'Edit notice' : 'Add a notice', path: '/notices', id, error, body: html`
${field('Title', 'title', v.title, 'maxlength="150" required')}
${area('Details', 'body', v.body, 7)}
${houseSelect(ctx.houses, v.house_id)}
${photoField(ctx, v, 'Photo')}
${check('Keep at the top', 'pinned', v.pinned)}
${urgentBox(ctx, v, 'the house')}` });

export async function saveNotice(ctx, form, old) {
  const row = { house_id: houseFrom(ctx.houses, form), title: str(form, 'title', 150), body: str(form, 'body', 10000), pinned: form.get('pinned') ? 1 : 0, urgent: urgentFrom(form) };
  const again = (e) => noticeForm(ctx, { ...row, photo: old?.photo }, old?.id, e);
  if (!row.title) return again('Title is missing.');
  if (row.house_id === undefined) return again('Pick a house.');
  const p = await savePhoto(ctx, form, old?.photo);
  if (p.error) return again(p.error);
  return { saved: true, mail: await store(ctx, 'notices', old?.id, { ...row, photo: p.key }, old) };
}

/* ---- purchases ---- */

const purchaseRow = (ctx, p, edit) => html`<tr>
<td class="date">${day(p.bought)}</td>
<td>${p.item}${p.store && html` <span class="small">${p.store}</span>`}
${p.note && html`<div class="small text">${text(p.note)}</div>`}
<div class="small">${p.author}, ${houseName(ctx.houses, p.house_id)}${p.photo && html`, <a href="/photo/${p.photo}">receipt</a>`} ${edit && editLink(ctx, '/purchases', p.id)}</div></td>
<td class="num">${money(p.cents)}</td>
</tr>`;

export async function purchasesPage(ctx) {
  const db = ctx.env.DB;
  const s = scope(ctx.user, ctx.all, 'p.house_id');
  const { results: years } = await db.prepare(`SELECT substr(p.bought, 1, 4) AS y, SUM(p.cents) AS total FROM purchases p WHERE ${s.sql} GROUP BY y ORDER BY y DESC`).bind(...s.args).all();
  const asked = ctx.url.searchParams.get('year');
  const year = years.find((y) => y.y === asked) || years[0];
  const list = year ? (await db.prepare(`SELECT p.*, u.name AS author FROM purchases p JOIN users u ON u.id = p.user_id WHERE ${s.sql} AND substr(p.bought, 1, 4) = ? ORDER BY p.bought DESC, p.id DESC`)
    .bind(...s.args, year.y).all()).results : [];
  const months = [...new Set(list.map((p) => p.bought.slice(0, 7)))];
  return page(ctx, 'Purchases', '/purchases', html`${heading(ctx, 'Purchases', '/purchases', 'Add a purchase')}
${years.length > 1 && html`<p>${years.map((y) => (y === year ? html`<b>${y.y}</b> ` : html`<a href="/purchases?year=${y.y}${ctx.all ? '&all=1' : ''}">${y.y}</a> `))}</p>`}
${year ? html`<p>Total for ${year.y}: <b>${money(year.total)}</b></p>
<table class="full">${months.map((m) => {
    const rows = list.filter((p) => p.bought.startsWith(m));
    return html`<tr><th colspan="2">${month(m)}</th><th class="num">${money(rows.reduce((a, p) => a + p.cents, 0))}</th></tr>${rows.map((p) => purchaseRow(ctx, p, true))}`;
  })}</table>` : html`<p>No purchases.</p>`}`);
}

export const purchaseForm = (ctx, v, id, error) => formPage(ctx, { title: id ? 'Edit purchase' : 'Add a purchase', path: '/purchases', id, error, body: html`
${field('What was bought', 'item', v.item, 'maxlength="150" required')}
${field('Cost', 'cost', v.cost ?? (v.cents === undefined ? '' : (v.cents / 100).toFixed(2)), 'inputmode="decimal" class="short" required')}
${field('Store', 'store', v.store, 'maxlength="100"')}
${field('Date', 'bought', v.bought ?? today(), 'type="date" class="short" required')}
${houseSelect(ctx.houses, v.house_id)}
${area('Note', 'note', v.note, 3)}
${photoField(ctx, v, 'Receipt photo')}` });

export async function savePurchase(ctx, form, old) {
  const row = { house_id: houseFrom(ctx.houses, form), item: str(form, 'item', 150), store: str(form, 'store', 100), cents: toCents(form.get('cost')), bought: str(form, 'bought', 10), note: str(form, 'note', 2000) };
  const again = (e) => purchaseForm(ctx, { ...row, cost: str(form, 'cost', 20), photo: old?.photo }, old?.id, e);
  if (!row.item) return again('What was bought?');
  if (row.cents === null) return again('Cost has to be a number, like 24.99.');
  if (!isDay(row.bought)) return again('Date is missing.');
  if (row.house_id === undefined) return again('Pick a house.');
  const p = await savePhoto(ctx, form, old?.photo);
  if (p.error) return again(p.error);
  await store(ctx, 'purchases', old?.id, { ...row, photo: p.key }, old);
  return { saved: true };
}

/* ---- chores ---- */

const REPEATS = [['', 'No'], ['week', 'Every week'], ['2weeks', 'Every 2 weeks'], ['month', 'Every month']];

/** The next due day after s. The 31st goes to the last day of a shorter month. */
export function nextDue(s, repeats) {
  const [y, m, d] = s.split('-').map(Number);
  if (repeats === 'month') {
    const last = new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
    return new Date(Date.UTC(y, m, Math.min(d, last))).toISOString().slice(0, 10);
  }
  return new Date(Date.UTC(y, m - 1, d + (repeats === '2weeks' ? 14 : 7))).toISOString().slice(0, 10);
}

/** Yours, up for grabs in your house, or you are an officer. */
export const mayFinish = (user, c) => Boolean(user.officer) || c.assignee === user.id || (c.assignee === null && (c.house_id === null || c.house_id === user.house_id));

const CHORES = `SELECT c.*, a.name AS who, d.name AS finisher FROM chores c LEFT JOIN users a ON a.id = c.assignee LEFT JOIN users d ON d.id = c.done_by`;

const choreItem = (ctx, c, edit) => html`<tr>
<td>${c.title}
${c.details && html`<div class="small text">${text(c.details)}</div>`}
<div class="small">${urgentMark(c)}${c.who || 'Anyone'}, ${houseName(ctx.houses, c.house_id)}${c.repeats && `, ${REPEATS.find(([k]) => k === c.repeats)?.[1].toLowerCase()}`} ${edit && editLink(ctx, '/chores', c.id)}</div></td>
<td class="date">${c.due ? (c.due < today() ? html`<span class="late">${day(c.due)}</span>` : day(c.due)) : ''}</td>
<td class="act">${mayFinish(ctx.user, c) && button(`/chores/${c.id}/done`, 'Done')}</td>
</tr>`;

const choreTable = (ctx, list, edit) => html`<table class="full"><tr><th>Chore</th><th>Due</th><th></th></tr>${list.map((c) => choreItem(ctx, c, edit))}</table>`;

export async function choresPage(ctx) {
  const db = ctx.env.DB;
  const s = scope(ctx.user, ctx.all, 'c.house_id');
  // One that is yours is always on your list, whichever house it is for.
  const { results: open } = await db.prepare(`${CHORES} WHERE (${s.sql} OR c.assignee = ?) AND c.done IS NULL ORDER BY c.due IS NULL, c.due, c.id`).bind(...s.args, ctx.user.id).all();
  const { results: done } = await db.prepare(`${CHORES} WHERE ${s.sql} AND c.done IS NOT NULL ORDER BY c.done DESC LIMIT 20`).bind(...s.args).all();
  const mine = open.filter((c) => c.assignee === ctx.user.id);
  const rest = open.filter((c) => c.assignee !== ctx.user.id);
  return page(ctx, 'Chores', '/chores', html`${heading(ctx, 'Chores', '/chores', 'Add a chore')}
${mine.length > 0 && html`<h2>Yours</h2>${choreTable(ctx, mine, true)}`}
${rest.length > 0 && html`<h2>${mine.length ? 'Others' : 'To do'}</h2>${choreTable(ctx, rest, true)}`}
${open.length === 0 && html`<p>Nothing to do.</p>`}
${done.length > 0 && html`<h2>Done</h2>
<table class="full">${done.map((c) => html`<tr><td>${c.title}</td><td>${c.finisher}, ${when(c.done)}</td><td class="act">${(ctx.user.officer || c.done_by === ctx.user.id) && button(`/chores/${c.id}/undo`, 'Undo')}</td></tr>`)}</table>`}`);
}

export async function choreForm(ctx, v, id, error) {
  const { results: people } = await ctx.env.DB.prepare('SELECT id, name, house_id FROM users WHERE active = 1 ORDER BY name COLLATE NOCASE').all();
  return formPage(ctx, { title: id ? 'Edit chore' : 'Add a chore', path: '/chores', id, error, body: html`
${field('Chore', 'title', v.title, 'maxlength="150" required')}
${area('Details', 'details', v.details, 3)}
${houseSelect(ctx.houses, v.house_id)}
<p><label for="assignee">Who</label><br>
<select id="assignee" name="assignee"><option value="">Anyone</option>
${ctx.houses.map((h) => html`<optgroup label="${h.name}">${people.filter((p) => p.house_id === h.id).map((p) => html`<option value="${p.id}"${p.id === v.assignee ? html` selected` : ''}>${p.name}</option>`)}</optgroup>`)}
</select></p>
${field('Due (optional)', 'due', v.due, 'type="date" class="short"')}
${select('Repeat', 'repeats', REPEATS, v.repeats)}
${urgentBox(ctx, v, 'that person, or the house if it is for anyone,')}` });
}

export async function saveChore(ctx, form, old) {
  const who = form.get('assignee') ? Number(form.get('assignee')) : null;
  const row = { house_id: houseFrom(ctx.houses, form), title: str(form, 'title', 150), details: str(form, 'details', 5000), assignee: who, due: str(form, 'due', 10) || null, repeats: str(form, 'repeats', 10), urgent: urgentFrom(form) };
  const again = (e) => choreForm(ctx, row, old?.id, e);
  if (!row.title) return again('What is the chore?');
  if (row.house_id === undefined) return again('Pick a house.');
  if (row.due && !isDay(row.due)) return again("That due date doesn't look right.");
  if (!REPEATS.some(([k]) => k === row.repeats)) return again('Pick how often it repeats.');
  if (who !== null && !await ctx.env.DB.prepare('SELECT 1 FROM users WHERE id = ? AND active = 1').bind(who).first()) return again('Pick a person.');
  return { saved: true, mail: await store(ctx, 'chores', old?.id, row, old) };
}

export async function finishChore(ctx, c) {
  const db = ctx.env.DB;
  const r = await db.prepare('UPDATE chores SET done = ?, done_by = ? WHERE id = ? AND done IS NULL').bind(Date.now(), ctx.user.id, c.id).run();
  if (r.meta.changes !== 1 || !c.repeats) return; // a second tap makes no second copy
  const now = today();
  let due = nextDue(c.due || now, c.repeats);
  while (due <= now) due = nextDue(due, c.repeats);
  const next = await db.prepare('INSERT INTO chores (house_id, title, details, assignee, due, repeats, user_id, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id')
    .bind(c.house_id, c.title, c.details, c.assignee, due, c.repeats, c.user_id, Date.now()).first();
  await db.prepare('UPDATE chores SET next_id = ? WHERE id = ?').bind(next.id, c.id).run();
}

export async function undoChore(ctx, c) {
  const db = ctx.env.DB;
  if (c.next_id) await db.prepare('DELETE FROM chores WHERE id = ? AND done IS NULL').bind(c.next_id).run();
  await db.prepare('UPDATE chores SET done = NULL, done_by = NULL, next_id = NULL WHERE id = ?').bind(c.id).run();
}

/* ---- polls ---- */

export const pollOpen = (p) => !p.closed && !(p.closes && p.closes < today());
export const mayVote = (user, p) => pollOpen(p) && (p.house_id === null || p.house_id === user.house_id);

async function loadPolls(ctx, polls) {
  const db = ctx.env.DB;
  const out = [];
  for (const p of polls) {
    const [o, v] = await db.batch([
      db.prepare('SELECT id, label FROM poll_options WHERE poll_id = ? ORDER BY id').bind(p.id),
      db.prepare('SELECT v.option_id, v.user_id, u.name FROM votes v JOIN users u ON u.id = v.user_id WHERE v.poll_id = ? ORDER BY u.name COLLATE NOCASE').bind(p.id),
    ]);
    out.push({ ...p, options: o.results, votes: v.results, voters: new Set(v.results.map((x) => x.user_id)).size, mine: v.results.filter((x) => x.user_id === ctx.user.id).map((x) => x.option_id) });
  }
  return out;
}

const pollResults = (p) => html`<table class="results">${p.options.map((o) => {
  const got = p.votes.filter((v) => v.option_id === o.id);
  return html`<tr><td>${o.label}${p.mine.includes(o.id) && html` <span class="small">(you)</span>`}
${p.show_names && got.length ? html`<div class="small">${got.map((v) => v.name).join(', ')}</div>` : ''}</td>
<td><progress value="${got.length}" max="${p.voters || 1}"></progress></td><td class="num">${got.length}</td></tr>`;
})}</table>`;

function pollItem(ctx, p, back, change) {
  const vote = mayVote(ctx.user, p) && (!p.mine.length || change);
  const facts = [houseName(ctx.houses, p.house_id), !pollOpen(p) ? 'closed' : p.closes ? `closes ${day(p.closes)}` : null, `${p.voters} voted`, p.show_names ? 'names are shown' : null].filter(Boolean).join(', ');
  return html`<div class="item" id="poll${p.id}">
<h3>${p.question}</h3>
<p class="small">${pollOpen(p) && urgentMark(p)}${facts} ${back === '/polls' && editLink(ctx, '/polls', p.id)}</p>
${vote ? html`<form method="post" action="/polls/${p.id}/vote">
<input type="hidden" name="back" value="${back}">
${p.options.map((o) => html`<p class="option"><label><input type="${p.multi ? 'checkbox' : 'radio'}" name="option" value="${o.id}"${p.mine.includes(o.id) ? html` checked` : ''}${p.multi ? '' : html` required`}> ${o.label}</label></p>`)}
<p><button>Vote</button>${p.multi ? ' Pick as many as you want' : ''}</p>
</form>` : html`${pollResults(p)}${mayVote(ctx.user, p) && html`<p class="small"><a href="/polls?change=${p.id}${ctx.all ? '&all=1' : ''}#poll${p.id}">Change your vote</a></p>`}`}
</div>`;
}

export async function pollsPage(ctx) {
  const s = scope(ctx.user, ctx.all);
  const { results } = await ctx.env.DB.prepare(`SELECT * FROM polls WHERE ${s.sql} ORDER BY id DESC LIMIT 50`).bind(...s.args).all();
  const polls = await loadPolls(ctx, results);
  const change = Number(ctx.url.searchParams.get('change'));
  const open = polls.filter(pollOpen);
  const shut = polls.filter((p) => !pollOpen(p));
  return page(ctx, 'Polls', '/polls', html`${heading(ctx, 'Polls', '/polls', 'Add a poll')}
${open.length ? open.map((p) => pollItem(ctx, p, '/polls', p.id === change)) : html`<p>No open polls.</p>`}
${shut.length > 0 && html`<h2>Closed</h2>${shut.map((p) => pollItem(ctx, p, '/polls', false))}`}`);
}

export const pollForm = (ctx, v, id, error) => formPage(ctx, { title: id ? 'Edit poll' : 'Add a poll', path: '/polls', id, error, extra: id && button(`/polls/${id}/${pollOpen(v) ? 'close' : 'reopen'}`, pollOpen(v) ? 'Close the poll' : 'Reopen the poll'), body: html`
${field('Question', 'question', v.question, 'maxlength="200" required')}
${!id && area('Choices, one per line', 'options', v.options, 5)}
${houseSelect(ctx.houses, v.house_id)}
${field('Last day to vote (optional)', 'closes', v.closes, 'type="date" class="short"')}
${!id && html`${check('People can pick more than one', 'multi', v.multi)}
${check('Show who voted for what', 'show_names', v.show_names)}`}
${urgentBox(ctx, v, 'the house')}` });

export async function savePoll(ctx, form, old) {
  const db = ctx.env.DB;
  const row = { house_id: houseFrom(ctx.houses, form), question: str(form, 'question', 200), closes: str(form, 'closes', 10) || null, urgent: urgentFrom(form) };
  const typed = str(form, 'options', 5000);
  const options = [...new Set(typed.split('\n').map((o) => o.trim().slice(0, 150)).filter(Boolean))];
  // Set once: changing these after people have voted would change what they voted for.
  const fixed = { multi: form.get('multi') ? 1 : 0, show_names: form.get('show_names') ? 1 : 0 };
  const again = (e) => pollForm(ctx, { ...row, ...fixed, closed: old?.closed, options: typed }, old?.id, e);
  if (!row.question) return again('Question is missing.');
  if (row.house_id === undefined) return again('Pick a house.');
  if (row.closes && !isDay(row.closes)) return again("That date doesn't look right.");
  if (old) return { saved: true, mail: await store(ctx, 'polls', old.id, row, old) };
  if (options.length < 2) return again('A poll needs at least 2 choices.');
  if (options.length > 20) return again('20 choices at most.');
  const { id } = await db.prepare('INSERT INTO polls (house_id, question, closes, urgent, multi, show_names, user_id, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id')
    .bind(row.house_id, row.question, row.closes, row.urgent, fixed.multi, fixed.show_names, ctx.user.id, Date.now()).first();
  await db.batch(options.map((o) => db.prepare('INSERT INTO poll_options (poll_id, label) VALUES (?, ?)').bind(id, o)));
  return { saved: true, mail: row.urgent ? await tell(ctx, 'polls', id, row) : null };
}

export async function vote(ctx, p, form) {
  if (!mayVote(ctx.user, p)) return;
  const db = ctx.env.DB;
  const { results } = await db.prepare('SELECT id FROM poll_options WHERE poll_id = ?').bind(p.id).all();
  let picks = [...new Set(form.getAll('option').map(Number))].filter((id) => results.some((o) => o.id === id));
  if (!p.multi) picks = picks.slice(0, 1);
  if (!picks.length) return;
  await db.batch([
    db.prepare('DELETE FROM votes WHERE poll_id = ? AND user_id = ?').bind(p.id, ctx.user.id),
    ...picks.map((o) => db.prepare('INSERT INTO votes (poll_id, option_id, user_id) VALUES (?, ?, ?)').bind(p.id, o, ctx.user.id)),
  ]);
}

export const closePoll = (ctx, p, closed) => ctx.env.DB.prepare('UPDATE polls SET closed = ?, closes = CASE WHEN ? = 0 AND closes < ? THEN NULL ELSE closes END WHERE id = ?').bind(closed, closed, today(), p.id).run();

/* ---- problems ---- */

/** Officers any time; whoever reported it until it is fixed. */
export const mayEditProblem = (user, p) => user.officer || (p.user_id === user.id && !p.fixed);

const PROBLEMS = 'SELECT p.*, u.name AS author, f.name AS fixer FROM problems p JOIN users u ON u.id = p.user_id LEFT JOIN users f ON f.id = p.fixed_by';

const problemItem = (ctx, p) => html`<div class="item">
<h3>${p.title}</h3>
<p class="small">${!p.fixed && urgentMark(p)}${when(p.created)}, ${p.author}, ${houseName(ctx.houses, p.house_id)}${p.fixed && `, fixed ${when(p.fixed)} by ${p.fixer}`} ${mayEditProblem(ctx.user, p) && html`<a href="/problems/${p.id}/edit">Edit</a>`}</p>
${p.details && html`<div class="text">${text(p.details)}</div>`}
${p.photo && html`<p><a href="/photo/${p.photo}"><img src="/photo/${p.photo}" alt="" loading="lazy"></a></p>`}
${p.note && html`<div class="text"><b>Officer:</b> ${text(p.note)}</div>`}
${ctx.user.officer && html`<div class="act">${p.fixed ? button(`/problems/${p.id}/unfix`, 'Reopen') : button(`/problems/${p.id}/fix`, 'Mark fixed')}</div>`}
</div>`;

export async function problemsPage(ctx) {
  const db = ctx.env.DB;
  const s = scope(ctx.user, ctx.all, 'p.house_id');
  const { results: open } = await db.prepare(`${PROBLEMS} WHERE (${s.sql} OR p.user_id = ?) AND p.fixed IS NULL ORDER BY p.urgent DESC, p.id DESC`).bind(...s.args, ctx.user.id).all();
  const { results: fixed } = await db.prepare(`${PROBLEMS} WHERE (${s.sql} OR p.user_id = ?) AND p.fixed IS NOT NULL ORDER BY p.fixed DESC LIMIT 20`).bind(...s.args, ctx.user.id).all();
  return page(ctx, 'Problems', '/problems', html`${heading(ctx, 'Problems', '/problems', 'Report a problem')}
${open.length ? open.map((p) => problemItem(ctx, p)) : html`<p>No open problems.</p>`}
${fixed.length > 0 && html`<h2>Fixed</h2>${fixed.map((p) => problemItem(ctx, p))}`}`);
}

export const problemForm = (ctx, v, id, error) => formPage(ctx, { title: id ? 'Edit problem' : 'Report a problem', path: '/problems', id, error, body: html`
${field("What's wrong", 'title', v.title, 'maxlength="150" required')}
${area('Details', 'details', v.details, 4)}
${houseSelect(ctx.houses, v.house_id)}
${photoField(ctx, v, 'Photo')}
${id && ctx.user.officer && area('Note from the officers', 'note', v.note, 3)}
${urgentBox(ctx, v, 'the officers')}` });

export async function saveProblem(ctx, form, old) {
  const row = { house_id: houseFrom(ctx.houses, form), title: str(form, 'title', 150), details: str(form, 'details', 5000), urgent: urgentFrom(form), note: ctx.user.officer && old ? str(form, 'note', 2000) : old?.note || '' };
  const again = (e) => problemForm(ctx, { ...row, photo: old?.photo }, old?.id, e);
  if (!row.title) return again("What's wrong?");
  if (row.house_id === undefined) return again('Pick a house.');
  const p = await savePhoto(ctx, form, old?.photo);
  if (p.error) return again(p.error);
  return { saved: true, mail: await store(ctx, 'problems', old?.id, { ...row, photo: p.key }, old) };
}

export const fixProblem = (ctx, p, fixed) => ctx.env.DB.prepare(`UPDATE problems SET fixed = ?, fixed_by = ? WHERE id = ? AND fixed IS ${fixed ? '' : 'NOT '}NULL`)
  .bind(fixed ? Date.now() : null, fixed ? ctx.user.id : null, p.id).run();

/* ---- home ---- */

export async function homePage(ctx) {
  const db = ctx.env.DB;
  const s = scope(ctx.user, false);
  const { results: chores } = await db.prepare(`${CHORES} WHERE c.assignee = ? AND c.done IS NULL ORDER BY c.due IS NULL, c.due, c.id`).bind(ctx.user.id).all();
  const { results: rows } = await db.prepare(`SELECT * FROM polls WHERE ${s.sql} AND closed = 0 AND (closes IS NULL OR closes >= ?)
    AND NOT EXISTS (SELECT 1 FROM votes v WHERE v.poll_id = polls.id AND v.user_id = ?) ORDER BY id DESC`).bind(...s.args, today(), ctx.user.id).all();
  const polls = await loadPolls(ctx, rows);
  const list = await notices(ctx, 5);
  const { results: bought } = await db.prepare(`SELECT p.*, u.name AS author FROM purchases p JOIN users u ON u.id = p.user_id WHERE ${scope(ctx.user, false, 'p.house_id').sql} ORDER BY p.bought DESC, p.id DESC LIMIT 5`).bind(...s.args).all();
  // Only the officers have these on their front page.
  const again = ctx.user.officer ? await toReconsider(ctx) : 0;
  const { results: broken } = ctx.user.officer ? await db.prepare(`SELECT p.id, p.title, p.urgent, p.house_id, p.created FROM problems p WHERE ${scope(ctx.user, false, 'p.house_id').sql} AND p.fixed IS NULL ORDER BY p.urgent DESC, p.id DESC LIMIT 10`).bind(...s.args).all() : { results: [] };
  return page(ctx, 'Home', '/', html`<h1>${houseName(ctx.houses, ctx.user.house_id)}</h1>
${ctx.user.officer && html`<p class="tools">Add: <a href="/notices/new">notice</a> | <a href="/purchases/new">purchase</a> | <a href="/chores/new">chore</a> | <a href="/polls/new">poll</a> | <a href="/projects/new">project</a></p>`}
${!ctx.user.officer && html`<p class="tools"><a href="/problems/new">Report a problem</a> | <a href="/projects/new">Add a project</a></p>`}
${again > 0 && html`<p><a href="/projects?house=all&show=rejected">${again} rejected ${again === 1 ? 'project' : 'projects'} to reconsider</a></p>`}
${chores.length > 0 && html`<h2>Your chores</h2>${choreTable(ctx, chores, false)}`}
${broken.length > 0 && html`<h2>Open problems</h2><table class="full">${broken.map((p) => html`<tr><td><a href="/problems">${p.title}</a>${p.urgent ? html` <span class="late">High priority</span>` : ''}</td><td class="date">${when(p.created)}</td></tr>`)}</table>`}
${polls.length > 0 && html`<h2>Vote</h2>${polls.map((p) => pollItem(ctx, p, '/', false))}`}
<h2>Notices</h2>
${list.length ? list.map((n) => noticeItem(ctx, n, false)) : html`<p>No notices.</p>`}
${list.length === 5 && html`<p><a href="/notices">All notices</a></p>`}
<h2>Recent purchases</h2>
${bought.length ? html`<table class="full">${bought.map((p) => purchaseRow(ctx, p, false))}</table>
<p><a href="/purchases">All purchases</a></p>` : html`<p>No purchases.</p>`}`);
}
