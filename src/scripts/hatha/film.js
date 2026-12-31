// Turns the realistic yogi: thirty pictures around him and three close ones, and covers the whole screen on request.
// He also performs the posture: move.mp4 holds the whole way in and out, and src/data/hatha-move.json tells at which second each position is reached.
// The voice guidance sends 'hys:step' {breath, label, view, pose, out, second, total} and 'hys:stop', as for the live yogi.
const R = document.getElementById('hf');
if (R) {
  const N = 30, AT = { front: 0, side: 7.5, back: 15 }, $ = (q) => R.querySelector(q), c = $('canvas'), x = c.getContext('2d'), quick = matchMedia('(prefers-reduced-motion: reduce)').matches, word = $('[data-breath]');
  const load = (n) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = `${R.dataset.at}${n}.webp`; });
  const btns = [...R.querySelectorAll('[data-v]')], other = $('[data-other]'), F = [], S = {};
  let at = 0, to = 0, still = null, flip = false, run = false, px = null, last = '', full = false, hold = 0;
  const M = JSON.parse(R.dataset.move || 'null'), film = $('video'), old = document.createElement('canvas'); let pos = 0, goal = 0, pace = 1, going = false, ready = false, kind = '', fade = 0, wait = 0, then = 0;
  const mark = (v) => btns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.v === v)));
  const side = (f) => { flip = f; other?.setAttribute('aria-pressed', String(f)); kick(); };
  function draw() {
    if (going && film.currentTime >= goal - .02) arrive();
    at += (to - at) * (quick ? 1 : .2); if (Math.abs(to - at) < .01) at = to;
    const d = Math.min(2, devicePixelRatio || 1), w = Math.round(c.clientWidth * d), h = Math.round(c.clientHeight * d), k = ((Math.round(flip ? -at : at) % N) + N) % N, i = still === 'move' ? (film.readyState > 1 ? film : null) : still ? S[still] : (k === 0 && S.front) || F[k], kd = still || 'turn', a = fade ? Math.min(1, (performance.now() - fade) / 450) : 1, id = [still, k, w, h, flip, !!i, still === 'move' ? film.currentTime : 0, a].join();
    if (kind && kd !== kind && !quick && c.width) { old.width = c.width; old.height = c.height; old.getContext('2d').drawImage(c, 0, 0); fade = performance.now(); kind = kd; last = ''; run = true; return requestAnimationFrame(draw); }
    kind = kd; if (a >= 1) fade = 0;
    if (i && w && h && id !== last) {
      last = id; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } const s = Math.min(w, h), X = (w - s) / 2, Y = h - s, I = i.videoWidth || i.width;
      x.setTransform(flip ? -1 : 1, 0, 0, 1, flip ? w : 0, 0); x.imageSmoothingQuality = 'high';
      if (X > 0) { x.drawImage(i, 0, 0, 2, I, 0, 0, X + 1, h); x.drawImage(i, I - 2, 0, 2, I, X + s - 1, 0, X + 1, h); } // the room goes on to both sides
      if (Y > 0) x.drawImage(i, 0, 0, I, 2, 0, 0, w, Y + 1); x.drawImage(i, X, Y, s, s);
      if (a < 1) { x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1 - a; x.drawImage(old, 0, 0, w, h); x.globalAlpha = 1; } // one picture melts into the next
    }
    if (at !== to || fade || going || (still === 'move' && !i)) requestAnimationFrame(draw); else run = false;
  }
  const kick = () => { if (!run && F.length) { run = true; requestAnimationFrame(draw); } };
  // ---- the movement: plays from where he is to the position that the words ask for
  function arrive() { going = false; film.pause(); pos = goal; kick(); const f = then; then = 0; if (f) wait = setTimeout(f, 900); }
  async function go(t, next = 0) {
    if (!ready) { next && next(); return; } clearTimeout(wait); then = next; still = 'move'; mark('');
    if (t < pos - .05 || going) pos = t > M.end ? M.end : Math.max(0, ...Object.values(M.at).filter((q) => q < t - .05)); // backwards and after a jump: begin at the position before
    goal = t; const from = pos; if (Math.abs(film.currentTime - from) > .06) { film.currentTime = from; await new Promise((r) => { film.addEventListener('seeked', r, { once: true }); setTimeout(r, 700); }); } if (goal !== t) return;
    going = true; kick(); if (t - from < .05) return arrive(); film.playbackRate = pace;
    try { if (quick) throw 0; await film.play(); } catch { if (goal === t && going) { film.currentTime = t; film.addEventListener('seeked', () => { last = ''; kick(); }, { once: true }); arrive(); } }
  }
  film?.addEventListener('timeupdate', () => { if (going && film.currentTime >= goal - .02) arrive(); }); film?.addEventListener('ended', () => going && arrive());
  function step(s) { const t = s.pose && M?.at[s.pose], v = s.view && s.view !== 'front' ? () => look(s.view) : 0; if (t !== undefined && ready) go(t, v); else if (s.view) look(s.view); }
  function look(v) { clearTimeout(wait); if (going) { going = false; film.pause(); } pos = M ? M.end : 0; if (v in AT) { if (still === 'move') at = to = 3; still = null; let d = ((AT[v] - at) % N + N) % N; if (d > N / 2) d -= N; to = at + d; } else still = v; mark(v); kick(); }
  btns.forEach((b) => { b.onclick = () => look(b.dataset.v); }); other?.addEventListener('click', () => side(!flip));
  c.onpointerdown = (e) => { px = e.clientX; c.setPointerCapture(e.pointerId); };
  c.onpointermove = (e) => { if (px === null || (going && Math.abs(e.clientX - px) < 12)) return; const d = e.clientX - px; if (still && Math.abs(d) < 6) return; if (still === 'move') { clearTimeout(wait); going = false; film.pause(); pos = M.end; at = to = 3; } still = null; to -= d * N / (Math.min(c.clientWidth, 760) * 1.1); px = e.clientX; mark(''); kick(); };
  c.onpointerup = c.onpointercancel = () => { px = null; };
  c.onkeydown = (e) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { still = null; to += d; mark(''); kick(); e.preventDefault(); } };
  new ResizeObserver(kick).observe(c);
  // ---- the words of the breath, and the view that belongs to the instruction
  const say = (t, k = '') => { if (word.textContent !== t) word.textContent = t; word.className = k; };
  addEventListener('hys:step', ({ detail: s }) => {
    clearTimeout(hold); if (s.second !== undefined && !!s.second !== flip) side(!!s.second); if (s.intro && M && ready) go(0); else if (M && s.out !== undefined && ready) { if (s.out === 0) { still = 'move'; pos = M.end; } if (M.out[s.out] !== undefined) go(M.out[s.out]); } else step(s);
    if (s.breath === 'in' || s.breath === 'out') say(s.breath === 'in' ? 'Breathe in' : 'Breathe out', s.breath);
    else if (s.inFor) { say('Breathe in', 'in'); hold = setTimeout(() => say('Breathe out', 'out'), s.inFor * 1000); } else say(s.label || 'Breathe naturally');
  });
  addEventListener('hys:stop', () => { clearTimeout(hold); say('Breathe naturally'); });
  addEventListener('hys:pace', ({ detail }) => { pace = detail; if (going) film.playbackRate = pace; });
  addEventListener('hys:tap', () => {
    if (!full && innerWidth < 861 && Math.abs(R.getBoundingClientRect().top - 92) > 20) R.scrollIntoView({ block: 'start', behavior: quick ? 'auto' : 'smooth' }); // the yogi stays in sight on a phone
    if (film && ready && !going) film.play().then(() => { if (!going) film.pause(); }).catch(() => {}); }); // phones only play a film that a tap has begun once
  const cards = [...document.querySelectorAll('[data-step]')]; const lit = (n) => cards.forEach((b, i) => b.closest('li').classList.toggle('on', i === n));
  cards.forEach((b, i) => { b.onclick = () => { lit(i); R.scrollIntoView({ block: 'start', behavior: quick ? 'auto' : 'smooth' }); step(JSON.parse(b.dataset.step)); }; });
  addEventListener('hys:step', ({ detail: s }) => lit(s.nr ?? -1)); addEventListener('hys:stop', () => { if (going) { film.pause(); film.currentTime = goal; arrive(); } });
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
      if (film && M) { // the whole film is fetched first, so that jumping inside it needs no waiting
        const q = film.canPlayType('video/mp4; codecs="avc1.4D401F"') ? 'mp4' : 'webm', b = await fetch(`${R.dataset.at}move.${q}`); if (!b.ok) return;
        film.muted = true; film.addEventListener('loadedmetadata', () => { ready = true; R.dataset.moves = '1'; }, { once: true }); film.preload = 'auto'; film.src = URL.createObjectURL(await b.blob()); film.load();
      }
    } catch (e) { console.warn(e); R.querySelector('.hfv').hidden = true; }
  })();
}
