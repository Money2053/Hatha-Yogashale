// Downloads the approved photos in src/data/images.json during the build, makes two WebP sizes and stores them on our own site.
// If a photo cannot be fetched, the page shows its drawn illustration instead and the build goes on.
import fs from 'node:fs'; import sharp from 'sharp';
const dir = 'public/photos'; fs.mkdirSync(dir, { recursive: true });
const list = JSON.parse(fs.readFileSync('src/data/images.json')).images.filter((i) => i.url), wait = (ms) => new Promise((r) => setTimeout(r, ms));
const allowed = new Set(['images.unsplash.com', 'upload.wikimedia.org', 'images.pexels.com']); let got = 0, kept = 0; const failed = [];
for (const i of list) {
  if (!/^[a-z0-9-]+$/.test(i.id) || !allowed.has(new URL(i.url).hostname)) throw new Error(`Photo ${i.id}: address or name not allowed`);
  if (!i.creator || !i.source || !i.licence) throw new Error(`Photo ${i.id} has no licence record`);
  if ([1400, 700].every((w) => fs.existsSync(`${dir}/${i.id}-${w}.webp`))) { kept++; continue; }
  for (let n = 1; ; n++) {
    try {
      const r = await fetch(i.url, { headers: { 'User-Agent': 'HathaYogashaleBuild/1.0 (https://github.com/Money2053/Hatha-Yogashale)' }, signal: AbortSignal.timeout(25000) });
      if (!r.ok || !/^image\//.test(r.headers.get('content-type') ?? '')) throw new Error(`status ${r.status}`);
      const b = Buffer.from(await r.arrayBuffer());
      for (const w of [1400, 700]) await sharp(b).rotate().toColourspace('srgb').resize({ width: w, withoutEnlargement: true }).webp({ quality: 76 }).toFile(`${dir}/${i.id}-${w}.webp`);
      got++; break;
    } catch (e) { if (n === 3 || /ENOTFOUND|CONNECT|403/.test(String(e.cause ?? e))) { failed.push(`${i.id} (${e.cause?.code ?? e.message})`); break; } await wait(1500 * n); }
  }
}
console.log(`Photos: ${got} downloaded, ${kept} already here, ${failed.length} not available${failed.length ? ': ' + failed.join(', ') : ''}`);
