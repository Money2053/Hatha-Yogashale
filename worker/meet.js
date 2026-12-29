// Live meetings: one Durable Object per room, kept in the EU. It introduces people to each other and enforces the rules
// (waiting room, host controls, time limit). Picture and sound never pass through it: they go encrypted between the
// participants. Chat is passed on and not stored.
//
//   GET    /api/meet             who am I, my plan, my meetings
//   POST   /api/meet             new meeting {title, at}
//   DELETE /api/meet             {code}
//   GET    /api/meet/room/CODE   WebSocket
//
// Optional secrets (Cloudflare dashboard > Realtime > TURN) for people behind strict firewalls:
//   TURN_KEY_ID, TURN_KEY_API_TOKEN
import { DurableObject } from 'cloudflare:workers';
import { store } from './accounts.js';

export const FREE_MINUTES = 60, MAX_PEOPLE = 8, CODE = /^[a-z]{3}-[a-z]{4}-[a-z]{3}$/;
const json = (b, status = 200) => Response.json(b, { status, headers: { 'cache-control': 'no-store' } });
const clip = (v, n) => String(v ?? '').replace(/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, ' ').trim().slice(0, n);
const room = (env, code) => { const ns = env.ACCOUNTS_EU === '0' ? env.ROOMS : env.ROOMS.jurisdiction('eu'); return ns.get(ns.idFromName(code)); };

export async function meet(request, env) {
  const url = new URL(request.url), cookie = request.headers.get('Cookie') || '', m = request.method, db = store(env);
  const origin = request.headers.get('Origin'); let own = false; try { own = new URL(origin).host === url.host; } catch {}
  const code = url.pathname.match(/^\/api\/meet\/room\/([a-z-]+)$/)?.[1];
  if (code) {
    if (request.headers.get('Upgrade') !== 'websocket') return json({ error: 'Not found.' }, 404);
    if (!own) return json({ error: 'Request refused.' }, 403);
    const x = CODE.test(code) ? await db.meetJoin(cookie, code) : null;
    // a socket is opened even when the meeting does not exist, so that the page can say so
    const h = new Headers(request.headers); h.set('x-meet', encodeURIComponent(JSON.stringify(x || { none: true }))); h.delete('Cookie');
    return room(env, x && !x.refuse ? code : 'none').fetch(new Request(request.url, { headers: h }));
  }
  if (url.pathname !== '/api/meet') return json({ error: 'Not found.' }, 404);
  if (m === 'GET') return json({ ...(await db.meetMine(cookie)), freeMinutes: FREE_MINUTES, maxPeople: +env.MEET_MAX || MAX_PEOPLE });
  if (!own) return json({ error: 'Request refused.' }, 403);
  if (!/application\/json/.test(request.headers.get('content-type') || '')) return json({ error: 'Send JSON.' }, 415);
  const b = await request.json().catch(() => null); if (!b || typeof b !== 'object') return json({ error: 'Send JSON.' }, 400);
  if (m === 'POST') { const r = await db.meetNew(cookie, clip(b.title, 80), typeof b.at === 'string' && !Number.isNaN(Date.parse(b.at)) ? new Date(b.at).toISOString() : null); return json(r, r.status || 200); }
  if (m === 'DELETE') { const r = await db.meetDelete(cookie, String(b.code)); if (r.ok) await room(env, String(b.code)).close('deleted'); return json(r, r.status || 200); }
  return json({ error: 'Not found.' }, 404);
}

