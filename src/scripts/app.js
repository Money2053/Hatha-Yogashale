import { read, write } from './store.js';
const nav = document.querySelector('.nav'), burger = document.querySelector('.burger');
burger?.addEventListener('click', () => burger.setAttribute('aria-expanded', String(nav.classList.toggle('open'))));
const shut = (keep) => document.querySelectorAll('.nav li.open').forEach((li) => { if (li !== keep) { li.classList.remove('open'); li.querySelector('.dd').setAttribute('aria-expanded', 'false'); } });
document.querySelectorAll('.nav .dd').forEach((b) => b.addEventListener('click', () => { const li = b.closest('li'); shut(li); b.setAttribute('aria-expanded', String(li.classList.toggle('open'))); }));
document.addEventListener('click', (e) => { if (!e.target.closest('.nav')) shut(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { const open = document.querySelector('.nav li.open .dd'); shut(); open?.focus(); if (!open && nav.classList.contains('open')) burger.click(), burger.focus(); } });
// save / complete / enrol
function paint() {
  const s = read();
  document.querySelectorAll('[data-toggle]').forEach((b) => { const on = !!s[b.dataset.toggle][b.dataset.key]; b.setAttribute('aria-pressed', String(on)); b.textContent = on ? b.dataset.on : b.dataset.off; });
  document.querySelectorAll('[data-item]').forEach((li) => li.classList.toggle('done', !!s.done[li.dataset.item]));
  document.querySelectorAll('[data-course]').forEach((c) => { const n = c.querySelectorAll('[data-item]').length, d = c.querySelectorAll('[data-item].done').length; c.querySelector('.bar i').style.width = (d / n) * 100 + '%'; c.querySelector('.count').textContent = d === n ? 'Course completed' : `${d} of ${n} completed`;
    c.querySelectorAll('[data-mod]').forEach((m) => { const a = m.querySelectorAll('[data-item]').length, b = m.querySelectorAll('[data-item].done').length; m.querySelector('.mc').textContent = b === a ? 'Completed' : b ? `${b} of ${a}` : ''; });
    const nx = c.querySelector('[data-item]:not(.done) a'), k = c.querySelector('.cont'); if (k) { k.href = (nx ?? c.querySelector('[data-item] a')).getAttribute('href'); k.textContent = !nx ? 'Review the course' : d ? 'Continue learning' : 'Start with the first lesson'; } });
  document.querySelectorAll('[data-coursecard]').forEach((c) => { if (s.enrolled[c.dataset.coursecard]) c.querySelector('.go').textContent = 'Continue learning'; });
}
document.addEventListener('click', (e) => { const b = e.target.closest('[data-toggle]'); if (!b) return; write((s) => { const m = s[b.dataset.toggle]; m[b.dataset.key] ? delete m[b.dataset.key] : (m[b.dataset.key] = Date.now()); }); paint(); });
document.querySelectorAll('[data-print]').forEach((b) => b.addEventListener('click', () => window.print()));
paint();
