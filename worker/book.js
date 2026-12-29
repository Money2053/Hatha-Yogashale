// Class calendar, bookings and payments. These methods belong to the AccountStore, so that places, students and payments
// are changed together and a class can never be booked twice for the same place.
//
//   GET  /api/book                 the calendar, my bookings, what can be paid online
//   POST /api/book                 {class}  book a place; answers {url} when it has to be paid at Stripe
//   POST /api/book/check           {release} asks Stripe about payments that are not finished
//   POST /api/book/cancel          {booking}
//   POST /api/book/subscribe, /unsubscribe, /withdraw
//   For the teacher: POST /api/book/teacher {key}, /class, /class/cancel, /paid, /conf
//
// Payments: Stripe Checkout, a payment page run by Stripe. Card numbers never reach this site. One secret switches it on
// (Cloudflare > Workers & Pages > hatha-yogashale > Settings > Variables and Secrets):
//   STRIPE_SECRET_KEY   sk_test_... to try it without real money, sk_live_... for real payments
// Which ways to pay are offered (cards, Apple Pay, Google Pay, Swish, Klarna) is chosen in the Stripe dashboard.
// No webhook is needed: the site asks Stripe itself, when the student comes back and every two minutes until it is settled.
const HOUR = 3600_000, DAY = 24 * HOUR, HOLD = 31 * 60_000;
export const CANCEL_HOURS = 24, WITHDRAW_DAYS = 14, MAX_PLACES = 7;
const json = (b, status = 200) => Response.json(b, { status, headers: { 'cache-control': 'no-store' } });
const clip = (v, n) => String(v ?? '').replace(/[\u0000-\u0009\u000b-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, ' ').trim().slice(0, n);
const no = (error, status = 400, more) => json({ error, ...more }, status);
export const when = (t) => new Date(t).toLocaleString('en-GB', { timeZone: 'Europe/Stockholm', weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' (Swedish time)';
const kr = (o) => `${o % 100 ? (o / 100).toFixed(2) : o / 100} kr`;
const roomCode = () => { const L = []; while (L.length < 10) for (const b of crypto.getRandomValues(new Uint8Array(20))) if (b < 234 && L.length < 10) L.push(String.fromCharCode(97 + (b % 26))); const s = L.join(''); return `${s.slice(0, 3)}-${s.slice(3, 7)}-${s.slice(7)}`; };

export const booking = {
  bookSetup() {
    this.sql.exec(`CREATE TABLE IF NOT EXISTS classes (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL, code TEXT UNIQUE NOT NULL, title TEXT, kind TEXT, start INTEGER NOT NULL,
      minutes INTEGER, places INTEGER, price INTEGER, note TEXT, cancelled INTEGER DEFAULT 0, created TEXT)`);
    this.sql.exec('CREATE INDEX IF NOT EXISTS classes_start ON classes(start)');
    // state: held (waiting for payment), booked, cancelled. refund: '' none, due, done, hand (paid outside the site)
    this.sql.exec(`CREATE TABLE IF NOT EXISTS bookings (id TEXT PRIMARY KEY, class_id INTEGER NOT NULL, uid INTEGER NOT NULL, state TEXT NOT NULL, price INTEGER, paid INTEGER DEFAULT 0,
      session TEXT, intent TEXT, refund TEXT DEFAULT '', created TEXT, held INTEGER)`);
    this.sql.exec('CREATE INDEX IF NOT EXISTS bookings_class ON bookings(class_id)'); this.sql.exec('CREATE INDEX IF NOT EXISTS bookings_uid ON bookings(uid)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS conf (k TEXT PRIMARY KEY, v TEXT)');
    const has = this.sql.exec('PRAGMA table_info(users)').toArray().map((c) => c.name);
    for (const [c, t] of [['teacher', 'INTEGER DEFAULT 0'], ['customer', 'TEXT'], ['subscription', 'TEXT'], ['sub_session', 'TEXT'], ['sub_start', 'INTEGER'], ['sub_stop', 'INTEGER DEFAULT 0'], ['sub_seen', 'INTEGER DEFAULT 0']]) if (!has.includes(c)) this.sql.exec(`ALTER TABLE users ADD COLUMN ${c} ${t}`);
  },
  conf(k, d = '') { return this.sql.exec('SELECT v FROM conf WHERE k = ?', k).toArray()[0]?.v ?? d; },
  setConf(k, v) { if (this.conf(k, null) !== String(v)) this.sql.exec('INSERT INTO conf (k, v) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v', k, String(v)); },
  get payOn() { return !!this.env.STRIPE_SECRET_KEY; },

  // ---------- Stripe ----------
  async stripe(path, body, method = body ? 'POST' : 'GET', key) {
    const flat = (o, pre = '', out = []) => { for (const [k, v] of Object.entries(o)) { if (v === undefined || v === null) continue; const n = pre ? `${pre}[${k}]` : k; typeof v === 'object' ? flat(v, n, out) : out.push([n, String(v)]); } return out; };
    const r = await fetch(`${this.env.STRIPE_API || 'https://api.stripe.com'}/v1/${path}`, { method, signal: AbortSignal.timeout(20_000), headers: { authorization: `Bearer ${this.env.STRIPE_SECRET_KEY}`, 'stripe-version': '2024-06-20', ...(key && { 'idempotency-key': key }), ...(body && { 'content-type': 'application/x-www-form-urlencoded' }) }, ...(body && { body: new URLSearchParams(flat(body)).toString() }) });
    const j = await r.json().catch(() => ({})); if (!r.ok) { const e = new Error(`stripe ${r.status} ${j.error?.code || j.error?.type || ''}`); e.code = j.error?.code || ''; e.http = r.status; throw e; } return j;
  },
  async wake(ms) { const a = await this.ctx.storage.getAlarm(), t = Date.now() + ms; if (!a || a > t) await this.ctx.storage.setAlarm(t); },
  async alarm() {
    if (!this.payOn) return; let soon = false, late = false;
    for (const b of this.sql.exec("SELECT * FROM bookings WHERE state = 'held'").toArray()) try { const c = this.klass(b.class_id); if (!c || c.cancelled || Date.now() > c.start + 600_000) await this.release(b); else await this.settle(b); const n = this.oneBooking(b.id); if (n.state === 'held') Date.now() - n.held < 2 * HOUR ? (soon = true) : (late = true); } catch (e) { console.log('book alarm:', e.message); soon = true; }
    for (const u of this.sql.exec('SELECT * FROM users WHERE sub_session IS NOT NULL').toArray()) try { await this.settleSub(u); if (this.byId(u.id)?.sub_session) soon = true; } catch (e) { console.log('sub alarm:', e.message); soon = true; }
    for (const b of this.sql.exec("SELECT * FROM bookings WHERE refund = 'due'").toArray()) { await this.refund(b); if (this.oneBooking(b.id)?.refund === 'due') late = true; }
    if (soon) await this.wake(120_000); else if (late) await this.wake(HOUR);
  },

  // ---------- bookings ----------
  klass(id) { return this.sql.exec('SELECT * FROM classes WHERE id = ?', id).toArray()[0] || null; },
  oneBooking(id) { return this.sql.exec('SELECT * FROM bookings WHERE id = ?', id).toArray()[0] || null; },
  taken(id) { return this.sql.exec("SELECT COUNT(*) AS n FROM bookings WHERE class_id = ? AND state IN ('held', 'booked')", id).one().n; },
  calendar(u) {
    const from = Date.now() - (u?.teacher ? 30 * DAY : 3 * HOUR), my = u ? this.sql.exec("SELECT * FROM bookings WHERE uid = ? AND state IN ('held', 'booked')", u.id).toArray() : [];
    return this.sql.exec('SELECT * FROM classes WHERE start > ? AND cancelled = 0 ORDER BY start LIMIT 500', from).toArray().filter((c) => u?.teacher || c.start + c.minutes * 60_000 > Date.now()).map((c) => {
      const m = my.find((b) => b.class_id === c.id), t = u?.teacher && c.uid === u.id, o = { id: c.id, title: c.title, kind: c.kind, start: c.start, minutes: c.minutes, places: c.places, left: Math.max(0, c.places - this.taken(c.id)), price: c.price, note: c.note };
      if (m) o.mine = { id: m.id, state: m.state, paid: !!m.paid, price: m.price, ...(m.state === 'booked' && { code: c.code }) };
      if (t) { o.code = c.code; o.people = this.sql.exec("SELECT b.id, b.state, b.paid, b.price, b.intent, b.refund, u.first, u.last, u.email FROM bookings b LEFT JOIN users u ON u.id = b.uid WHERE b.class_id = ? AND (b.state != 'cancelled' OR b.refund IN ('due', 'hand')) ORDER BY b.created", c.id).toArray().map((b) => ({ id: b.id, state: b.state, paid: !!b.paid, price: b.price, online: !!b.intent, refund: b.refund, name: b.email ? `${b.first} ${b.last}` : 'Deleted account', email: b.email || '' })); }
      return o;
    });
  },
  refundsDue(u) { return this.sql.exec("SELECT b.id, b.price, b.refund, c.title, c.start, x.first, x.last FROM bookings b JOIN classes c ON c.id = b.class_id LEFT JOIN users x ON x.id = b.uid WHERE b.refund IN ('due', 'hand') AND c.uid = ? ORDER BY c.start", u.id).toArray().map((r) => ({ id: r.id, price: r.price, auto: r.refund === 'due', title: r.title, start: r.start, name: r.first ? `${r.first} ${r.last}` : 'Deleted account' })); },
  async book(request, p, b) {
    const u = await this.user(request), post = request.method === 'POST', url = new URL(request.url);
    if (request.method === 'GET' && p === '/api/book') {
      const month = +this.conf('month', 0) || 0, S = this.env.STRIPE_SECRET_KEY || '', x = u && (await this.fresh(u));
      return json({ now: Date.now(), classes: this.calendar(x), pay: { on: this.payOn, test: /^(sk|rk)_test_/.test(S), note: this.conf('note') }, month, cancelHours: CANCEL_HOURS, maxPlaces: MAX_PLACES,
        user: x ? { name: x.first, teacher: !!x.teacher, member: this.member(x), subUntil: x.teacher ? 'always' : x.sub_until || '', sub: x.subscription ? { stops: !!x.sub_stop, withdraw: !!x.sub_start && Date.now() - x.sub_start < WITHDRAW_DAYS * DAY } : null } : null, ...(x?.teacher && { refunds: this.refundsDue(x) }) });
    }
    if (!post) return no('Not found.', 404); if (!u) return no('Please log in first.', 401, { login: true });
    this.setConf('origin', url.origin);
    if (p === '/api/book') return this.reserve(u, b, url.origin);
    if (p === '/api/book/check') {
      for (const h of this.sql.exec("SELECT * FROM bookings WHERE uid = ? AND state = 'held'", u.id).toArray()) try { b.release ? await this.release(h) : await this.settle(h); } catch (e) { console.log('book check:', e.message); }
      if (u.sub_session) try { await this.settleSub(u, b.release); } catch (e) { console.log('sub check:', e.message); }
      const n = this.byId(u.id); return json({ ok: true, open: this.sql.exec("SELECT COUNT(*) AS n FROM bookings WHERE uid = ? AND state = 'held'", u.id).one().n + (n.sub_session ? 1 : 0), member: this.member(n) });
    }
    if (p === '/api/book/cancel') { const k = this.oneBooking(String(b.booking)); if (!k || k.uid !== u.id || k.state === 'cancelled') return no('This booking is already gone.', 404); const c = this.klass(k.class_id); if (Date.now() > c.start) return no('This class has already started.', 409); const r = await this.drop(k, c.start - Date.now() >= CANCEL_HOURS * HOUR); return r.error ? no(r.error, 502) : json({ ok: true, ...r }); }
    if (p === '/api/book/subscribe' && this.controlOn() && !this.approved(u)) return no('The school must approve your account before you can subscribe.', 403);
    if (p === '/api/book/subscribe') return this.subscribe(u, url.origin);
    if (p === '/api/book/unsubscribe') { if (!u.subscription || !this.payOn) return no('There is no subscription to end.', 404); try { await this.stripe('subscriptions/' + u.subscription, { cancel_at_period_end: true }); } catch (e) { console.log(e.message); return no('The payment service did not answer. Please try again in a moment.', 502); } this.sql.exec('UPDATE users SET sub_stop = 1 WHERE id = ?', u.id); return json({ ok: true, until: u.sub_until }); }
    if (p === '/api/book/withdraw') return this.withdraw(u);
    if (p === '/api/book/teacher') {
      if (!this.env.ADMIN_KEY) return no('Add the variable ADMIN_EMAIL with your email address in Cloudflare, then log in again.', 503); if (this.limited('teacher:' + u.id, 10, HOUR)) return no('Too many attempts. Please try again in an hour.', 429);
      if (!(await this.isAdminKey(b.key))) return no('This is not the right key.', 401, { field: 'key' }); this.sql.exec('UPDATE users SET teacher = 1 WHERE id = ?', u.id); return json({ ok: true });
    }
    if (!u.teacher) return no('Only the teacher can do this.', 403);
    switch (p) {
      case '/api/book/class': return this.addClass(u, b);
      case '/api/book/class/cancel': return this.cancelClass(u, b);
      case '/api/book/paid': { const k = this.oneBooking(String(b.booking)), c = k && this.klass(k.class_id); if (!k || c.uid !== u.id) return no('Not found.', 404); if (k.intent) return no('This was paid online. Stripe keeps the record.', 409); if (k.state === 'cancelled') { if (k.refund === 'hand') this.sql.exec("UPDATE bookings SET refund = 'done' WHERE id = ?", k.id); } else this.sql.exec('UPDATE bookings SET paid = ? WHERE id = ?', b.paid ? 1 : 0, k.id); return json({ ok: true }); }
      case '/api/book/conf': { const m = Math.round(+b.month || 0); if (m && (m < 1000 || m > 1_000_000)) return no('The price must be between 10 and 10 000 kr, or empty.', 400, { field: 'month' }); this.setConf('month', m); this.setConf('note', clip(b.note, 300)); return json({ ok: true }); }
    }
    return no('Not found.', 404);
  },
  async reserve(u, b, origin) {
    const c = this.klass(+b.class); if (!c || c.cancelled) return no('This class is no longer open.', 404);
    if (this.controlOn() && !this.approved(u)) return no('The school must approve your account before you can book. Please try again later.', 403);
    if (Date.now() > c.start) return no('This class has already started.', 409); if (c.uid === u.id) return no('This is your own class.', 409);
    if (this.limited('book:' + u.id, 40, HOUR)) return no('Too many attempts. Please try again in an hour.', 429);
    const old = this.sql.exec("SELECT * FROM bookings WHERE class_id = ? AND uid = ? AND state != 'cancelled'", c.id, u.id).toArray()[0];
    if (old?.state === 'booked') return no('You already have a place in this class.', 409);
    if (old) { try { const s = old.session && (await this.stripe('checkout/sessions/' + old.session)); if (s?.status === 'open' && s.url) return json({ ok: true, url: s.url }); await this.settle(old); } catch (e) { console.log(e.message); return no('The payment service did not answer. Please try again in a moment.', 502); } return json({ ok: true, again: true }); }
    if (c.price && !this.payOn && !this.conf('note')) return no('Online payment is not open yet. Please try again later.', 409);
    if (this.taken(c.id) >= c.places) return no('This class is full.', 409);
    const online = c.price > 0 && this.payOn, id = crypto.randomUUID(); // the place is taken before Stripe is asked, so nobody pays for a full class
    this.sql.exec('INSERT INTO bookings (id, class_id, uid, state, price, created, held) VALUES (?, ?, ?, ?, ?, ?, ?)', id, c.id, u.id, online ? 'held' : 'booked', c.price, new Date().toISOString(), Date.now());
    if (!online) { this.ctx.waitUntil(this.tell(this.oneBooking(id), 'booked')); return json({ ok: true, booked: true }); }
    try {
      const s = await this.stripe('checkout/sessions', { mode: 'payment', client_reference_id: id, customer_email: u.email, line_items: { 0: { quantity: 1, price_data: { currency: 'sek', unit_amount: c.price, product_data: { name: c.title, description: `Online yoga class, ${when(c.start)}, ${c.minutes} minutes` } } } }, metadata: { booking: id }, payment_intent_data: { description: `${c.title}, ${when(c.start)}`, metadata: { booking: id } }, expires_at: Math.floor((Date.now() + HOLD) / 1000), success_url: `${origin}/book/?pay=done`, cancel_url: `${origin}/book/?pay=back` }, 'POST', 'book-' + id);
      this.sql.exec('UPDATE bookings SET session = ? WHERE id = ?', s.id, id); await this.wake(120_000); return json({ ok: true, url: s.url });
    } catch (e) { console.log('book:', e.message); this.sql.exec("UPDATE bookings SET state = 'cancelled' WHERE id = ?", id); return no('The payment page could not be opened. Nothing was paid. Please try again in a moment.', 502); }
  },
  /** Asks Stripe what became of a payment. */
  async settle(b) {
    if (!b.session) { if (Date.now() - b.held > 120_000) this.sql.exec("UPDATE bookings SET state = 'cancelled' WHERE id = ? AND state = 'held'", b.id); return; }
    const s = await this.stripe('checkout/sessions/' + b.session), now = this.oneBooking(b.id); if (now?.state !== 'held') return;
    if (s.payment_status === 'paid') {
      const c = this.klass(b.class_id); this.sql.exec("UPDATE bookings SET state = 'booked', paid = 1, intent = ? WHERE id = ?", s.payment_intent, b.id);
      if (c.cancelled) return this.drop(this.oneBooking(b.id), true); this.ctx.waitUntil(this.tell(this.oneBooking(b.id), 'booked'));
    } else if (s.status === 'expired') this.sql.exec("UPDATE bookings SET state = 'cancelled' WHERE id = ?", b.id);
  },
  /** The student left the payment page: close it at Stripe first, then free the place. */
  async release(b) { if (b.session) try { await this.stripe(`checkout/sessions/${b.session}/expire`, {}, 'POST'); } catch (e) { if (!e.http) throw e; } await this.settle(b); },
  /** Ends a booking. The money goes back when `back` is true. */
  async drop(b, back) {
    if (b.state === 'held') { try { await this.release(b); } catch { return { error: 'The payment service did not answer. Please try again in a moment.' }; } b = this.oneBooking(b.id); if (b.state === 'cancelled') return { refund: 'none' }; if (b.state === 'held') return { error: 'The payment is still being processed. Please try again later.' }; }
    const money = b.paid && b.price && back; this.sql.exec("UPDATE bookings SET state = 'cancelled', refund = ? WHERE id = ? AND state = 'booked'", money ? (b.intent ? 'due' : 'hand') : '', b.id);
    if (!money) return { refund: b.paid && b.price ? 'late' : 'none' }; if (!b.intent) return { refund: 'hand' }; await this.refund(this.oneBooking(b.id)); return { refund: this.oneBooking(b.id).refund };
  },
  async refund(b) {
    if (b?.refund !== 'due' || !this.payOn) return;
    try { await this.stripe('refunds', { payment_intent: b.intent }, 'POST', `refund-${b.id}-${new Date().toISOString().slice(0, 10)}`); } catch (e) { if (e.code !== 'charge_already_refunded') { console.log('refund:', e.message); return this.wake(HOUR); } }
    this.sql.exec("UPDATE bookings SET refund = 'done' WHERE id = ?", b.id);
  },
  async tell(b, what) {
    if (!this.mailOn) return; const u = this.byId(b.uid), c = this.klass(b.class_id), at = this.conf('origin', 'https://hathayogashale.com'); if (!u || !c) return;
    try {
      if (what === 'booked') {
        await this.mail(u.email, `Your place: ${c.title}`, [`Namaste ${u.first},`, `You have a place in ${c.title}: ${when(c.start)}, ${c.minutes} minutes, online.`, b.price ? (b.paid ? `Paid: ${kr(b.price)}.` : `To pay: ${kr(b.price)}. ${this.conf('note')}`) : 'This class is free.', `You can cancel under Book a class${b.paid && b.price ? `, and you get your money back until ${CANCEL_HOURS} hours before the class` : ''}.`], ['Open my booking', `${at}/book/`]);
        const t = this.byId(c.uid); if (t) await this.mail(t.email, `New booking: ${c.title}`, [`${u.first} ${u.last} has booked ${c.title}, ${when(c.start)}.`], ['Open the calendar', `${at}/book/manage/`]);
      } else await this.mail(u.email, `Cancelled: ${c.title}`, [`Namaste ${u.first},`, `Unfortunately the class ${c.title}, ${when(c.start)}, is cancelled.`, b.paid && b.price ? 'You get all your money back.' : 'You do not have to do anything.'], ['See other classes', `${at}/book/`]);
    } catch (e) { console.log('book mail:', e.message); }
  },

  // ---------- the teacher ----------
  addClass(u, b) {
    const title = clip(b.title, 80), kind = b.kind === 'private' ? 'private' : 'group', minutes = Math.round(+b.minutes), places = kind === 'private' ? 1 : Math.round(+b.places), price = Math.round(+b.price || 0), now = Date.now();
    const starts = [...new Set((Array.isArray(b.starts) ? b.starts : []).map((s) => Date.parse(s)))];
    if (!title) return no('Please give the class a name.', 400, { field: 'title' }); if (!starts.length || starts.length > 52 || starts.some((s) => !(s > now && s < now + 400 * DAY))) return no('Please choose a date and time in the future, at most one year ahead.', 400, { field: 'at' });
    if (!(minutes >= 10 && minutes <= 240)) return no('A class can last between 10 and 240 minutes.', 400, { field: 'minutes' }); if (!(places >= 1 && places <= MAX_PLACES)) return no(`A class can have between 1 and ${MAX_PLACES} places.`, 400, { field: 'places' });
    if (price && (price < 1000 || price > 1_000_000)) return no('The price must be between 10 and 10 000 kr, or 0 for a free class.', 400, { field: 'price' });
    const all = this.sql.exec('SELECT start, minutes FROM classes WHERE uid = ? AND cancelled = 0 AND start > ?', u.id, now - DAY).toArray(), hit = starts.find((s) => all.some((c) => s < c.start + c.minutes * 60_000 && c.start < s + minutes * 60_000)); if (hit) return no(`You already have a class at that time: ${when(hit)}.`, 409, { field: 'at' });
    for (const s of starts) this.sql.exec('INSERT INTO classes (uid, code, title, kind, start, minutes, places, price, note, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', u.id, roomCode(), title, kind, s, minutes, places, price, clip(b.note, 600), new Date().toISOString());
    return json({ ok: true, added: starts.length });
  },
  async cancelClass(u, b) {
    const c = this.klass(+b.id); if (!c || c.uid !== u.id || c.cancelled) return no('This class is already gone.', 404); if (Date.now() > c.start + c.minutes * 60_000) return no('This class is over.', 409);
    this.sql.exec('UPDATE classes SET cancelled = 1 WHERE id = ?', c.id); let n = 0; // first closed, then everyone gets the money back
    for (const k of this.sql.exec("SELECT * FROM bookings WHERE class_id = ? AND state != 'cancelled'", c.id).toArray()) { const was = k.state; await this.drop(k, true); if (was === 'booked') { n++; await this.tell(k, 'off'); } }
    if (this.sql.exec("SELECT COUNT(*) AS n FROM bookings WHERE class_id = ? AND state = 'held'", c.id).one().n) await this.wake(120_000); return json({ ok: true, people: n });
  },

  // ---------- subscription ----------
  async subscribe(u, origin) {
    const m = +this.conf('month', 0); if (!m || !this.payOn) return no('Subscriptions are not open yet.', 409); if (u.teacher || u.sub_until === 'always' || (u.subscription && !u.sub_stop)) return no('You already have a subscription.', 409); if (u.subscription) return no('Your subscription is still running. You can subscribe again when it has ended.', 409);
    if (this.limited('sub:' + u.id, 10, HOUR)) return no('Too many attempts. Please try again in an hour.', 429);
    try {
      if (u.sub_session) { const s = await this.stripe('checkout/sessions/' + u.sub_session); if (s.status === 'open' && s.url) return json({ ok: true, url: s.url }); await this.settleSub(u); if (this.byId(u.id).subscription) return json({ ok: true, again: true }); }
      let cu = u.customer; if (!cu) { cu = (await this.stripe('customers', { email: u.email, name: `${u.first} ${u.last}`, metadata: { student: u.id } }, 'POST', `customer-${u.id}-${u.created}`)).id; this.sql.exec('UPDATE users SET customer = ? WHERE id = ?', cu, u.id); }
      const s = await this.stripe('checkout/sessions', { mode: 'subscription', customer: cu, line_items: { 0: { quantity: 1, price_data: { currency: 'sek', unit_amount: m, recurring: { interval: 'month' }, product_data: { name: 'Hatha Yogashale subscription', description: 'Meetings you host have no time limit. Paid monthly until you end it.' } } } }, expires_at: Math.floor((Date.now() + HOLD) / 1000), success_url: `${origin}/meet/?pay=done`, cancel_url: `${origin}/meet/?pay=back` });
      this.sql.exec('UPDATE users SET sub_session = ? WHERE id = ?', s.id, u.id); await this.wake(120_000); return json({ ok: true, url: s.url });
    } catch (e) { console.log('subscribe:', e.message); return no('The payment page could not be opened. Nothing was paid. Please try again in a moment.', 502); }
  },
  async settleSub(u, release) {
    if (release) try { await this.stripe(`checkout/sessions/${u.sub_session}/expire`, {}, 'POST'); } catch (e) { if (!e.http) throw e; }
    const s = await this.stripe('checkout/sessions/' + u.sub_session);
    if (s.status === 'complete' && s.subscription) { this.sql.exec('UPDATE users SET subscription = ?, sub_session = NULL, sub_start = ?, sub_stop = 0, sub_seen = 0 WHERE id = ?', s.subscription, Date.now(), u.id); await this.renew(this.byId(u.id)); } else if (s.status === 'expired') this.sql.exec('UPDATE users SET sub_session = NULL WHERE id = ?', u.id);
  },
  /** Reads the paid period from Stripe. */
  async renew(u) {
    const s = await this.stripe('subscriptions/' + u.subscription), end = new Date(s.current_period_end * 1000).toISOString().slice(0, 10), ok = ['active', 'trialing'].includes(s.status);
    this.sql.exec('UPDATE users SET sub_seen = ?, sub_stop = ? WHERE id = ?', Date.now(), s.cancel_at_period_end ? 1 : 0, u.id);
    if (ok && u.sub_until !== 'always' && !(u.sub_until > end)) this.sql.exec('UPDATE users SET sub_until = ? WHERE id = ?', end, u.id); if (['canceled', 'incomplete_expired'].includes(s.status)) this.sql.exec('UPDATE users SET subscription = NULL WHERE id = ?', u.id);
  },
  /** Looks at Stripe again when the paid time has run out. */
  async fresh(u) { if (!u?.subscription || !this.payOn || this.member(u) || Date.now() - (u.sub_seen || 0) < 600_000) return u; try { await this.renew(u); } catch (e) { this.sql.exec('UPDATE users SET sub_seen = ? WHERE id = ?', Date.now() - 540_000, u.id); console.log('renew:', e.message); } return this.byId(u.id); },
  /** The 14 days in which a consumer may withdraw: ends at once, and the payment goes back. */
  async withdraw(u) {
    if (!u.subscription || !this.payOn) return no('There is no subscription to end.', 404); if (!u.sub_start || Date.now() - u.sub_start > WITHDRAW_DAYS * DAY) return no('The 14 days are over. You can still end the subscription for the next month.', 409);
    try { const s = await this.stripe(`subscriptions/${u.subscription}?expand[]=latest_invoice`), pi = s.latest_invoice?.payment_intent; if (pi) try { await this.stripe('refunds', { payment_intent: pi }, 'POST', 'withdraw-' + u.subscription); } catch (e) { if (e.code !== 'charge_already_refunded') throw e; } if (s.status !== 'canceled') await this.stripe('subscriptions/' + u.subscription, null, 'DELETE'); } catch (e) { console.log('withdraw:', e.message); return no('The payment service did not answer. Please try again in a moment.', 502); }
    this.sql.exec('UPDATE users SET subscription = NULL, sub_until = NULL, sub_start = NULL, sub_stop = 0 WHERE id = ?', u.id); return json({ ok: true });
  },

  // ---------- account ----------
  myBookings(uid) { return this.sql.exec('SELECT c.title, c.start, c.minutes, b.state, b.price, b.paid, b.refund, b.created FROM bookings b JOIN classes c ON c.id = b.class_id WHERE b.uid = ? ORDER BY c.start', uid).toArray().map((r) => ({ ...r, start: new Date(r.start).toISOString(), price: r.price / 100, currency: 'SEK', paid: !!r.paid })); },
  /** Before an account is deleted: no more payments, places given back. Answers an error text when that is not possible. */
  async closeBookings(u) {
    if (u.teacher && this.sql.exec('SELECT COUNT(*) AS n FROM classes WHERE uid = ? AND cancelled = 0 AND start > ?', u.id, Date.now()).one().n) return 'You still have classes in the calendar. Please cancel them first.';
    if (u.sub_session && this.payOn) try { await this.settleSub(u, true); u = this.byId(u.id); } catch { return 'The payment service did not answer. Please try again in a moment.'; }
    if (u.subscription) { if (!this.payOn) return 'Your subscription could not be ended. Please contact the school.'; try { await this.stripe('subscriptions/' + u.subscription, null, 'DELETE'); } catch (e) { if (e.http !== 404) return 'Your subscription could not be ended. Please try again in a moment.'; } this.sql.exec('UPDATE users SET subscription = NULL WHERE id = ?', u.id); }
    for (const k of this.sql.exec("SELECT b.*, c.start AS start FROM bookings b JOIN classes c ON c.id = b.class_id WHERE b.uid = ? AND b.state != 'cancelled' AND c.start > ?", u.id, Date.now()).toArray()) { const r = await this.drop(k, k.start - Date.now() >= CANCEL_HOURS * HOUR); if (r.error) return r.error; }
    this.sql.exec("DELETE FROM bookings WHERE uid = ? AND refund NOT IN ('due', 'hand')", u.id); this.sql.exec('UPDATE bookings SET uid = 0 WHERE uid = ?', u.id); return null;
  },
};
