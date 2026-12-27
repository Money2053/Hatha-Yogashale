// Stops the build if a photo is used without a licence record.
import fs from 'node:fs'; import path from 'node:path';
const reg = new Set(JSON.parse(fs.readFileSync('src/data/images.json')).images.map((i) => i.file)), bad = [];
for (const f of fs.readdirSync('src/content', { recursive: true }).filter((f) => f.endsWith('.md'))) { const m = fs.readFileSync(path.join('src/content', f), 'utf8').match(/^image: ['"]?([^'"\n]+)/m); if (m && !reg.has(m[1])) bad.push(`${f} uses ${m[1]}`); }
const walk = (d) => (fs.existsSync(d) ? fs.readdirSync(d, { recursive: true }) : []).filter((f) => /\.(jpe?g|png|webp|avif)$/i.test(f)).map((f) => '/' + path.join(d.replace('public/', ''), f));
for (const f of [...walk('public/assets/yoga'), ...walk('public/media')]) if (!reg.has(f)) bad.push(`${f} is in the site`);
if (bad.length) { console.error('Photos without a licence record in src/data/images.json:\n  ' + bad.join('\n  ')); process.exit(1); }
console.log(`${reg.size} photos registered, none missing a licence`);
