// What a course asks for, worked out from the student's real record. Used by the course page, the dashboard and the certificate.
/** @param c {items: string[], quizzes: string[], final?: string, key: string} */
export function standing(c, s) {
  const all = [...c.items, ...(c.final ? [c.final] : [])], done = all.filter((k) => s.done[k]);
  const parts = c.items.filter((k) => !c.quizzes.includes(k)), need = [];
  if (!s.enrolled[c.key]) need.push('Enrol in the course');
  const p = parts.filter((k) => !s.done[k]).length, q = c.quizzes.filter((k) => !s.done[k]).length;
  if (p) need.push(p === 1 ? '1 lesson or practice left' : `${p} lessons and practices left`);
  if (q) need.push(q === 1 ? '1 assessment to pass' : `${q} assessments to pass`);
  if (c.final && !s.done[c.final]) need.push('Pass the final assessment');
  return { total: all.length, done: done.length, pct: Math.round((done.length / all.length) * 100), need, ok: need.length === 0 && !!c.final };
}
export const passMark = (n) => Math.ceil(n * 0.8);
