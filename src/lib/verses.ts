// The complete texts. Data: src/data/verses/*.json. Sources and licences: README, "Classical texts".
import ys from '../data/verses/yoga-sutras.json'; import hp from '../data/verses/hatha-pradipika.json'; import bg from '../data/verses/bhagavad-gita.json'; import texts from '../data/texts.json';
export type Verse = { id: string; dev: string[]; iast: string[]; tr: string; mean?: string; words?: string[][]; sp?: string; head?: string; hdev?: string; note?: string; risk?: string; with?: string; study?: string; slip?: [string, string, string][]; fix?: [string, string][] };
export const VERSES: Record<string, Verse[]> = { 'yoga-sutras': ys as Verse[], 'hatha-pradipika': hp as Verse[], 'bhagavad-gita': bg as Verse[] };
export const chapters = (id: string) => (texts as any)[id].chapters as any[];
export const inChapter = (id: string, n: number) => VERSES[id].filter((v) => +v.id.split('.')[0] === n);
export const anchor = (v: { id: string }) => 'v' + v.id.split('.')[1];
export const chapterUrl = (id: string, n: number | string) => `/knowledge/${id}/chapter-${n}/`;
export const verseUrl = (id: string, v: { id: string }) => `${chapterUrl(id, v.id.split('.')[0])}#${anchor(v)}`;
export const chapterUrls = () => Object.keys(VERSES).flatMap((id) => chapters(id).map((c) => chapterUrl(id, c.n)));
/** The established translation of a verse, with the translator’s name. */
export const translation = (id: string, n: string) => { const v = VERSES[id].find((x) => x.id === n)!; return { text: v.tr, by: META[id].by as string }; };
/** Titles of the texts in Devanāgarī. */
export const DEVA: Record<string, string> = { 'yoga-sutras': 'योगसूत्र', 'hatha-pradipika': 'हठप्रदीपिका', 'bhagavad-gita': 'भगवद्गीता' };
export const META: Record<string, any> = {
  'yoga-sutras': { short: 'Yoga Sūtra', alias: 'yoga sutra ys patanjali', one: 'sutra', many: 'sutras', by: 'Charles Johnston, 1912', about: 'The translation is by Charles Johnston, The Yoga Sutras of Patanjali (1912). He reads the text in a spiritual way of his own time. The additional explanation is a short plain-English aid written for this site. It is not a translation or a commentary.', edition: 'GRETIL electronic text of the Yogasūtra (195 sutras). Sutra 3.21a is added from editions that count 196.' },
  'hatha-pradipika': { short: 'Haṭha Pradīpikā', alias: 'hatha yoga pradipika hatha yoga sutra hyp svatmarama', one: 'verse', many: 'verses', by: 'Pancham Sinh, 1914', about: 'The translation is by Pancham Sinh, The Hatha Yoga Pradipika (1914), which is in the public domain. The copy we used contains scanning mistakes, which are left as they are and marked. Some of the wording is dated and some is free. Verse numbers differ between editions.', edition: 'GRETIL electronic text of the Haṭhayogapradīpikā (392 verses). Numbers follow this text. The 1914 translation uses other numbers in places, and we have matched it verse by verse.' },
  'bhagavad-gita': { short: 'Bhagavad Gītā', alias: 'bhagavad gita bg geeta', one: 'verse', many: 'verses', by: 'Annie Besant, 1922', about: 'The translation is by Annie Besant (1922), which is in the public domain. The Sanskrit text, the word-by-word meaning and the additional explanation come from readgita.com under the CC BY 4.0 licence.', edition: 'Sanskrit text as published by readgita.com (700 verses).' },
};
const DN = '०१२३४५६७८९'; const dn = (s: string) => s.replace(/[a-z]/g, '').replace(/\d/g, (d) => DN[+d]);
/** Verse text with the traditional punctuation: a single stroke at the half, a double stroke at the end. */
export const script = (v: Verse) => v.dev.map((l, i, a) => i === a.length - 1 ? `${l} ॥\u00a0${dn(v.id)}\u00a0॥` : a.length % 2 === 0 && i === a.length / 2 - 1 ? `${l}\u00a0।` : l).join('\n');
