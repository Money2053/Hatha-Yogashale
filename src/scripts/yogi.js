// Yogi's chat window. The answer is written by a language model; the passages below it come word for word from the library.
import { ICON } from './yogi-icon.js';
const SS = 'hys-yogi', el = (t, p = {}, ...k) => { const e = document.createElement(t); for (const [n, v] of Object.entries(p)) n in e ? (e[n] = v) : e.setAttribute(n, v); e.append(...k.filter((x) => x != null && x !== '')); return e; };
const START = ['What does the Gītā teach about the restless mind?', 'What are the seven steps in the Gheraṇḍa Saṁhitā?', 'How do I begin with prāṇāyāma safely?', 'What does Yoga Sūtra 1.2 mean?'];
let log = []; try { log = JSON.parse(sessionStorage.getItem(SS) || '[]'); } catch {}
const keep = () => { try { sessionStorage.setItem(SS, JSON.stringify(log.slice(-12))); } catch {} };

/** Small, safe markdown: paragraphs, lists, bold, italics and [n] links to passages. No HTML from the answer is used. */
function rich(text, srcs, id) {
  const out = document.createDocumentFragment(); let list = null, para = null;
  const inline = (s, into) => { for (const m of s.split(/(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|\[\d+(?:\s*,\s*\d+)*\])/)) { if (!m) continue; if (/^\*\*/.test(m)) into.append(el('b', { textContent: m.slice(2, -2) })); else if (/^\*./.test(m) && m.endsWith('*') && m.length > 2) into.append(el('i', { textContent: m.slice(1, -1) })); else if (/^\[\d/.test(m)) { for (const n of m.match(/\d+/g)) if (srcs?.some((x) => x.n === +n)) into.append(el('a', { href: `#${id}-${n}`, className: 'yn', textContent: n, 'aria-label': `Passage ${n}`, onclick: (e) => { e.preventDefault(); const d = document.getElementById(`${id}-${n}`); d.closest('.ysrc').open = true; d.open = true; d.querySelector('summary').focus(); d.scrollIntoView({ block: 'nearest' }); } })); } else into.append(m); } };
  for (const raw of text.split('\n')) { const l = raw.trim(), h = /^#{1,4}\s+(.+)/.exec(l), b = /^(?:[-*•]|(\d+)[.)])\s+(.*)/.exec(l); if (!l) { list = para = null; continue; }
    if (b) { para = null; if (!list) out.append((list = el(b[1] ? 'ol' : 'ul'))); const li = el('li'); inline(b[2], li); list.append(li); } else { list = null; if (h) { para = null; const p = el('p'); inline(`**${h[1].replace(/\*/g, '')}**`, p); out.append(p); } else { if (para) para.append(document.createElement('br')); else out.append((para = el('p'))); inline(l, para); } } }
  return out;
}
function passages(srcs, id, open) {
  if (!srcs?.length) return ''; return el('details', { className: 'ysrc', open: !!open }, el('summary', { textContent: `Passages from the library (${srcs.length})` }), ...srcs.map((s) => el('details', { id: `${id}-${s.n}`, className: 'yp' }, el('summary', {}, el('span', { className: 'yn', textContent: s.n }), el('span', {}, s.r, s.by ? el('small', { textContent: ` ${s.by}` }) : '')),
    s.c ? el('p', { className: 'ycare', textContent: 'A historical practice. We do not teach it. Do not try it from a text.' }) : '', s.v ? el('p', { className: 'iast', lang: 'sa-Latn', textContent: s.v }) : '', s.t ? el(s.s === 'site' ? 'p' : 'blockquote', { textContent: s.t }) : '', s.m ? el('p', { className: 'small', textContent: 'Our explanation: ' + s.m }) : '', s.u ? el('a', { href: s.u, textContent: s.s === 'site' ? 'Open the page' : 'Open the verse' }) : el('p', { className: 'small', textContent: `${s.text}. Free translation, given as in our digital copy. It may contain scanning mistakes.` }))));
}
/** Verse numbers in the answer that are in none of the passages. The reader is told to check them. */
const loose = (text, srcs) => { const all = (srcs || []).map((s) => ` ${s.r} ${s.t} ${s.m || ''}`).join(' '); return [...new Set(text.match(/\b\d{1,2}\.\d{1,3}\b/g) || [])].filter((n) => { const [c, v] = n.split('.').map(Number); return !new RegExp(`(^|[^\\d.])${c}\\.${v}(?!\\d)`).test(all) && !(srcs || []).some((s) => { const m = /(\d+)\.(\d+)[–-](\d+)/.exec(s.r); return m && +m[1] === c && +m[2] <= v && v <= +m[3]; }); }); };

function chat(root) {
  const list = el('div', { className: 'ylog' }), state = el('p', { className: 'ystate', role: 'status' }), box = el('textarea', { id: 'yq', rows: 2, maxLength: 1000, placeholder: 'Ask about yoga, a verse or a practice', enterKeyHint: 'send' }), send = el('button', { className: 'btn', type: 'submit', textContent: 'Ask' }), form = el('form', { className: 'yform' }, el('label', { htmlFor: 'yq', className: 'yl', textContent: 'Your question' }), box, send);
  const fresh = el('button', { type: 'button', className: 'ylink', textContent: 'Start again', onclick: () => { ctl?.abort(); log = []; keep(); draw(); box.focus(); } });
  root.append(list, state, form, el('p', { className: 'ynote' }, 'Yogi is an AI and can be wrong. Check the passages. Not medical advice. ', el('a', { href: '/privacy/#yogi', textContent: 'Privacy' }), ' ', fresh));
  let ctl = null, seq = 0; const end = () => { list.scrollTop = list.scrollHeight; };
  const finish = (m, box2, id) => { box2.replaceChildren(rich(m.text, m.sources, id)); const l = m.care || m.limit ? [] : loose(m.text, m.sources); if (l.length) box2.append(el('p', { className: 'ycare', textContent: `Yogi mentioned ${l.join(', ')}, which is not among the passages it looked up. Please check it in the text.` })); if (m.broken) box2.append(el('p', { className: 'ycare', textContent: 'The answer stopped early. Please ask again.' })); if (m.signup) box2.append(el('p', {}, el('a', { className: 'btn', href: '/account/#start', textContent: 'Create a free account' }))); box2.append(passages(m.sources, id, m.plain)); };
  const add = (m) => { const id = 'y' + ++seq, b = el('div', { className: m.role === 'user' ? 'yme' : 'yai' }); if (m.role === 'user') b.textContent = m.text; else finish(m, b, id); list.append(b); return [b, id]; };
  const draw = () => { list.replaceChildren(); state.textContent = ''; fresh.hidden = !log.length; if (!log.length) list.append(el('div', { className: 'yai' }, el('p', { textContent: 'Namaste. I am Yogi, an AI study assistant. I look up your question in the yoga texts and our lessons, and I show you the passages I used.' })), el('div', { className: 'ychips' }, ...START.map((t) => el('button', { type: 'button', textContent: t, onclick: () => ask(t) })))); else log.forEach(add); end(); };
  async function ask(text) {
    text = text.trim(); if (!text || ctl) return; if (!log.length) list.replaceChildren(); log.push({ role: 'user', text }); add(log.at(-1)); keep(); box.value = ''; fresh.hidden = false; ctl = new AbortController(); send.disabled = true; state.textContent = 'Yogi is looking in the texts…'; end();
    const m = { role: 'assistant', text: '' }, id = 'y' + ++seq, b = el('div', { className: 'yai' }); let buf = '', mine = ctl;
    try {
      const r = await fetch('/api/yogi', { method: 'POST', credentials: 'same-origin', signal: ctl.signal, headers: { 'content-type': 'application/json' }, body: JSON.stringify({ messages: log.slice(-6).map((x) => ({ role: x.role, content: x.text })) }) });
      if (!(r.headers.get('content-type') || '').includes('event-stream')) throw new Error((await r.json().catch(() => ({}))).error || 'Yogi does not answer right now. Please try again in a moment.');
      const rd = r.body.getReader(), dec = new TextDecoder(); list.append(b);
      for (;;) { const { value, done } = await rd.read(); if (done) break; buf += dec.decode(value, { stream: true }); let i; while ((i = buf.indexOf('\n')) >= 0) { const l = buf.slice(0, i).trim(); buf = buf.slice(i + 1); if (!l.startsWith('data:') || l.includes('[DONE]')) continue; const j = JSON.parse(l.slice(5)); if (j.response) m.text += j.response; for (const k of ['sources', 'plain', 'care', 'limit', 'signup', 'broken']) if (k in j) m[k] = j[k]; } if (m.text) { state.textContent = 'Yogi is writing…'; const low = list.scrollHeight - list.scrollTop - list.clientHeight < 80; b.replaceChildren(rich(m.text, m.sources, id)); if (low) end(); } }
      if (!m.text) throw new Error('Yogi did not answer. Please try again.');
      log.push(m); keep(); finish(m, b, id); state.textContent = 'Answer ready.'; b.scrollIntoView({ block: 'nearest' });
    } catch (e) { b.remove(); if (e.name !== 'AbortError') { log.pop(); keep(); box.value = text; state.textContent = e instanceof TypeError ? 'No connection. Please check your internet and try again.' : e.message; } }
    finally { if (ctl === mine) ctl = null; send.disabled = false; }
  }
  form.addEventListener('submit', (e) => { e.preventDefault(); ask(box.value); }); box.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); ask(box.value); } }); draw(); return box;
}
export const inline = (root) => chat(root);
export function panel(btn) {
  const close = el('button', { type: 'button', className: 'yx', 'aria-label': 'Close Yogi', textContent: '×' }), body = el('div', { className: 'ybody' }), p = el('section', { className: 'ypanel', role: 'dialog', 'aria-labelledby': 'yt', hidden: true }, el('header', {}, el('span', { innerHTML: ICON }), el('h2', { id: 'yt', textContent: 'Ask Yogi' }), el('a', { href: '/yogi/', textContent: 'Full page' }), close), body); document.body.append(p); const box = chat(body);
  const shut = () => { p.hidden = true; btn.hidden = false; btn.setAttribute('aria-expanded', 'false'); btn.focus(); }; close.onclick = shut; p.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); shut(); } });
  return { open() { p.hidden = false; btn.hidden = true; btn.setAttribute('aria-expanded', 'true'); box.focus(); } };
}
