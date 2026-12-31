// Turns the realistic yogi: thirty pictures around him and three close ones. The voice guidance sends 'hys:step' and 'hys:stop', as for the live yogi.
const R = document.getElementById('hf');
if (R) {
  const N = 30, $ = (q) => R.querySelector(q), c = $('canvas'), x = c.getContext('2d'), quick = matchMedia('(prefers-reduced-motion: reduce)').matches, word = $('[data-breath]');
  const load = (n) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = `${R.dataset.at}${n}.webp`; });
  const btns = [...R.querySelectorAll('[data-v]')], other = $('[data-other]'), F = [], S = {};
  let at = 0, to = 0, still = null, flip = false, run = false, px = null, last = '';
  const mark = (v) => btns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.v === v)));
  const side = (f) => { flip = f; other?.setAttribute('aria-pressed', String(f)); kick(); };
  function draw() {
    at += (to - at) * (quick ? 1 : .2); if (Math.abs(to - at) < .01) at = to;
    const w = Math.round(c.clientWidth * Math.min(2, devicePixelRatio || 1)), k = ((Math.round(flip ? -at : at) % N) + N) % N, i = still ? S[still] : (k === 0 && S.front) || F[k], id = [still, k, w, flip, !!i].join();
    if (i && w && id !== last) { last = id; if (c.width !== w) c.width = c.height = w; x.setTransform(flip ? -1 : 1, 0, 0, 1, flip ? w : 0, 0); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, w, w); }
    if (at !== to) requestAnimationFrame(draw); else run = false;
  }
  const kick = () => { if (!run && F.length) { run = true; requestAnimationFrame(draw); } };
  const turn = (v) => { still = null; let d = ((v - at) % N + N) % N; if (d > N / 2) d -= N; to = at + d; };
  btns.forEach((b) => { b.onclick = () => { const v = b.dataset.v; if (isNaN(v)) still = v; else turn(+v); mark(v); kick(); }; });
  other?.addEventListener('click', () => side(!flip));
  c.onpointerdown = (e) => { px = e.clientX; c.setPointerCapture(e.pointerId); };
  c.onpointermove = (e) => { if (px === null) return; const d = e.clientX - px; if (still && Math.abs(d) < 6) return; still = null; to -= d * N / (c.clientWidth * 1.1); px = e.clientX; mark(''); kick(); };
  c.onpointerup = c.onpointercancel = () => { px = null; };
  c.onkeydown = (e) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { still = null; to += d; mark(''); kick(); e.preventDefault(); } };
  addEventListener('resize', kick);
  addEventListener('hys:step', ({ detail: s }) => { if (s.second !== undefined && !!s.second !== flip) side(!!s.second); const t = s.label || { in: 'Breathe in', out: 'Breathe out' }[s.breath] || 'Breathe naturally'; if (word.textContent !== t) word.textContent = t; });
  addEventListener('hys:stop', () => { word.textContent = 'Breathe naturally'; });
  (async () => {
    try {
      S.front = await load('front'); const t = await Promise.all([...Array(N).keys()].map((i) => load(`t${String(i).padStart(2, '0')}`))); const s = await Promise.all(['hand', 'feet', 'head'].map(load));
      F.push(...t); [S.hand, S.feet, S.head] = s; kick(); requestAnimationFrame(() => requestAnimationFrame(() => { c.classList.add('on'); R.dataset.ready = '1'; }));
    } catch (e) { console.warn(e); R.querySelectorAll('button, .hyh').forEach((b) => { b.hidden = true; }); }
  })();
}
