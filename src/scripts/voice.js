// Spoken guidance. Uses the voice built into the visitor's own device; nothing is recorded or sent by this site.
const KEY = 'hys-voice-v1', synth = 'speechSynthesis' in window ? speechSynthesis : null;
let pref = { voice: '', rate: 0.9 }; try { pref = { ...pref, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch {}
export const hasVoice = !!synth;
export let heard = null; // true once the device has really spoken, false if it stayed silent
const english = () => (synth?.getVoices() ?? []).filter((v) => /^en/i.test(v.lang));
const best = () => { const v = english(); return v.find((x) => x.voiceURI === pref.voice) || v.find((x) => /natural|enhanced|premium|google uk english female/i.test(x.name)) || v.find((x) => /en[-_]GB/i.test(x.lang)) || v[0]; };
const guess = (t) => 700 + (t.split(/\s+/).length * 390) / pref.rate;
let release = null;
export function hush() { synth?.cancel(); const r = release; release = null; r?.(); }
/** Speaks one line and resolves when it is finished. Keeps time even on a device without a voice. */
export function say(text) {
  hush();
  return new Promise((done) => {
    let over = false, started = false; const timers = []; const end = () => { if (over) return; over = true; timers.forEach(clearTimeout); if (release === end) release = null; done(); }; release = end;
    if (!synth) { timers.push(setTimeout(end, guess(text))); return; }
    const u = new SpeechSynthesisUtterance(text), v = best(); if (v) u.voice = v; u.lang = v?.lang ?? 'en-GB'; u.rate = pref.rate; u.pitch = 0.95;
    say.keep = u; // some browsers drop the end event if the line is garbage collected
    u.onstart = () => { started = true; heard = true; }; u.onend = end;
    u.onerror = () => { if (!over && !started) { heard ??= false; timers.push(setTimeout(end, guess(text))); } else end(); };
    timers.push(setTimeout(() => { if (!started) { heard ??= false; timers.push(setTimeout(end, Math.max(0, guess(text) - 2500))); } }, 2500), setTimeout(end, guess(text) * 2.5 + 5000));
    synth.speak(u);
  });
}
export const swap = (t, second) => t.replace(/\{([lr])\}/g, (_, s) => ((s === 'r') !== !!second ? 'right' : 'left'));
export function settings(root) {
  const sel = root.querySelector('[data-voice]'), rate = root.querySelector('[data-rate]');
  const fill = () => { const v = english(); sel.closest('label').hidden = v.length < 2; const b = best(); sel.replaceChildren(...v.map((x) => { const o = new Option(x.name.replace(/\s*\(.*\)/, '') + ` (${x.lang.replace('_', '-')})`, x.voiceURI); o.selected = x === b; return o; })); };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(pref)); } catch {} };
  fill(); synth?.addEventListener?.('voiceschanged', fill); rate.value = String(pref.rate); if (!rate.value) rate.value = '0.9';
  sel.addEventListener('change', () => { pref.voice = sel.value; save(); }); rate.addEventListener('change', () => { pref.rate = +rate.value; save(); });
}
