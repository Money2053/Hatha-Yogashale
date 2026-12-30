// Who may see what. The rules belong to the AccountStore; the gate below stands in front of every page and recording.
//
// The admin is the account whose email is in the Cloudflare variable ADMIN_EMAIL (several: separated by commas).
// Nothing is locked until the admin switches the control on, on the page /manage/.
//   levels: open        everyone
//           approved    students whom the admin has approved
//           subscriber  approved students with a subscription
//           chosen      only people to whom the admin has given it; others do not see it
//           hidden      only the admin
//   A rule for one page ("practice:tadasana") wins over the rule for its group ("g:asana").
//   GET  /api/manage            people, rules, settings
//   POST /api/manage/person     {id, status | sub | grant, key, on}
//   POST /api/manage/rule       {key, level}
//   POST /api/manage/settings   {start | on | guests}
export const LEVELS = ['open', 'approved', 'subscriber', 'chosen', 'hidden'];
const json = (b, status = 200) => Response.json(b, { status, headers: { 'cache-control': 'no-store' } }), no = (error, status = 400) => json({ error }, status);
const PRACTICE = ['asana', 'surya-namaskara', 'hatha-pradipika', 'ashtanga', 'pranayama', 'meditation', 'yoga-nidra', 'mudra', 'bandha', 'sequences'];
const KEY = /^(g:)?[a-z][a-z0-9:-]{1,120}$/;

