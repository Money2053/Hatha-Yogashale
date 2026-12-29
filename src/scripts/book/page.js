import { api } from '../sync.js'; import { $, el, say, kr, day, time, zone, key, btn, ask } from './ui.js';
let D = { classes: [], pay: {} }, month = null, pick = '', more = false;
const end = (c) => c.start + c.minutes * 60_000, hrs = () => D.cancelHours;
function ics(c) {
  const z = (t) => new Date(t).toISOString().replace(/[-:]|\.\d+/g, ''), x = (s) => String(s).replace(/([\\;,])/g, '\\$1').replace(/\n/g, '\\n'), url = `${location.origin}/meet/room/?m=${c.mine.code}`;
  const t = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Hatha Yogashale//Booking//EN', 'BEGIN:VEVENT', `UID:class-${c.id}@hathayogashale.com`, `DTSTAMP:${z(Date.now())}`, `DTSTART:${z(c.start)}`, `DTEND:${z(end(c))}`, `SUMMARY:${x(c.title)}`, 'LOCATION:Online', `DESCRIPTION:${x('Join: ' + url)}`, `URL:${url}`, 'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Yoga class', 'TRIGGER:-PT30M', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'];
  const a = el('a', { href: URL.createObjectURL(new Blob([t.join('\r\n')], { type: 'text/calendar' })), download: 'yoga-class.ics' }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
const meta = (c) => `${c.kind === 'private' ? 'Private lesson' : 'Group class'}, ${c.minutes} minutes`;
function mine(c) {
  const b = c.mine, open = b.state === 'booked', li = el('li', {}, el('h4', { textContent: c.title }), el('p', { textContent: `${day(c.start)}, ${time(c.start)}–${time(end(c))}` }), el('p', { className: 'meta', textContent: open ? (b.price ? (b.paid ? `Paid: ${kr(b.price)}` : `To pay: ${kr(b.price)}. ${D.pay.note || ''}`) : 'Free class') : 'Waiting for your payment. Your place is kept for 30 minutes.' }));
  const row = el('div', { className: 'row' });
  if (open) row.append(el('a', { className: 'btn', href: `/meet/room/?m=${b.code}`, textContent: 'Join the class' }), btn('Add to my calendar', () => ics(c), true)); else row.append(btn('Continue to payment', () => book(c)));
  const free = c.start - Date.now() >= hrs() * 3600_000, paid = b.paid && b.price;
  if (c.start > Date.now()) row.append(btn('Cancel', () => ask(li, [`Cancel your place in ${c.title}, ${day(c.start)} at ${time(c.start)}?`, ...(paid ? [free ? `You get ${kr(b.price)} back.` : `The class starts in less than ${hrs()} hours. You do not get your money back.`] : [])], paid && !free ? 'Cancel without refund' : 'Yes, cancel my place', async () => {
    const r = await api('book/cancel', 'POST', { booking: b.id }); await load(); if (r.status !== 200) return say(r.error, true);
    say({ done: 'Your place is cancelled. The money is on its way back to you. This can take 5 to 10 days, depending on your bank.', due: 'Your place is cancelled. The refund could not be sent yet. We keep trying.', hand: 'Your place is cancelled. The school will send your money back.', late: 'Your place is cancelled.', none: 'Your place is cancelled.' }[r.refund]);
  }, 'Keep my place'), true, `Cancel ${c.title}, ${day(c.start)}`)); li.append(row); return li;
}
async function book(c) {
  const r = await api('book', 'POST', { class: c.id }); if (r.status === 200 && r.url) { location.href = r.url; return new Promise(() => {}); }
  await load(); if (r.status !== 200) return say(r.error, true); say(c.price && !D.pay.on ? `You have a place in ${c.title}. ${D.pay.note}` : `You have a place in ${c.title}, ${day(c.start)} at ${time(c.start)}. Your bookings have the link to join.`);
}
function item(c) {
  const full = !c.left && !c.mine, begun = c.start < Date.now(), closed = c.price && !D.pay.on && !D.pay.note;
  const li = el('li', {}, el('h4', { textContent: c.title }), el('p', { textContent: `${pick ? '' : day(c.start) + ', '}${time(c.start)}–${time(end(c))}` }), el('p', { className: 'meta', textContent: `${meta(c)}. ${kr(c.price)}. ${c.mine ? 'You have a place.' : full ? 'Full.' : c.kind === 'private' ? 'Available.' : `${c.left} ${c.left === 1 ? 'place' : 'places'} left.`}` }), c.note && el('p', { textContent: c.note }));
  if (c.mine || full || begun) return li; if (closed) { li.append(el('p', { className: 'meta', textContent: 'Online payment is not open yet, so this class cannot be booked.' })); return li; }
  const go = c.price && D.pay.on ? `Book and pay ${kr(c.price)}` : c.price ? `Book for ${kr(c.price)}` : 'Book my place';
  li.append(el('div', { className: 'row' }, D.user ? btn('Book', () => ask(li, [`${c.title}, ${day(c.start)}, ${time(c.start)}–${time(end(c))} (${zone} time). ${kr(c.price)}.`, c.price ? `${D.pay.on ? `You pay on the next page, run by Stripe. Refund until ${hrs()} hours before the class.` : D.pay.note}` : 'You can cancel at any time before the class.'], go, () => book(c)), false, `Book ${c.title}, ${day(c.start)} at ${time(c.start)}`) : el('a', { className: 'btn', href: '/account/?next=/book/', textContent: 'Log in to book' }))); return li;
}
function draw() {
  const days = new Map(); for (const c of D.classes) (days.get(key(c.start)) || days.set(key(c.start), []).get(key(c.start))).push(c); if (pick && !days.has(pick)) pick = '';
  const now = new Date(), first = new Date(now.getFullYear(), now.getMonth(), 1), last = new Date(Math.max(new Date(now.getFullYear() + 1, now.getMonth(), 1), ...D.classes.map((c) => c.start))); // the calendar always runs a year ahead
   month ||= D.classes[0] ? new Date(new Date(D.classes[0].start).getFullYear(), new Date(D.classes[0].start).getMonth(), 1) : first;
  $('month').textContent = month.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' }); $('prev').disabled = month <= first; $('nextm').disabled = month.getFullYear() * 12 + month.getMonth() >= last.getFullYear() * 12 + last.getMonth();
  const n = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate(), pad = (month.getDay() + 6) % 7;
  $('days').replaceChildren(...Array.from({ length: pad }, () => el('i')), ...Array.from({ length: n }, (_, i) => { const d = new Date(month.getFullYear(), month.getMonth(), i + 1), k = key(d), l = days.get(k), cls = k === key(now) ? 'today' : ''; if (!l) return el('i', { textContent: i + 1, className: cls }); const b = el('button', { type: 'button', textContent: i + 1, className: cls }); b.setAttribute('aria-label', `${day(d)}, ${l.length} ${l.length === 1 ? 'class' : 'classes'}`); b.setAttribute('aria-pressed', String(k === pick)); b.onclick = () => { pick = pick === k ? '' : k; draw(); [...$('days').querySelectorAll('button')].find((x) => x.textContent === String(i + 1))?.focus(); }; return b; }));
  const L = pick ? days.get(pick) : D.classes; $('lt').textContent = pick ? day(L[0].start) : 'Coming classes'; $('all').hidden = !pick; $('cl').hidden = !L.length; const cut = !pick && !more && L.length > 7; $('cl').replaceChildren(...(cut ? L.slice(0, 6) : L).map(item)); $('more').hidden = !cut; $('more').textContent = `Show all ${L.length} classes`;
  $('none').hidden = !!L.length; $('none').textContent = 'No classes are open for booking right now. Please look again soon.';
  const M = D.classes.filter((c) => c.mine); $('mine').hidden = !M.length; $('ml').replaceChildren(...M.map(mine));
}
async function load() {
  const r = await api('book'); if (r.status !== 200) { say(r.error, true); return false; } D = r; if (D.user?.teacher) D.classes = D.classes.filter((c) => end(c) > Date.now());
  $('boss').hidden = !D.user?.teacher; $('test').hidden = !D.pay.test; document.querySelectorAll('[data-h]').forEach((x) => (x.textContent = D.cancelHours)); $('zone').textContent = `Times are shown in your time zone: ${zone}.`; draw(); return true;
}
const move = (n) => { month = new Date(month.getFullYear(), month.getMonth() + n, 1); draw(); };
$('prev').onclick = () => move(-1); $('nextm').onclick = () => move(1); $('more').onclick = () => { more = true; draw(); $('cl').children[6]?.querySelector('button,a')?.focus(); }; $('all').onclick = () => { pick = ''; draw(); $('cl').querySelector('button,a')?.focus(); };
const q = new URLSearchParams(location.search).get('pay'); if (q) history.replaceState(null, '', location.pathname);
if (q === 'back') { await api('book/check', 'POST', { release: true }); if (await load()) say('You left the payment page. Nothing was paid, and your place is free again.'); }
else if (q === 'done') { say('One moment. We are checking your payment.'); let r; for (let i = 0; i < 8; i++) { r = await api('book/check', 'POST', {}); if (r.status !== 200 || !r.open) break; await new Promise((f) => setTimeout(f, 1500)); } if (await load()) say(r.status !== 200 ? r.error : r.open ? 'Your payment is still being processed. Your booking shows here as soon as it is ready.' : 'Thank you. Your payment is received and your place is booked. Your bookings have the link to join.', r.status !== 200); }
else await load();
addEventListener('pageshow', (e) => { if (e.persisted) load(); });
