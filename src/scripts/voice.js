// Spoken guidance. Plays the school's recorded voices and falls back to the device's own voice for a line without a recording.
import voices from '../data/voices.json'; import { key, swap } from './lines.js';
export { swap };
const KEY = 'hys-voice-v3', DEVICE = 'device', synth = 'speechSynthesis' in window ? speechSynthesis : null, SAMPLE = 'Stand tall, and let your breath settle.';
let pref = { voice: voices[0].id, rate: 0.9, vol: 1 }; try { pref = { ...pref, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch {}
if (pref.voice !== DEVICE && !voices.some((v) => v.id === pref.voice)) pref.voice = voices[0].id;
export let heard = null; // true once something was really spoken, false if the device stayed silent
const audio = new Audio(); audio.preload = 'auto'; const have = {}, blobs = new Map();
const list = (id) => (have[id] ??= fetch(`/voice/${id}/index.json`).then((r) => (r.ok ? r.json() : [])).then((a) => new Set(a)).catch(() => new Set()));
if (pref.voice !== DEVICE) list(pref.voice);
const english = () => (synth?.getVoices() ?? []).filter((v) => /^en/i.test(v.lang)), guess = (t) => 700 + (t.split(/\s+/).length * 390) / pref.rate;
/** The pace of a whole practice also sets the pace of the voice. */
export const speed = (r) => { pref.rate = r; }; export const takes = guess;
let release = null;
export function hush() { audio.pause(); synth?.cancel(); const r = release; release = null; r?.(); }
/** Call inside a tap: phones only allow sound that begins with one. */
export function unlock() { if (unlock.done) return; unlock.done = true; audio.src = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA='; audio.play().catch(() => {}); try { synth?.speak(new SpeechSynthesisUtterance('')); } catch {} }
const file = async (id, k) => { const n = `${id}/${k}`; if (!blobs.has(n)) blobs.set(n, fetch(`/voice/${n}.mp3`).then((r) => { if (!r.ok) throw 0; return r.blob(); }).then((b) => URL.createObjectURL(b)).catch(() => { blobs.delete(n); return null; })); return blobs.get(n); };
/** Fetches the coming lines so that there is no gap before each one. */
export async function prepare(lines) { const id = pref.voice; if (id === DEVICE) return; const h = await list(id); for (const t of lines) { if (pref.voice !== id) return; const k = key(t); if (h.has(k)) await file(id, k); } }
/** Speaks one line and resolves when it is finished. Keeps time even if nothing can be heard. */
export function say(text) {
  hush();
  return new Promise((done) => {
    let over = false; const timers = [], end = () => { if (over) return; over = true; timers.forEach(clearTimeout); if (release === end) release = null; done(); }; release = end;
    recorded(text, end, timers, () => over).then((ok) => { if (!ok && !over) device(text, end, timers, () => over); });
  });
}
async function recorded(text, end, timers, over) {
  if (pref.voice === DEVICE) return false; const k = key(text), h = await list(pref.voice); if (over()) return true; if (!h.has(k)) return false;
  const u = await Promise.race([file(pref.voice, k), new Promise((r) => timers.push(setTimeout(() => r(null), 5000)))]); if (over()) return true; if (!u) return false;
  audio.onended = end; audio.volume = pref.vol; audio.src = u; audio.preservesPitch = true; audio.playbackRate = pref.rate / 0.9;
  try { await audio.play(); audio.playbackRate = pref.rate / 0.9; heard = true; timers.push(setTimeout(end, 30000)); return true; } catch { return over(); }
}
function device(text, end, timers, over) {
  let started = false; if (!synth) { heard ??= false; timers.push(setTimeout(end, guess(text))); return; }
  const v = english(), pick = v.find((x) => /natural|enhanced|premium/i.test(x.name)) || v.find((x) => /en[-_]GB/i.test(x.lang)) || v[0], u = new SpeechSynthesisUtterance(text); if (pick) u.voice = pick; u.lang = pick?.lang ?? 'en-GB'; u.rate = pref.rate; u.volume = pref.vol;
  device.keep = u; u.onstart = () => { started = true; heard = true; }; u.onend = end;
  u.onerror = () => { if (!over() && !started) { heard ??= false; timers.push(setTimeout(end, guess(text))); } else end(); };
  timers.push(setTimeout(() => { if (!started) { heard ??= false; timers.push(setTimeout(end, Math.max(0, guess(text) - 2500))); } }, 2500), setTimeout(end, guess(text) * 2.5 + 5000)); synth.speak(u);
}
export function settings(root, busy = () => false) {
  const sel = root.querySelector('[data-voice]'), rate = root.querySelector('[data-rate]'), hear = root.querySelector('[data-hear]'), vol = root.querySelector('[data-vol]');
  // iPhones only allow volume to be set with the buttons on the phone
  audio.volume = 0.5; if (audio.volume !== 0.5) root.querySelector('[data-voll]').hidden = true; audio.volume = pref.vol; vol.value = pref.vol;
  if (![...sel.options].some((o) => o.value === pref.voice)) pref.voice = sel.options[0].value; // this page has fewer voices
  sel.value = pref.voice; rate.value = String(pref.rate); if (!rate.value) rate.value = '0.9';
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(pref)); } catch {} }, sample = () => { unlock(); if (!busy()) say(SAMPLE); };
  sel.addEventListener('change', () => { pref.voice = sel.value; save(); sample(); }); rate.addEventListener('change', () => { pref.rate = +rate.value; save(); sample(); }); hear.addEventListener('click', sample); vol.addEventListener('input', () => { pref.vol = +vol.value; audio.volume = pref.vol; save(); });
}
