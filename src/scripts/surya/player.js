// Guides the rounds: mantra, then twelve postures, with the yogi, the words and the voice on one clock.
import { yogi, START } from './body.js'; import { write, today, wake } from '../store.js'; import S from '../../data/surya.json';
const $ = (i) => document.getElementById(i), R = $('sn'), cv = $('sc'), K = 'hys-surya', P = S.positions, BR = { in: 'Breathe in', out: 'Breathe out' }, INTRO = 2, MANTRA = 8.1;
let Y = null, view = { yaw: 0.35, pitch: START.pitch }, want = null, on = false, t = 0, last = 0, seg = -1, free = 0, sleep, ended = false, moved = null, drawn = '';
let pref = { spd: 'medium', rn: '12', vc: 'male', sd: 'all' }; try { pref = { ...pref, ...JSON.parse(localStorage.getItem(K) || '{}') }; } catch {}
const radio = () => R.querySelector('[name=spd]:checked')?.value || 'medium', keep = () => { try { localStorage.setItem(K, JSON.stringify({ spd: radio(), rn: $('rn').value, vc: $('vc').value, sd: $('sd').value })); } catch {} };
if (S.speeds[pref.spd]) R.querySelector(`[value=${pref.spd}]`).checked = true; for (const k of ['rn', 'vc', 'sd']) { $(k).value = pref[k]; if (!$(k).value) $(k).selectedIndex = 0; }

// ---------- sound: one player, clips fetched ahead ----------
const au = new Audio(), clips = new Map(); au.preload = 'auto';
const url = (n) => { const k = `${$('vc').value}/${n}`; if (!clips.has(k)) clips.set(k, fetch(`/surya/voice/${k}.mp3`).then((r) => { if (!r.ok) throw new Error(r.status); return r.blob(); }).then((b) => URL.createObjectURL(b)).catch(() => { clips.delete(k); return null; })); return clips.get(k); };
let turn = 0; async function say(n, must) { const me = ++turn, u = await url(n); if (me !== turn || (!on && !must)) return; if (!u) return fail(); au.src = u; try { await au.play(); fail(''); } catch (e) { if (e.name !== 'AbortError') fail(); } }
const fail = (x = 'No sound could be played. Check your connection and the volume. The movement goes on.') => { $('se').textContent = x; $('se').hidden = !x; }, hush = () => { turn++; au.pause(); };
const right = (r) => r % 2 === 0, clip = (r, i) => `${radio()}-${i}${i === 4 || i === 9 ? (right(r) ? 'r' : 'l') : ''}`;
const ahead = (r) => { if ($('sd').value === 'off') return; url(`mantra-${(r % 12) + 1}`); if ($('sd').value === 'all') { url('slow-in'); url('slow-out'); } if ($('sd').value === 'all') for (let i = 2; i <= 12; i++) url(clip(r, i)); };

// ---------- the plan ----------
const plan = () => { const s = S.speeds[radio()], rounds = +$('rn').value, one = MANTRA + 11 * (s.move + s.hold); return { s, rounds, one, all: rounds * one }; };
const where = () => { const p = plan(), r = Math.min(p.rounds - 1, Math.floor(t / p.one)), x = t - r * p.one; if (x < MANTRA) return { r, i: 1, k: 1, x }; const y = x - MANTRA, n = p.s.move + p.s.hold, i = Math.min(10, Math.floor(y / n)); return { r, i: i + 2, k: Math.min(1, (y - i * n) / p.s.move), x: y - i * n }; };
// the breath: every posture has one, up to the end. Each entry is [in or out, from, to] in seconds; it never stands still.
const airs = (i) => { const { move: m, hold: h } = S.speeds[radio()], b = P[i - 1].breath, all = m + h; if (b === 'chant') return [['in', 0, INTRO], ['out', INTRO, MANTRA]]; const slow = radio() === 'slow', end = slow ? m : all, main = b === 'both' ? 'out' : b, a = b === 'both' ? [['in', 0, end * .32], ['out', end * .32, end]] : [[b, 0, end]]; if (slow) a.push([main === 'in' ? 'out' : 'in', m, m + h / 2], [main, m + h / 2, all]); return a; };
const air = (w) => { const a = airs(w.i), n = Math.max(0, a.findIndex((e) => w.x < e[2])), [d, s, e] = a[n], q = Math.min(1, Math.max(0, (w.x - s) / (e - s))), u = (1 - Math.cos(Math.PI * q)) / 2; return { n, d, lvl: d === 'in' ? u : 1 - u }; };
const line = (i, d, to) => { $('sb').textContent = `${i} of 12.${to ? ` Greeting to ${to}.` : ''} `; const b = document.createElement('b'); b.textContent = BR[d]; b.className = d; $('sb').append(b); };
const f = (x) => `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, '0')}`;
function words(w) {
  const p = P[w.i - 1], m = S.mantras[w.r % 12], n = plan().rounds; $('sr').textContent = `Round ${w.r + 1} of ${n}`; const [name, sa] = p.other && !right(w.r) ? p.other : [p.name, p.sa]; line(w.i, air(w).d, w.i === 1 && m.to); $('st').textContent = name; $('ss').textContent = sa; $('sh').textContent = p.how;
  $('sm').hidden = false; $('sm').children[0].textContent = m.deva; $('sm').children[1].textContent = m.iast; mark('pl', w.i); mark('ml', w.i > 1 ? 0 : (w.r % 12) + 1);
}
const mark = (l, n) => [...$(l).children].forEach((e, i) => e.classList.toggle('on', i === n - 1));
function paint() { const p = plan(); R.classList.toggle('run', on); $('si').style.width = `${Math.min(100, t / p.all * 100)}%`; $('tm').textContent = t > 0 && !ended ? `${f(p.all - t)} left` : `${p.rounds} ${p.rounds === 1 ? 'round' : 'rounds'}, about ${Math.max(1, Math.round(p.all / 60))} ${Math.round(p.all / 60) <= 1 ? 'minute' : 'minutes'}`; $('go').textContent = on ? 'Pause' : t > 0 && !ended ? 'Continue' : ended ? 'Start again' : 'Start'; $('re').hidden = on || !t || ended; $('nx').hidden = p.rounds < 2 || ended; $('nx').disabled = where().r >= p.rounds - 1; }

