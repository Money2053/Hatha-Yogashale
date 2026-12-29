// The admin page: people, content, video calls. The server checks every request again (worker/control.js).
import { api } from './sync.js'; import { $, el, say, btn, ask } from './book/ui.js';
const L = [['open', 'Everyone'], ['approved', 'Approved students'], ['subscriber', 'Subscribers'], ['chosen', 'Only people I choose'], ['hidden', 'Nobody (hidden)']], NAME = Object.fromEntries(L);
const plain = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); let D, M, by;
const post = async (p, b, ok) => { const r = await api('manage/' + p, 'POST', b); if (r.status !== 200) { say(r.error, true); return false; } await load(); if (ok) say(ok); return true; };
const date = (s) => (s ? new Date(s).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : ''), title = (k) => (k.startsWith('g:') ? `All of ${M.groups.find((g) => 'g:' + g.g === k)?.t ?? k}` : k === 'tool:yogi' ? 'Yogi, the AI assistant' : k === 'tool:host' ? 'Starting own meetings' : by.get(k)?.t ?? k);
function picker(label, value, run, first) { // a choice that is saved at once
  const s = el('select', {}, ...(first ? [el('option', { value: '', textContent: first })] : []), ...L.map(([v, t]) => el('option', { value: v, textContent: t }))); s.value = value; s.setAttribute('aria-label', label);
  s.onchange = async () => { s.disabled = true; const v = s.value; if (!(await run(v))) s.value = value; else value = v; s.disabled = false; s.focus(); }; return s;
}
const rule = async (key, level) => { const r = await api('manage/rule', 'POST', { key, level }); if (r.status !== 200) { say(r.error, true); return false; } if (level) D.rules[key] = level; else delete D.rules[key]; say(''); return true; };

// ---------- people ----------
const opened = new Set();
function person(u) {
  const wait = u.status === 'pending', S = { pending: 'Waiting', approved: 'Approved', blocked: 'Blocked', admin: 'Admin' }[u.status], subs = u.sub === 'always' ? 'Subscription without an end' : u.member && u.status !== 'admin' ? `Subscription until ${date(u.sub)}` : '';
  const li = el('li', {}, el('h4', {}, u.name, el('span', { className: 'st ' + u.status, textContent: S })), el('p', { textContent: u.email + (D.mail ? (u.verified ? ', confirmed' : ', not confirmed') : '') }), el('p', { className: 'meta', textContent: `Signed up ${date(u.created)}. ${u.about}.${subs ? ` ${subs}.` : ''}` })); if (u.status === 'admin') return li;
  const set = (status, ok) => post('person', { id: u.id, status }, ok), row = el('div', { className: 'row' }), who = `: ${u.name}`; li.append(row);
  if (u.status !== 'approved') row.append(btn(wait ? 'Approve' : 'Unblock and approve', () => set('approved', `${u.name} is approved.`), false, 'Approve' + who));
  if (u.status !== 'blocked') row.append(btn(wait ? 'Refuse' : 'Block', () => ask(li, [`Block ${u.name}?`, `They are logged out and cannot log in again. You can undo this later.${u.paid ? ' Their paid subscription goes on. End it in Stripe.' : ''}`], 'Yes, block', () => set('blocked', `${u.name} is blocked.`)), true, 'Block' + who));
  if (u.status === 'approved') row.append(btn('Take back approval', () => set('pending', `${u.name} is waiting for approval again.`), true, 'Take back approval' + who));
  if (u.status === 'blocked') return li;
  const d = el('details', { open: opened.has(u.id) }, el('summary', { textContent: `Subscription and personal access${u.grants.length ? ` (${u.grants.length})` : ''}` })); d.ontoggle = () => (d.open ? opened.add(u.id) : opened.delete(u.id));
  const sel = (label, ...o) => { const s = el('select', {}, ...o); return [s, el('label', { className: 'f' }, label, s)]; }, opt = (v, t) => el('option', { value: v, textContent: t });
  const [ss, sl] = sel('Subscription', opt('', 'No change'), opt('1', 'Add 1 month'), opt('3', 'Add 3 months'), opt('12', 'Add 12 months'), opt('always', 'Without an end'), ...(u.sub && !u.paid ? [opt('stop', 'End it now')] : []));
  ss.onchange = () => ss.value && post('person', { id: u.id, sub: ss.value }, `The subscription of ${u.name} is changed.`);
  const [gs, gl] = sel('Give access to', opt('', 'Choose a group or a page'), ...M.groups.map((g) => { const o = el('optgroup', { label: g.t }, opt('g:' + g.g, `All of ${g.t}`), ...M.items.filter((i) => i.g === g.g).map((i) => opt(i.k, i.t))); return o; }), el('optgroup', { label: 'Tools' }, opt('tool:yogi', title('tool:yogi')), opt('tool:host', title('tool:host'))));
  gs.onchange = () => gs.value && post('person', { id: u.id, key: gs.value, on: true }, `${u.name} can now open: ${title(gs.value)}.`);
  d.append(el('div', { className: 'gv' }, sl, gl, u.grants.length > 0 && el('ul', { className: 'ppl' }, ...u.grants.map((k) => el('li', {}, el('span', { textContent: title(k) }), btn('Remove', () => post('person', { id: u.id, key: k, on: false }, 'The access is removed.'), true, `Remove ${title(k)}${who}`)))))); li.append(d); d.classList.add('gv'); return li;
}
function people() {
  const q = plain($('pq').value.trim()), f = $('pf').value, n = D.people.filter((u) => u.status === 'pending').length, A = D.people.filter((u) => plain(u.name + ' ' + u.email).includes(q) && (!f || (f === 'sub' ? u.member && u.status !== 'admin' : u.status === f))).sort((a, b) => (b.status === 'pending') - (a.status === 'pending'));
  $('np').textContent = n || ''; $('np').setAttribute('aria-label', n ? `${n} waiting` : ''); $('pn').textContent = A.length ? `${A.length} ${A.length === 1 ? 'person' : 'people'}` : 'Nobody here.'; $('pl').replaceChildren(...A.slice(0, 200).map(person));
}

