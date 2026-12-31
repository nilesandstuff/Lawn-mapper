// Page building: escaping, the layout, and how dates and money are written.

const ZONE = 'America/New_York';

class Raw { constructor(s) { this.s = s; } toString() { return this.s; } }

export const esc = (v) => String(v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const put = (v) => {
  if (v === null || v === undefined || v === false) return '';
  if (v === true) return '';
  if (v instanceof Raw) return v.s;
  if (Array.isArray(v)) return v.map(put).join('');
  return esc(v);
};

/** html`<b>${name}</b>`: everything put in is escaped unless it is html itself. */
export const html = (parts, ...values) => new Raw(parts.reduce((out, p, i) => out + p + (i < values.length ? put(values[i]) : ''), ''));

/** What someone typed, with its line breaks and links kept. */
export function text(s) {
  return String(s || '').split(/(https?:\/\/[^\s<>"]+)/).map((bit, i) => {
    if (i % 2 === 0) return html`${bit}`;
    const end = bit.match(/[.,;:!?)]*$/)[0];
    const url = end ? bit.slice(0, -end.length) : bit;
    return html`<a href="${url}" target="_blank" rel="noopener noreferrer">${url}</a>${end}`;
  });
}

/** Today, YYYY-MM-DD, where the houses are. */
export const today = (ms = Date.now()) => new Intl.DateTimeFormat('en-CA', { timeZone: ZONE, year: 'numeric', month: '2-digit', day: '2-digit' }).format(ms);

export const isDay = (s) => /^\d{4}-\d{2}-\d{2}$/.test(s) && !Number.isNaN(Date.parse(s)) && new Date(s).toISOString().slice(0, 10) === s;

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

/** 2026-03-09 -> Mar 9, with the year when it is not this one. */
export function day(s) {
  if (!s) return '';
  const [y, m, d] = s.split('-').map(Number);
  return `${MONTHS[m - 1].slice(0, 3)} ${d}${String(y) === today().slice(0, 4) ? '' : `, ${y}`}`;
}
export const month = (s) => `${MONTHS[Number(s.slice(5, 7)) - 1]} ${s.slice(0, 4)}`;
export const when = (ms) => day(today(ms));

export const money = (cents) => `$${(cents / 100).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')}`;

/** An estimate: no cents when there are none. */
export const about = (cents) => `about ${money(cents).replace(/\.00$/, '')}`;

/** "$1,204.50" -> 120450, or null. */
export function toCents(s) {
  const t = String(s || '').replace(/[$,\s]/g, '');
  return /^\d{1,7}(\.\d{1,2})?$/.test(t) ? Math.round(Number(t) * 100) : null;
}

const NAV = [['/', 'Home'], ['/notices', 'Notices'], ['/purchases', 'Purchases'], ['/chores', 'Chores'], ['/polls', 'Polls'], ['/projects', 'Projects'], ['/problems', 'Problems']];

export function layout({ user, title, path = '', body }) {
  const nav = user?.officer ? [...NAV, ['/people', 'People']] : NAV;
  const here = (href) => (href === '/' ? path === '/' : path.startsWith(href));
  return html`<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>${user ? `${title} - House Maintenance` : title}</title>
<link rel="stylesheet" href="/style.css">
<link rel="icon" href="/icon.png">
<script src="/site.js" defer></script>
</head>
<body>
${user && html`<div id="top">
<div class="wrap"><b>House Maintenance</b> <a id="me" href="/account">${user.name}</a></div>
<div class="wrap" id="nav">${nav.map(([href, label]) => html`<a href="${href}"${here(href) ? html` class="here"` : ''}>${label}</a>`)}</div>
</div>`}
<div class="wrap" id="main">
${body}
</div>
</body>
</html>`;
}

/* ---- form pieces ---- */

export const errorLine = (error) => error && html`<p class="error">${error}</p>`;

export const field = (label, name, value = '', attrs = '') => html`<p><label for="${name}">${label}</label><br>
<input id="${name}" name="${name}" value="${value ?? ''}" ${new Raw(attrs)}></p>`;

export const area = (label, name, value = '', rows = 5) => html`<p><label for="${name}">${label}</label><br>
<textarea id="${name}" name="${name}" rows="${rows}">${value ?? ''}</textarea></p>`;

export const select = (label, name, options, value = '') => html`<p><label for="${name}">${label}</label><br>
<select id="${name}" name="${name}">${options.map(([v, l]) => html`<option value="${v}"${String(v) === String(value ?? '') ? html` selected` : ''}>${l}</option>`)}</select></p>`;

export const check = (label, name, on) => html`<p><label><input type="checkbox" name="${name}" value="1"${on ? html` checked` : ''}> ${label}</label></p>`;

/** A form that is one button. ask: the question put first. */
export const button = (action, label, ask = '') => html`<form method="post" action="${action}" class="inline"${ask ? html` data-ask="${ask}"` : ''}><button>${label}</button></form>`;
