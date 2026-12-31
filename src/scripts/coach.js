// The spoken coach on a single practice page.
import { say, hush, swap, settings, heard, unlock, prepare } from './voice.js'; import { bell, wake, write } from './store.js';
const el = document.getElementById('coach');
if (el) {
  const g = JSON.parse(el.dataset.guide), name = el.dataset.name, $ = (q) => el.querySelector(q), go = $('#cgo'), line = $('.line'), sub = $('.phase'), bar = $('.bar i'), breaths = $('#cbr'), often = $('#cgu');
  let plan = [], at = 0, run = 0, on = false, release; settings(el, () => on);
  function build() {
    const n = +breaths.value, p = [{ say: `${name}. ${g.care} Move slowly, and stop if anything hurts.`, wait: 2, phase: 'Before you begin' }];
    for (const second of g.sides ? [false, true] : [false]) {
      const side = g.sides ? (second ? 'Second side' : 'First side') : ''; const add = (o) => p.push({ second, ...o, phase: [side, o.phase].filter(Boolean).join(', ') });
      if (second) add({ say: 'Now the other side.', wait: 2, phase: 'change sides' });
      g.setup.forEach((s) => add({ say: swap(s.say, second), wait: s.wait, pose: s.pose, view: s.view, phase: 'coming into the posture' }));
      add({ bell: 1, say: g.loop ? `Begin now, for ${n} rounds.` : `Stay here for ${n} breaths.`, wait: 1, view: 'front', phase: 'stay' });
      for (let i = 1; i <= n; i++) {
        const ph = `breath ${i} of ${n}`, left = n - i;
        if (g.loop) g.loop.forEach((l) => add({ ...l, say: l.label + '.', total: l.seconds, phase: ph }));
        else if (often?.value === 'every') { // the voice goes with every breath, and now and then gives a hint instead
          const cue = i % 4 === 0 && left > 0 ? swap(g.cues[(i / 4 - 1) % g.cues.length], second) : '';
          add({ say: left === 0 ? 'Last breath.' : 'Breathe in.', total: 4, breath: 'in', seconds: 4, label: 'Breathe in', phase: ph }); add({ say: cue || 'And breathe out.', total: 5, breath: 'out', seconds: 5, label: 'Breathe out', phase: ph });
        } else if (i === 1 || (n <= 8 && i % 2 === 1 && i !== n)) { add({ say: 'Breathe in.', total: 4, breath: 'in', seconds: 4, label: 'Breathe in', phase: ph }); add({ say: 'And breathe out.', total: 5, breath: 'out', seconds: 5, label: 'Breathe out', phase: ph }); }
        else { const every = n > 8 ? 5 : 2, cue = i % every === 0 ? swap(g.cues[(i / every - 1) % g.cues.length], second) : ''; add({ say: left === 0 ? 'Last breath.' : cue, total: 9, phase: ph }); }
      }
      g.exit.forEach((x, i) => add({ say: swap(x, second), wait: 5, pose: i ? undefined : g.exitPose, phase: 'coming out' }));
    }
    p.push({ bell: 2, say: 'Well done. Notice how you feel now.', wait: 1, phase: 'Finished' }); return p;
  }
  const sleep = (s, id) => new Promise((r) => { const end = Date.now() + s * 1000; const t = setInterval(() => { if (id !== run || Date.now() >= end) { clearInterval(t); r(); } }, 100); });
  async function play() {
    const id = ++run;
    while (at < plan.length) {
      const s = plan[at], t0 = Date.now(); sub.textContent = s.phase; if (s.say) line.textContent = s.say; bar.style.width = (at / plan.length) * 100 + '%'; dispatchEvent(new CustomEvent('hys:step', { detail: s }));
      if (s.bell) { bell(s.bell === 2); await sleep(1, id); if (id !== run) return; }
      if (s.say) await say(s.say); if (id !== run) return;
      if (heard === false) $('.novoice').hidden = false;
      await sleep(s.total ? Math.max(0.3, s.total - (Date.now() - t0) / 1000) : s.wait, id); if (id !== run) return; at++;
    }
    bar.style.width = '100%'; write((s) => { s.done[el.dataset.key] = Date.now(); }); const m = document.querySelector('[data-toggle=done]'); if (m) { m.setAttribute('aria-pressed', 'true'); m.textContent = m.dataset.on; } at = 0; stop('Start again');
  }
  function stop(label) { on = false; run++; dispatchEvent(new CustomEvent('hys:stop')); hush(); release?.(); go.textContent = label; breaths.disabled = at > 0; if (often) often.disabled = at > 0; el.classList.toggle('run', false); }
  function start() { unlock(); if (at === 0) { plan = build(); prepare(plan.map((s) => s.say).filter(Boolean)); } on = true; release = wake(); go.textContent = 'Pause'; breaths.disabled = true; if (often) often.disabled = true; el.classList.toggle('run', true); $('.ctl').hidden = false; play(); }
  const jump = (n) => { at = Math.max(0, Math.min(plan.length - 1, n)); hush(); if (on) play(); else { line.textContent = plan[at].say || line.textContent; sub.textContent = plan[at].phase; } };
  const next = () => { let k = at + 1; while (k < plan.length - 1 && !plan[k].say) k++; return k; }, prev = () => { let k = at; while (k > 0 && !plan[k].say) k--; return k; };
  go.addEventListener('click', () => (on ? stop('Continue') : start())); $('#crep').addEventListener('click', () => jump(prev())); $('#cskip').addEventListener('click', () => jump(next()));
  $('#cend').addEventListener('click', () => { at = 0; stop('Start voice guidance'); line.textContent = 'Stopped. Start again whenever you like.'; sub.textContent = ''; bar.style.width = 0; $('.ctl').hidden = true; }); addEventListener('pagehide', hush);
}
