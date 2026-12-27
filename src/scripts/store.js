// On-device learning record. No account, no server: it stays in this browser.
const KEY = 'hys-learning-v1';
const blank = { done: {}, saved: {}, enrolled: {}, quiz: {}, sessions: [], open: {}, cert: {} };
let mem = { ...blank };
export function read() { try { return { ...blank, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { return mem; } }
export function write(fn) { const s = read(); fn(s); mem = s; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch {} return s; }
export function clear() { mem = structuredClone(blank); try { localStorage.removeItem(KEY); } catch {} }
export const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
let ac;
export function bell(low) { try { ac ??= new AudioContext(); ac.resume(); [1, 2.76, 5.4].forEach((m, i) => { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = (low ? 262 : 392) * m; g.gain.setValueAtTime(0.16 / (i + 1), ac.currentTime); g.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + 2.4 / (i + 1)); o.connect(g).connect(ac.destination); o.start(); o.stop(ac.currentTime + 2.5); }); } catch {} }
export function wake() { let l; const on = async () => { try { l = await navigator.wakeLock?.request('screen'); } catch {} }; const again = () => { if (document.visibilityState === 'visible') on(); }; document.addEventListener('visibilitychange', again); on(); return () => { document.removeEventListener('visibilitychange', again); try { l?.release(); } catch {} }; }
