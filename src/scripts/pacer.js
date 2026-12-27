import { bell, wake } from './store.js'; import { say, hush, unlock, prepare, settings } from './voice.js';
const el = document.getElementById('pacer');
if (el) {
  const pat = JSON.parse(el.dataset.pattern), rounds = +el.dataset.rounds, orb = el.querySelector('.orb'), lab = el.querySelector('b'), rc = el.querySelector('.rc'), go = document.getElementById('pacego'), pace = document.getElementById('pace');
  let timer, tick, on = false, release; settings(el, () => on);
  const talk = (t) => { if (document.getElementById('pacevoice').checked) say(t); };
  const stop = (msg) => { hush(); on = false; clearTimeout(timer); clearInterval(tick); release?.(); go.textContent = 'Start'; lab.textContent = msg; orb.style.transitionDuration = '1s'; orb.style.transform = 'scale(.5)'; pace.disabled = false; };
  const step = (i, r) => {
    if (i === pat.length) { i = 0; r++; }
    if (r > rounds) { bell(true); setTimeout(() => talk('Finished. Sit quietly, and let your breath return to normal.'), 900); rc.textContent = 'Finished. Sit quietly for a minute and let the breath return to normal.'; return stop('Rest'); }
    const s = pat[i].seconds * +pace.value; let left = Math.round(s);
    if (i === 0) rc.textContent = `Round ${r} of ${rounds}`;
    lab.textContent = `${pat[i].label} ${left}`; talk(pat[i].label); clearInterval(tick);
    tick = setInterval(() => { if (--left > 0) lab.textContent = `${pat[i].label} ${left}`; }, 1000);
    orb.style.transitionDuration = s + 's'; orb.style.transform = /out/i.test(pat[i].label) ? 'scale(.5)' : 'scale(1)';
    timer = setTimeout(() => step(i + 1, r), s * 1000);
  };
  go.addEventListener('click', () => { if (on) { rc.textContent = ''; return stop('Ready'); } unlock(); prepare(pat.map((x) => x.label)); on = true; go.textContent = 'Stop'; pace.disabled = true; release = wake(); bell(); step(0, 1); });
}
