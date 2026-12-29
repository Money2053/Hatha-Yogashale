import { api } from '../sync.js';
const $ = (i) => document.getElementById(i), el = (t, p, ...k) => { const e = Object.assign(document.createElement(t), p); e.append(...k); return e; };
const say = (t, bad) => { const m = $('say'); m.textContent = t; m.classList.toggle('bad', !!bad); m.hidden = !t; if (t) { m.scrollIntoView({ block: 'center' }); m.focus({ preventScroll: true }); } };
const link = (c) => `${location.origin}/meet/room/?m=${c}`, go = (c) => (location.href = `/meet/room/?m=${c}`);
$('join').onsubmit = (e) => { e.preventDefault(); const v = e.target.code.value.toLowerCase(), m = v.match(/[a-z]{3}-?[a-z]{4}-?[a-z]{3}(?![a-z-])/g)?.pop(); if (!m) { say('Please enter the code from your invitation. It looks like abc-defg-hij.', true); return e.target.code.focus(); } const c = m.replace(/-/g, ''); go(`${c.slice(0, 3)}-${c.slice(3, 7)}-${c.slice(7)}`); };
const when = (d) => new Date(d).toLocaleString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
const copy = async (b, m) => { const zone = Intl.DateTimeFormat().resolvedOptions().timeZone, t = [m.title, m.at && `${when(m.at)} (${zone.replace('_', ' ')})`, `Join: ${link(m.code)}`, `Code: ${m.code}`].filter(Boolean).join('\n'); try { await navigator.clipboard.writeText(t); b.textContent = 'Copied'; setTimeout(() => (b.textContent = 'Copy invitation'), 2000); } catch { prompt('Copy this invitation', t); } };
async function load() {
  const r = await api('meet'); if (r.status !== 200) return say(r.error, true); $('host').hidden = !r.user; $('out').hidden = !!r.user; $('mine').hidden = !r.meetings.length; document.querySelectorAll('[data-max]').forEach((x) => (x.textContent = r.maxPeople));
  if (r.user) $('tier').textContent = r.user.member ? 'You have a subscription. Your meetings have no time limit.' : 'With your free account a meeting can last one hour.';
  $('list').replaceChildren(...r.meetings.map((m) => {
    const c = el('button', { type: 'button', className: 'btn line', textContent: 'Copy invitation' }); c.onclick = () => copy(c, m);
    const d = el('button', { type: 'button', className: 'btn line', textContent: 'Delete' }); d.setAttribute('aria-label', `Delete ${m.title}`); d.onclick = async () => { if (!d.sure) { d.sure = true; d.textContent = 'Delete it?'; setTimeout(() => { d.sure = false; d.textContent = 'Delete'; }, 4000); return; } const x = await api('meet', 'DELETE', { code: m.code }); if (x.status !== 200) say(x.error, true); load(); };
    return el('li', {}, el('div', {}, el('h3', { textContent: m.title }), el('p', { textContent: `${m.at ? when(m.at) : 'Open at any time'}. Code ${m.code}` })), el('div', { className: 'row' }, el('a', { className: 'btn', href: `/meet/room/?m=${m.code}`, textContent: 'Start' }), c, d));
  }));
}
const make = async (b, body) => { b.disabled = true; const r = await api('meet', 'POST', body); b.disabled = false; if (r.status !== 200) { say(r.error, true); if (r.login) load(); return null; } return r.code; };
$('now').onclick = async (e) => { const c = await make(e.currentTarget, {}); if (c) go(c); };
$('later').onclick = () => { const p = $('plan'); p.hidden = !p.hidden; $('later').setAttribute('aria-expanded', String(!p.hidden)); if (!p.hidden) p.elements.title.focus(); };
$('plan').onsubmit = async (e) => { e.preventDefault(); const f = e.target, t = f.elements.title.value.trim(), a = f.elements.at.value; if (!t) { say('Please give the meeting a name.', true); return f.elements.title.focus(); } if (!a) { say('Please choose a date and time.', true); return f.elements.at.focus(); } const c = await make(f.querySelector('button'), { title: t, at: new Date(a).toISOString() }); if (c) { f.reset(); $('later').click(); await load(); say('The meeting is saved. Copy the invitation and send it to your students.'); } };
load();
