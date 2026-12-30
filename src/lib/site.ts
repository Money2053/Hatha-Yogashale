import { getCollection } from 'astro:content';
import en from '../i18n/en.json';
import subjects from '../data/subjects.json';
import pathways from '../data/pathways.json';
const strings: Record<string, Record<string, string>> = { en };
export const t = (key: string, locale = 'en') => strings[locale]?.[key] ?? strings.en[key] ?? key;
export const CATS = ['asana', 'surya-namaskara', 'hatha-pradipika', 'ashtanga', 'pranayama', 'meditation', 'yoga-nidra', 'mudra', 'bandha'] as const;
export { subjects, pathways };
export const slug = (e: { id: string }) => e.id.split('/').slice(1).join('/');
const rank = (d: any) => d.modules ? ['beginner', 'intermediate', 'advanced', 'specialised'].indexOf(d.category) : d.order ?? d.minutes ?? 0;
const get = async (c: any, locale = 'en') => (await getCollection(c, (e: any) => !e.data.draft && e.id.startsWith(locale + '/'))).sort((a: any, b: any) => rank(a.data) - rank(b.data)) as any[];
export type Item = { kind: string; slug: string; url: string; title: string; sub: string; summary: string; level: string; minutes: number; topic: string; format: string; figure?: string; devanagari?: string; key: string; entry: any };
let cache: Promise<{ all: Item[]; find: (k: string, s: string) => Item }> | undefined;
export const catalogue = () => (cache ??= build());
async function build() {
  const [p, l, s, q, c] = await Promise.all(['practices', 'lessons', 'sequences', 'quizzes', 'courses'].map((n) => get(n)));
  const sub = (id: string) => subjects.find((x) => x.id === id)?.title ?? t(id);
  const mk = (kind: string, e: any, o: any): Item => ({ kind, slug: slug(e), key: `${kind}:${slug(e)}`, title: e.data.title, summary: e.data.summary ?? '', level: e.data.level, minutes: e.data.minutes, entry: e, sub: '', ...o });
  const all: Item[] = [
    ...p.map((e) => mk('practice', e, { url: e.data.category === slug(e) ? `/practice/${slug(e)}/` : `/practice/${e.data.category}/${slug(e)}/`, sub: e.data.sanskrit, topic: t(e.data.category), format: 'Practical lesson', figure: e.data.figure, devanagari: e.data.devanagari })),
    ...s.map((e) => mk('sequence', e, { url: `/practice/sequences/${slug(e)}/`, sub: `${e.data.minutes} minutes`, topic: t('sequences'), format: 'Guided session' })),
    ...l.map((e) => mk('lesson', e, { url: `/knowledge/${e.data.subject}/${slug(e)}/`, sub: e.data.verse?.ref ?? '', topic: sub(e.data.subject), format: e.data.type === 'verse' ? 'Classical verse' : e.data.subject === 'sanskrit' ? 'Sanskrit lesson' : e.data.subject === 'anatomy' || slug(e) === 'practising-safely' ? 'Scientific explanation' : 'Philosophical article', devanagari: e.data.verse?.devanagari })),
    ...q.map((e) => mk('quiz', e, { url: `/library/quizzes/${slug(e)}/`, summary: `${e.data.questions.length} questions with explanations.`, minutes: Math.ceil(e.data.questions.length * 0.7), topic: sub(e.data.topic), format: { quiz: 'Quiz', chapter: 'Chapter check', module: 'Module check', final: 'Final assessment' }[e.data.kind as string] })),
    ...c.map((e) => mk('course', e, { url: `/courses/${slug(e)}/`, level: e.data.category, sub: e.data.duration, topic: 'Courses', format: 'Course', minutes: 0 })),
  ];
  const map = new Map(all.map((i) => [i.key, i]));
  const find = (k: string, s: string) => { const i = map.get(`${k}:${s}`); if (!i) throw new Error(`Content link points to missing or draft ${k} "${s}"`); return i; };
  return { all, find };
}
