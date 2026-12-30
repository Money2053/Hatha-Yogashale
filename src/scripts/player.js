// Guided session: figure, clock, bell and spoken instructions.
import { bell, wake, write, today } from './store.js'; import { say, hush, swap, settings, unlock, prepare } from './voice.js';
const P = document.getElementById('player'), $ = (q) => P.querySelector(q), btns = [...P.querySelectorAll('ol button')], play = $('#play'), mode = $('#mode'), sr = $('.sr');
const total = btns.reduce((a, b) => a + +b.dataset.s, 0), f = (n) => `${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}`, MK = 'hys-guidance-v1';
let i = 0, left = +btns[0].dataset.s, line = 0, phase = 'setup', on = false, run = 0, release;
settings(P, () => on); try { mode.value = localStorage.getItem(MK) || 'full'; if (!mode.value) mode.value = 'full'; } catch {}
const tell = (d) => dispatchEvent(new CustomEvent('hys:step', { detail: { second: second(), yogi: parse(btns[i].dataset.y) ?? undefined, ...d } }));
const parse = (s) => (s ? JSON.parse(s) : null), second = () => /second side/.test(btns[i].dataset.l);
const sleep = (s, id) => new Promise((r) => { const end = Date.now() + s * 1000; const t = setInterval(() => { if (id !== run || Date.now() >= end) { clearInterval(t); r(); } }, 100); });
function bar() { $('.bar i').style.width = ((btns.slice(0, i).reduce((a, b) => a + +b.dataset.s, 0) + (+btns[i].dataset.s - left)) / total) * 100 + '%'; $('.time').textContent = f(left); }
function paint() { const b = btns[i]; $('.nm').textContent = b.dataset.l; $('.cue').textContent = b.dataset.cue; P.querySelectorAll('[data-fig]').forEach((d) => (d.hidden = d.dataset.fig !== b.dataset.f)); btns.forEach((x, k) => { x.parentElement.className = k === i ? 'on' : k < i ? 'past' : ''; k === i ? x.setAttribute('aria-current', 'step') : x.removeAttribute('aria-current'); }); bar(); }
const talk = async (t, id) => { $('.cue').textContent = t; if (mode.value !== 'off') await say(t); return id === run; };
/** Spoken during the hold, while the clock runs. */
async function coach(id, g, loop) {
  if (mode.value !== 'full') return;
  if (loop) { for (let k = 0; id === run && left > loop[k % loop.length].seconds; k++) { const s = loop[k % loop.length], t0 = Date.now(); tell(s); if (!(await talk(s.label + '.', id))) return; await sleep(Math.max(0.2, s.seconds - (Date.now() - t0) / 1000), id); } return; }
  const gap = +btns[i].dataset.s > 150 ? 40 : 16; let k = 0;
  while (id === run) { await sleep(gap, id); if (id !== run || left < 9) return; const c = g?.cues ?? []; if (c.length && !(await talk(swap(c[k++ % c.length], second()), id))) return; }
}
async function go() {
  const id = ++run; paint();
  for (;;) {
    const b = btns[i], g = parse(b.dataset.g), loop = parse(b.dataset.loop), full = mode.value === 'full';
    if (phase === 'setup') {
      if (line === 0) { bell(); sr.classList.add('vh'); sr.textContent = b.dataset.l; await sleep(1.2, id); if (id !== run) return; }
      const lines = full && g ? [{ say: `${b.dataset.l}. ${second() ? '' : g.care}`, wait: 1 }, ...g.setup] : [{ say: `${b.dataset.l}. ${b.dataset.cue}`, wait: 0 }];
      if (mode.value !== 'off') for (; line < lines.length; line++) { tell({ pose: lines[line].pose }); if (!(await talk(swap(lines[line].say, second()), id))) return; await sleep(full ? Math.min(lines[line].wait, 6) : 0, id); if (id !== run) return; }
      phase = 'hold'; $('.cue').textContent = b.dataset.cue; const y = parse(b.dataset.y); tell({ pose: loop?.[0]?.pose ?? y?.keys.at(-1) });
    }
    if (phase === 'hold') {
      const end = Date.now() + left * 1000; coach(id, g, loop);
      while (left > 0) { await sleep(0.2, id); if (id !== run) return; left = Math.max(0, Math.round((end - Date.now()) / 1000)); bar(); }
      phase = 'exit'; line = 0;
    }
    hush(); if (full && g) for (; line < g.exit.length; line++) { tell({ pose: line ? undefined : g.exitPose }); if (!(await talk(swap(g.exit[line], second()), id))) return; await sleep(3, id); if (id !== run) return; }
    if (i === btns.length - 1) return finish(id);
    set(i + 1); paint(); ahead();
  }
}
/** Loads the recordings for this step and the next. */
function ahead() { if (mode.value === 'off') return; const t = []; for (const b of btns.slice(i, i + 2)) { const g = parse(b.dataset.g), two = /second side/.test(b.dataset.l); if (mode.value === 'full' && g) t.push(`${b.dataset.l}. ${two ? '' : g.care}`, ...[...g.setup.map((x) => x.say), ...g.cues, ...g.exit].map((x) => swap(x, two))); else t.push(`${b.dataset.l}. ${b.dataset.cue}`); if (mode.value === 'full') (parse(b.dataset.loop) ?? []).forEach((l) => t.push(l.label + '.')); } prepare(t); }
function set(k) { i = Math.max(0, Math.min(btns.length - 1, k)); left = +btns[i].dataset.s; line = 0; phase = 'setup'; }
async function finish() { bell(true); pause(); play.textContent = 'Start again'; sr.classList.remove('vh'); sr.textContent = 'Session complete. It has been added to My learning.'; write((s) => { s.done[P.dataset.key] = Date.now(); s.sessions.push({ d: today(), m: +P.dataset.min, k: P.dataset.key }); }); set(0); if (mode.value !== 'off') setTimeout(() => { if (!on) say('Your session is complete. Take your time before you move on.'); }, 1500); }
function pause() { on = false; run++; hush(); dispatchEvent(new CustomEvent('hys:stop')); release?.(); play.textContent = 'Continue'; }
play.addEventListener('click', () => { if (on) return pause(); unlock(); on = true; ahead(); release = wake(); play.textContent = 'Pause'; sr.classList.add('vh'); go(); });
const jump = (k) => { hush(); set(k); if (on) { ahead(); go(); } else { paint(); tell({ preview: 1 }); } };
$('#next').addEventListener('click', () => jump(i + 1)); $('#prev').addEventListener('click', () => jump(i - 1)); btns.forEach((b, k) => b.addEventListener('click', () => jump(k)));
mode.addEventListener('change', () => { try { localStorage.setItem(MK, mode.value); } catch {} if (mode.value === 'off') hush(); }); addEventListener('pagehide', hush);
