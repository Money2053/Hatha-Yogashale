// The dashboard. Every line is built from the record in this browser. Nothing is estimated.
import { read, clear } from './store.js'; import { standing } from './course.js';
const $ = (i) => document.getElementById(i), D = JSON.parse($('data').textContent), I = new Map(D.items.map(([key, title, url, format, min, topic, rel, quiz]) => [key, { key, title, url, format, min, topic, rel, quiz }])), C = new Map(D.courses.map((c) => [c.key, c]));
const el = (t, p = {}, ...k) => { const e = Object.assign(document.createElement(t), p); e.append(...k.filter((x) => x != null && x !== '')); return e; };
const day = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate());
const when = (t) => { const d = new Date(t), k = Math.round((day(new Date()) - day(d)) / 864e5); return k <= 0 ? 'today' : k === 1 ? 'yesterday' : k < 7 ? `${k} days ago` : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }); };
const row = (i, small, text) => el('li', {}, el('a', { href: i.url, textContent: i.title }), el('small', { textContent: small }), text ? el('p', { textContent: text }) : '');
const by = (o, f = (x) => x) => Object.entries(o).filter(([k]) => I.has(k)).sort((a, b) => f(b[1]) - f(a[1]));
const fill = (id, list, sel = 'ul') => { const g = $('g-' + id); g.hidden = !list.length; g.querySelector(sel).replaceChildren(...list); return list.length; };

