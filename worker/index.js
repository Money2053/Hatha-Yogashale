// Hatha Yogashale on Cloudflare Workers. The website is static files from dist/; this Worker answers /api/* only.
//   /api/auth/*, /api/account/*, /api/accounts   student accounts   (worker/accounts.js)
//   /api/book*                                   class calendar, bookings, payments (worker/book.js)
//   /api/manage*                                 the admin: who may see what (worker/control.js), and the gate before every page
//   /api/unlock                                  the front door while the school is being built (worker/closed.js)
//   /api/yogi*                                   the AI assistant   (worker/yogi.js)
//   /api/meet*                                   live meetings      (worker/meet.js)
import { accounts, AccountStore } from './accounts.js';
import { yogi, YogiStore } from './yogi.js';
import { meet, MeetRoom } from './meet.js';
import { gate } from './control.js';
import { store } from './accounts.js';
import { closed, doorOn } from './closed.js';
export { AccountStore, YogiStore, MeetRoom };
/** Sends the asked-for part of a sound file. iPhones play long recordings only from a server that can do this. */
async function part(request, r) {
  const m = (request.headers.get('Range') || '').match(/^bytes=(\d*)-(\d*)$/); if (r.status !== 200) return r; const h = new Headers(r.headers); h.set('Accept-Ranges', 'bytes');
  if (!m || (!m[1] && !m[2]) || request.method !== 'GET') return new Response(r.body, { status: 200, headers: h });
  const b = await r.arrayBuffer(), n = b.byteLength, from = m[1] ? +m[1] : Math.max(0, n - +m[2]), to = m[1] && m[2] ? Math.min(+m[2], n - 1) : n - 1;
  if (from >= n || from > to) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${n}` } });
  h.set('Content-Range', `bytes ${from}-${to}/${n}`); h.set('Content-Length', String(to - from + 1)); h.delete('Content-Encoding'); return new Response(b.slice(from, to + 1), { status: 206, headers: h });
}
export default {
  async fetch(request, env, ctx) {
    const p = new URL(request.url).pathname;
    try { const shut = await closed(request, env, store(env)); if (shut) return shut; } catch (e) { console.log('door:', e.message); return new Response('Please try again in a moment.', { status: 503, headers: { 'retry-after': '5' } }); } // never open by mistake
    try {
      if (/^\/api\/(auth|account|accounts|book|manage)(\/|$)/.test(p)) return await accounts(request, env);
      if (/^\/api\/yogi(\/|$)/.test(p)) return await yogi(request, env, ctx);
      if (/^\/api\/meet(\/|$)/.test(p)) return await meet(request, env);
      if (p.startsWith('/api/')) return Response.json({ error: 'Not found.' }, { status: 404 });
    } catch (e) { console.log('worker:', e.stack || e.message); return Response.json({ error: 'Something went wrong. Please try again.' }, { status: 500 }); }
    return gate(request, env, store(env), async (q) => (/^\/(nidra(-sound)?|surya\/voice)\//.test(p) ? part(q, await env.ASSETS.fetch(q)) : env.ASSETS.fetch(q)), doorOn(env));
  },
};