export const control = {
  controlSetup() {
    const has = this.sql.exec('PRAGMA table_info(users)').toArray().map((c) => c.name); if (!has.includes('status')) this.sql.exec("ALTER TABLE users ADD COLUMN status TEXT DEFAULT 'pending'");
    this.sql.exec('CREATE TABLE IF NOT EXISTS rules (k TEXT PRIMARY KEY, level TEXT NOT NULL)'); this.sql.exec('CREATE TABLE IF NOT EXISTS grants (uid INTEGER, k TEXT, PRIMARY KEY (uid, k))');
    // a section that is added later follows the choice the admin has made for āsana
    if (this.controlOn() && this.conf('surya', '0') !== '1') { const r = this.sql.exec("SELECT level FROM rules WHERE k = 'g:asana'").toArray()[0]; if (r) this.sql.exec("INSERT OR IGNORE INTO rules (k, level) VALUES ('g:surya-namaskara', ?)", r.level); this.setConf('surya', '1'); }
    if (this.controlOn() && this.conf('hathap', '0') !== '1') { const r = this.sql.exec("SELECT level FROM rules WHERE k = 'g:asana'").toArray()[0]; if (r) this.sql.exec("INSERT OR IGNORE INTO rules (k, level) VALUES ('g:hatha-pradipika', ?)", r.level); this.setConf('hathap', '1'); }
  },
  adminMail(e) { return String(this.env.ADMIN_EMAIL || '').toLowerCase().split(',').map((x) => x.trim()).filter(Boolean).includes(e); },
  /** The account with the admin's email address gets the admin's rights. Where the site can send email, the address must be
   *  confirmed first; where it cannot, nobody can sign up with that address (see signup), so only an older account can match. */
  lift(u) {
    if (!u || u.teacher) return u;
    if (this.adminMail(u.email) && (u.verified || !this.mailOn)) { this.sql.exec("UPDATE users SET teacher = 1, status = 'approved' WHERE id = ?", u.id); return this.byId(u.id); } return u;
  },
  controlOn() { return this.conf('control', '0') === '1'; },
  approved(u) { return !!u && (!!u.teacher || u.status === 'approved'); },
  accessState() { return { on: this.controlOn(), guests: this.conf('guests', '0') === '1', rules: Object.fromEntries(this.sql.exec('SELECT k, level FROM rules').toArray().map((r) => [r.k, r.level])) }; },
  async viewer(cookie) { const u = await this.fresh(await this.byCookie(cookie)); return u ? { id: u.id, admin: !!u.teacher, ok: this.approved(u), blocked: u.status === 'blocked', sub: this.member(u), grants: this.sql.exec('SELECT k FROM grants WHERE uid = ?', u.id).toArray().map((r) => r.k) } : null; },
  /** Whether this account may use a tool such as hosting meetings. */
  mayUse(u, key) { if (!this.controlOn()) return true; const s = this.accessState(); return allowed(s, u && { admin: !!u.teacher, ok: this.approved(u), blocked: u.status === 'blocked', sub: this.member(u), grants: this.sql.exec('SELECT k FROM grants WHERE uid = ?', u.id).toArray().map((r) => r.k) }, { k: key, g: 'tools' }); },
  setSub(u, n) {
    const from = u.sub_until && u.sub_until !== 'always' && this.member(u) ? new Date(u.sub_until + 'T12:00:00Z') : new Date(), day = from.getUTCDate(); let v = null;
    if (['1', '3', '12'].includes(n)) { from.setUTCDate(1); from.setUTCMonth(from.getUTCMonth() + +n); from.setUTCDate(Math.min(day, new Date(Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + 1, 0)).getUTCDate())); v = from.toISOString().slice(0, 10); } else if (n === 'always') v = 'always'; else if (n !== 'stop') return false;
    this.sql.exec('UPDATE users SET sub_until = ? WHERE id = ?', v, u.id); return true;
  },
  async manage(request, p, b) {
    const u = await this.user(request); if (!u) return json({ error: 'Please log in first.', login: true }, 401); if (!u.teacher) return no('Only the admin can open this.', 403);
    if (request.method === 'GET') {
      const g = {}; for (const r of this.sql.exec('SELECT uid, k FROM grants').toArray()) (g[r.uid] ||= []).push(r.k);
      return json({ ...this.accessState(), mail: this.mailOn, me: u.id, people: this.sql.exec('SELECT id, first, last, email, verified, status, teacher, sub_until, subscription, created, last_login, age, background, practising, styles FROM users ORDER BY created DESC').toArray().map((r) => ({ id: r.id, name: `${r.first} ${r.last}`, email: r.email, verified: !!r.verified, status: r.teacher ? 'admin' : r.status || 'pending', sub: r.sub_until || '', paid: !!r.subscription, member: this.member(r), created: r.created, last: r.last_login, about: [r.age, r.background, `Practising: ${r.practising}`, JSON.parse(r.styles || '[]').join(', ')].filter(Boolean).join('. '), grants: g[r.id] || [] })) });
    }
    this.setConf('origin', new URL(request.url).origin);
    if (p === '/api/manage/person') {
      const x = this.byId(+b.id); if (!x) return no('This account no longer exists.', 404);
      if (b.status) {
        if (x.teacher) return no('The admin account cannot be changed here.', 409); if (!['approved', 'pending', 'blocked'].includes(b.status)) return no('Unknown choice.'); const was = x.status; this.sql.exec('UPDATE users SET status = ? WHERE id = ?', b.status, x.id); if (b.status === 'blocked') this.endSessions(x.id);
        if (b.status === 'approved' && was !== 'approved' && this.mailOn) this.ctx.waitUntil(this.mail(x.email, 'Your account is approved', [`Namaste ${x.first},`, 'Hatha Yogashale has approved your account. You can now open the lessons for students, book classes and join them.'], ['Open the school', this.conf('origin') + '/']).catch((e) => console.log('approve mail', e.message)));
      } else if (b.sub) { if (!this.setSub(x, String(b.sub))) return no('Unknown choice.'); if (b.sub !== 'stop' && !x.teacher && x.status === 'pending') this.sql.exec("UPDATE users SET status = 'approved' WHERE id = ?", x.id); }
      else if (b.key) { if (!KEY.test(b.key)) return no('Unknown page.'); if (b.on) { this.sql.exec('INSERT OR IGNORE INTO grants (uid, k) VALUES (?, ?)', x.id, b.key); if (x.status === 'pending') this.sql.exec("UPDATE users SET status = 'approved' WHERE id = ?", x.id); } else this.sql.exec('DELETE FROM grants WHERE uid = ? AND k = ?', x.id, b.key); }
      return json({ ok: true });
    }
    if (p === '/api/manage/rule') { if (!KEY.test(String(b.key))) return no('Unknown page.'); if (!b.level) this.sql.exec('DELETE FROM rules WHERE k = ?', b.key); else if (LEVELS.includes(b.level)) this.sql.exec('INSERT INTO rules (k, level) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET level = excluded.level', b.key, b.level); else return no('Unknown choice.'); return json({ ok: true }); }
    if (p === '/api/manage/settings') {
      const put = (k, l) => this.sql.exec('INSERT INTO rules (k, level) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET level = excluded.level', k, l);
      if (b.start) {
        if (!['practice', 'all', 'none'].includes(b.start)) return no('Unknown choice.'); if (b.start !== 'none') for (const g of PRACTICE) put('g:' + g, 'approved');
        if (b.start === 'all') for (const g of ['k-foundations', 'k-yoga-sutras', 'k-hatha-pradipika', 'k-bhagavad-gita', 'k-other-texts', 'k-anatomy', 'k-lifestyle', 'k-sanskrit', 'courses', 'quizzes'].concat(Array.isArray(b.groups) ? b.groups.filter((x) => /^k-[a-z-]{2,40}$/.test(x)) : [])) put('g:' + g, 'approved');
        put('tool:host', 'approved'); this.setConf('control', '1');
      }
      if (typeof b.on === 'boolean') this.setConf('control', b.on ? '1' : '0'); if (typeof b.guests === 'boolean') this.setConf('guests', b.guests ? '1' : '0'); return json({ ok: true });
    }
    return no('Not found.', 404);
  },
};

