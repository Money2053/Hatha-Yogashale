// Every page the admin can open or close. Read by the worker (worker/control.js) and, for the admin only, by /manage/.
import { catalogue, CATS, t, subjects } from '../../lib/site'; import { VERSES, chapters, chapterUrl, META } from '../../lib/verses';
export async function GET() {
  const { all } = await catalogue(), groups = [...CATS, 'sequences'].map((c) => ({ g: c as string, t: t(c), s: 'Practice' })).concat(subjects.map((s: any) => ({ g: 'k-' + s.id, t: s.title, s: 'Knowledge' })), [{ g: 'courses', t: 'Courses', s: 'Courses and tests' }, { g: 'quizzes', t: 'Quizzes', s: 'Courses and tests' }]);
  const of = (i: any) => (i.kind === 'practice' ? i.entry.data.category : i.kind === 'sequence' ? 'sequences' : i.kind === 'lesson' ? 'k-' + i.entry.data.subject : i.kind === 'course' ? 'courses' : 'quizzes');
  const items = [...Object.keys(VERSES).flatMap((id) => chapters(id).map((c) => ({ k: `text:${id}-${c.n}`, u: chapterUrl(id, c.n), t: `${META[id].short}, chapter ${c.n}: ${c.title}`, g: 'k-' + id }))), ...all.map((i) => ({ k: i.key, u: i.url, t: i.kind === 'practice' ? `${i.title} (${i.sub})` : i.sub && i.kind === 'lesson' ? `${i.sub}: ${i.title}` : i.title, g: of(i) }))];
  return new Response(JSON.stringify({ groups, items }), { headers: { 'Content-Type': 'application/json' } });
}
