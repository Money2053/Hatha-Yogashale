// Turns the realistic yogi: thirty pictures around him and three close ones, and covers the whole screen on request.
// The voice guidance sends 'hys:step' {breath, label, view, second, total} and 'hys:stop', as for the live yogi.
const R = document.getElementById('hf');
if (R) {
  const N = 30, AT = { front: 0, side: 7.5, back: 15 }, $ = (q) => R.querySelector(q), c = $('canvas'), x = c.getContext('2d'), quick = matchMedia('(prefers-reduced-motion: reduce)').matches, word = $('[data-breath]');
  const load = (n) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = `${R.dataset.at}${n}.webp`; });
  const btns = [...R.querySelectorAll('[data-v]')], other = $('[data-other]'), F = [], S = {};
  let at = 0, to = 0, still = null, flip = false, run = false, px = null, last = '', full = false, hold = 0;
  const mark = (v) => btns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.v === v)));
  const side = (f) => { flip = f; other?.setAttribute('aria-pressed', String(f)); kick(); };
  function draw() {
    at += (to - at) * (quick ? 1 : .2); if (Math.abs(to - at) < .01) at = to;
    const d = Math.min(2, devicePixelRatio || 1), w = Math.round(c.clientWidth * d), h = Math.round(c.clientHeight * d), k = ((Math.round(flip ? -at : at) % N) + N) % N, i = still ? S[still] : (k === 0 && S.front) || F[k], id = [still, k, w, h, flip, !!i].join();
    if (i && w && h && id !== last) {
      last = id; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } const s = Math.min(w, h), X = (w - s) / 2, Y = h - s, I = i.width;
      x.setTransform(flip ? -1 : 1, 0, 0, 1, flip ? w : 0, 0); x.imageSmoothingQuality = 'high';
      if (X > 0) { x.drawImage(i, 0, 0, 2, I, 0, 0, X + 1, h); x.drawImage(i, I - 2, 0, 2, I, X + s - 1, 0, X + 1, h); } // the room goes on to both sides
      if (Y > 0) x.drawImage(i, 0, 0, I, 2, 0, 0, w, Y + 1); x.drawImage(i, X, Y, s, s);
    }
    if (at !== to) requestAnimationFrame(draw); else run = false;
  }
  const kick = () => { if (!run && F.length) { run = true; requestAnimationFrame(draw); } };
  function look(v) { if (v in AT) { still = null; let d = ((AT[v] - at) % N + N) % N; if (d > N / 2) d -= N; to = at + d; } else still = v; mark(v); kick(); }
  btns.forEach((b) => { b.onclick = () => look(b.dataset.v); }); other?.addEventListener('click', () => side(!flip));
  c.onpointerdown = (e) => { px = e.clientX; c.setPointerCapture(e.pointerId); };
  c.onpointermove = (e) => { if (px === null) return; const d = e.clientX - px; if (still && Math.abs(d) < 6) return; still = null; to -= d * N / (Math.min(c.clientWidth, 760) * 1.1); px = e.clientX; mark(''); kick(); };
  c.onpointerup = c.onpointercancel = () => { px = null; };
  c.onkeydown = (e) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { still = null; to += d; mark(''); kick(); e.preventDefault(); } };
  new ResizeObserver(kick).observe(c);
  // ---- the words of the breath, and the view that belongs to the instruction
  const say = (t, k = '') => { if (word.textContent !== t) word.textContent = t; word.className = k; };
  addEventListener('hys:step', ({ detail: s }) => {
    clearTimeout(hold); if (s.second !== undefined && !!s.second !== flip) side(!!s.second); if (s.view) look(s.view);
    if (s.breath === 'in' || s.breath === 'out') say(s.breath === 'in' ? 'Breathe in' : 'Breathe out', s.breath);
    else if (s.total === 9) { say('Breathe in', 'in'); hold = setTimeout(() => say('Breathe out', 'out'), 4000); } else say(s.label || 'Breathe naturally');
  });
  addEventListener('hys:stop', () => { clearTimeout(hold); say('Breathe naturally'); });
  // ---- full screen: the browser's own where it exists, otherwise (iPhone) the practice covers the whole page
  const FE = () => document.fullscreenElement || document.webkitFullscreenElement, fb = $('[data-full]');
  function wide(y) { if (y === full) return; full = y; R.classList.toggle('full', y); document.documentElement.style.overflow = y ? 'hidden' : ''; fb.setAttribute('aria-pressed', String(y)); fb.lastElementChild.textContent = y ? 'Close' : 'Full screen'; last = ''; kick(); if (!y) R.scrollIntoView({ block: 'start' }); }
  fb.onclick = () => { if (full) { if (FE()) (document.exitFullscreen || document.webkitExitFullscreen).call(document); wide(false); } else { wide(true); const q = R.requestFullscreen || R.webkitRequestFullscreen; try { q?.call(R)?.catch?.(() => {}); } catch {} } };
  for (const n of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(n, () => { if (!FE()) wide(false); });
  document.addEventListener('keydown', (e) => { if (full && e.key === 'Escape') wide(false); });
  (async () => {
    try {
      S.front = await load('front'); const t = await Promise.all([...Array(N).keys()].map((i) => load(`t${String(i).padStart(2, '0')}`))); const s = await Promise.all(['hand', 'feet', 'head'].map(load));
      F.push(...t); [S.hand, S.feet, S.head] = s; kick(); requestAnimationFrame(() => requestAnimationFrame(() => { c.classList.add('on'); R.dataset.ready = '1'; }));
    } catch (e) { console.warn(e); R.querySelector('.hfv').hidden = true; }
  })();
}
