const $ = (i) => document.getElementById(i), rows = [...document.querySelectorAll('#res li')], ids = ['q', 'format', 'topic', 'level', 'dur'];
const plain = (s) => (/[\u0900-\u097f]/.test(s) ? s : s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()).trim();
function run() {
  const w = plain($('q').value).split(/\s+/).filter(Boolean), v = Object.fromEntries(ids.map((i) => [i, $(i).value])); let n = 0;
  for (const r of rows) { const d = r.dataset, m = +d.min; const ok = (!('term' in d) || w.length > 0 || v.format === 'Glossary entry') && w.every((x) => d.t.includes(x)) && (!v.format || d.format === v.format) && (!v.topic || d.topic === v.topic) && (!v.level || d.level === v.level) && (!v.dur || (m > 0 && (v.dur === '999' ? m > 30 : m <= +v.dur))); r.hidden = !ok; if (ok) n++; }
  if (w.length) { const score = (r) => { const a = plain(r.querySelector('a').textContent); return w.every((x) => a.includes(x)) ? 0 : 1; }; [...rows].sort((a, b) => score(a) - score(b) || rows.indexOf(a) - rows.indexOf(b)).forEach((r) => $('res').append(r)); } else rows.forEach((r) => $('res').append(r));
  $('n').textContent = n === 1 ? '1 result' : `${n} results`; $('none').hidden = n > 0;
}
ids.forEach((i) => $(i).addEventListener('input', run)); $('lib').addEventListener('submit', (e) => e.preventDefault()); $('clear').addEventListener('click', () => { $('lib').reset(); run(); $('q').focus(); });
document.querySelectorAll('.sug').forEach((b) => b.addEventListener('click', () => { $('lib').reset(); $('q').value = b.textContent; run(); })); run();
