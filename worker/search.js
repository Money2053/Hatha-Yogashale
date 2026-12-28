// Finds the passages that fit a question: BM25 over the whole library, exact verse numbers, and a small bridge between
// Sanskrit terms and everyday English. No AI is used here, so the passages are always real.
const STOP = new Set('a an the and or of to in on is are was were be been it its this that these those i me my we our you your he she they them his her their what which who whom how why when where do does did can could should would will shall may might must about with from for by at as if not no so than then there here have has had tell explain say says said please give want know mean meaning means between more most some any all also into out up yoga text verse chapter according'.split(' '));
export const norm = (s) => String(s).toLowerCase().normalize('NFC').replace(/ṛ|ṝ/g, 'ri').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’'‘`]/g, '').replace(/sh/g, 's').replace(/chh|ch/g, 'c').replace(/w/g, 'v').replace(/ee/g, 'i').replace(/oo/g, 'u').replace(/aa/g, 'a').replace(/ngy|jny/g, 'jn').replace(/mk/g, 'nk');
const stem = (w) => w.length > 5 ? w.replace(/(ings?|edly|ed|es|s)$/, '') : w.length > 3 ? w.replace(/s$/, '') : w;
const STOPN = new Set([...STOP].map((w) => stem(norm(w))));
export const words = (s) => (norm(s).match(/[a-z]{2,}/g) || []).map(stem).filter((w) => w.length > 1 && !STOPN.has(w));
const BRIDGE = [
  'breath breathing pranayama prana inhalation exhalation', 'posture pose asana seat', 'meditation dhyana contemplation', 'concentration dharana', 'absorption samadhi trance', 'mind chitta citta manas', 'detachment dispassion vairagya nonattachment', 'practice abhyasa', 'restraints yama', 'observances niyama', 'nonviolence nonharming ahimsa', 'truth truthfulness satya', 'contentment santosha', 'surrender devotion ishvara pranidhana bhakti', 'suffering pain affliction klesha dukkha', 'ignorance avidya', 'liberation freedom moksha kaivalya emancipation', 'action work karma', 'knowledge jnana wisdom', 'self soul atman purusha', 'nature prakriti', 'qualities gunas sattva rajas tamas', 'food diet eating mitahara', 'cleansing purification shatkarma dhauti neti basti nauli kapalabhati trataka', 'energy kundalini serpent shakti', 'channels nadi sushumna ida pingala', 'cakra chakra lotus centre muladhara', 'lock bandha', 'seal gesture mudra', 'sound nada anahata', 'om aum pranava syllable', 'teacher guru', 'duty dharma', 'death dying imperishable', 'fear courage fearless', 'anger desire lust', 'sleep dream waking turiya', 'corpse shavasana mritasana rest', 'lotus padmasana', 'retention kumbhaka', 'gaze trataka drishti', 'obstacles antaraya distractions', 'intuition pratibha', 'balance equanimity samatva', 'faith shraddha', 'peace calm shanti tranquil', 'withdrawal pratyahara senses',
].map((l) => [...new Set(words(l))]);
const TEXTS = [['bg', /\b(gita|geeta|bg|bhagavad)\b/], ['ys', /\b(yoga ?sutras?|sutras?|ys|patanjali)\b/], ['hp', /\b(hatha ?(yoga)? ?pradipika|pradipika|hyp|hp|svatmarama)\b/], ['ghs', /\b(gheranda|gerand[ah]?|geranda)\b/], ['ss', /\b(s[hi]*iva ?sa[mn]hita|shiva samhita|siva samhita)\b/], ['up', /\b(upanis?h?ads?|upanisads?)\b/], ['viv', /\bvivekananda\b/]];
const flat = (s) => String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const UPN = ['isa', 'kena', 'katha', 'prasna', 'mundaka', 'mandukya', 'taittiriya', 'aitareya', 'candogya', 'brihadaranyaka', 'svetasvatara', 'kausitaki', 'maitri', 'kaivalya', 'amritabindu', 'tejobindu', 'sandilya', 'yogatattva', 'dhyanabindu', 'hamsa', 'amritanada', 'nadabindu', 'yogakundali'];

