// Moves the yogi: key positions, breath, the air at the nose, and three views of the same moment.
// The voice guidance and the session player send 'hys:step' {pose, exit, breath, air, quick, jaw, hum, seconds, label, second, yogi} and 'hys:stop'.
import { yogi } from './body.js';
const R = document.getElementById('hy');
if (R) {
  const $ = (q) => R.querySelector(q), cvs = [...R.querySelectorAll('canvas')], session = !!R.dataset.session, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let me = JSON.parse(R.dataset.yogi), moves = JSON.parse(R.dataset.moves), loop = JSON.parse(R.dataset.loop); if (!moves.length) moves = me.keys;
  // positions of one family pass into each other; between families the picture fades
  const FAM = { 'prone-text': 'p', 'dhanur-1': 'p', dhanur: 'p', 'kneel-text': 'k', 'kurma-text': 'k', simha: 'k', 'mayura-1': 'm', mayura: 'm', lie: 's', sava: 's', 'uttana-1': 's', 'uttana-kurma': 's', 'viparita-1': 's', viparita: 's', 'udd-1': 'u', udd: 'u' }, fam = (k) => FAM[k] || 'f';
  const VIEW = { front: 0, side: Math.PI / 2, back: Math.PI }, V = cvs.map((c) => ({ c, x: c.getContext('2d'), k: c.dataset.view, off: 0, see: true }));
  let Y, gl, on = !calm, A = me.keys.at(-1), B = A, t = 1, mirror = me.flip, sw = null, clock = 0, last = 0, guided = false, idle = 0, F = null, G = null, queue = [], hold = 0, jaw = 0, lvl = .5, ease = 0, dirty = true;
  let br = { mode: 'auto', at: 0, len: 9 }; const air0 = () => me.air;
  const smooth = (x) => x * x * (3 - 2 * x), setFrame = (keys) => { F = Y.frame(keys); G ??= { ...F, aim: [...F.aim], mat: [...F.mat] }; };
  const word = (w) => { const e = $('[data-breath]'); if (e.textContent !== w) e.textContent = w; };
  function go(k, dur = 2.2) { if (!k || !Y || !Y.keys.includes(k)) return; if (k === B) return; if (t < 1 && !sw) { A = t > .5 ? B : A; } else A = B; B = k; t = 0; go.dur = calm ? .01 : dur; sw = fam(A) !== fam(B) ? { a: A, b: B } : null; dirty = true; }
  /** What the breath does: level 0 (empty) to 1 (full), and the way of the air. */
  function breath(dt) {
    br.at += dt; const x = br.at; let q = null, way = 0, ph = 0, name = '';
    if (br.mode === 'in' || br.mode === 'out') { ph = Math.min(1, x / br.len); const e = smooth(ph); q = br.mode === 'in' ? br.from + (1 - br.from) * e : br.from * (1 - e); way = br.mode === 'in' ? 1 : -1; name = br.label; }
    else if (br.mode === 'quick') { const p = (x / br.len) % 1; ph = p; if (br.len <= 1) { q = p < .3 ? 1 - smooth(p / .3) : smooth((p - .3) / .7); way = p < .3 ? -1 : 0; ph = p / .3; } else { const h = p < .5; ph = h ? p * 2 : p * 2 - 1; q = h ? smooth(ph) : 1 - smooth(ph); way = h ? 1 : -1; } name = br.label; }
    else { const T = 9, p = x % T; const h = p < 4; ph = h ? p / 4 : (p - 4) / 5; q = h ? smooth(ph) : 1 - smooth(ph); way = h ? 1 : -1; name = br.label || (h ? 'Breathe in' : 'Breathe out'); q = br.mode === 'easy' ? .25 + q * .5 : q; }
    lvl += (q - lvl) * Math.min(1, dt * 12); word(name); return { way, ph, side: br.air || air0(), hum: br.hum };
  }
  const setBreath = (s) => { br = { mode: s.quick ? 'quick' : s.breath || 'auto', at: 0, len: s.quick || s.seconds || 4, from: lvl, label: s.label || '', air: s.air, hum: s.hum, jaw: s.jaw || 0 }; if (s.pose) go(s.pose, Math.min(1.6, (s.seconds || 4) * .4)); };
  function air(v, b, yaw) {
    if (!b.way || lvlOff) return; const w = v.c.width, x = v.x, mouth = b.side === 'mouth', into = b.way > 0, d0 = Math.max(0, 1); x.lineCap = 'round';
    for (const s of b.side === 'left' ? [1] : b.side === 'right' ? [-1] : [1, -1]) for (let j = 0; j < 3; j++) { const n = 18; let prev = null; for (let i = 0; i <= n; i++) { const u = i / n, p = Y.stream(u, mirror && b.side !== 'both' ? s : s, j, mouth, yaw); if (prev && p && prev.p) { const go = into ? 1 - u : u, al = Math.max(0, 1 - Math.abs(go - (b.ph * 1.5 - .25)) / .36) * Math.min(1, (1 - u) * 3 + .1); if (al > .03) { x.strokeStyle = `rgba(36,108,196,${(al * .9).toFixed(3)})`; x.lineWidth = w * (.0035 + .007 * u); x.beginPath(); x.moveTo((prev.p[0] + 1) / 2 * w, (1 - prev.p[1]) / 2 * w); x.lineTo((p[0] + 1) / 2 * w, (1 - p[1]) / 2 * w); x.stroke(); } } prev = { p }; } }
  }
  let lvlOff = false;
  function paint(b) {
    const e = smooth(t), a = sw ? (e < .5 ? sw.a : sw.b) : A, z = sw ? a : B, k = sw ? 0 : e, fade = sw ? Math.abs(1 - 2 * e) : 1;
    for (const v of V) { if (!v.see) continue; Y.draw({ a, b: z, t: k, yaw: VIEW[v.k] + (v.k === 'front' ? 0 : v.k === 'side' ? 0 : 0) + v.off, pitch: G.pitch, mirror, breath: lvl * 1.35 * (me.breath || 1), jaw, half: G.half, wide: G.wide, aim: G.aim, mat: G.mat }); v.x.globalAlpha = 1; if (fade < 1) { v.x.fillStyle = '#DCEBFA'; v.x.fillRect(0, 0, v.c.width, v.c.height); v.x.globalAlpha = fade; } v.x.drawImage(gl, 0, 0); v.x.globalAlpha = 1; if (fade > .9) air(v, b, VIEW[v.k] + v.off); }
  }
  let li = 0, lt = 0;
  function own(dt) { // without guidance: the pattern of the practice runs quietly by itself
    if (queue.length) { if (t >= 1) { hold += dt; if (hold > 1.6) { hold = 0; const n = queue.shift(); if (n === '#other') { mirror = !mirror; dirty = true; } else go(n); } } return; }
    if (!loop.length) return; lt -= dt; if (lt <= 0) { const s = loop[li++ % loop.length]; lt = s.quick || s.breath === 'easy' ? Math.min(8, s.seconds) : s.seconds; setBreath(s); }
  }
  let slow = 0, cap = Math.min(2, devicePixelRatio || 1), run = false;
  function size() { const w = Math.round(Math.min(720, Math.max(...cvs.map((c) => c.clientWidth)) * cap)); if (!w || gl.width === w) return; gl.width = gl.height = w; cvs.forEach((c) => { c.width = c.height = w; }); dirty = true; }
  function tick(now) {
    const dt = Math.min(.12, (now - last) / 1000); last = now; if (!Y) return;
    if (t < 1) { t = Math.min(1, t + dt / go.dur); dirty = true; } if (!guided && on) own(dt);
    const j = br.jaw || 0; jaw += (j - jaw) * Math.min(1, dt * 5); if (jaw < .01) jaw = 0;
    let moving = false; for (const k of ['half', 'wide', 'pitch']) { const d = F[k] - G[k]; if (Math.abs(d) > .002) { G[k] += d * Math.min(1, dt * 3); moving = true; } } for (const k of ['aim', 'mat']) F[k].forEach((x, i) => { const d = x - G[k][i]; if (Math.abs(d) > .002) { G[k][i] += d * Math.min(1, dt * 3); moving = true; } });
    const live = on || guided || t < 1, b = live ? breath(dt) : { way: 0 }; if (live || moving || dirty) { const s = performance.now(); paint(b); dirty = false; const d = performance.now() - s; if (d > 40 && ++slow > 20 && cap > 1) { cap = Math.max(1, cap - .5); slow = 0; size(); } }
    if (live || moving || queue.length) requestAnimationFrame(tick); else run = false;
  }
  const kick = () => { if (!run && Y) { run = true; last = performance.now(); requestAnimationFrame(tick); } }, label = () => { $('[data-hplay]').textContent = on ? 'Pause' : 'Move'; };
  const allOff = () => $('[data-hreset]').toggleAttribute('hidden', V.every((v) => Math.abs(v.off) < .01));
  for (const v of V) { let g = null; v.c.onpointerdown = (e) => { g = [e.clientX, v.off]; v.c.setPointerCapture(e.pointerId); }; v.c.onpointermove = (e) => { if (g) { v.off = g[1] - (e.clientX - g[0]) * .01; dirty = true; kick(); } }; v.c.onpointerup = v.c.onpointercancel = () => { g = null; allOff(); }; }
  $('[data-hplay]').onclick = () => { on = !on; label(); kick(); };
  $('[data-hreset]').onclick = () => { V.forEach((v) => { v.off = 0; }); allOff(); dirty = true; kick(); };
  $('[data-hmove]')?.addEventListener('click', () => { on = true; label(); const l = moves.filter((k, i) => k !== moves[i - 1]); queue = l.slice(1); if (B === l[0]) hold = 1; else go(l[0], 1.8); kick(); });
  $('[data-hside]')?.addEventListener('click', (e) => { mirror = !mirror; e.currentTarget.setAttribute('aria-pressed', String(mirror !== me.flip)); dirty = true; kick(); });
  addEventListener('hys:step', ({ detail: s }) => {
    if (s.yogi) { const n = s.yogi; if (n.keys.join() !== me.keys.join() || n.flip !== me.flip) { me = n; if (Y) setFrame(n.keys); if (!s.pose && !guided) go(n.keys.at(-1)); } br = { ...br, air: undefined }; }
    if (s.preview) { go(me.keys.at(-1)); kick(); return; }
    guided = true; queue = []; if (s.second !== undefined) { const m = me.flip !== !!s.second; if (m !== mirror) { mirror = m; dirty = true; } }
    if (s.breath || s.quick) setBreath(s); else { if (s.pose) go(s.pose); if (br.mode !== 'auto') br = { mode: 'auto', at: 0 }; } kick();
  });
  addEventListener('hys:stop', () => { guided = false; br = { mode: 'auto', at: br.at || 0 }; li = 0; lt = 0; if (!queue.length && t >= 1) go(me.keys.at(-1)); kick(); });
  (async () => {
    try {
      gl = document.createElement('canvas'); gl.width = gl.height = 300; Y = await yogi(gl); setFrame(me.keys); size(); addEventListener('resize', () => { size(); kick(); });
      paint({ way: 0 }); cvs.forEach((c) => c.classList.add('on')); const io = new IntersectionObserver((l) => { l.forEach((x) => { const v = V.find((y) => y.c === x.target); v.see = x.isIntersecting; if (v.see) dirty = true; }); kick(); }); cvs.forEach((c) => io.observe(c)); label(); kick(); R.dataset.ready = '1';
    } catch (e) { console.warn(e); R.querySelectorAll('button, .hyh').forEach((x) => { x.hidden = true; }); word('Front, side and back view'); }
  })();
}
