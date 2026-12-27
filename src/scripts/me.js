import { read, clear } from './store.js';
const $ = (i) => document.getElementById(i);
const day = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate());
const when = (t) => { const d = new Date(t), k = Math.round((day(new Date()) - day(d)) / 864e5); return k <= 0 ? 'today' : k === 1 ? 'yesterday' : k < 7 ? `${k} days ago` : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }); };
function paint() {
  const s = read(); $('n1').textContent = Object.keys(s.done).length; $('n2').textContent = s.sessions.reduce((a, x) => a + x.m, 0); $('n3').textContent = new Set(s.sessions.map((x) => x.d)).size;
  // recent activity comes from real timestamps only
  const recent = {}; for (const [k, t] of Object.entries(s.done)) recent[k] = { t, w: 'Completed' }; for (const [k, v] of Object.entries(s.quiz)) if (!(recent[k]?.t > v.at)) recent[k] = { t: v.at, w: 'Quiz taken' }; for (const [k, t] of Object.entries(s.enrolled)) recent[k] = { t, w: 'Enrolled' };
  const top = Object.entries(recent).sort((a, b) => b[1].t - a[1].t).slice(0, 6), rec = Object.fromEntries(top); let any = 0, next = null;
  document.querySelectorAll('[data-g]').forEach((g) => {
    const kind = g.dataset.g, m = kind === 'recent' ? rec : s[kind], ul = g.querySelector('ul'); let n = 0;
    g.querySelectorAll('li').forEach((li) => {
      const v = m[li.dataset.k]; li.hidden = !v; if (!v) return; n++; const sm = li.querySelector('small');
      if (kind === 'quiz') sm.textContent = `Best result ${v.best} of ${v.of}, last taken ${when(v.at)}`;
      if (kind === 'recent') sm.textContent = `${v.w}, ${when(v.t)}`;
      if (li.dataset.mods) {
        const mods = JSON.parse(li.dataset.mods), all = mods.flat(), d = all.filter((x) => s.done[x[0]]).length, dm = mods.filter((x) => x.every((y) => s.done[y[0]])).length;
        sm.textContent = `${Math.round((d / all.length) * 100)}% done, ${dm} of ${mods.length} modules completed`; li.querySelector('.bar i').style.width = (d / all.length) * 100 + '%';
        const nx = all.find((x) => !s.done[x[0]]), last = Math.max(v, ...all.map((x) => s.done[x[0]] || 0)); if (nx && (!next || last > next.last)) next = { last, nx, c: li.querySelector('a').textContent, started: d > 0 };
      }
    });
    if (kind === 'recent') top.forEach(([k]) => { const li = ul.querySelector(`[data-k="${k}"]`); if (li) ul.append(li); });
    g.hidden = !n; any += n;
  });
  $('next').hidden = !next; if (next) { $('nc').textContent = next.c; $('nt').textContent = next.nx[1]; $('nl').href = next.nx[2]; $('nl').textContent = next.started ? 'Continue learning' : 'Start learning'; }
  $('empty').hidden = any > 0; $('wipe').hidden = !any; $('cert').hidden = !Object.keys(s.enrolled).length;
}
const ask = (on) => { $('sure').hidden = !on; $('del').hidden = on; }; $('del').onclick = () => ask(true); $('no').onclick = () => ask(false); $('yes').onclick = () => { clear(); ask(false); paint(); }; paint();
