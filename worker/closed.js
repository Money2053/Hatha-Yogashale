// The front door while the school is being built: everything is closed except the āsana pages and the sign-up (account, terms, privacy).
//   SITE_PASSWORD  a secret in Cloudflare, at least 10 characters. Without it nobody gets in: the site stays closed.
//   SITE_LOCK      a variable in Cloudflare. The value "off" opens the whole site again. The rules of /manage/ are not touched.
// Whoever gives the password gets a signed cookie for 30 days. A new password ends all earlier cookies.
const DAYS = 30, NAME = '__Host-hys_door', enc = new TextEncoder();
// An account alone opens no lesson: the door stays shut for it until the school opens.
const OPEN = [/^\/practice\/asana(\/|$)/, /^\/(account|terms|privacy)\/?$/, /^\/api\/auth\/(me|signup|login|logout|verify|forgot|reset)$/, /^\/api\/account\/(resend|password|code|delete|export|profile|learning)$/], FILES = ['/favicon.svg', '/share.png', '/robots.txt'];
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
const sign = async (key, text) => hex(await crypto.subtle.sign('HMAC', await crypto.subtle.importKey('raw', enc.encode(key), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), enc.encode(text)));
const same = async (a, b) => { const k = crypto.getRandomValues(new Uint8Array(32)), q = await crypto.subtle.importKey('raw', k, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']); return crypto.subtle.verify('HMAC', q, await crypto.subtle.sign('HMAC', q, enc.encode(a)), enc.encode(b)); };
const secret = (env) => { const s = String(env.SITE_PASSWORD || ''); return s.length >= 10 ? s : ''; };
const clean = (p) => { try { p = decodeURIComponent(p); } catch { return '/?'; } return p.replace(/\/{2,}/g, '/'); };
const next = (x) => (/^\/(?![/\\])[\w/.?=&%#-]*$/.test(x || '') && !x.startsWith('/api/') ? x : '/');
const HEAD = { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex', 'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY', 'referrer-policy': 'same-origin', 'content-security-policy': "default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'" };
const page = (to, note = '', status = 403, ready = true) => new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Hatha Yogashale</title><link rel="icon" href="/favicon.svg"><style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;background:#F6F2E9;color:#29332E;font:17px/1.6 system-ui,sans-serif}main{width:100%;max-width:440px}h1{font:600 2.4rem/1.1 Georgia,serif;color:#263F34;margin:0 0 14px}p{margin:0 0 18px}form{margin:26px 0;padding:20px;background:#fff;border:1px solid #E1DACE;border-radius:12px}label{display:block;font-weight:600;margin-bottom:8px}input{width:100%;height:48px;font:inherit;padding:0 12px;border:1px solid #8a8f88;border-radius:6px;margin-bottom:14px}button,.b{display:inline-block;min-height:48px;padding:11px 22px;font:600 1rem/1.5 system-ui,sans-serif;border:1.5px solid #263F34;border-radius:6px;background:#263F34;color:#fff;cursor:pointer;text-decoration:none}.b{background:none;color:#263F34}.n{color:#8A2F1B;font-weight:600}:focus-visible{outline:3px solid #B89B6A;outline-offset:2px}</style></head><body><main>
<h1>Hatha Yogashale</h1><p>We are still preparing this part of the school. It will open when it is ready.</p><p><a class="b" href="/practice/asana/">Open the āsana practice</a></p>
${ready ? `<form method="post" action="/api/unlock"><input type="hidden" name="next" value="${to.replace(/&/g, '&amp;').replace(/"/g, '&quot;')}">${note && `<p class="n" role="alert">${note}</p>`}<label for="pw">Password</label><input id="pw" name="password" type="password" autocomplete="current-password" maxlength="200" required><button>Open</button></form>` : ''}</main></body></html>`, { status, headers: HEAD });

// When the account database does not answer (Cloudflare's daily allowance, for example), wrong passwords are counted here instead.
const tries = new Map();
const slow = (ip) => { const now = Date.now(), t = (tries.get(ip) || []).filter((x) => now - x < 900_000); t.push(now); if (tries.size > 5000) tries.clear(); tries.set(ip, t); return t.length > 5; };
export const doorOn = (env) => String(env.SITE_LOCK || '').trim().toLowerCase() !== 'off';

/** Returns an answer when the door is closed for this request, or null when it may go on. `db` is the AccountStore. */
export async function closed(request, env, db) {
  if (!doorOn(env)) return null;
  const url = new URL(request.url), p = clean(url.pathname), key = secret(env), cookie = request.headers.get('Cookie') || '';
  if (p === '/api/unlock') {
    if (request.method !== 'POST') return Response.redirect(new URL('/', url), 303);
    let from = ''; try { from = new URL(request.headers.get('Origin')).host; } catch {} if (from !== url.host) return page('/', 'Please try again from this page.');
    const f = await request.formData().catch(() => new FormData()), to = next(String(f.get('next') || '/')); if (!key) return page(to, '', 403, false);
    const ip = request.headers.get('CF-Connecting-IP') || 'local'; let many; try { many = await db.limited('door:' + ip, 10, 900_000); } catch (e) { console.log('door', e.message); many = slow(ip); }
    if (many) return page(to, 'Too many attempts. Please wait 15 minutes.', 429);
    if (!(await same(String(f.get('password') || '').slice(0, 200), key))) return page(to, 'That password is not correct.');
    const end = Date.now() + DAYS * 864e5; return new Response(null, { status: 303, headers: { location: to, 'cache-control': 'no-store', 'set-cookie': `${NAME}=${end}.${await sign(key, 'door:' + end)}; Path=/; Max-Age=${DAYS * 86400}; HttpOnly; Secure; SameSite=Lax` } });
  }
  if (FILES.includes(p) || (OPEN.some((r) => r.test(p)) && !/(^|\/)\.{1,2}(\/|$)|[\\%]/.test(p))) return null;
  const c = new RegExp(`(?:^|;\\s*)${NAME}=(\\d{13})\\.([0-9a-f]{64})(?:;|$)`).exec(cookie);
  if (key && c && +c[1] > Date.now() && (await same(await sign(key, 'door:' + c[1]), c[2]))) return null;
  if (/hys_session=/.test(cookie)) { try { if ((await db.viewer(cookie))?.admin) return null; } catch (e) { console.log('door', e.message); } }
  if (p.startsWith('/api/')) return Response.json({ error: 'This part of the school is not open yet.' }, { status: 403, headers: { 'cache-control': 'no-store' } });
  if (/\.[a-z0-9]{2,5}$/i.test(p) && !/\.html$/i.test(p)) return new Response('Not open yet', { status: 403, headers: { 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
  return page(next(url.pathname + url.search), '', 403, !!key);
}
