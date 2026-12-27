// Lists every line the site can speak. Used to record the voices, and by the build to report lines that lack a recording.
import fs from 'node:fs'; import { parse } from 'yaml'; import { key, swap } from '../src/scripts/lines.js';
const dir = (c) => fs.readdirSync(`src/content/${c}/en`).map((f) => ({ slug: f.slice(0, -3), ...parse(fs.readFileSync(`src/content/${c}/en/${f}`, 'utf8').split('\n---\n')[0].slice(4)) })).filter((x) => !x.draft);
const out = new Map(), add = (t) => out.set(key(t), t.trim());
const pr = Object.fromEntries(dir('practices').map((p) => [p.slug, p]));
['Stand tall, and let your breath settle.', 'Breathe in.', 'And breathe out.', 'Last breath.', 'Now the other side.', 'Well done. Notice how you feel now.', 'Your session is complete. Take your time before you move on.', 'Finished. Sit quietly, and let your breath return to normal.'].forEach(add);
for (const p of Object.values(pr)) {
  for (const x of p.pattern ?? []) { add(x.label); add(x.label + '.'); }
  const g = p.guide; if (!g) continue;
  add(`${p.title}. ${g.care} Move slowly, and stop if anything hurts.`);
  for (const n of new Set([3, 5, 8, 15, 30, g.breaths])) add(g.loop ? `Begin now, for ${n} rounds.` : `Stay here for ${n} breaths.`);
  for (const second of g.sides ? [false, true] : [false]) [...g.setup.map((s) => s.say), ...g.cues, ...g.exit].forEach((t) => add(swap(t, second)));
  for (const l of g.loop ?? []) add(l.label + '.');
}
for (const s of dir('sequences')) for (const x of s.steps) { const g = pr[x.practice]?.guide, second = /second side/.test(x.label); add(`${x.label}. ${x.cue}`); if (g) add(`${x.label}. ${second ? '' : g.care}`); }
if (process.argv[2] === '--json') fs.writeFileSync(process.argv[3], JSON.stringify(Object.fromEntries(out)));
else for (const v of JSON.parse(fs.readFileSync('src/data/voices.json'))) { const have = new Set(JSON.parse(fs.readFileSync(`public/voice/${v.id}/index.json`))); const miss = [...out].filter(([k]) => !have.has(k)); console.log(`Voice ${v.id}: ${out.size - miss.length} of ${out.size} lines recorded${miss.length ? '; the device voice speaks the rest' : ''}`); miss.slice(0, 5).forEach(([, t]) => console.log('  missing:', t)); }
