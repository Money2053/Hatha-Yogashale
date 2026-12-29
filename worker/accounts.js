// Student accounts: sign-up, log-in, recovery, profile, learning record, data export and deletion (GDPR).
// Adapted from the RiG Investors member accounts.
//
// Storage: one SQLite-backed Durable Object kept in the EU (AccountStore). Nothing has to be created by hand.
// Accounts work without email. Each new account gets a recovery code for a forgotten password.
// When these secrets are set in Cloudflare (Workers & Pages > hatha-yogashale > Settings > Variables and Secrets),
// the site also sends confirmation and password-reset emails:
//   BREVO_API_KEY   API key from Brevo (free plan)
//   MAIL_FROM       sender, for example  Hatha Yogashale <no-reply@hathayogashale.com>  (domain confirmed in Brevo)
//   MAIL_REPLY_TO   optional, where replies go
//   ADMIN_KEY       a long password of your own; opens the student list at /api/accounts
//
// Passwords are stored only as PBKDF2-SHA256 hashes with a random salt. Sessions, links and recovery codes are random and
// only their SHA-256 is stored. The session cookie is HttpOnly, Secure and SameSite=Lax.
import { DurableObject } from 'cloudflare:workers';
import { OPTIONS, TERMS_VERSION } from './options.js';
import { booking } from './book.js';
import { control } from './control.js';

const DAY = 86400_000, HOUR = 3600_000, SESSION_DAYS = 30, COOKIE = 'hys_session', ITER = 100_000;
const enc = new TextEncoder();
const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const randomToken = () => b64u(crypto.getRandomValues(new Uint8Array(32)));
const sha = async (s) => b64u(await crypto.subtle.digest('SHA-256', enc.encode(s)));
const same = (a, b) => { a = String(a); b = String(b); let d = a.length ^ b.length; for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i) || 0) ^ (b.charCodeAt(i) || 0); return d === 0; };
async function pbkdf2(pw, salt, iter) { const k = await crypto.subtle.importKey('raw', enc.encode(pw), 'PBKDF2', false, ['deriveBits']); return b64u(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode(salt), iterations: iter }, k, 256)); }
const hashPw = async (pw) => { const salt = randomToken().slice(0, 22); return `pbkdf2$${ITER}$${salt}$${await pbkdf2(pw, salt, ITER)}`; };
const checkPw = async (pw, stored) => { const [, it, salt, h] = String(stored || `pbkdf2$${ITER}$x$y`).split('$'); return same(await pbkdf2(pw, salt, +it || ITER), h); };
// 20 letters and digits without look-alikes (no I, L, O, U, 0, 1): about 98 bits
const AB = 'ABCDEFGHJKMNPQRSTVWXYZ23456789';
const newCode = () => { let s = ''; while (s.length < 20) for (const b of crypto.getRandomValues(new Uint8Array(32))) if (b < 240 && s.length < 20) s += AB[b % 30]; return s.match(/.{5}/g).join('-'); };
const plainCode = (s) => String(s || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 40);

