// Camera and microphone. Every effect runs on this device; nothing is sent anywhere to be processed.
import { loadRnnoise, RnnoiseWorkletNode, NoiseGateWorkletNode } from '@sapphi-red/web-noise-suppressor';
const V = '/meet/vendor/', K = 'hys-meet', PHONE = matchMedia('(pointer:coarse)').matches;
const BASE = { cam: '', mic: '', spk: '', noise: 'standard', gate: false, echo: true, agc: true, vol: 100, mirror: true, hd: true, wide: false, whole: true, saver: false, bg: 'none', filter: 'none', light: 0, name: '', micOn: true, camOn: true };
export const cfg = (() => { try { return { ...BASE, ...JSON.parse(localStorage.getItem(K) || '{}') }; } catch { return { ...BASE }; } })(); if (cfg.bg === 'own') cfg.bg = 'none';
export const keep = (p) => { Object.assign(cfg, p); try { localStorage.setItem(K, JSON.stringify(cfg)); } catch {} };
export const own = { img: null }; // a background picture from this device, only in memory
const pictures = {}; const picture = (n) => { if (n === 'own') return own.img; if (!pictures[n]) { pictures[n] = new Image(); pictures[n].src = `/meet/bg-${n}.webp`; } return pictures[n].complete && pictures[n].naturalWidth ? pictures[n] : null; };
export const devices = async () => { try { const l = await navigator.mediaDevices.enumerateDevices(); return { cam: l.filter((d) => d.kind === 'videoinput' && d.deviceId), mic: l.filter((d) => d.kind === 'audioinput' && d.deviceId), spk: l.filter((d) => d.kind === 'audiooutput' && d.deviceId) }; } catch { return { cam: [], mic: [], spk: [] }; } };
/** Says in plain words why a device could not be opened. */
export const reason = (e, what) => (e?.name === 'NotAllowedError' ? `Your browser does not let this page use the ${what}. Allow it in the browser’s site settings, then try again.` : e?.name === 'NotFoundError' || e?.name === 'OverconstrainedError' ? `No ${what} was found.` : e?.name === 'NotReadableError' ? `The ${what} is being used by another program. Close it and try again.` : `The ${what} could not be started.`);

// ---------- microphone: device > noise cancelling > gate > volume > the others ----------
export const mic = {
  ctx: null, raw: null, out: null, on: false, nodes: [], level: 0, ready: null, strong: false, seq: 0,
  init() { if (this.ctx) return; this.ctx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 48000 }); this.out = this.ctx.createMediaStreamDestination(); this.out.channelCount = 1; this.vol = this.ctx.createGain(); this.meter = this.ctx.createAnalyser(); this.meter.fftSize = 512; this.vol.connect(this.out); this.vol.connect(this.meter); },
  get track() { return this.out?.stream.getAudioTracks()[0] || null; },
  wake() { if (this.ctx?.state === 'suspended') this.ctx.resume().catch(() => {}); },
  async start() {
    this.init(); this.wake(); const n = ++this.seq, original = cfg.noise === 'off';
    const c = { deviceId: cfg.mic ? { exact: cfg.mic } : undefined, echoCancellation: cfg.echo, noiseSuppression: !original, autoGainControl: cfg.agc && !original, channelCount: 1 };
    this.raw?.getTracks().forEach((t) => t.stop()); let s; try { s = await navigator.mediaDevices.getUserMedia({ audio: c }); } catch (e) { if (!cfg.mic || e.name === 'NotAllowedError') { this.on = false; throw e; } keep({ mic: '' }); return this.start(); }
    if (n !== this.seq) return s.getTracks().forEach((t) => t.stop()); this.raw = s; await this.wire(); this.set(this.on);
  },
  async wire() {
    const n = this.seq; let strong = null, gate = null; this.strong = false;
    try {
      if (cfg.noise === 'strong') { this.wasm ||= loadRnnoise({ url: V + 'rnnoise.wasm', simdUrl: V + 'rnnoise_simd.wasm' }); const [w] = await Promise.all([this.wasm, (this.w1 ||= this.ctx.audioWorklet.addModule(V + 'rnnoise.js'))]); strong = new RnnoiseWorkletNode(this.ctx, { wasmBinary: w, maxChannels: 1 }); }
      if (cfg.gate) { await (this.w2 ||= this.ctx.audioWorklet.addModule(V + 'gate.js')); gate = new NoiseGateWorkletNode(this.ctx, { openThreshold: -46, closeThreshold: -52, holdMs: 260, maxChannels: 1 }); }
    } catch (e) { console.warn('noise cancelling:', e); this.wasm = this.w1 = this.w2 = null; strong = null; }
    if (n !== this.seq || !this.raw) return; for (const x of this.nodes) { try { x.disconnect(); x.destroy?.(); } catch {} }
    const src = this.ctx.createMediaStreamSource(this.raw); this.nodes = [src, strong, gate].filter(Boolean); this.nodes.reduce((a, b) => (a.connect(b), b)).connect(this.vol); this.strong = !!strong; this.volume(); this.raw.getAudioTracks()[0].onended = () => { if (this.raw && n === this.seq) this.lost?.(); };
  },
  volume() { if (this.vol) this.vol.gain.value = cfg.vol / 100; },
  set(on) { this.on = on; this.raw?.getAudioTracks().forEach((t) => (t.enabled = on)); if (this.track) this.track.enabled = on; if (on) this.wake(); },
  /** Loudness from 0 to 1, for the level meter. */
  loud() { if (!this.meter || !this.on) return 0; const b = new Float32Array(512); this.meter.getFloatTimeDomainData(b); let s = 0; for (const x of b) s += x * x; const db = 20 * Math.log10(Math.sqrt(s / 512) + 1e-7); return Math.max(0, Math.min(1, (db + 60) / 50)); },
  stop() { this.seq++; this.raw?.getTracks().forEach((t) => t.stop()); this.raw = null; },
};

