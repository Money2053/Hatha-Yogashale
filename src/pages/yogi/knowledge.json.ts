// Everything Yogi can look up: the complete texts, our lessons and practices, and the free translations in src/data/yogi/library.json.
import library from '../../data/yogi/library.json'; import guides from '../../data/guides.json'; import glossary from '../../data/glossary.json';
import { VERSES, META, verseUrl, chapters, chapterUrl } from '../../lib/verses'; import { catalogue } from '../../lib/site';
const ID: Record<string, string> = { 'yoga-sutras': 'ys', 'hatha-pradipika': 'hp', 'bhagavad-gita': 'bg' };
const md = (s = '') => s.replace(/^#+\s*(.+?)[.:]?\s*$/gm, '$1: ').replace(/^\s*(?:[-*]|\d+\.)\s+(.+?)[.;]?\s*$/gm, '• $1;').replace(/;(\s*)(?=\n\s*\n(?!•)|$)/g, '.$1').replace(/^\|?[\s:|-]+\|?$/gm, '').replace(/^\|(.+)\|$/gm, '$1.').replace(/ \| /g, ', ').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/[*_#>`]+/g, '').replace(/\s+/g, ' ').trim();
const cut = (s: string, n = 800) => { const o: string[] = []; let c = ''; for (const x of s.split(/(?<=[.!?”])\s+/)) { if (c && c.length + x.length > n) { o.push(c); c = ''; } c = (c + ' ' + x).trim(); } if (c) o.push(c); return o; };
export const GET = async () => {
  const { all } = await catalogue(); const P: any[] = [];
  for (const id of Object.keys(VERSES)) {
    for (const v of VERSES[id]) if (v.tr || v.mean) P.push({ s: ID[id], r: `${META[id].short} ${v.id}`, t: v.tr || '', v: v.iast.join(' / '), ...(v.mean ? { m: v.mean } : {}), u: verseUrl(id, v), ...(v.risk ? { c: 1 } : {}) });
    for (const c of chapters(id)) { const g = (guides as any)[id][c.n]; P.push({ s: 'site', r: `${META[id].short}, chapter ${c.n}: ${c.title}`, t: md(`${c.sanskrit}. ${c.verses} ${META[id].many}. ${g.about} Parts: ${g.parts.map((p: any) => `${c.n}.${p[0]}–${p[1]} ${p[2]}`).join('; ')}. In practice: ${g.practice}`), u: chapterUrl(id, c.n) }); }
  }
  for (const i of all) {
    const d = i.entry.data, r = i.sub && i.kind === 'lesson' ? `${i.sub}: ${i.title}` : i.kind === 'practice' ? `${i.title} (${i.sub})` : i.title;
    const add = (t: string) => cut(md(t)).forEach((x) => P.push({ s: 'site', r, t: x, u: i.url }));
    if (i.kind === 'practice') { add(`${i.summary} ${md(i.entry.body)}`); add(`How to practise ${i.title}: ${d.steps.join(' ')} ${d.breathing ?? ''}`); add(`Care in ${i.title}: ${d.precautions.join(' ')} Easier versions: ${d.modifications.join(' ')} Common mistakes: ${d.mistakes.join('. ')}.`); }
    else if (i.kind === 'lesson') { const c = d.verse?.commentary; add(i.summary + ' ' + i.entry.body); if (c) add(`Traditional commentary, ${c.author}, ${c.work}. Our summary: ${c.summary}`); if (d.practical) add('In practice: ' + d.practical); }
    else if (i.kind === 'course' || i.kind === 'sequence') add(`${i.format}. ${i.summary} ${d.duration ?? `${d.minutes} minutes`}, level ${i.level}.`);
  }
  for (const g of glossary as any[]) P.push({ s: 'site', r: `Glossary: ${g.term}`, t: `${g.term} (${g.devanagari}): ${g.meaning}`, u: '/library/glossary/' });
  P.push({ s: 'site', r: 'Health and safety', t: 'Stop with sharp, pinching or radiating pain, numbness or tingling that does not pass, dizziness, breathlessness or a racing heart. Ask a clinician first if you are pregnant or have recently given birth, or have heart disease, uncontrolled blood pressure, glaucoma, osteoporosis, a disc problem, epilepsy, a lung condition, a serious psychiatric condition, or a recent injury or operation. We teach without breath retention, apart from a brief pause in Uḍḍīyāna Bandha.', u: '/health/' });
  const sources: any = { site: ['Hatha Yogashale lesson', '', ''], ...Object.fromEntries(Object.keys(ID).map((k) => [ID[k], [META[k].short, ...META[k].by.split(', ')]])), ...library.sources };
  return new Response(JSON.stringify({ sources, passages: [...P, ...library.passages] }), { headers: { 'Content-Type': 'application/json' } });
};