// words in titles of texts say where to look, not what to look for
const NAMES = new Set(words('gita geeta bhagavad bg sutra sutras patanjali ys hatha pradipika hyp hp svatmarama gheranda geranda samhita siva shiva sanhita upanishad upanishads vivekananda'));
export function build(kb) {
  const P = kb.passages, post = new Map(), len = new Float32Array(P.length), refs = new Map(); let total = 0;
  P.forEach((p, i) => {
    const tf = new Map(), put = (s, k) => { for (const w of words(s)) tf.set(w, (tf.get(w) || 0) + k); };
    put(p.r, p.s === 'site' ? 2.5 : 1); put(p.t, 1); if (p.v) put(p.v, 0.7); if (p.m) put(p.m, 0.8);
    let n = 0; for (const [w, k] of tf) { n += k; let l = post.get(w); if (!l) post.set(w, (l = [])); l.push(i, k); } len[i] = n; total += n;
    if (p.s !== 'site') { const m = /(\d+)\.(\d+)(?:[–-](\d+))?(?:,|$)/.exec(p.r); if (m) for (let v = +m[2]; v <= +(m[3] || m[2]) && v < +m[2] + 30; v++) { const k = `${p.s} ${m[1]}.${v}`; refs.has(k) ? refs.get(k).push(i) : refs.set(k, [i]); } }
    else { const m = /^(Yoga Sūtra|Haṭha (?:Yoga )?Pradīpikā|Bhagavad Gītā) (\d+\.\d+)/.exec(p.r); if (m) { const k = `${{ Y: 'ys', H: 'hp', B: 'bg' }[m[1][0]]} ${m[2]}`; refs.has(k) ? refs.get(k).push(i) : refs.set(k, [i]); } }
  });
  return { kb, P, post, len, avg: total / P.length, refs };
}
/** The verses that a question names, such as "Gita 2.47" or "chapter 2 verse 47 of the Gita". */
export function named(q) {
  const f = flat(q), t = TEXTS.filter(([, re]) => re.test(f)).map(([id]) => id), nums = [...f.matchAll(/\b(\d{1,2}) ?[.:] ?(\d{1,3})\b/g)].map((m) => `${+m[1]}.${+m[2]}`);
  const m = /chapter (\d{1,2})[^\d]{1,25}(?:verse|sutra|sloka|shloka)s? (\d{1,3})/.exec(f); if (m) nums.push(`${+m[1]}.${+m[2]}`);
  return { texts: t, nums: [...new Set(nums)].slice(0, 4) };
}
export function search(ix, q, { limit = 8, prev = '' } = {}) {
  const n = named(q), N = ix.P.length, W = new Map(), ups = UPN.filter((u) => norm(q).includes(u));
  let own = words(q); if (n.texts.length || ups.length) { const rest = own.filter((w) => !NAMES.has(w) && !ups.includes(w)); if (rest.length || n.nums.length) own = rest; } own.forEach((w) => W.set(w, 1)); if (prev) words(prev).forEach((w) => W.has(w) || W.set(w, own.length < 3 ? 0.7 : 0.25));
  for (const g of BRIDGE) if (g.some((w) => own.includes(w))) for (const w of g) if (!W.has(w)) W.set(w, 0.4);
  const S = new Map();
  for (const [w, k] of W) { const l = ix.post.get(w); if (!l) continue; const df = l.length / 2, idf = Math.log(1 + (N - df + 0.5) / (df + 0.5)); for (let a = 0; a < l.length; a += 2) { const i = l[a], tf = l[a + 1]; S.set(i, (S.get(i) || 0) + k * idf * (tf * 2.2) / (tf + 1.2 * (0.35 + 0.65 * ix.len[i] / ix.avg))); } }
  const wanted = new Set(n.texts), out = [], per = new Map(), seen = new Set();
  if (wanted.has('ys')) wanted.add('ysv'); if (wanted.has('up')) { wanted.add('yu'); wanted.add('mau'); }
  const take = (i, force) => { const p = ix.P[i], g = p.s === 'site' ? p.u : p.s; if (seen.has(i)) return; const c = per.get(g) || 0, cap = p.s === 'site' ? 1 : wanted.has(p.s) ? 4 : 2; if (!force && c >= cap) return; seen.add(i); per.set(g, c + 1); out.push(i); };
  for (const v of n.nums) for (const s of (n.texts.length ? [...wanted] : ['bg', 'ys', 'hp'])) for (const i of (ix.refs.get(`${s} ${v}`) || []).slice(0, 3)) if (out.length < 5) take(i, true);
  const exact = out.length;
  if (exact && !own.length) for (const v of n.nums.slice(0, 1)) for (const s of n.texts) { const [c, k] = v.split('.').map(Number); for (const d of [-1, 1, 2]) for (const i of (ix.refs.get(`${s} ${c}.${k + d}`) || []).slice(0, 1)) take(i, true); }
  const ranked = [...S].map(([i, x]) => { const p = ix.P[i]; let k = 1; if (wanted.has(p.s)) k *= 2.6; if (p.s === 'site') k *= 1.15; if (p.s === 'viv') k *= 0.85; if (ups.length && ups.some((u) => norm(p.r).includes(u))) k *= 2.2; if (p.t.length < 60) k *= 0.8; return [i, x * k]; }).sort((a, b) => b[1] - a[1]);
  const best = ranked[0]?.[1] || 0; for (const [i, x] of ranked) { if (out.length >= limit || x < best * 0.35) break; take(i); }
  return { hits: out.map((i) => ix.P[i]), best, exact, known: own.filter((w) => ix.post.has(w)).length, own: own.length };
}
