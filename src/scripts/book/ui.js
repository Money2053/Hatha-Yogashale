export const $ = (i) => document.getElementById(i), el = (t, p = {}, ...k) => { const e = Object.assign(document.createElement(t), p); e.append(...k.filter(Boolean)); return e; };
export const say = (t, bad) => { const m = $('say'); m.textContent = t; m.classList.toggle('bad', !!bad); m.hidden = !t; if (t) { m.scrollIntoView({ block: 'center' }); m.focus({ preventScroll: true }); } };
export const kr = (o) => (o ? `${(o / 100).toLocaleString('en-GB', { minimumFractionDigits: o % 100 ? 2 : 0, maximumFractionDigits: 2 }).replace(/,/g, ' ')} kr` : 'Free');
export const day = (t, y) => new Date(t).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', ...(y && { year: 'numeric' }) });
export const time = (t) => new Date(t).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
export const zone = Intl.DateTimeFormat().resolvedOptions().timeZone.replace(/_/g, ' ');
export const key = (t) => { const d = new Date(t); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
/** A button that is pressed once and works until the answer is there. */
export const btn = (text, run, line, label) => { const b = el('button', { type: 'button', className: line ? 'btn line' : 'btn', textContent: text }); if (label) b.setAttribute('aria-label', label); b.onclick = async () => { if (b.disabled) return; b.disabled = true; b.textContent = 'One moment…'; try { await run(b); } finally { b.disabled = false; b.textContent = text; } }; return b; };
/** Asks before something that cannot be undone. */
export const ask = (li, text, yes, run, stay = 'Not now') => { li.querySelector('.ask')?.remove(); const box = el('div', { className: 'ask' }, ...text.map((t) => el('p', { textContent: t }))), row = li.querySelector(':scope>.row'); const shut = () => { box.remove(); if (row) { row.hidden = false; row.querySelector('button')?.focus(); } }; box.append(el('div', { className: 'row' }, btn(yes, run), Object.assign(btn(stay, shut, true)))); if (row) row.hidden = true; li.append(box); box.querySelector('button').focus(); };