// ---------- content ----------
function content() {
  const q = plain($('cq').value.trim()), open = new Set([...$('cg').querySelectorAll('details[open]')].map((d) => d.dataset.g)), out = []; let sec;
  for (const g of M.groups) {
    const all = M.items.filter((i) => i.g === g.g), hit = q ? all.filter((i) => plain(i.t).includes(q)) : all; if (q && !hit.length) continue; if (g.s !== sec) out.push(el('h3', { className: 'sec', textContent: (sec = g.s) }));
    const body = el('div'), sum = el('summary'), own = () => all.filter((i) => D.rules[i.k]).length, lab = () => (sum.textContent = `${hit.length} ${hit.length === 1 ? 'page' : 'pages'}${own() ? `, ${own()} with their own choice` : ''}`);
    const fill = () => body.replaceChildren(...hit.map((i) => { const r = el('div', { className: 'it' + (D.rules[i.k] ? ' own' : '') }, el('a', { href: i.u, textContent: i.t }), picker(i.t, D.rules[i.k] || '', async (v) => { const ok = await rule(i.k, v); r.classList.toggle('own', !!D.rules[i.k]); lab(); return ok; }, `Like the group: ${NAME[D.rules['g:' + g.g] || 'open']}`)); return r; }));
    const d = el('details', {}, sum, body); d.dataset.g = g.g; lab(); d.ontoggle = () => d.open && !body.firstChild && fill(); if (q || open.has(g.g)) { fill(); d.open = true; }
    out.push(el('div', { className: 'grp' }, el('div', { className: 'gh' }, el('b', { textContent: g.t }), picker(g.t, D.rules['g:' + g.g] || 'open', async (v) => { const ok = await rule('g:' + g.g, v); if (body.firstChild) fill(); return ok; })), d));
  }
  if (!q) out.push(el('h3', { className: 'sec', textContent: 'Tools' }), el('div', { className: 'grp' }, el('div', { className: 'gh' }, el('b', { textContent: title('tool:yogi') }), picker(title('tool:yogi'), D.rules['tool:yogi'] || 'open', (v) => rule('tool:yogi', v)))));
  $('cg').replaceChildren(...(out.length ? out : [el('p', { textContent: 'No page with this name.' })]));
}

// ---------- calls and the lock ----------
function calls() {
  $('guests').checked = D.guests; const s = picker('Who may start own meetings', D.rules['tool:host'] || 'open', (v) => rule('tool:host', v)); s.options[0].textContent = 'Everyone with an account'; $('host').replaceChildren(el('div', { className: 'gh' }, el('b', { textContent: 'Who may start own meetings' }), s));
  $('lt').textContent = 'Your choices are in force. If you switch the lock off, everything is open to everyone again. Your choices are kept.'; $('lb').replaceChildren(btn('Switch the lock off', () => { const li = $('lb').parentElement; ask(li, ['Open every page to everyone?', 'Anyone with an account can then also join video calls. Blocked people stay blocked.'], 'Yes, open everything', () => post('settings', { on: false }), 'Keep the lock'); }, true));
}
$('guests').onchange = async (e) => { if (!(await post('settings', { guests: e.target.checked }))) e.target.checked = !e.target.checked; };
function start() {
  const saved = Object.keys(D.rules).length > 0, B = [...(saved ? [['', 'Use my earlier choices', 'The lock works again as you left it.', { on: true }]] : []), ['', 'Practice for approved students', 'Āsana, breathing, meditation, Yoga Nidrā and the other practices need your approval. The classical texts, lessons and courses stay open to everyone.', { start: 'practice' }], ['', 'Everything for approved students', 'Visitors see the home page and the lists. Each page opens only for people you have approved.', { start: 'all' }], ['', 'Keep all open, and choose page by page', 'Nothing is closed yet. Video calls need your approval from now on.', { start: 'none' }]];
  $('so').replaceChildren(...B.map(([, h, t, b]) => el('div', {}, el('h3', { textContent: h }), el('p', { textContent: t }), btn('Choose this', () => post('settings', b, 'The lock is on. Now approve your students under People.'), false, h))));
}
const T = ['people', 'content', 'calls'], tab = (n, focus) => { for (const t of T) { const on = t === n; $('t-' + t).setAttribute('aria-selected', on); $('t-' + t).tabIndex = on ? 0 : -1; $('p-' + t).hidden = !on; } if (focus) $('t-' + n).focus(); history.replaceState(null, '', '#' + n); };
T.forEach((t, i) => { $('t-' + t).onclick = () => tab(t); $('t-' + t).onkeydown = (e) => { const s = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (s) tab(T[(i + s + 3) % 3], true); }; });
$('pq').oninput = $('pf').onchange = people; $('cq').oninput = content;
async function load() { const r = await api('manage'); if (r.status !== 200) return say(r.error, true); D = r; $('start').hidden = D.on; $('in').hidden = false; $('t-content').hidden = $('t-calls').hidden = !D.on; if (!D.on) { start(); tab('people'); } people(); if (D.on) { content(); calls(); } }
const m = await fetch('/manage/items.json').then((r) => (r.ok ? r.json() : null)).catch(() => null);
if (!m) say('The list of pages could not be loaded. Please load the page again.', true); else { M = m; by = new Map(M.items.map((i) => [i.k, i])); const h = location.hash.slice(1); await load(); if (D) tab(D.on && T.includes(h) ? h : 'people'); }