// ---------- the picture ----------
let full = false, slow = 0, cap = Math.min(2, devicePixelRatio || 1);
function size() { const b = cv.getBoundingClientRect(), k = full ? Math.min(1, 1500 / Math.max(1, Math.max(b.width, b.height) * cap)) : 1, w = Math.max(300, Math.round(b.width * cap * k)), h = full ? Math.max(300, Math.round(b.height * cap * k)) : w; if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; drawn = ''; } }
let lvl = .3; function show(place, mirror) { if (!Y) return; const k = [place.toFixed(3), mirror, view.yaw.toFixed(3), view.pitch.toFixed(3), lvl.toFixed(2)].join(); if (k === drawn && Y.still()) return; drawn = k; const a = performance.now(); if (Y.draw(place, { ...view, mirror, breath: lvl * 1.9 })) $('sp').hidden = true; const d = performance.now() - a; if (d > 28 && ++slow > 30 && cap > 1) { cap = Math.max(1, cap - 0.5); slow = 0; size(); } }
let from = 0, spin = false;
function tick(now) {
  const dt = Math.min(0.25, (now - last) / 1000); last = now; let busy = on || !!moved;
  if (want !== null) { const d = want - view.yaw; if (Math.abs(d) < 0.004) { view.yaw = want; want = null; } else { view.yaw += d * Math.min(1, dt * 6); busy = true; } }
  if (on) {
    t += dt; const p = plan(); if (t >= p.all) finish(); else { const w = where(), b = air(w), s = w.r * 100 + w.i * 5 + b.n; lvl = b.lvl; if (s !== seg) { seg = s; words(w); const a = $('sd').value; if (w.i === 1) { if (!b.n) { ahead(w.r); if (w.r + 1 < p.rounds) setTimeout(() => ahead(w.r + 1), 4000); if (a === 'all') say('slow-in'); } else if (a !== 'off') say(`mantra-${(w.r % 12) + 1}`); } else if (a === 'all') { if (!b.n) say(clip(w.r, w.i)); else if (w.x >= p.s.move && radio() === 'slow') say('slow-' + b.d); } } show(w.i > 1 ? w.i - 2 + w.k : 0, !right(w.r)); }
    paint();
  } else if (moved) { moved.k = Math.min(1, moved.k + dt / 1.6); show(moved.a + (moved.b - moved.a) * moved.k, false); if (moved.k >= 1) moved = null; } else show(from, t > 0 && !ended ? !right(where().r) : false);
  if (busy || on || (Y && !Y.still())) requestAnimationFrame(tick); else spin = false;
}
const near = () => full || R.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
const run = () => { if (!spin) { spin = true; last = performance.now(); requestAnimationFrame(tick); } };
function start() { if (ended) { t = 0; ended = false; } moved = null; on = true; seg = -1; sleep ??= wake(); au.src || (au.src = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA='); au.play().catch(() => {}); paint(); run(); if (R.getBoundingClientRect().top < 60 || $('sb').getBoundingClientRect().bottom > innerHeight - 60) near(); }
function pause() { if (!on) return; const w = where(); from = w.i > 1 ? w.i - 2 + w.k : 0; on = false; hush(); sleep?.(); sleep = null; paint(); }
function finish() { on = false; ended = true; from = 0; t = plan().all; sleep?.(); sleep = null; $('sb').textContent = 'Complete'; $('st').textContent = 'Lie down on your back and relax'; $('ss').textContent = ''; $('sh').textContent = ''; $('sm').hidden = true; mark('pl', 0); mark('ml', 0); if ($('sd').value === 'all') say('end', true); write((s) => { s.done[R.dataset.key] = Date.now(); s.sessions.push({ d: today(), m: Math.max(1, Math.round(plan().all / 60)), k: R.dataset.key }); }); const m = document.querySelector('[data-toggle=done]'); if (m) { m.setAttribute('aria-pressed', 'true'); m.textContent = m.dataset.on; } }
$('go').onclick = () => (on ? pause() : start());
$('nx').onclick = () => { const p = plan(), r = where().r; if (r + 1 < p.rounds) { t = (r + 1) * p.one; from = 0; seg = -1; words(where()); hush(); if (!on) run(); paint(); } };
$('re').onclick = () => { t = 0; from = 0; seg = -1; ended = false; $('sr').textContent = ''; $('sm').hidden = true; $('sb').textContent = 'Twelve postures, twelve mantras'; $('st').textContent = 'Choose your pace, then press Start'; $('ss').textContent = ''; $('sh').textContent = ''; mark('pl', 0); mark('ml', 0); paint(); run(); };
// a new pace or number of rounds keeps the place in the practice
let old = plan(); const change = () => { const p = plan(), r = Math.floor(t / old.one), x = t - r * old.one; if (t > 0 && !ended) { const n = old.s.move + old.s.hold, y = x < MANTRA ? x : MANTRA + (x - MANTRA) / n * (p.s.move + p.s.hold); t = Math.min(r, p.rounds - 1) * p.one + y; } old = p; keep(); paint(); if (t > 0 && !ended) $('sr').textContent = `Round ${where().r + 1} of ${p.rounds}`; };
R.querySelectorAll('[name=spd]').forEach((e) => (e.onchange = change)); $('rn').onchange = change; $('vc').onchange = keep; $('sd').onchange = () => { keep(); if ($('sd').value === 'off') hush(); };
// tap a posture or a mantra
$('pl').onclick = (e) => { const b = e.target.closest('[data-p]'); if (!b) return; pause(); const n = +b.dataset.p, p = P[n - 1]; moved = { a: from, b: n - 1, k: 0 }; if (n > 7 && moved.a === 0) moved.a = 11; if (n < 5 && moved.a === 11) moved.a = 0; from = n - 1; t = 0; ended = false; seg = -1; $('sr').textContent = ''; $('sm').hidden = true; line(n, p.breath === 'chant' || p.breath === 'both' ? 'in' : p.breath); $('st').textContent = p.name; $('ss').textContent = p.sa; $('sh').textContent = p.how; mark('pl', n); mark('ml', 0); paint(); run(); near(); };
$('ml').onclick = (e) => { const b = e.target.closest('[data-m]'); if (!b) return; pause(); mark('ml', +b.dataset.m); say(`mantra-${b.dataset.m}`, true); };
// turn him with a finger, the mouse or the buttons
const cams = [...R.querySelectorAll('.cam button')], cam = () => cams.forEach((b) => b.setAttribute('aria-pressed', String(Math.abs(+b.dataset.y - (want ?? view.yaw)) < 0.05)));
cams.forEach((b) => (b.onclick = () => { want = +b.dataset.y; cam(); run(); }));
let grip = null; cv.addEventListener('pointerdown', (e) => { grip = [e.clientX, e.clientY, view.yaw, view.pitch]; cv.setPointerCapture(e.pointerId); }); cv.addEventListener('pointermove', (e) => { if (!grip) return; want = null; view.yaw = grip[2] - (e.clientX - grip[0]) * 0.009; if (e.pointerType === 'mouse') view.pitch = Math.max(0.03, Math.min(1.2, grip[3] + (e.clientY - grip[1]) * 0.006)); cam(); run(); }); for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, () => (grip = null));
// full screen: the browser's own where it exists, otherwise (iPhone) the practice covers the whole page
const FE = () => document.fullscreenElement || document.webkitFullscreenElement;
function wide(y) { if (y === full) return; full = y; R.classList.toggle('full', y); document.documentElement.style.overflow = y ? 'hidden' : ''; $('fs').setAttribute('aria-pressed', String(y)); $('fs').lastElementChild.textContent = y ? 'Close' : 'Full screen'; size(); run(); if (!y) R.scrollIntoView({ block: 'start' }); }
$('fs').onclick = () => { if (full) { if (FE()) (document.exitFullscreen || document.webkitExitFullscreen).call(document); wide(false); } else { wide(true); const q = R.requestFullscreen || R.webkitRequestFullscreen; try { q?.call(R)?.catch?.(() => {}); } catch {} } };
for (const n of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(n, () => { if (!FE()) wide(false); });
document.addEventListener('keydown', (e) => { if (!full) return; if (e.key === 'Escape') wide(false); else if (e.key === ' ' && !/^(BUTTON|SELECT|INPUT)$/.test(e.target.tagName)) { e.preventDefault(); on ? pause() : start(); } });
document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
new ResizeObserver(() => { size(); run(); }).observe(cv);
paint(); size(); try { Y = await yogi(cv); run(); } catch (e) { console.warn('yogi', e.message); fail('The moving figure cannot be shown in this browser. The voice, the words and the pictures below still guide you.'); }
