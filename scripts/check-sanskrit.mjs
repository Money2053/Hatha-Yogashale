// Compares every Devanagari text with its IAST transliteration, letter by letter.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const Sanscript = createRequire(import.meta.url)('@indic-transliteration/sanscript');
import { parse } from 'yaml';
const norm = (s) => s.toLowerCase().normalize('NFC').replace(/[\u200c\u200d]/g, '').replace(/m\u0310|~/g, 'ṃ').replace(/[\s\-–'’|।॥.,?ऽ]/g, '').replace(/ii$/, '2').replace(/२$/, '2');
let bad = 0, n = 0;
const check = (where, iast, dev) => { n++; const a = norm(iast), b = norm(Sanscript.t(dev, 'devanagari', 'iast')); if (a !== b) { bad++; console.log('MISMATCH', where, '\n ', a, '\n ', b); } };
for (const c of ['practices', 'lessons']) for (const f of fs.readdirSync(`src/content/${c}/en`)) {
  const m = parse(fs.readFileSync(path.join('src/content', c, 'en', f), 'utf8').split('\n---\n')[0].slice(4));
  if (m.devanagari) check(f, m.sanskrit, m.devanagari);
  if (m.verse) check(f, m.verse.iast, m.verse.devanagari);
  if (m.verse?.commentary) check(f + ' commentary', m.verse.commentary.iast, m.verse.commentary.devanagari);
}
for (const g of JSON.parse(fs.readFileSync('src/data/glossary.json'))) check(g.term, g.term, g.devanagari);
for (const f of fs.readdirSync('src/data/verses')) for (const v of JSON.parse(fs.readFileSync('src/data/verses/' + f))) { check(f + ' ' + v.id, v.iast.join(' '), v.dev.join(' ')); if (v.head) check(f + ' ' + v.id, v.head, v.hdev); }
{ const s = JSON.parse(fs.readFileSync('src/data/surya.json')); for (const m of s.mantras) check('surya mantra', m.iast.replace('oṃ', ''), m.deva.replace('ॐ', '')); for (const v of s.verses) check('surya verse', v.iast, v.deva); }
console.log(`${n} Sanskrit texts checked, ${bad} mismatches`); process.exit(bad ? 1 : 0);
