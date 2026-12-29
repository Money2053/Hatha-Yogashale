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
// subscription: shown when the school has set a price and payment is open
import { btn, ask, kr } from '../book/ui.js';
/** The classes this person has booked or teaches, each with a button that goes straight into the room. */
function classes(r) {
  const now = Date.now(), L = (r.classes || []).filter((c) => (c.mine?.code || c.code) && c.start + c.minutes * 60_000 > now).slice(0, 5), clock = (t) => new Date(t).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  $('jl').hidden = !L.length; $('jl').replaceChildren(...L.map((c) => { const soon = c.start - now < 30 * 60_000, on = c.start <= now; return el('li', {}, el('div', {}, el('h3', { textContent: c.title }), el('p', { textContent: `${on ? 'Going on now' : when(c.start)}, until ${clock(c.start + c.minutes * 60_000)}` })), el('a', { className: soon ? 'btn' : 'btn line', href: `/meet/room/?m=${c.mine?.code || c.code}`, textContent: c.code ? 'Start the class' : 'Join the class' })); }));
  $('jt').textContent = !r.user ? 'Log in, and your booked classes show here with a button to join.' : L.length ? '' : 'You have no booked classes right now.'; $('jt').hidden = !$('jt').textContent;
  $('jb').replaceChildren(...(!r.user ? [el('a', { className: 'btn', href: '/account/?next=/meet/', textContent: 'Log in' }), el('a', { className: 'btn line', href: '/book/', textContent: 'See the calendar' })] : [el('a', { className: L.length ? 'btn line' : 'btn', href: '/book/', textContent: L.length ? 'See the calendar' : 'Book a class' })]));
}
async function subs() {
  const r = await api('book'); classes(r.status === 200 ? r : {}); if (r.status !== 200 || !r.user || r.user.teacher) return; const u = r.user; $('howsub').hidden = u.member; const box = $('subs'), row = el('div', { className: 'row' }), text = [], done = async (x, t) => { await load(); await subs(); say(x.status === 200 ? t : x.error, x.status !== 200); };
  if (u.sub) {
    text.push(u.sub.stops ? `Your subscription ends on ${u.subUntil}. No more money is taken.` : `Your subscription is renewed every month until you end it.`);
    if (!u.sub.stops) row.append(btn('End the subscription', () => ask(box, [`End your subscription? You keep it until ${u.subUntil}, and no more money is taken.`], 'Yes, end it', async () => done(await api('book/unsubscribe', 'POST', {}), 'Your subscription is ended. You keep it until the last paid day.'), 'Keep it'), true));
    if (u.sub.withdraw) row.append(btn('Withdraw within 14 days', () => ask(box, ['Withdraw from the subscription? It ends at once, and you get your payment back.'], 'Yes, withdraw', async () => done(await api('book/withdraw', 'POST', {}), 'Your subscription is ended and your payment is on its way back.'), 'Keep it'), true));
  } else if (r.pay.on && r.month && !u.member) {
    $('howsub').textContent = 'You can subscribe above, under Host a meeting.'; text.push(`Subscription: ${kr(r.month)} a month. Meetings you host have no time limit.${r.pay.test ? ' Test mode: no real money is taken.' : ''}`);
    row.append(btn('Subscribe', () => ask(box, [`${kr(r.month)} is taken now and then every month, until you end it here. You can withdraw within 14 days and get your money back.`], `Subscribe and pay ${kr(r.month)} a month`, async () => { const x = await api('book/subscribe', 'POST', {}); if (x.url) { location.href = x.url; return new Promise(() => {}); } await done(x, 'Your subscription is active.'); })));
  }
  box.replaceChildren(...text.map((t) => el('p', { textContent: t, style: 'margin:0 0 12px' })), row); box.hidden = !text.length;
}
const paid = new URLSearchParams(location.search).get('pay'); if (paid) history.replaceState(null, '', location.pathname);
if (paid) { if (paid === 'done') say('One moment. We are checking your payment.'); let r; for (let i = 0; i < 8; i++) { r = await api('book/check', 'POST', { release: paid === 'back' }); if (r.status !== 200 || !r.open) break; await new Promise((f) => setTimeout(f, 1500)); } say(r.status !== 200 ? r.error : paid === 'back' ? 'You left the payment page. Nothing was paid.' : r.member ? 'Thank you. Your subscription is active.' : 'Your payment is still being processed. Please look again in a few minutes.', r.status !== 200); }
load(); subs();
