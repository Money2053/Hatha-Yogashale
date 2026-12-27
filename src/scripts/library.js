import { read } from './store.js';
const rec = read(), state = (k) => (rec.done[k] ? 'done' : rec.open[k] ? 'open' : 'new'), PAGE = 30; let shown = PAGE;
const $ = (i) => document.getElementById(i), rows = [...document.querySelectorAll('#res li')], ids = ['q', 'format', 'topic', 'level', 'dur', 'status'];
const plain = (s) => (/[\u0900-\u097f]/.test(s) ? s : s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[’']/g, '')).trim();
function run(fresh = true) {
  if (fresh) { show = 20; shown = PAGE; }
  const w = plain($('q').value).split(/\s+/).filter(Boolean), v = Object.fromEntries(ids.map((i) => [i, $(i).value])); let n = 0;
  for (const r of rows) { const d = r.dataset, m = +d.min; const ok = (!('term' in d) || w.length > 0 || v.format === 'Glossary entry') && w.every((x) => d.t.includes(x)) && (!v.format || d.format === v.format) && (!v.topic || d.topic === v.topic) && (!v.level || d.level === v.level) && (!v.dur || (m > 0 && (v.dur === '999' ? m > 30 : m <= +v.dur))) && (!v.status || (v.status === 'saved' ? !!rec.saved[d.k] : /^(lesson|practice|sequence|quiz):/.test(d.k) && state(d.k) === v.status)); r.hidden = !ok; if (ok) n++; }
  if (w.length) { const score = (r) => { const a = plain(r.querySelector('a').textContent); return w.every((x) => a.includes(x)) ? 0 : 1; }; [...rows].sort((a, b) => score(a) - score(b) || rows.indexOf(a) - rows.indexOf(b)).forEach((r) => $('res').append(r)); } else rows.forEach((r) => $('res').append(r));
  // long lists open in steps, and the address keeps the search, so that Back returns to the same results
  let c = 0; $('res').querySelectorAll('li:not([hidden])').forEach((r) => { if (++c > shown) r.hidden = true; }); $('more').hidden = n <= shown;
  const u = new URLSearchParams(ids.filter((i) => $(i).value).map((i) => [i, $(i).value])); history.replaceState(null, '', u.size ? '?' + u : location.pathname);
  const on = ids.slice(1).filter((i) => $(i).value); $('act').hidden = !on.length; $('chips').replaceChildren(...on.map((i) => { const b = document.createElement('button'), t = $(i).selectedOptions[0].textContent.replace(/ \(\d+\)$/, ''); b.type = 'button'; b.textContent = t + ' ×'; b.setAttribute('aria-label', 'Remove filter: ' + t); b.onclick = () => { $(i).value = ''; run(); $(i).focus(); }; return b; }));
  $('n').textContent = n === 1 ? '1 result' : `${n} results`; verses(w, v, n);
}
// The complete texts: loaded once, on the first search.
let index, asked, show = 20;
async function verses(w, v, n) {
  const use = w.length > 0 && !v.level && !v.dur && !v.status && (!v.format || v.format === 'Classical verse'); const me = (asked = {}); let hits = [];
  if (use) {
    try { index ??= await fetch('/verses.json').then((r) => r.json()); } catch { index = undefined; }
    if (me !== asked) return;
    // A verse number with a book name searches that book only. Loose spelling: sh finds ś and ṣ.
    const nums = w.filter((x) => /^\d+(\.\d*[a-z]?)?$/.test(x)), rest = w.filter((x) => !nums.includes(x)), names = (t) => rest.filter((x) => t.alias.split(' ').includes(x)).length, top = Math.max(0, ...(index ?? []).map(names));
    for (const t of index ?? []) if (nums.length && names(t) < top) continue; else if (!v.topic || v.topic === t.topic) for (const r of t.rows) {
      const named = rest.filter((x) => !t.alias.split(' ').includes(x)).map((x) => x.replace(/sh/g, 's').replace(/ch/g, 'c').replace(/ri/g, 'r'));
      if (nums.every((x) => (x.includes('.') && !x.endsWith('.') ? r[0] === x : r[0].startsWith(x.replace(/\.?$/, '.')))) && (named.length || nums.length || rest.length) && named.every((x) => r[3].includes(x) || r[4].includes(x))) hits.push([t, r]);
    }
  }
  if (use && !index) { $('vsec').hidden = false; $('vn').textContent = 'The verses could not be loaded. Check your connection and search again.'; $('vres').replaceChildren(); $('vmore').hidden = true; $('none').hidden = true; return; }
  $('vsec').hidden = !hits.length; $('none').hidden = n + hits.length > 0; $('vn').textContent = hits.length === 1 ? '1 verse' : `${hits.length} verses`;
  $('vres').replaceChildren(...hits.slice(0, show).map(([t, r]) => { const li = document.createElement('li'), a = document.createElement('a'), s = document.createElement('small'), p = document.createElement('p'); a.href = r[1]; a.textContent = `${t.name} ${r[0]}`; s.lang = 'sa'; s.textContent = r[4].length > 60 ? r[4].slice(0, r[4].lastIndexOf(' ', 60)) + ' …' : r[4]; p.textContent = r[2]; li.append(a, s, p); return li; }));
  $('vmore').hidden = hits.length <= show;
}
$('vmore').addEventListener('click', () => { const from = show; show += 40; run(false); setTimeout(() => $('vres').children[from]?.querySelector('a').focus(), 60); });
ids.forEach((i) => $(i).addEventListener('input', () => run())); $('lib').addEventListener('submit', (e) => e.preventDefault()); $('clear').addEventListener('click', () => { $('lib').reset(); run(); $('q').focus(); });
document.querySelectorAll('.sug').forEach((b) => b.addEventListener('click', () => { $('lib').reset(); $('q').value = b.textContent; run(); })); const init = new URLSearchParams(location.search); ids.forEach((i) => { $(i).value = init.get(i) ?? ''; if ($(i).selectedIndex === -1) $(i).value = ''; });
rows.forEach((r) => { const k = r.dataset.k, w = { done: 'completed', open: 'opened' }[state(k)], sm = r.querySelector('small'); [rec.done[k] || rec.open[k] ? w : '', rec.saved[k] ? 'saved' : ''].filter(Boolean).forEach((t) => { const i = document.createElement('i'); i.textContent = (sm.textContent ? ', ' : '') + t; sm.append(i); }); });
$('more').addEventListener('click', () => { const from = shown; shown += PAGE; run(false); [...$('res').querySelectorAll('li:not([hidden])')][from]?.querySelector('a').focus(); }); $('clear2').addEventListener('click', () => { $('lib').reset(); run(); $('q').focus(); }); run();
