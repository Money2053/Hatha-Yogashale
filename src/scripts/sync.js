// Keeps the learning record in step with the student's account. Does nothing for visitors without an account.
import { read, put } from './store.js';
const K = 'hys-account';
export const account = () => { try { return JSON.parse(localStorage.getItem(K) || 'null'); } catch { return null; } };
const set = (a) => { try { a ? localStorage.setItem(K, JSON.stringify(a)) : localStorage.removeItem(K); } catch {} document.documentElement.classList.toggle('member', !!a); };
const mark = (p) => { const a = account(); if (a) set({ ...a, ...p }); };
export const api = async (path, method = 'GET', body) => {
  let r; try { r = await fetch('/api/' + path, { method, credentials: 'same-origin', ...(body ? { headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) } : {}) }); } catch { return { status: 0, error: 'No connection. Please check your internet and try again.' }; }
  const j = (r.headers.get('content-type') || '').includes('json') ? await r.json().catch(() => ({})) : { error: 'The server did not answer. Please try again in a moment.' }; return { ...j, status: r.status };
};
/** Both records together: nothing that was completed on either device is lost. */
export function merge(a, b) {
  const o = { ...b, ...a }, time = (x) => (typeof x === 'number' ? x : x?.at || 0);
  for (const k of ['done', 'saved', 'enrolled', 'cert']) { o[k] = { ...b[k] }; for (const [i, v] of Object.entries(a[k] || {})) o[k][i] = !(i in o[k]) || time(v) < time(o[k][i]) || (v?.name && !o[k][i]?.name) ? v : o[k][i]; }
  o.open = { ...b.open }; for (const [i, v] of Object.entries(a.open || {})) o.open[i] = Math.max(v, o.open[i] || 0);
  o.quiz = { ...b.quiz }; for (const [i, v] of Object.entries(a.quiz || {})) { const w = o.quiz[i]; o.quiz[i] = !w ? v : { ...(v.at > w.at ? v : w), best: Math.max(v.best, w.best) }; }
  o.sessions = [...new Map([...(b.sessions || []), ...(a.sessions || [])].map((x) => [JSON.stringify(x), x])).values()]; return o;
}
let busy = null, again = false, timer;
/** Sends changes to the account, or loads a newer record from it. */
export function sync() { if (busy) { again = true; return busy; } return (busy = run().finally(() => { busy = null; if (again) { again = false; sync(); } })); }
async function run() {
  let a = account(); if (!a) return true;
  for (let n = 0; n < 4; n++) {
    a = account(); if (!a) return true;
    if (!a.dirty || !a.base) { // look at the account first
      const r = await api('account/learning'); if (r.status === 401) { set(null); return false; } if (r.status !== 200) return false;
      a = account(); if (!a) return true;
      if (r.value && r.updated !== a.base && a.dirty !== 'clear') put(a.dirty ? merge(read(), r.value) : r.value);
      mark({ base: r.updated }); if (!a.dirty) return true; a = account();
    }
    const was = a.dirty, stamp = a.stamp, r = await api('account/learning', 'PUT', { value: read(), base: a.base });
    if (r.status === 200) { a = account(); mark({ base: r.updated, dirty: a?.stamp === stamp ? false : a.dirty }); if (a?.stamp === stamp) return true; continue; }
    if (r.status === 401) { set(null); return false; } if (r.status !== 409) return false;
    const g = await api('account/learning'); if (g.status !== 200) return false; if (was !== 'clear' && g.value) put(merge(read(), g.value)); mark({ base: g.updated });
  }
  return false;
}
export function signedIn(user) { const a = account(); set({ email: user.email, base: a?.email === user.email ? a.base : 0, dirty: a?.email === user.email ? a.dirty : 'change', stamp: Date.now() }); return sync(); }
export const forget = () => set(null);
document.addEventListener('hys:record', (e) => { const a = account(); if (!a) return; mark({ dirty: a.dirty === 'clear' && e.detail !== 'clear' ? 'clear' : e.detail, stamp: Date.now() + Math.random() }); clearTimeout(timer); timer = setTimeout(sync, 700); });
if (account() && !location.pathname.startsWith('/account/')) sync();