/** The rule in one place: may this viewer open this item? `s` is accessState(), `v` a viewer or null, `i` {k, g}. */
export const levelOf = (s, i) => s.rules[i.k] || s.rules['g:' + i.g] || 'open';
export function allowed(s, v, i) {
  if (!s.on || v?.admin) return true; const l = levelOf(s, i); if (v?.blocked) return false; if (l === 'open') return true; if (l === 'hidden' || !v?.ok) return false;
  if (v.grants.includes(i.k) || v.grants.includes('g:' + i.g)) return true; return l === 'approved' || (l === 'subscriber' && v.sub);
}
/** Items that others should not even see in lists. */
const unseen = (s, v, i) => !allowed(s, v, i) && ['chosen', 'hidden'].includes(levelOf(s, i));

let items, state = { at: 0 };
export async function map(env) { return (items ||= (async () => { const r = await env.ASSETS.fetch('https://assets.local/manage/items.json'); if (!r.ok) throw new Error('items ' + r.status); const j = await r.json(); return { ...j, url: new Map(j.items.map((i) => [i.u, i])), key: new Map(j.items.map((i) => [i.k, i])) }; })().catch((e) => { items = null; throw e; })); }
export async function rules(db, now = false) { if (!now && Date.now() - state.at < 5000) return state.v; const v = await db.accessState(); state = { at: Date.now(), v }; return v; }
export const plainPath = (p) => { try { p = decodeURIComponent(p); } catch {} p = p.replace(/\/{2,}/g, '/').replace(/\/index(\.html)?$/, '/').replace(/\.html$/, ''); return /\.[a-z0-9]{2,5}$/i.test(p) || p.endsWith('/') ? p : p + '/'; };

