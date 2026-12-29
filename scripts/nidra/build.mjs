// Joins the recorded lines and silences into complete Yoga Nidrā recordings, during the build.
// All parts are MP3 of the same kind (24 kHz, mono, 48 kbit/s, every frame 144 bytes, no bit reservoir), so frames can simply be put in a row.
import fs from 'node:fs';
const plan = JSON.parse(fs.readFileSync('nidra/plan.json')), out = 'public/nidra/', FRAME = 144, quiet = fs.readFileSync('nidra/silence.mp3').subarray(FRAME * 10, FRAME * 11); fs.mkdirSync(out, { recursive: true });
for (const [id, list] of Object.entries(plan)) {
  const [m, voice] = id.split('-'), clip = (k) => { const b = fs.readFileSync(k === 'bell' ? 'nidra/bell.mp3' : `nidra/${voice}/${k}.mp3`); if (b.length % FRAME || b[0] !== 0xff) throw new Error(`nidra: ${k} is not in the right format`); return b; };
  const b = Buffer.concat(list.flatMap(([k, n]) => [clip(k), Buffer.alloc(n * FRAME, quiet)])); fs.writeFileSync(`${out}yoga-nidra-${m}-${voice}.mp3`, b); if (b.length > 24.9 * 1048576) throw new Error('nidra: file too large for Cloudflare');
}
console.log(`${Object.keys(plan).length} Yoga Nidrā recordings joined`);