function courses(s) {
  return Object.entries(s.enrolled).filter(([k]) => C.has(k)).map(([k, at]) => { const c = C.get(k), st = standing(c, s), all = [...c.items, ...(c.final ? [c.final] : [])]; return { c, st, next: I.get(all.find((x) => !s.done[x])), last: Math.max(at, ...all.map((x) => Math.max(s.done[x] || 0, s.open[x] || 0))) }; }).sort((a, b) => b.last - a.last);
}
function card({ c, st, next, }, s) {
  const mods = el('ol', {}, ...c.mods.map((m, n) => { const d = m.i.filter((k) => s.done[k]).length, ok = d === m.i.length; return el('li', { className: ok ? 'ok' : '', textContent: `${n + 1}. ${m.t}: ${ok ? 'completed' : `${d} of ${m.i.length}`}` }); }), c.final ? el('li', { className: s.done[c.final] ? 'ok' : '', textContent: `Final assessment: ${s.done[c.final] ? 'passed' : 'not passed yet'}` }) : '');
  const bar = el('div', { className: 'bar' }, el('i')); bar.firstChild.style.width = st.pct + '%'; const dm = c.mods.filter((m) => m.i.every((k) => s.done[k])).length;
  return el('li', {}, el('h3', {}, el('a', { href: c.url, textContent: c.title })), el('p', { textContent: `${st.pct}% done, ${st.done} of ${st.total} parts, ${dm} of ${c.mods.length} modules completed` }), bar, mods, el('div', { className: 'row' }, el('p', { textContent: st.ok ? 'Every requirement is met.' : `For the certificate: ${st.need.join(', ').replace(/, (\S)/g, (m) => m.toLowerCase())}.` }), st.ok ? el('a', { className: 'btn', href: `/my-learning/certificate/?course=${c.slug}`, textContent: 'Open certificate' }) : next ? el('a', { className: 'btn line', href: next.url, textContent: `Next: ${next.title}` }) : ''));
}
/** Up to three suggestions, each with the reason taken from the record. */
function recommend(s, cs, not) {
  const out = new Map(), add = (i, why) => { if (i && i.key !== not && !out.has(i.key) && out.size < 3) out.set(i.key, { i, why }); };
  for (const { c, st, next } of cs) if (!st.ok) add(next, `The next part of ${c.title}.`);
  for (const [k, v] of by(s.quiz, (x) => x.at)) if (!s.done[k]) { const l = [...I.values()].find((x) => x.quiz === k); add(l ?? I.get(k), `You had ${v.best} of ${v.of} in “${I.get(k).title}”. ${l ? 'Read this again, then repeat it.' : 'Try it again.'}`); }
  const last = by(s.done).slice(0, 4).map(([k]) => I.get(k));
  for (const l of last) if (l.quiz && !s.quiz[l.quiz]) add(I.get(l.quiz), `Check what you learned in “${l.title}”.`);
  for (const l of last) for (const r of l.rel) if (!s.done[r]) add(I.get(r), `Belongs together with “${l.title}”, which you completed.`);
  for (const [k] of by(s.saved)) if (!s.done[k]) add(I.get(k), 'You saved this for later.');
  // a finished course is followed by one that has not been started
  if (cs.length && cs.every((x) => x.st.ok)) { const c = D.courses.find((x) => !s.enrolled[x.key]); if (c) add({ key: c.key, title: c.title, url: c.url, format: 'Course' }, `You finished ${cs[0].c.title}. This is a course you have not started.`); }
  return [...out.values()];
}
function paint() {
  const s = read(), cs = courses(s); $('n1').textContent = Object.keys(s.done).length; $('n2').textContent = s.sessions.reduce((a, x) => a + x.m, 0); $('n3').textContent = new Set(s.sessions.map((x) => x.d)).size;
  // continue: whatever was touched last, an open lesson or a course
  const open = by(s.open).filter(([k]) => !s.done[k]), a = open[0], b = cs.find((x) => x.next); let next = null;
  if (a && (!b || a[1] >= b.last)) { const i = I.get(a[0]), c = cs.find((x) => [...x.c.items, x.c.final].includes(a[0])); next = { i, top: c ? c.c.title : i.topic, why: `You opened this ${when(a[1])}.`, go: 'Continue learning' }; }
  else if (b) next = { i: b.next, top: b.c.title, why: b.st.done ? `${b.st.done} of ${b.st.total} parts completed.` : 'You are enrolled and ready to begin.', go: b.st.done ? 'Continue learning' : 'Start learning' };
  $('next').hidden = !next; if (next) { $('nc').textContent = next.top; $('nt').textContent = next.i.title; $('nw').textContent = next.why; $('nl').href = next.i.url; $('nl').textContent = next.go; }
  let any = 0; const rec = recommend(s, cs, next?.i.key);
  any += fill('courses', cs.map((x) => card(x, s)));
  fill('rec', rec.map(({ i, why }) => el('li', {}, el('h3', {}, el('a', { href: i.url, textContent: i.title })), el('p', { textContent: why }), el('small', { textContent: i.min ? `${i.format}, ${i.min} min` : i.format }))));
  any += fill('open', open.slice(0, 8).map(([k, t]) => row(I.get(k), `${I.get(k).format}, opened ${when(t)}`)));
  any += fill('saved', by(s.saved).map(([k, t]) => row(I.get(k), `${I.get(k).format}, saved ${when(t)}${s.done[k] ? ', completed' : ''}`)));
  any += fill('quiz', by(s.quiz, (x) => x.at).map(([k, v]) => row(I.get(k), `Best result ${v.best} of ${v.of}, last taken ${when(v.at)}`, s.done[k] ? 'Passed' : 'Not passed yet')));
  const log = [...by(s.done).map(([k, t]) => [I.get(k), t, k.startsWith('quiz:') ? 'Passed' : 'Completed']), ...by(s.quiz, (x) => x.at).filter(([k, v]) => !(s.done[k] >= v.at)).map(([k, v]) => [I.get(k), v.at, 'Assessment taken']), ...Object.entries(s.enrolled).filter(([k]) => C.has(k)).map(([k, t]) => [C.get(k), t, 'Enrolled']), ...Object.entries(s.cert).filter(([k]) => C.has(k)).map(([k, v]) => [C.get(k), v.at, 'Certificate issued'])].sort((x, y) => y[1] - x[1]).slice(0, 6);
  any += fill('recent', log.map(([i, t, w]) => row(i, `${w}, ${when(t)}`)));
  const groups = Map.groupBy ? Map.groupBy(by(s.done).filter(([k]) => !k.startsWith('quiz:')), ([k]) => I.get(k).topic) : by(s.done).filter(([k]) => !k.startsWith('quiz:')).reduce((m, x) => m.set(I.get(x[0]).topic, [...(m.get(I.get(x[0]).topic) ?? []), x]), new Map());
  any += fill('done', [...groups].map(([t, l], n) => el('details', { open: n === 0 }, el('summary', { textContent: `${t} (${l.length})` }), el('ul', { className: 'res' }, ...l.map(([k, at]) => row(I.get(k), `Completed, ${when(at)}`))))), '.dl');
  $('empty').hidden = any > 0; $('wipe').hidden = !any; const secs = [...document.querySelectorAll('.me section:not([hidden])')]; $('toc').hidden = secs.length < 3; $('toc').replaceChildren(...secs.map((g) => el('a', { href: '#' + g.id, textContent: g.querySelector('h2').textContent })));
}
const ask = (on) => { $('sure').hidden = !on; $('del').hidden = on; }; $('del').onclick = () => ask(true); $('no').onclick = () => ask(false); $('yes').onclick = () => { clear(); ask(false); paint(); }; paint(); addEventListener('pageshow', (e) => e.persisted && paint());
document.addEventListener('hys:loaded', paint);
let acc = null; try { acc = localStorage.getItem('hys-account'); } catch {}
if (acc) { document.querySelector('.ph .lead')?.replaceChildren('Your own record, saved in your account. Everything here comes from what you have really done.'); $('sure').firstChild.textContent = 'Delete everything on this device and in your account, certificates included?'; }