/** Stands in front of the files. `send` delivers the file itself. */
export async function gate(request, env, db, send, door = false) {
  const url = new URL(request.url), p = plainPath(url.pathname), cookie = request.headers.get('Cookie') || '';
  if (p === '/yogi/knowledge.json') return new Response('Not found', { status: 404 });
  let s, v = null; try { s = await rules(db); } catch (e) {
    console.log('rules', e.message); if (door && !p.startsWith('/manage/')) return send(bare(request)); // the front door has already decided: an āsana page, or somebody with the password
    return new Response('Please try again in a moment.', { status: 503, headers: { 'retry-after': '5' } }); // never open by mistake
  }
  const mine = p.startsWith('/manage/'); if (!s.on && !mine) return send(request);
  const M = await map(env); if (/hys_session=/.test(cookie)) { try { v = await db.viewer(cookie); } catch (e) { console.log('viewer', e.message); if (door && !mine) return send(bare(request)); } }
  const refuse = async (why, item) => {
    const r = await env.ASSETS.fetch(new Request(new URL('/locked/', url), { headers: { accept: 'text/html' } })), h = new Headers({ 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' }); for (const k of ['content-security-policy', 'x-frame-options', 'referrer-policy', 'permissions-policy', 'x-content-type-options']) if (r.headers.get(k)) h.set(k, r.headers.get(k));
    return new HTMLRewriter().on('#lock', { element(e) { e.setAttribute('data-why', why); } }).on('[data-title]', { element(e) { if (item) e.setInnerContent(item.t); } }).on('a[data-next]', { element(e) { e.setAttribute('href', `/account/?next=${/^\/[a-z][\w/-]*$/.test(p) ? p : '/'}`); } }).transform(new Response(r.body, { status: 403, headers: h }));
  };
  if (mine) return v?.admin ? send(bare(request)) : refuse(v ? 'none' : 'login');
  const snd = /^\/nidra(?:-sound)?\/(yoga-nidra-\d+)/.exec(p), i = p.startsWith('/surya/') ? M.key.get('practice:surya-namaskara') : snd ? M.key.get('practice:' + snd[1]) : M.url.get(p);
  if (i && !allowed(s, v, i)) { const l = levelOf(s, i), why = v?.blocked || l === 'hidden' ? 'none' : !v ? (l === 'chosen' ? 'none' : 'login') : !v.ok ? 'pending' : l === 'subscriber' ? 'subscriber' : 'none'; return snd || p.startsWith('/surya/') ? new Response('Not allowed', { status: 403, headers: { 'cache-control': 'no-store' } }) : refuse(why, l === 'chosen' || l === 'hidden' ? null : i); }
  if (snd || p.startsWith('/surya/')) { const r = await send(request), h = new Headers(r.headers); h.set('cache-control', 'private, no-store'); return new Response(r.body, { status: r.status, headers: h }); }
  if (p === '/verses.json') { // the search in the complete texts: only the chapters this viewer may open
    const j = await (await send(bare(request))).json(), of = (t) => M.groups.find((g) => g.t === t.topic)?.g, may = (t, n) => { const g = of(t); return !!g && allowed(s, v, { k: `text:${g.slice(2)}-${n}`, g }); };
    return Response.json(j.map((t) => ({ ...t, rows: t.rows.filter((r) => may(t, r[0].split('.')[0])) })).filter((t) => t.rows.length), { headers: { 'cache-control': 'no-store' } });
  }
  if (p === '/sitemap.xml' || p === '/rss.xml') { const r = await send(bare(request)), x = await r.text(); return new Response(x.replace(/<(url|item)>.*?<\/\1>/gs, (e) => { const l = /<(?:loc|link)>https?:\/\/[^/]+([^<]*)</.exec(e), i = l && M.url.get(plainPath(l[1])); return i && !allowed(s, v, i) ? '' : e; }), { headers: { 'content-type': 'application/xml', 'cache-control': 'no-store' } }); }
  const r = await send(bare(request)); if (!(r.headers.get('content-type') || '').includes('text/html')) return r;
  // lists: a lock on what is closed, nothing at all where the admin wants it unseen
  const at = (href) => { if (!href || !/^\/(?!\/)/.test(href)) return null; return M.url.get(plainPath(href.split(/[?#]/)[0])); }, h = new Headers(r.headers); h.set('cache-control', 'private, no-cache'); h.delete('etag');
  const mark = (e, i) => { const l = levelOf(s, i); if (unseen(s, v, i)) { e.replace('<i data-gone></i>', { html: true }); return false; } if (!allowed(s, v, i)) e.setAttribute('data-lock', l === 'subscriber' ? 'sub' : 'ok'); return true; };
  return new HTMLRewriter().on('p a[href]', { element(e) { const i = at(e.getAttribute('href')); if (i && unseen(s, v, i)) e.removeAttribute('href'); } }).on('a[href]', { element(e) { const i = at(e.getAttribute('href')); if (i) mark(e, i); } }).on('#res li[data-k]', { element(e) { const i = M.key.get(e.getAttribute('data-k')); if (!i) return; if (mark(e, i) && !allowed(s, v, i)) e.setAttribute('data-t', `${i.t} ${i.k.split(':')[1].replace(/-/g, ' ')}`.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()); } }).transform(new Response(r.body, { status: r.status, headers: h }));
}
const bare = (q) => { const h = new Headers(q.headers); h.delete('if-none-match'); h.delete('if-modified-since'); return new Request(q, { headers: h }); };
