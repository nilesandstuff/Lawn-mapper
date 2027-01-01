// The People page, for officers: invite links, who is in, the houses' names.

import { html, layout, field, select, button, when } from './html.js';
import { newToken, sha } from './auth.js';

const DAYS = 14;

export async function peoplePage(env, user, houses) {
  const { results: people } = await env.DB.prepare('SELECT id, name, email, house_id, officer FROM users WHERE active = 1 ORDER BY name COLLATE NOCASE').all();
  const { results: links } = await env.DB.prepare(`SELECT i.*, h.name AS house, u.name AS user_name FROM invites i LEFT JOIN houses h ON h.id = i.house_id LEFT JOIN users u ON u.id = i.user_id
    WHERE i.expires > ? AND i.kind != 'first' AND (i.max_uses IS NULL OR i.uses < i.max_uses) ORDER BY i.id DESC`).bind(Date.now()).all();
  return layout({ user, title: 'People', path: '/people', body: html`<h1>People</h1>
<h2>Invite</h2>
<form method="post" action="/people/invite">
${select('House', 'house', houses.map((h) => [h.id, h.name]), user.house_id)}
${select('Link is for', 'for', [['one', 'One person'], ['many', 'Anyone who has it (good for a group chat)'], ['officer', 'One person, as an officer']])}
<p><button>Make link</button></p>
</form>
${links.length > 0 && html`<h2>Links not used up yet</h2>
<table>${links.map((l) => html`<tr><td>${l.kind === 'reset' ? `New password for ${l.user_name}` : `${l.house}, ${l.officer ? 'officer' : l.max_uses ? 'one person' : 'anyone'}`}${!l.max_uses && l.uses ? `, used ${l.uses}x` : ''}</td><td>until ${when(l.expires)}</td><td>${button(`/people/invite/${l.id}/cancel`, 'Cancel')}</td></tr>`)}</table>`}
${houses.map((h) => {
    const here = people.filter((p) => p.house_id === h.id);
    return html`<h2>${h.name} (${here.length})</h2>
${here.length > 0 && html`<table>${here.map((p) => html`<tr><td><a href="/people/${p.id}">${p.name}</a>${p.officer ? ' (officer)' : ''}</td><td>${p.email}</td></tr>`)}</table>`}`;
  })}
<h2>House names</h2>
<form method="post" action="/people/houses">
${houses.map((h) => field(`House ${h.id}`, `house${h.id}`, h.name, 'maxlength="60" required'))}
<p><button>Save</button></p>
</form>` });
}

export function linkPage(user, link, what) {
  return layout({ user, title: 'Link', path: '/people', body: html`<h1>${what}</h1>
<p>Copy this and send it. It won't be shown again. It works for ${DAYS} days.</p>
<p><input id="link" value="${link}" readonly></p>
<p><button type="button" data-copy="link">Copy</button></p>
<p><a href="/people">Back to people</a></p>` });
}

async function makeInvite(env, user, { kind, house = null, officer = 0, userId = null, max = 1 }) {
  const t = newToken();
  await env.DB.prepare('INSERT INTO invites (hash, kind, house_id, officer, user_id, max_uses, expires, created_by, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)')
    .bind(await sha(t), kind, house, officer, userId, max, Date.now() + DAYS * 86400000, user.id, Date.now()).run();
  return t;
}

export async function invite(env, user, houses, form, origin) {
  const house = houses.find((h) => h.id === Number(form.get('house')));
  if (!house) return null;
  const who = form.get('for');
  const t = await makeInvite(env, user, { kind: 'join', house: house.id, officer: who === 'officer' ? 1 : 0, max: who === 'many' ? null : 1 });
  return linkPage(user, `${origin}/join/${t}`, `Invite for ${house.name}${who === 'officer' ? ' (officer)' : ''}`);
}

export const cancelInvite = (env, id) => env.DB.prepare('DELETE FROM invites WHERE id = ?').bind(id).run();

export const getPerson = (env, id) => env.DB.prepare('SELECT id, name, email, house_id, officer FROM users WHERE id = ? AND active = 1').bind(id).first();

export const personPage = (user, houses, p) => layout({ user, title: p.name, path: '/people', body: html`<h1>${p.name}</h1>
<p>${p.email}</p>
<form method="post" action="/people/${p.id}">
${select('House', 'house', houses.map((h) => [h.id, h.name]), p.house_id)}
${p.id !== user.id && select('Role', 'officer', [[0, 'Resident'], [1, 'Officer']], p.officer)}
<p><button>Save</button></p>
</form>
${p.id !== user.id && html`<div class="more">${button(`/people/${p.id}/reset`, 'Make new password link')} ${button(`/people/${p.id}/remove`, 'Remove', `Remove ${p.name}? They will be signed out.`)}</div>`}
<p><a href="/people">Back to people</a></p>` });

export async function savePerson(env, user, houses, p, form) {
  const house = Number(form.get('house'));
  if (!houses.some((h) => h.id === house)) return;
  // Nobody changes their own role, so there is always an officer left.
  const officer = p.id === user.id ? 1 : form.get('officer') === '1' ? 1 : 0;
  await env.DB.prepare('UPDATE users SET house_id = ?, officer = ? WHERE id = ?').bind(house, officer, p.id).run();
  // Their votes only count on what is for the house they are in now.
  await env.DB.prepare('DELETE FROM project_votes WHERE user_id = ? AND project_id IN (SELECT id FROM projects WHERE house_id IS NOT NULL AND house_id != ?)').bind(p.id, house).run();
  await env.DB.prepare('UPDATE project_against SET old = 1 WHERE user_id = ? AND project_id IN (SELECT id FROM projects WHERE house_id IS NOT NULL AND house_id != ?)').bind(p.id, house).run();
}

export async function resetLink(env, user, p, origin) {
  const t = await makeInvite(env, user, { kind: 'reset', userId: p.id });
  return linkPage(user, `${origin}/join/${t}`, `New password for ${p.name}`);
}

export async function removePerson(env, user, p) {
  if (p.id === user.id) return;
  await env.DB.batch([
    env.DB.prepare('UPDATE users SET active = 0, officer = 0 WHERE id = ?').bind(p.id),
    env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(p.id),
    env.DB.prepare('DELETE FROM project_votes WHERE user_id = ?').bind(p.id),
    env.DB.prepare('UPDATE project_against SET old = 1 WHERE user_id = ?').bind(p.id),
    env.DB.prepare("DELETE FROM invites WHERE kind = 'reset' AND user_id = ?").bind(p.id),
    env.DB.prepare('UPDATE chores SET assignee = NULL WHERE assignee = ? AND done IS NULL').bind(p.id),
  ]);
}

export async function saveHouses(env, houses, form) {
  const names = houses.map((h) => [(form.get(`house${h.id}`) || '').trim().slice(0, 60), h.id]).filter(([n]) => n);
  if (names.length) await env.DB.batch(names.map(([n, id]) => env.DB.prepare('UPDATE houses SET name = ? WHERE id = ?').bind(n, id)));
}
