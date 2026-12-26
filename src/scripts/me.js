import { read, clear } from './store.js';
const $ = (i) => document.getElementById(i);
function paint() {
  const s = read(); $('n1').textContent = Object.keys(s.done).length; $('n2').textContent = s.sessions.reduce((a, x) => a + x.m, 0); $('n3').textContent = new Set(s.sessions.map((x) => x.d)).size; let any = 0;
  document.querySelectorAll('[data-g]').forEach((g) => { const m = s[g.dataset.g]; let n = 0; g.querySelectorAll('li').forEach((li) => { const v = m[li.dataset.k]; li.hidden = !v; if (!v) return; n++; if (g.dataset.g === 'quiz') li.querySelector('small').textContent = `Best result ${v.best} of ${v.of}`; if (li.dataset.parts) { const p = li.dataset.parts.split(' '); li.querySelector('small').textContent = `${p.filter((x) => s.done[x]).length} of ${p.length} completed`; } }); g.hidden = !n; any += n; });
  $('empty').hidden = any > 0; $('wipe').hidden = !any;
}
const ask = (on) => { $('sure').hidden = !on; $('del').hidden = on; }; $('del').onclick = () => ask(true); $('no').onclick = () => ask(false); $('yes').onclick = () => { clear(); ask(false); paint(); }; paint();