const EMAIL = /^[^\s@]{1,64}@[^\s@]+\.[^\s@]{2,}$/;
const clip = (v, n) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f]/g, '').trim().slice(0, n);
const one = (v, list) => (list.includes(v) ? v : null);
const many = (v, list) => (Array.isArray(v) ? list.filter((x) => v.includes(x)) : []);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const json = (body, status = 200, headers = {}) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...headers } });
const OUT = `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;

export const store = (env) => { const ns = env.ACCOUNTS_EU === '0' ? env.ACCOUNTS : env.ACCOUNTS.jurisdiction('eu'); return ns.get(ns.idFromName('all')); };

export function accounts(request, env) {
  const url = new URL(request.url);
  if (!['GET', 'HEAD'].includes(request.method) && url.pathname !== '/api/accounts') {
    const origin = request.headers.get('Origin'); // browsers always send Origin with these; only this site may change anything
    let ok = false; try { ok = !!origin && new URL(origin).host === url.host; } catch {}
    if (!ok) return json({ error: 'Request refused.' }, 403);
    if (!/application\/json/.test(request.headers.get('content-type') || '')) return json({ error: 'Send JSON.' }, 415);
  }
  return store(env).fetch(request);
}

export class AccountStore extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.env = env; this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, first TEXT, last TEXT, age TEXT, background TEXT, heard TEXT,
      known TEXT, practising TEXT, styles TEXT, injuries TEXT, injury_note TEXT, health_at TEXT, pw TEXT NOT NULL, code TEXT,
      verified INTEGER DEFAULT 0, terms_version TEXT, terms_at TEXT, risk_at TEXT, created TEXT, last_login TEXT, updated TEXT)`);
    this.sql.exec('CREATE TABLE IF NOT EXISTS tokens (hash TEXT PRIMARY KEY, uid INTEGER NOT NULL, kind TEXT NOT NULL, expires INTEGER NOT NULL)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS tokens_uid ON tokens(uid)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS hits (k TEXT, at INTEGER)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS hits_k ON hits(k, at)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS learning (uid INTEGER PRIMARY KEY, v TEXT, updated INTEGER)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS meetings (code TEXT PRIMARY KEY, uid INTEGER NOT NULL, title TEXT, at TEXT, created TEXT)');
    // a subscription is kept as its last day ('always' has no end); the school sets it in the student list
    if (!this.sql.exec('PRAGMA table_info(users)').toArray().some((c) => c.name === 'sub_until')) this.sql.exec('ALTER TABLE users ADD COLUMN sub_until TEXT');
    this.bookSetup(); this.controlSetup();
    this.sql.exec('CREATE TABLE IF NOT EXISTS outbox (at INTEGER, to_addr TEXT, subject TEXT, text TEXT)'); // local tests only (DEV_MAIL_ECHO)
  }
  get mailOn() { return this.env.DEV_MAIL_ECHO === '1' || !!(this.env.BREVO_API_KEY && this.env.MAIL_FROM); }

  async fetch(request) {
    const url = new URL(request.url), p = url.pathname, m = request.method;
    const origin = url.origin, ip = request.headers.get('CF-Connecting-IP') || 'local';
    try {
      if (p === '/api/accounts') return await this.adminList(request, ip);
      if (p === '/api/auth/me' && m === 'GET') { const u = await this.fresh(await this.user(request)); return json({ user: u ? this.pub(u) : null, mail: this.mailOn }); }
      if (p === '/api/auth/dev-outbox' && this.env.DEV_MAIL_ECHO === '1') return json(this.sql.exec('SELECT * FROM outbox ORDER BY at DESC LIMIT 20').toArray());
      if (p === '/api/account/export' && m === 'GET') return await this.withUser(request, (u) => this.exportData(u));
      if (p === '/api/account/learning' && m === 'GET') return await this.withUser(request, (u) => { const r = this.learning(u.id); return json({ value: r ? JSON.parse(r.v) : null, updated: r?.updated ?? 0 }); });
      if (p === '/api/manage' && m === 'GET') return await this.manage(request, p);
      if (p === '/api/book' && m === 'GET') return await this.book(request, p);
      if (m === 'GET' || m === 'HEAD') return json({ error: 'Not found.' }, 404);
      const raw = await request.text(); if (raw.length > 400_000) return json({ error: 'Too much data.' }, 413);
      let b; try { b = JSON.parse(raw); } catch { b = null; } if (!b || typeof b !== 'object') return json({ error: 'Send JSON.' }, 400);
      if (p.startsWith('/api/manage/') && m === 'POST') return await this.manage(request, p, b);
      if (/^\/api\/book(\/|$)/.test(p)) return await this.book(request, p, b);
      if (m === 'PUT' && p === '/api/account/learning') return await this.withUser(request, (u) => this.saveLearning(u, b));
      if (m === 'PATCH' && p === '/api/account/profile') return await this.withUser(request, (u) => this.profile(u, b));
      if (m === 'POST') switch (p) {
        case '/api/auth/signup': return await this.signup(b, ip, origin);
        case '/api/auth/login': return await this.login(b, ip);
        case '/api/auth/logout': return await this.logout(request);
        case '/api/auth/verify': return await this.verify(b);
        case '/api/auth/forgot': return await this.forgot(b, ip, origin);
        case '/api/auth/reset': return await this.reset(b, ip);
        case '/api/account/resend': return await this.withUser(request, (u) => this.resend(u, origin));
        case '/api/account/password': return await this.withUser(request, (u) => this.changePassword(u, b));
        case '/api/account/code': return await this.withUser(request, (u) => this.renewCode(u, b));
        case '/api/account/delete': return await this.withUser(request, (u) => this.remove(u, b));
      }
      return json({ error: 'Not found.' }, 404);
    } catch (e) {
      console.log('accounts:', e.stack || e.message);
      if (String(e.message).startsWith('mail ')) return json({ error: 'The email could not be sent. Please try again in a few minutes.' }, 502);
      return json({ error: 'Something went wrong. Please try again.' }, 500);
    }
  }

  // ---------- helpers ----------
  count(k, ms) { return this.sql.exec('SELECT COUNT(*) AS n FROM hits WHERE k = ? AND at > ?', k, Date.now() - ms).one().n; }
  hit(k) { this.sql.exec('DELETE FROM hits WHERE at < ?', Date.now() - DAY); this.sql.exec('INSERT INTO hits (k, at) VALUES (?, ?)', k, Date.now()); }
  limited(k, max, ms) { if (this.count(k, ms) >= max) return true; this.hit(k); return false; }
  byEmail(e) { return this.sql.exec('SELECT * FROM users WHERE email = ?', e).toArray()[0] || null; }
  byId(id) { return this.sql.exec('SELECT * FROM users WHERE id = ?', id).toArray()[0] || null; }
  learning(id) { return this.sql.exec('SELECT v, updated FROM learning WHERE uid = ?', id).toArray()[0] || null; }
  pub(u) { return { email: u.email, first: u.first, last: u.last, age: u.age, background: u.background, heard: u.heard, known: u.known, practising: u.practising, styles: JSON.parse(u.styles || '[]'), injuries: JSON.parse(u.injuries || '[]'), injuryNote: u.injury_note || '', healthConsent: !!u.health_at, verified: !!u.verified, created: u.created, member: this.member(u), subUntil: u.teacher ? 'always' : u.sub_until || '', admin: !!u.teacher, status: this.controlOn() ? (u.teacher ? 'approved' : u.status || 'pending') : '' }; }
  member(u) { return !!u?.teacher || (!!u?.sub_until && (u.sub_until === 'always' || u.sub_until >= new Date().toISOString().slice(0, 10))); }
  async newToken(uid, kind, ms) {
    const t = randomToken(); this.sql.exec('DELETE FROM tokens WHERE expires < ?', Date.now());
    if (kind !== 'session') this.sql.exec('DELETE FROM tokens WHERE uid = ? AND kind = ?', uid, kind);
    this.sql.exec('INSERT INTO tokens (hash, uid, kind, expires) VALUES (?, ?, ?, ?)', await sha(t), uid, kind, Date.now() + ms); return t;
  }
  async token(t, kind, use) {
    if (typeof t !== 'string' || !t || t.length > 100) return null;
    const h = await sha(t), row = this.sql.exec('SELECT * FROM tokens WHERE hash = ? AND kind = ? AND expires > ?', h, kind, Date.now()).toArray()[0];
    if (row && use) this.sql.exec('DELETE FROM tokens WHERE hash = ?', h); return row || null;
  }
  cookie(h) { return String(h || '').match(new RegExp(`(?:^|;\\s*)${COOKIE}=([A-Za-z0-9_-]+)`))?.[1] || ''; }
  async user(request) { const r = await this.token(this.cookie(request.headers.get('Cookie')), 'session'); return r ? this.lift(this.byId(r.uid)) : null; }
  async withUser(request, f) { const u = await this.user(request); return u ? f(u) : json({ error: 'Please log in again.', login: true }, 401); }
  async session(u) { const t = await this.newToken(u.id, 'session', SESSION_DAYS * DAY); this.sql.exec('UPDATE users SET last_login = ? WHERE id = ?', new Date().toISOString(), u.id); return { 'Set-Cookie': `${COOKIE}=${t}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${SESSION_DAYS * 86400}` }; }
  endSessions(id) { this.sql.exec("DELETE FROM tokens WHERE uid = ? AND kind = 'session'", id); }
  /** For Yogi: what may help it answer this student. Injuries only when the student agreed to it. */
  async forYogi(cookieHeader) {
    const r = await this.token(this.cookie(cookieHeader), 'session'), u = r ? this.byId(r.uid) : null; if (!u) return null;
    const p = this.pub(u); return { id: u.id, practising: p.practising, styles: p.styles, injuries: p.healthConsent ? p.injuries.filter((x) => x !== 'No injuries' && x !== 'Other') : [] };
  }

  // ---------- meetings ----------
  async byCookie(c) { const r = await this.token(this.cookie(c), 'session'); return r ? this.lift(this.byId(r.uid)) : null; }
  meetings(uid) { return this.sql.exec('SELECT code, title, at, created FROM meetings WHERE uid = ? ORDER BY COALESCE(at, created) DESC LIMIT 50', uid).toArray(); }
  async meetMine(c) { const u = await this.fresh(await this.byCookie(c)); return u ? { user: { name: u.first, member: this.member(u), subUntil: u.sub_until || '' }, meetings: this.meetings(u.id) } : { user: null, meetings: [] }; }
  async meetNew(c, title, at) {
    const u = await this.byCookie(c); if (!u) return { error: 'Please log in to start a meeting.', login: true, status: 401 };
    if (!this.mayUse(u, 'tool:host')) return { error: this.approved(u) ? 'The school has not opened this for your account.' : 'The school must approve your account before you can host a meeting.', status: 403 };
    if (this.meetings(u.id).length >= 50) return { error: 'You have 50 meetings. Please delete some old ones first.', status: 409 };
    if (this.limited('meet:' + u.id, 30, DAY)) return { error: 'You have made many meetings today. Please use one of them again.', status: 429 };
    const L = [...crypto.getRandomValues(new Uint8Array(40))].filter((b) => b < 234).slice(0, 10).map((b) => String.fromCharCode(97 + (b % 26))).join(''), code = `${L.slice(0, 3)}-${L.slice(3, 7)}-${L.slice(7)}`;
    this.sql.exec('INSERT INTO meetings (code, uid, title, at, created) VALUES (?, ?, ?, ?, ?)', code, u.id, title || `Meeting with ${u.first}`, at, new Date().toISOString()); return { ok: true, code };
  }
  async meetDelete(c, code) { const u = await this.byCookie(c); if (!u) return { error: 'Please log in again.', login: true, status: 401 }; const n = this.sql.exec('DELETE FROM meetings WHERE code = ? AND uid = ? RETURNING code', code, u.id).toArray(); return n.length ? { ok: true } : { error: 'This meeting is already gone.', status: 404 }; }
  /** What a room needs to know about the person who knocks and about its host. */
  async meetJoin(c, code) {
    const m = this.sql.exec('SELECT uid, title FROM meetings WHERE code = ?1 UNION ALL SELECT uid, title FROM classes WHERE code = ?1 AND cancelled = 0', code).toArray()[0], h = m && (await this.fresh(this.byId(m.uid))); if (!h) return null; const u = await this.byCookie(c), on = this.controlOn();
    const refuse = !on || (u && this.approved(u)) ? '' : u ? (u.status === 'blocked' ? 'refused' : 'pending') : this.conf('guests', '0') === '1' ? '' : 'account';
    return { refuse, title: m.title, host: { id: h.id, member: this.member(h) }, user: u ? { id: u.id, name: u.first } : null };
  }

  readProfile(b) {
    const O = OPTIONS, f = { first: clip(b.first, 60), last: clip(b.last, 60), age: one(b.age, O.age), background: one(b.background, O.background), heard: one(b.heard, O.heard), known: one(b.known, O.known), practising: one(b.practising, O.practising), styles: many(b.styles, O.styles), injuries: many(b.injuries, O.injuries), note: clip(b.injuryNote, 500) };
    const bad = (field, error) => [null, { error, field }];
    if (!f.first) return bad('first', 'Please enter your first name.');
    if (!f.last) return bad('last', 'Please enter your last name.');
    if (!f.age) return bad('age', 'Please choose your age group. Accounts are for adults, 18 or older.');
    if (!f.background) return bad('background', 'Please choose your work or background.');
    if (!f.heard) return bad('heard', 'Please say how you came to know about yoga.');
    if (!f.known) return bad('known', 'Please say how long you have known about yoga.');
    if (!f.practising) return bad('practising', 'Please say how long you have been practising.');
    if (!f.styles.length) return bad('styles', 'Please choose at least one kind of yoga, or “None yet”.');
    if (f.styles.length > 1) f.styles = f.styles.filter((x) => x !== 'None yet');
    if (f.injuries.length > 1 || f.note) f.injuries = f.injuries.filter((x) => x !== 'No injuries');
    // injuries are health data: kept only with separate consent, and never required
    if ((f.injuries.length || f.note) && b.healthConsent !== true) return bad('healthConsent', 'You told us about injuries. Please agree that we may store this, or remove your answers.');
    f.health = f.injuries.length || f.note ? new Date().toISOString() : null; return [f, null];
  }
  passwordProblem(pw, email) {
    if (typeof pw !== 'string' || pw.length < 10) return 'Your password needs at least 10 characters.';
    if (pw.length > 200) return 'Your password is too long. Use 200 characters at most.';
    if (pw.toLowerCase() === email) return 'Please do not use your email address as your password.';
    if (/^(.)\1+$/.test(pw) || /^(0123456789|1234567890|12345678910|qwertyuiop|password\d*)$/i.test(pw)) return 'That password is too easy to guess. Please choose another one.';
    return null;
  }

  // ---------- email ----------
  async mail(to, subject, lines, button) {
    const text = [...lines, `${button[0]}: ${button[1]}`, 'Hatha Yogashale. Online yoga school, based in Sweden.'].join('\n\n');
    if (this.env.DEV_MAIL_ECHO === '1') { this.sql.exec('INSERT INTO outbox (at, to_addr, subject, text) VALUES (?, ?, ?, ?)', Date.now(), to, subject, text); return; }
    const m = String(this.env.MAIL_FROM).match(/^\s*(.*?)\s*<([^>]+)>\s*$/);
    const html = `<!doctype html><html><body style="margin:0;background:#F6F2E9;font:16px/1.6 Arial,sans-serif;color:#29332E"><div style="max-width:520px;margin:0 auto;padding:28px 20px"><p style="font:600 22px Georgia,serif;color:#263F34">Hatha Yogashale</p><div style="background:#FFFDFA;border:1px solid #E1DACE;border-radius:8px;padding:24px">${lines.map((l) => `<p style="margin:0 0 14px">${esc(l)}</p>`).join('')}<p style="margin:22px 0 8px"><a href="${esc(button[1])}" style="display:inline-block;background:#263F34;color:#F6F2E9;text-decoration:none;font-weight:600;padding:12px 20px;border-radius:4px">${esc(button[0])}</a></p><p style="margin:14px 0 0;font-size:13px;color:#5B615A;word-break:break-all">If the button does not work, open this link:<br>${esc(button[1])}</p></div></div></body></html>`;
    const r = await fetch('https://api.brevo.com/v3/smtp/email', { method: 'POST', headers: { 'api-key': this.env.BREVO_API_KEY, 'content-type': 'application/json', accept: 'application/json' }, body: JSON.stringify({ sender: m ? { name: m[1] || 'Hatha Yogashale', email: m[2] } : { name: 'Hatha Yogashale', email: String(this.env.MAIL_FROM).trim() }, to: [{ email: to }], ...(this.env.MAIL_REPLY_TO ? { replyTo: { email: this.env.MAIL_REPLY_TO } } : {}), subject, htmlContent: html, textContent: text }) });
    if (!r.ok) { console.log('brevo', r.status); throw new Error('mail ' + r.status); }
  }
  async sendVerify(u, origin) { const t = await this.newToken(u.id, 'verify', 2 * DAY); await this.mail(u.email, 'Confirm your email for Hatha Yogashale', [`Namaste ${u.first},`, 'Please confirm that this is your email address. The link works once and expires in 48 hours.', 'If you did not sign up, you can ignore this email.'], ['Confirm my email', `${origin}/account/?verify=${t}`]); }

  // ---------- sign-up and log-in ----------
  async signup(b, ip, origin) {
    if (b.website) return json({ error: 'Something went wrong. Please try again.' }, 400); // hidden field that only bots fill in
    const email = clip(b.email, 200).toLowerCase();
    if (!EMAIL.test(email)) return json({ error: 'Please enter a valid email address.', field: 'email' }, 400);
    const pe = this.passwordProblem(b.password, email); if (pe) return json({ error: pe, field: 'password' }, 400);
    const [f, err] = this.readProfile(b); if (err) return json(err, 400);
    if (b.risk !== true) return json({ error: 'Please confirm that you practise at your own risk.', field: 'risk' }, 400);
    if (b.terms !== true) return json({ error: 'Please accept the terms of use and the privacy notice.', field: 'terms' }, 400);
    if (this.limited('signup:' + ip, 10, HOUR)) return json({ error: 'Too many sign-ups from this connection. Please try again in an hour.' }, 429);
    if (!this.mailOn && this.adminMail(email)) return json({ error: 'This address is reserved for the school’s admin. Remove ADMIN_EMAIL in Cloudflare, sign up, and then add it again.', field: 'email' }, 403);
    if (this.byEmail(email)) return json({ error: 'There is already an account with this email address. Please log in instead.', field: 'email', exists: true }, 409);
    const now = new Date().toISOString(), code = newCode(), pw = await hashPw(b.password), ch = await sha(plainCode(code));
    if (this.byEmail(email)) return json({ error: 'There is already an account with this email address. Please log in instead.', field: 'email', exists: true }, 409); // a double tap
    this.sql.exec('INSERT INTO users (email, first, last, age, background, heard, known, practising, styles, injuries, injury_note, health_at, pw, code, terms_version, terms_at, risk_at, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
      email, f.first, f.last, f.age, f.background, f.heard, f.known, f.practising, JSON.stringify(f.styles), JSON.stringify(f.injuries), f.note, f.health, pw, ch, TERMS_VERSION, now, now, now);
    const u = this.byEmail(email); let sent = false;
    if (this.mailOn) try { await this.sendVerify(u, origin); sent = true; } catch (e) { console.log('verify mail', e.message); } // the account works even if the email fails
    this.lift(u); // the admin's own account needs no approval
    if (this.mailOn && this.controlOn()) for (const a of this.sql.exec('SELECT email FROM users WHERE teacher = 1 AND id != ?', u.id).toArray()) try { await this.mail(a.email, 'New student waiting for approval', [`${u.first} ${u.last} (${u.email}) has signed up.`], ['Open the admin page', `${origin}/manage/`]); } catch (e) { console.log('admin mail', e.message); }
    return json({ ok: true, user: this.pub(this.byId(u.id)), code, sent }, 200, await this.session(u));
  }
  async login(b, ip) {
    const email = clip(b.email, 200).toLowerCase(), pw = typeof b.password === 'string' ? b.password.slice(0, 200) : '';
    if (this.limited('login:' + ip, 30, HOUR / 4) || this.limited('login:' + email, 10, HOUR / 4)) return json({ error: 'Too many attempts. Please wait 15 minutes.' }, 429);
    const u = this.byEmail(email), ok = await checkPw(pw, u?.pw); // runs without an account too, so timing reveals nothing
    if (!u || !ok) return json({ error: 'The email or password is not correct.' }, 401);
    if (u.status === 'blocked' && !u.teacher) return json({ error: 'The school has closed this account.' }, 403);
    return json({ ok: true, user: this.pub(this.lift(u)) }, 200, await this.session(u));
  }
  async logout(request) { const t = this.cookie(request.headers.get('Cookie')); if (t) this.sql.exec('DELETE FROM tokens WHERE hash = ?', await sha(t)); return json({ ok: true }, 200, { 'Set-Cookie': OUT }); }
  async verify(b) {
    const r = await this.token(b.token, 'verify', true), u = r && this.byId(r.uid);
    if (!u) return json({ error: 'This link has expired or was already used. Log in to ask for a new one.' }, 400);
    this.sql.exec('UPDATE users SET verified = 1 WHERE id = ?', u.id); return json({ ok: true });
  }
  async resend(u, origin) { if (!this.mailOn) return json({ error: 'The site cannot send email yet.' }, 503); if (u.verified) return json({ ok: true }); if (this.limited('resend:' + u.id, 3, HOUR)) return json({ error: 'Please wait an hour before asking for another email.' }, 429); await this.sendVerify(u, origin); return json({ ok: true }); }
  async forgot(b, ip, origin) {
    if (!this.mailOn) return json({ error: 'The site cannot send email yet. Please use your recovery code.' }, 503);
    const email = clip(b.email, 200).toLowerCase(); if (!EMAIL.test(email)) return json({ error: 'Please enter a valid email address.', field: 'email' }, 400);
    if (this.limited('forgot:' + ip, 10, HOUR) || this.limited('forgot:' + email, 3, HOUR)) return json({ error: 'Too many requests. Please try again in an hour.' }, 429);
    const u = this.byEmail(email);
    if (u) await this.mail(u.email, 'Choose a new password for Hatha Yogashale', [`Namaste ${u.first},`, 'You asked for a new password. The link works once and expires in 1 hour.', 'If you did not ask for this, you can ignore this email. Your password has not changed.'], ['Choose a new password', `${origin}/account/?reset=${await this.newToken(u.id, 'reset', HOUR)}`]);
    return json({ ok: true });
  }
  /** A new password, with either the link from an email or the recovery code. */
  async reset(b, ip) {
    if (this.limited('reset:' + ip, 15, HOUR)) return json({ error: 'Too many attempts. Please try again in an hour.' }, 429);
    let u = null, link = null;
    if (b.token) { link = await this.token(b.token, 'reset'); u = link && this.byId(link.uid); if (!u) return json({ error: 'This link has expired or was already used. Please ask for a new one.' }, 400); }
    else {
      const email = clip(b.email, 200).toLowerCase(); if (this.limited('code:' + email, 10, HOUR)) return json({ error: 'Too many attempts. Please try again in an hour.' }, 429);
      const x = this.byEmail(email), h = await sha(plainCode(b.code)); if (!same(h, x?.code || '-') || !x) return json({ error: 'The email or recovery code is not correct.', field: 'code' }, 400); u = x;
    }
    if (u.status === 'blocked' && !u.teacher) return json({ error: 'The school has closed this account.' }, 403);
    const pe = this.passwordProblem(b.password, u.email); if (pe) return json({ error: pe, field: 'password' }, 400);
    const code = newCode(); if (link) this.sql.exec('DELETE FROM tokens WHERE hash = ?', link.hash);
    this.sql.exec('UPDATE users SET pw = ?, code = ?, verified = MAX(verified, ?), updated = ? WHERE id = ?', await hashPw(b.password), await sha(plainCode(code)), link ? 1 : 0, new Date().toISOString(), u.id);
    this.endSessions(u.id); return json({ ok: true, user: this.pub(this.byId(u.id)), code }, 200, await this.session(u));
  }

  // ---------- the signed-in student ----------
  profile(u, b) {
    const [f, err] = this.readProfile(b); if (err) return json(err, 400);
    this.sql.exec('UPDATE users SET first=?, last=?, age=?, background=?, heard=?, known=?, practising=?, styles=?, injuries=?, injury_note=?, health_at=?, updated=? WHERE id=?', f.first, f.last, f.age, f.background, f.heard, f.known, f.practising, JSON.stringify(f.styles), JSON.stringify(f.injuries), f.note, f.health, new Date().toISOString(), u.id);
    return json({ ok: true, user: this.pub(this.byId(u.id)) });
  }
  async confirmPw(u, pw) { if (this.limited('pw:' + u.id, 10, HOUR / 4)) return json({ error: 'Too many attempts. Please wait 15 minutes.' }, 429); return (await checkPw(String(pw || '').slice(0, 200), u.pw)) ? null : json({ error: 'The password is not correct.', field: 'current' }, 401); }
  async changePassword(u, b) {
    const no = await this.confirmPw(u, b.current); if (no) return no; const pe = this.passwordProblem(b.password, u.email); if (pe) return json({ error: pe, field: 'password' }, 400);
    this.sql.exec('UPDATE users SET pw = ?, updated = ? WHERE id = ?', await hashPw(b.password), new Date().toISOString(), u.id); this.endSessions(u.id); return json({ ok: true }, 200, await this.session(u));
  }
  async renewCode(u, b) { const no = await this.confirmPw(u, b.current); if (no) return no; const code = newCode(); this.sql.exec('UPDATE users SET code = ? WHERE id = ?', await sha(plainCode(code)), u.id); return json({ ok: true, code }); }
  async remove(u, b) {
    const no = await this.confirmPw(u, b.current); if (no) return no;
    const open = await this.closeBookings(u); if (open) return json({ error: open }, 409);
    for (const t of ['learning', 'tokens', 'meetings', 'grants']) this.sql.exec(`DELETE FROM ${t} WHERE uid = ?`, u.id);
    this.sql.exec('DELETE FROM users WHERE id = ?', u.id); return json({ ok: true }, 200, { 'Set-Cookie': OUT });
  }
  saveLearning(u, b) {
    const v = b.value; if (!v || typeof v !== 'object' || Array.isArray(v)) return json({ error: 'No record.' }, 400);
    const now = this.learning(u.id)?.updated ?? 0; if (now !== (b.base ?? 0)) return json({ error: 'Changed on another device.', conflict: true }, 409);
    const keep = Object.fromEntries(['done', 'saved', 'enrolled', 'quiz', 'sessions', 'open', 'cert', 'name'].filter((k) => k in v).map((k) => [k, v[k]])), at = Math.max(Date.now(), now + 1);
    this.sql.exec('INSERT INTO learning (uid, v, updated) VALUES (?, ?, ?) ON CONFLICT(uid) DO UPDATE SET v = excluded.v, updated = excluded.updated', u.id, JSON.stringify(keep), at); return json({ ok: true, updated: at });
  }
  exportData(u) {
    const l = this.learning(u.id);
    return new Response(JSON.stringify({ exported: new Date().toISOString(), account: { ...this.pub(u), termsVersion: u.terms_version, termsAcceptedAt: u.terms_at, ownRiskConfirmedAt: u.risk_at, healthConsentAt: u.health_at, lastLogin: u.last_login }, meetings: this.meetings(u.id), bookings: this.myBookings(u.id), learning: l ? JSON.parse(l.v) : null }, null, 2), { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'content-disposition': 'attachment; filename="hatha-yogashale-my-data.json"' } });
  }

  // ---------- the school's list of students ----------
  async isAdminKey(k) { return !!this.env.ADMIN_KEY && same(await sha(String(k || '')), await sha(this.env.ADMIN_KEY)); }
  async adminPass() { const t = randomToken(); this.sql.exec('INSERT INTO tokens (hash, uid, kind, expires) VALUES (?, 0, ?, ?)', await sha(t), 'admin', Date.now() + HOUR); return t; }
  async adminList(request, ip) {
    const h = { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex', 'content-security-policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'" };
    const page = (body, status = 200) => new Response(`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Students</title><style>body{font:16px/1.5 system-ui;margin:0 auto;padding:24px 16px;max-width:1200px;background:#F6F2E9;color:#29332E}input[type=password]{width:100%;max-width:360px;font-size:16px;padding:10px;display:block;margin:6px 0 14px}select{font-size:16px;padding:8px}button{font-size:16px;padding:10px 18px;background:#263F34;color:#fff;border:0;border-radius:4px}article{background:#fff;border:1px solid #E1DACE;border-radius:8px;padding:16px;margin:0 0 12px}h2{font-size:18px;margin:0 0 6px}</style><h1>Students</h1>${body}`, { status, headers: h });
    const form = (msg) => `${msg ? `<p role="alert"><b>${msg}</b></p>` : ''}<form method="post"><label>Admin key<input type="password" name="key" required autocomplete="off"></label><p><label><input type="radio" name="format" value="page" checked> Show here</label> <label><input type="radio" name="format" value="csv"> Spreadsheet (CSV)</label></p><button>Open</button></form>`;
    if (!this.env.ADMIN_KEY) return page('<p>Not switched on. Add a secret named ADMIN_KEY in Cloudflare first.</p>', 503);
    if (request.method !== 'POST') return page(form(''));
    if (this.count('admin:' + ip, HOUR) >= 10) return page(form('Too many attempts. Try again in an hour.'), 429);
    const fd = await request.formData().catch(() => null);
    const pass = await this.token(String(fd?.get('pass') || ''), 'admin'); // the opened list may change subscriptions for an hour
    if (!pass && !same(await sha(String(fd?.get('key') || '')), await sha(this.env.ADMIN_KEY))) { this.hit('admin:' + ip); return page(form('Wrong key.'), 401); }
    let note = ''; if (pass && fd.get('uid')) {
      const u = this.byId(+fd.get('uid')), n = String(fd.get('sub')); if (u) {
        const from = u.sub_until && u.sub_until !== 'always' && this.member(u) ? new Date(u.sub_until + 'T12:00:00Z') : new Date(), day = from.getUTCDate(); let v = null;
        if (['1', '3', '12'].includes(n)) { from.setUTCDate(1); from.setUTCMonth(from.getUTCMonth() + +n); from.setUTCDate(Math.min(day, new Date(Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + 1, 0)).getUTCDate())); v = from.toISOString().slice(0, 10); } else if (n === 'always') v = 'always'; else if (n !== 'stop') return page(form('Please try again.'), 400);
        this.sql.exec('UPDATE users SET sub_until = ? WHERE id = ?', v, u.id); note = `<p role="status"><b>${esc(u.first)} ${esc(u.last)}: ${v === 'always' ? 'subscription without an end date' : v ? `subscription until ${v}` : 'subscription ended'}.</b></p>`;
      }
    }
    const ticket = pass ? String(fd.get('pass')) : await this.adminPass();
    const rows = this.sql.exec('SELECT id, sub_until, created, first, last, email, verified, age, background, heard, known, practising, styles, injuries, injury_note, risk_at, last_login FROM users ORDER BY created DESC').toArray().map((r) => ({ ...r, verified: r.verified ? 'yes' : 'no', styles: JSON.parse(r.styles || '[]').join(', '), injuries: JSON.parse(r.injuries || '[]').join(', ') }));
    if (fd.get('format') === 'csv') {
      const cell = (v) => { v = String(v ?? ''); if (/^[=+\-@\t\r]/.test(v)) v = "'" + v; return `"${v.replace(/"/g, '""')}"`; }, cols = rows[0] ? Object.keys(rows[0]) : ['created'];
      return new Response('\ufeff' + [cols, ...rows.map((r) => cols.map((c) => r[c]))].map((r) => r.map(cell).join(',')).join('\r\n'), { headers: { 'content-type': 'text/csv; charset=utf-8', 'cache-control': 'no-store', 'content-disposition': 'attachment; filename="hatha-yogashale-students.csv"' } });
    }
    const sub = (r) => `<p><b>Subscription:</b> ${r.sub_until === 'always' ? 'no end date' : r.sub_until ? `${r.sub_until >= new Date().toISOString().slice(0, 10) ? 'until' : 'ended'} ${esc(r.sub_until)}` : 'none'}</p><form method="post"><input type="hidden" name="pass" value="${ticket}"><input type="hidden" name="uid" value="${r.id}"><label>Change to <select name="sub"><option value="1">1 month more</option><option value="3">3 months more</option><option value="12">1 year more</option><option value="always">no end date</option><option value="stop">no subscription</option></select></label> <button>Save</button></form>`;
    return page(note + `<p>${rows.length} in total. Injuries are shown only when the student agreed. Handle this list with care.</p>` + rows.map((r) => `<article><h2>${esc(r.first)} ${esc(r.last)}</h2>${esc(r.email)} (${r.verified === 'yes' ? 'confirmed' : 'not confirmed'}), signed up ${esc(r.created.slice(0, 10))}<br>Age ${esc(r.age)}. ${esc(r.background)}. Found yoga through: ${esc(r.heard)}.<br>Known yoga: ${esc(r.known)}. Practising: ${esc(r.practising)}. Kinds: ${esc(r.styles)}.<br>Injuries: ${esc(r.injuries || 'no answer')}${r.injury_note ? `. ${esc(r.injury_note)}` : ''}${sub(r)}</article>`).join(''));
  }
}
Object.defineProperties(AccountStore.prototype, Object.fromEntries(Object.entries({ ...Object.getOwnPropertyDescriptors(booking), ...Object.getOwnPropertyDescriptors(control) }).map(([k, d]) => [k, { ...d, enumerable: false }]))); // calendar, bookings and payments (worker/book.js)