// ---------- camera: device > background and filter on a canvas > the others ----------
const small = document.createElement('canvas'), sx = small.getContext('2d'), tiny = document.createElement('canvas'), tx = tiny.getContext('2d');
const cover = (g, img, W, H) => { const w = img.naturalWidth || img.width, h = img.naturalHeight || img.height, k = Math.max(W / w, H / h); g.drawImage(img, (W - w * k) / 2, (H - h * k) / 2, w * k, h * k); };
/** A soft copy by shrinking and enlarging, which works in every browser. */
function soft(g, img, W, H, f) { const w = Math.max(8, Math.round(W / f)), h = Math.max(8, Math.round(H / f)); small.width = w * 2; small.height = h * 2; sx.imageSmoothingQuality = 'high'; sx.drawImage(img, 0, 0, w * 2, h * 2); tiny.width = w; tiny.height = h; tx.imageSmoothingQuality = 'high'; tx.drawImage(small, 0, 0, w, h); sx.drawImage(tiny, 0, 0, w * 2, h * 2); for (const [x, y] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { sx.globalAlpha = 0.3; sx.drawImage(tiny, x, y, w * 2, h * 2); } sx.globalAlpha = 1; g.imageSmoothingQuality = 'high'; g.drawImage(small, 0, 0, W, H); }
const layer = (g, W, H, mode, fill, a) => { g.globalCompositeOperation = mode; g.globalAlpha = a; g.fillStyle = fill; g.fillRect(0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; };
export const FILTERS = { none: 'None', bright: 'Bright', warm: 'Warm', golden: 'Golden hour', soft: 'Soft focus', cool: 'Cool', mono: 'Black and white' };
function grade(g, W, H, cv) {
  const f = cfg.filter, L = +cfg.light;
  if (f === 'bright') { layer(g, W, H, 'screen', '#fff', 0.1); layer(g, W, H, 'soft-light', '#fff', 0.25); }
  if (f === 'warm') layer(g, W, H, 'soft-light', '#ff9a4d', 0.38);
  if (f === 'golden') { const r = g.createLinearGradient(0, 0, W, H); r.addColorStop(0, '#ffcf7a'); r.addColorStop(1, '#b5562a'); layer(g, W, H, 'soft-light', r, 0.6); layer(g, W, H, 'screen', '#ffb45e', 0.08); }
  if (f === 'soft') { layer(g, W, H, 'soft-light', '#fff', 0.2); g.globalAlpha = 0.42; soft(g, cv, W, H, 9); g.globalAlpha = 1; }
  if (f === 'cool') layer(g, W, H, 'soft-light', '#5da0ff', 0.38);
  if (f === 'mono') layer(g, W, H, 'saturation', '#808080', 1);
  if (L > 0) { layer(g, W, H, 'soft-light', '#fff', L / 60); layer(g, W, H, 'screen', '#fff', L / 260); } else if (L < 0) layer(g, W, H, 'multiply', '#000', -L / 110);
}
let seg = null, segState = '';
/** Loads the program that finds the person in the picture. Only when a background is chosen. */
export async function loadSeg() {
  if (seg) return seg; if (segState === 'bad') return null;
  try { await new Promise((ok, no) => { if (window.SelfieSegmentation) return ok(); const s = document.createElement('script'); s.src = V + 'selfie_segmentation.js'; s.onload = ok; s.onerror = no; document.head.append(s); }); const x = new window.SelfieSegmentation({ locateFile: (f) => V + f }); x.setOptions({ modelSelection: PHONE ? 0 : 1, selfieMode: false }); x.onResults((r) => cam.paint(r.image, r.segmentationMask)); await x.initialize(); return (seg = x); } catch (e) { console.warn('background:', e); segState = 'bad'; return null; }
}
export const cam = {
  raw: null, el: null, cv: null, g: null, out: null, tick: null, busy: false, ms: 0, scale: 1, n: 0, next: 0, told: false, change: () => {}, trouble: () => {}, seq: 0,
  get fx() { return cfg.bg !== 'none' || cfg.filter !== 'none' || +cfg.light !== 0; },
  get track() { const t = this.fx ? this.out?.getVideoTracks()[0] : this.raw?.getVideoTracks()[0]; return this.raw && t ? t : null; },
  async start() {
    const n = ++this.seq, hd = cfg.hd && !cfg.saver; this.raw?.getTracks().forEach((t) => t.stop()); let s;
    try { s = await navigator.mediaDevices.getUserMedia({ video: { deviceId: cfg.cam ? { exact: cfg.cam } : undefined, facingMode: cfg.cam ? undefined : 'user', width: { ideal: hd ? 1280 : 640 }, height: { ideal: hd ? 720 : 360 }, frameRate: { ideal: 30, max: 30 } } }); } catch (e) { if (!cfg.cam || e.name === 'NotAllowedError') { this.raw = null; throw e; } keep({ cam: '' }); return this.start(); }
    if (n !== this.seq) return s.getTracks().forEach((t) => t.stop()); this.raw = s; const t = s.getVideoTracks()[0]; try { t.contentHint = 'motion'; } catch {} t.onended = () => { if (this.raw === s) this.lost?.(); };
    if (cfg.wide) this.zoom(); if (!this.el) { this.el = Object.assign(document.createElement('video'), { muted: true, playsInline: true }); this.el.setAttribute('playsinline', ''); this.cv = document.createElement('canvas'); this.g = this.cv.getContext('2d'); }
    this.el.srcObject = s; await this.el.play().catch(() => {}); await this.apply();
  },
  /** The widest view the camera offers, so that the whole body fits. */
  zoom() { const t = this.raw?.getVideoTracks()[0], z = t?.getCapabilities?.().zoom; if (z) t.applyConstraints({ advanced: [{ zoom: cfg.wide ? z.min : Math.max(1, z.min) }] }).catch(() => {}); return !!z; },
  async apply() {
    if (!this.raw) return; if (cfg.bg !== 'none' && !seg) { this.loading?.(true); const x = await loadSeg(); this.loading?.(false); if (!x) { keep({ bg: 'none' }); this.trouble('Backgrounds do not work in this browser. Try Chrome, Edge or a newer phone.'); } } if (!this.raw) return;
    if (this.fx) { if (!this.out) { this.size(); this.g.drawImage(this.el, 0, 0, this.cv.width, this.cv.height); this.out = this.cv.captureStream(24); } if (!this.tick) { this.tick = new Worker('/meet/tick.js'); this.tick.onmessage = () => this.frame(); } this.tick.postMessage(42); } else this.tick?.postMessage(0);
    this.change(this.track);
  },
  size() { const w = this.el.videoWidth || 640, h = this.el.videoHeight || 360, k = Math.min(1, (PHONE ? 640 : 960) / Math.max(w, h)) * this.scale, W = Math.round((w * k) / 2) * 2, H = Math.round((h * k) / 2) * 2; if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; } },
  async frame() {
    if (this.busy || !this.raw || !this.fx || this.el.readyState < 2 || performance.now() < this.next) return; this.busy = true; const t = performance.now();
    try { this.size(); if (cfg.bg !== 'none' && seg) await seg.send({ image: this.el }); else this.paint(this.el, null); } catch (e) { console.warn('effects:', e); }
    const d = performance.now() - t; this.ms = this.ms * 0.85 + d * 0.15; this.n++; this.busy = false; this.next = performance.now() + Math.min(400, d * 0.8); // always leaves time for the rest of the page
    if (this.n > 25 && this.ms > 60) { this.n = 0; if (this.scale > 0.5) this.scale -= 0.25; else if (this.ms > 200 && !this.told && cfg.bg !== 'none') { this.told = true; this.trouble('Backgrounds are slow on this device. Your picture will be smoother without one.'); } } // a slower device gets a smaller picture
  },
  paint(img, mask) {
    const g = this.g, W = this.cv.width, H = this.cv.height; g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    if (mask) {
      g.clearRect(0, 0, W, H); g.drawImage(mask, 0, 0, W, H); g.globalCompositeOperation = 'source-in'; g.drawImage(img, 0, 0, W, H); g.globalCompositeOperation = 'destination-over';
      const p = cfg.bg.startsWith('blur') ? null : picture(cfg.bg); if (p) cover(g, p, W, H); else soft(g, img, W, H, cfg.bg === 'blur1' ? 14 : 34); g.globalCompositeOperation = 'source-over';
    } else g.drawImage(img, 0, 0, W, H);
    grade(g, W, H, this.cv);
  },
  stop() { this.seq++; this.tick?.postMessage(0); this.raw?.getTracks().forEach((t) => t.stop()); this.raw = null; if (this.el) this.el.srcObject = null; this.change(null); },
};