export class MeetRoom extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.max = +env.MEET_MAX || MAX_PEOPLE; this.rate = new Map();
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
    ctx.blockConcurrencyWhile(async () => { this.r = (await ctx.storage.get('r')) || null; });
  }
  fresh() { return { startedAt: 0, endsAt: 0, emptyAt: 0, locked: false, waiting: true, spotlight: '', quiet: false, chat: true, share: true, keys: {} }; }
  async save() { await this.ctx.storage.put('r', this.r); }
  all(skip) { return this.ctx.getWebSockets().filter((w) => w !== skip && w.readyState === 1).map((w) => [w, w.deserializeAttachment()]); }
  inside(skip) { return this.all(skip).filter(([, p]) => p?.in); }
  find(id) { return this.all().find(([, p]) => p?.id === id); }
  send(ws, m) { try { ws.send(JSON.stringify(m)); } catch {} }
  tell(m, skip) { for (const [w] of this.inside(skip)) this.send(w, m); }
  hosts(m, skip) { for (const [w, p] of this.inside(skip)) if (p.host || p.co) this.send(w, m); }
  pub(p) { return { id: p.id, name: p.name, host: p.host, co: p.co, mic: p.mic, cam: p.cam, hand: p.hand, screen: p.screen, guest: !p.uid }; }
  info() { const { startedAt, endsAt, locked, waiting, spotlight, quiet, chat, share } = this.r; return { startedAt, endsAt, locked, waiting, spotlight, quiet, chat, share, now: Date.now() }; }
  queue(skip) { this.hosts({ t: 'queue', list: this.all(skip).filter(([, p]) => p && p.wait).map(([, p]) => ({ id: p.id, name: p.name, guest: !p.uid })) }, skip); }

  async fetch(request) {
    const x = JSON.parse(decodeURIComponent(request.headers.get('x-meet') || '%7B%7D')), [client, server] = Object.values(new WebSocketPair());
    if (x.refuse) { server.accept(); server.send(JSON.stringify({ t: 'over', why: x.refuse })); server.close(4004, 'refused'); return new Response(null, { status: 101, webSocket: client }); }
    if (x.none || !x.host) { server.accept(); server.send(JSON.stringify({ t: 'over', why: 'none' })); server.close(4004, 'none'); return new Response(null, { status: 101, webSocket: client }); }
    if (this.ctx.getWebSockets().length > 60) { server.accept(); server.send(JSON.stringify({ t: 'over', why: 'full' })); server.close(4003, 'full'); return new Response(null, { status: 101, webSocket: client }); }
    this.ctx.acceptWebSocket(server);
    server.serializeAttachment({ id: crypto.randomUUID().slice(0, 8), uid: x.user?.id || 0, known: x.user?.name || '', host: !!x.user && x.user.id === x.host.id, title: x.title, member: x.host.member, name: '', in: false, wait: false, co: false, mic: false, cam: false, hand: 0, screen: false });
    return new Response(null, { status: 101, webSocket: client });
  }

  async webSocketMessage(ws, raw) {
    if (typeof raw !== 'string' || raw.length > 60_000) return;
    const now = Date.now(), k = this.rate.get(ws) || { at: now, n: 0 }; if (now - k.at > 5000) { k.at = now; k.n = 0; } if (++k.n > 400) return; this.rate.set(ws, k);
    let m; try { m = JSON.parse(raw); } catch { return; } const p = ws.deserializeAttachment(); if (!m || !p) return;
    if (m.t === 'hello' && !p.in && !p.wait) return this.hello(ws, p, m);
    if (m.t === 'leave') { ws.close(1000, 'left'); return this.gone(ws, p); }
    if (!p.in) return;
    const boss = p.host || p.co, set = () => ws.serializeAttachment(p);
    switch (m.t) {
      case 'sig': { const to = this.find(String(m.to)); if (to?.[1].in) this.send(to[0], { t: 'sig', from: p.id, d: m.d }); return; }
      case 'state': for (const f of ['mic', 'cam', 'screen']) if (typeof m[f] === 'boolean') p[f] = m[f]; if ('hand' in m) p.hand = m.hand ? p.hand || now : 0; if (p.screen && !this.r.share && !boss) p.screen = false; set(); return this.tell({ t: 'state', p: this.pub(p) });
      case 'chat': { const text = String(m.text ?? '').replace(/[\u0000-\u0009\u000b-\u001f]/g, '').trim().slice(0, 1500); if (!text || (!this.r.chat && !boss)) return; const line = { t: 'chat', from: p.id, name: p.name, text, at: now }; if (!m.to) return this.tell(line); const to = this.find(String(m.to)); if (to?.[1].in) { line.to = to[1].name; this.send(to[0], line); this.send(ws, line); } return; }
      case 'react': if (['🙏', '👏', '👍', '❤️', '😊', '🎉'].includes(m.e)) this.tell({ t: 'react', from: p.id, e: m.e }); return;
    }
    if (!boss) return; const at = m.id ? this.find(String(m.id)) : null, q = at?.[1];
    switch (m.t) {
      case 'admit': if (q?.wait) await this.enter(at[0], q); return;
      case 'admitall': for (const [w, a] of this.all()) if (a?.wait) await this.enter(w, a); return;
      case 'deny': if (q?.wait) { this.send(at[0], { t: 'over', why: 'denied' }); at[0].close(4001, 'denied'); this.gone(at[0], q); } return;
      case 'remove': if (q?.in && !q.host && q.id !== p.id) { for (const [key, v] of Object.entries(this.r.keys)) if (v.id === q.id) delete this.r.keys[key]; await this.save(); this.send(at[0], { t: 'over', why: 'removed' }); at[0].close(4001, 'removed'); this.gone(at[0], q); } return;
      case 'mute': if (q?.in) this.send(at[0], { t: 'mute', by: p.name }); return;
      case 'unmute': if (q?.in) this.send(at[0], { t: 'askmic', by: p.name }); return;
      case 'muteall': for (const [w, a] of this.inside(ws)) if (!a.host) this.send(w, { t: 'mute', by: p.name }); return;
      case 'hands': for (const [w, a] of this.inside()) if (a.hand) { a.hand = 0; w.serializeAttachment(a); this.tell({ t: 'state', p: this.pub(a) }); } return;
      case 'cohost': if (p.host && q?.in && !q.host) { q.co = !!m.on; at[0].serializeAttachment(q); for (const v of Object.values(this.r.keys)) if (v.id === q.id) v.co = q.co; await this.save(); this.tell({ t: 'state', p: this.pub(q) }); this.queue(); } return;
      case 'room': for (const f of ['locked', 'waiting', 'quiet', 'chat', 'share']) if (typeof m[f] === 'boolean') this.r[f] = m[f]; if ('spotlight' in m) this.r.spotlight = this.find(String(m.spotlight))?.[1].in ? String(m.spotlight) : ''; await this.save(); this.tell({ t: 'room', room: this.info() }); if (m.share === false) for (const [w, a] of this.inside()) if (a.screen && !a.host && !a.co) { a.screen = false; w.serializeAttachment(a); this.tell({ t: 'state', p: this.pub(a) }); } if (m.waiting === false) for (const [w, a] of this.all()) if (a?.wait) await this.enter(w, a); return;
      case 'end': if (p.host) await this.close('ended'); return;
    }
  }
  async hello(ws, p, m) {
    p.name = (clip(m.name, 40) || p.known || 'Guest'); p.mic = !!m.mic; p.cam = !!m.cam; ws.serializeAttachment(p);
    const now = Date.now(), live = this.inside(ws).length; this.r ||= this.fresh();
    // a meeting that everybody left more than ten minutes ago is over; the next one starts from the beginning
    if (!live && (this.r.startedAt === 0 || !this.r.emptyAt || now - this.r.emptyAt > 600_000 || (this.r.endsAt && now >= this.r.endsAt))) this.r = { ...this.fresh(), waiting: this.r.waiting };
    const back = typeof m.key === 'string' && this.r.keys[m.key]; if (back) { p.co = !!back.co; ws.serializeAttachment(p); delete this.r.keys[m.key]; }
    if (p.host || (back && this.r.startedAt)) return this.enter(ws, p);
    if (this.r.locked && live) { this.send(ws, { t: 'over', why: 'locked' }); return ws.close(4003, 'locked'); }
    const started = live > 0; if (started && !this.r.waiting) return this.enter(ws, p);
    p.wait = true; ws.serializeAttachment(p); this.send(ws, { t: 'wait', title: p.title, why: started ? 'approval' : 'host' }); this.queue();
  }
  async enter(ws, p) {
    if (this.inside(ws).length >= this.max + (p.host ? 1 : 0)) { if (p.wait) { this.hosts({ t: 'note', text: `The meeting is full. ${this.max} people can take part at once.` }); return; } this.send(ws, { t: 'over', why: 'full' }); return ws.close(4003, 'full'); }
    const now = Date.now(); if (!this.r.startedAt) this.r.startedAt = now;
    // the host's plan decides: one hour without a subscription, no limit with one
    if (p.host || !this.r.limitSet) { this.r.endsAt = p.member ? 0 : this.r.startedAt + (+this.env.MEET_FREE_SECONDS || FREE_MINUTES * 60) * 1000; this.r.limitSet = true; if (this.r.endsAt) await this.ctx.storage.setAlarm(this.r.endsAt); else await this.ctx.storage.deleteAlarm(); }
    p.wait = false; p.in = true; p.hand = 0; p.screen = false; const quiet = this.r.quiet && !p.host; if (quiet) p.mic = false; ws.serializeAttachment(p);
    const key = crypto.randomUUID(); this.r.keys[key] = { id: p.id, co: p.co }; this.r.emptyAt = 0; await this.save();
    const ice = await this.ice();
    this.send(ws, { t: 'in', me: this.pub(p), key, title: p.title, people: this.inside().map(([, a]) => this.pub(a)), room: this.info(), ice, quiet, max: this.max });
    this.tell({ t: 'join', p: this.pub(p) }, ws); this.tell({ t: 'room', room: this.info() }, ws); this.queue();
    if (p.host) for (const [w, a] of this.all()) if (a?.wait) { if (this.r.waiting) this.send(w, { t: 'wait', title: a.title, why: 'approval' }); else await this.enter(w, a); }
  }
  async ice() {
    const base = [{ urls: ['stun:stun.cloudflare.com:3478'] }], { TURN_KEY_ID: id, TURN_KEY_API_TOKEN: tok } = this.env; if (!id || !tok) return base;
    if (this.turn && this.turn.until > Date.now()) return this.turn.v;
    try { const r = await fetch(`https://rtc.live.cloudflare.com/v1/turn/keys/${id}/credentials/generate-ice-servers`, { method: 'POST', headers: { authorization: `Bearer ${tok}`, 'content-type': 'application/json' }, body: JSON.stringify({ ttl: 86400 }) }); if (!r.ok) throw new Error('turn ' + r.status); const v = (await r.json()).iceServers; this.turn = { v: Array.isArray(v) ? v : [v], until: Date.now() + 6 * 3600_000 }; return this.turn.v; } catch (e) { console.log('meet:', e.message); return base; }
  }
  gone(ws, p) {
    if (!p || p.left) return; const was = p.in; p.left = true; p.in = p.wait = false; try { ws.serializeAttachment(p); } catch {} this.rate.delete(ws);
    if (was) { this.tell({ t: 'left', id: p.id, name: p.name }, ws); if (this.r?.spotlight === p.id) { this.r.spotlight = ''; this.tell({ t: 'room', room: this.info() }, ws); } if (this.r && !this.inside(ws).length) this.r.emptyAt = Date.now(); if (this.r) this.ctx.waitUntil(this.save()); }
    this.queue(ws);
  }
  webSocketClose(ws) { this.gone(ws, ws.deserializeAttachment()); try { ws.close(); } catch {} }
  webSocketError(ws) { this.gone(ws, ws.deserializeAttachment()); }
  async alarm() { if (this.r?.endsAt && Date.now() >= this.r.endsAt - 500) await this.close('limit'); }
  async close(why) { for (const [w, p] of this.all()) { this.send(w, { t: 'over', why }); if (p) { p.left = true; p.in = p.wait = false; w.serializeAttachment(p); } w.close(4000, why); } this.r = null; await this.ctx.storage.deleteAlarm(); await this.ctx.storage.deleteAll(); }
}
