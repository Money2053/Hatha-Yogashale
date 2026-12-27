import { read, write } from './store.js'; import { passMark } from './course.js';
const f = document.getElementById('quiz'), out = document.getElementById('out'), sets = [...f.querySelectorAll('fieldset')], reset = f.querySelector('[type=reset]'), chk = document.getElementById('chk'), after = document.getElementById('after');
const need = passMark(sets.length), mix = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
// Answers change places every time, so a result shows understanding and not a remembered position.
const shuffle = () => sets.forEach((s) => { const w = s.querySelector('.why'); mix([...s.querySelectorAll('label')]).forEach((l) => s.insertBefore(l, w)); });
const best = () => { const o = read().quiz[f.dataset.key]; document.getElementById('best').textContent = o ? `Your best result so far: ${o.best} of ${o.of}.${read().done[f.dataset.key] ? ' Passed.' : ''}` : ''; };
f.addEventListener('submit', (e) => { e.preventDefault(); const miss = sets.find((s) => !s.querySelector(':checked')); if (miss) { out.textContent = 'Answer every question first.'; miss.querySelector('input').focus(); return; }
  let n = 0; sets.forEach((s) => { const c = s.querySelector(':checked'); s.querySelectorAll('label').forEach((l) => { const i = l.querySelector('input'), right = i.value === s.dataset.a; l.classList.toggle('right', right); l.classList.toggle('wrong', i === c && !right); i.disabled = true; }); const ok = c.value === s.dataset.a; s.querySelector('.res1').textContent = ok ? 'Correct.' : 'Not quite.'; if (ok) n++; });
  f.classList.add('done'); chk.hidden = true; reset.hidden = false; const pass = n >= need;
  out.textContent = `${n} of ${sets.length} correct. ${n === sets.length ? 'Well studied.' : pass ? 'Passed. Read the explanations to complete the picture.' : `You need ${need} to pass. Read the explanations, review the lessons and try again.`}`;
  write((s) => { const o = s.quiz[f.dataset.key]; s.quiz[f.dataset.key] = { best: Math.max(n, o?.best ?? 0), of: sets.length, at: Date.now() }; if (pass) s.done[f.dataset.key] ??= Date.now(); }); if (after) after.hidden = !pass; best(); });
f.addEventListener('reset', () => { f.classList.remove('done'); f.querySelectorAll('label').forEach((l) => { l.className = ''; l.querySelector('input').disabled = false; }); f.querySelectorAll('.res1').forEach((x) => (x.textContent = '')); chk.hidden = false; reset.hidden = true; out.textContent = ''; if (after) after.hidden = true; shuffle(); f.scrollIntoView(); });
shuffle(); best();
