// Hero landscape, one picture per technique, and category pictures. People are rendered from the 3D student in public/fig.
import { figure, plain } from './figure.js';
const G = '#263F34', G2 = '#496452', L = '#E1E9DF', O = '#B89B6A', B = '#74624B', C = '#FFFDFA', SK = '#B9805C', HR = '#2A2622', TOP = '#8FA08D';
const place = (id, x, y, w, h, o) => figure(id, { ground: false, wide: true, ...o }).replace('<svg class="fig"', `<svg class="fig" preserveAspectRatio="xMidYMax meet" x="${x}" y="${y}" width="${w}" height="${h}"`);
const pine = (x, y, h, c) => `<path fill="${c}" d="M${x} ${y - h}L${x + h * 0.17} ${y - h * 0.62}H${x + h * 0.09}L${x + h * 0.23} ${y - h * 0.34}H${x + h * 0.12}L${x + h * 0.29} ${y - h * 0.06}H${x + h * 0.03}V${y}H${x - h * 0.03}V${y - h * 0.06}H${x - h * 0.29}L${x - h * 0.12} ${y - h * 0.34}H${x - h * 0.23}L${x - h * 0.09} ${y - h * 0.62}H${x - h * 0.17}Z"/>`;
export function scene() {
  const birch = (x, y, h) => `<path d="M${x} ${y}L${x + 4} ${y - h}H${x + 11}L${x + 14} ${y}Z" fill="#F3EFE4"/>` + [0.2, 0.34, 0.47, 0.6, 0.74, 0.86].map((k, i) => `<path d="M${x + (i % 2 ? 2 : 6)} ${y - h * k}h${i % 2 ? 6 : 5}" stroke="${G}" stroke-width="2.4"/>`).join('');
  return `<svg class="scene" viewBox="0 0 1440 760" preserveAspectRatio="xMaxYMax slice" role="img" aria-label="Illustration: a person sits in meditation beside a quiet lake at sunrise, with forest and hills behind.">
<rect width="1440" height="760" fill="#EFE9DA"/><rect y="250" width="1440" height="200" fill="#F1E5CC"/><circle cx="1050" cy="318" r="176" fill="#EBD5A6"/><circle cx="1050" cy="318" r="134" fill="#E2C68D"/>
<path d="M0 430C160 370 260 392 380 356C520 314 610 376 760 350C900 326 1010 380 1140 348C1260 318 1350 352 1440 330V520H0Z" fill="#CBD4C2"/>
<path d="M0 470C140 430 300 452 440 420C600 384 700 440 860 424C1010 408 1120 446 1260 414C1340 396 1400 404 1440 398V540H0Z" fill="#A3B39C"/>
${[40, 92, 150, 196, 262, 318, 380, 442, 512, 566, 640, 700].map((x, i) => pine(x, 506, 54 + ((i * 37) % 34), '#6E8670')).join('')}${[1196, 1240, 1292, 1336, 1388, 1430].map((x, i) => pine(x, 506, 60 + ((i * 29) % 40), '#6E8670')).join('')}
<path d="M0 500H1440V660H0Z" fill="#C9D5CB"/><path d="M916 500H1184L1150 660H950Z" fill="#E6D9B2" opacity=".75"/>
${[[120, 530, 210], [420, 552, 160], [700, 526, 120], [980, 540, 150], [1010, 570, 90], [1240, 556, 150], [250, 590, 240], [620, 604, 180]].map(([x, y, w]) => `<path d="M${x} ${y}h${w}" stroke="#F3F1E4" stroke-width="3" stroke-linecap="round" opacity=".8"/>`).join('')}
<path d="M0 640C200 612 420 640 640 622C860 604 1100 596 1440 620V760H0Z" fill="${G2}"/><path d="M0 694C260 664 520 700 780 676C1040 652 1240 668 1440 660V760H0Z" fill="${G}"/>
${birch(1316, 690, 560)}${birch(1372, 706, 640)}${birch(1270, 676, 430)}
${[[1230, 236, 62], [1296, 168, 78], [1352, 116, 84], [1412, 168, 90], [1262, 292, 48], [1430, 262, 66], [1330, 60, 70], [1420, 58, 80]].map(([x, y, r], i) => `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * 0.66}" fill="${i % 2 ? '#7E9379' : '#90A389'}"/>`).join('')}
<ellipse cx="1030" cy="688" rx="196" ry="20" fill="#1C3027"/>${place('dhyana', 743, 285, 573, 420)}
${[[806, 690], [840, 700], [1206, 692], [1236, 704], [716, 704]].map(([x, y]) => `<path d="M${x} ${y}q-7 -22 -13 -30M${x} ${y}q1 -26 2 -36M${x} ${y}q8 -20 15 -27" stroke="#8FA081" stroke-width="3" fill="none" stroke-linecap="round"/>`).join('')}</svg>`;
}
const wrap = (bg, body, view = '0 0 320 200') => `<svg class="art" viewBox="${view}" aria-hidden="true"><rect width="320" height="200" fill="${bg}"/>${body}</svg>`;
const ground = (c = O) => `<path d="M50 184H270" stroke="${c}" stroke-width="2.4" stroke-linecap="round"/>`;
const seat = (id = 'sukhasana', o) => place(id, -4, -45, 328, 240, o);
const arrow = (d, c = G) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="3.4" stroke-linecap="round" marker-end="url(#ah)"/>`;
const defs = `<defs><marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4.4" markerHeight="4.4" orient="auto-start-reverse"><path d="M1 1L8 5L1 9" fill="none" stroke="${G}" stroke-width="2" stroke-linecap="round"/></marker></defs>`;
const pic = (n, x, y, w, h) => `<image href="/fig/${n}.webp" x="${x}" y="${y}" width="${w}" height="${h}"/>`;
// the face from the front; used where the technique happens at the nose, throat or eyes
export const face = () => pic('face', 42, 20, 236, 205.5);
const full = (n) => pic(n, 0, 0, 320, 200);
// the breathing organs on a plain body: lungs, and the diaphragm below them
export const lungs = (inhale) => `<g transform="translate(160 0)"><path d="M0 62V88M0 88L-13 100M0 88L13 100" stroke="#8A6B52" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M-6 92C-30 90 -42 112 -42 ${inhale ? 150 : 140}C-30 ${inhale ? 140 : 126} -14 ${inhale ? 141 : 126} -5 ${inhale ? 146 : 131}ZM6 92C30 90 42 112 42 ${inhale ? 150 : 140}C30 ${inhale ? 140 : 126} 14 ${inhale ? 141 : 126} 5 ${inhale ? 146 : 131}Z" fill="#D98E7C" opacity=".88"/><path d="${inhale ? 'M-48 158C-28 146 28 146 48 158' : 'M-46 154C-28 126 28 126 46 154'}" fill="none" stroke="${O}" stroke-width="5" stroke-linecap="round"/></g>`;
const lock = (y, on, t) => `<circle cx="160" cy="${y}" r="${on ? 9 : 6}" fill="${on ? O : 'none'}" stroke="${on ? G : O}" stroke-width="2.4"/>` + (on ? `<path d="M178 ${y}h58" stroke="${G}" stroke-width="2"/><circle cx="240" cy="${y}" r="3.4" fill="${G}"/>` : '');
const body = (n) => seat('sukhasana') + [62, 114, 158].map((y, i) => lock(y, i === n)).join('');
const JAL = 0.8016; // the same for the side view with the chin lowered
const SIDE = 0.8126; // width of the side view compared with its height, set for a height of 150
// rest at night; the moon grows with the length of the session, from a thin crescent to full
const night = (k) => { const r = 23, x = 244, y = 52, a = Math.abs(1 - 2 * k) * r; return wrap('#22362F', `<circle cx="${x}" cy="${y}" r="46" fill="#2E463C"/><circle cx="${x}" cy="${y}" r="${r}" fill="#3B5448"/><path d="M${x} ${y - r}A${r} ${r} 0 0 1 ${x} ${y + r}A${a} ${r} 0 0 ${k > 0.5 ? 1 : 0} ${x} ${y - r}Z" fill="#EBD9AE"/>${[[36, 34], [74, 62], [118, 28], [158, 58], [196, 26], [290, 104], [52, 98], [186, 96], [128, 88]].map(([a, b], i) => `<circle cx="${a}" cy="${b}" r="${i % 3 ? 1.3 : 2}" fill="#D9CFAE"/>`).join('')}<path d="M0 168C70 160 240 160 320 168V200H0Z" fill="#2E463C"/><path d="M34 178H286" stroke="${O}" stroke-width="7" stroke-linecap="round"/>` + place('savasana', -62, -106, 440, 292)); };
const T = {
  'diaphragmatic-breathing': () => wrap(L, `<path d="M22 171H298" stroke="${O}" stroke-width="2.4" stroke-linecap="round"/>` + place('supine-breath', -60, -115, 500, 312)),
  'nadi-shodhana': () => wrap(L, full('hand-nadi')),
  ujjayi: () => wrap('#E7E2D4', defs + face() + [0, 1, 2].map((i) => `<path d="M${146 - i * 2} ${142 + i * 6}q14 5 ${28 + i * 4} 0" fill="none" stroke="${G}" stroke-width="2.4" stroke-linecap="round"/>`).join('')),
  bhramari: () => wrap('#F1E9D8', face() + [66, 88, 110].map((r) => `<path d="M${160 - r} ${120 - r * 0.42}q-10 ${r * 0.42} 0 ${r * 0.84}M${160 + r} ${120 - r * 0.42}q10 ${r * 0.42} 0 ${r * 0.84}" fill="none" stroke="${O}" stroke-width="3" stroke-linecap="round"/>`).join('')),
  'breath-awareness': () => wrap('#DDE6DF', [110, 84, 58].map((r, i) => `<circle cx="160" cy="104" r="${r}" fill="${['#D2DED4', '#C5D4C8', '#B8CABD'][i]}"/>`).join('') + seat('dhyana')),
  'body-scan': () => wrap('#E9E3D5', ground() + place('savasana', -40, -46, 400, 250) + [50, 94, 138, 211, 268].map((x, i) => `<circle cx="${x}" cy="${[163, 164, 165, 169, 168][i]}" r="5" fill="${O}" stroke="${C}" stroke-width="1.6"/>`).join('') + `<path d="M50 132H268" stroke="${O}" stroke-width="1.8" stroke-dasharray="4 5"/>`),
  trataka: () => wrap('#33493E', `<circle cx="244" cy="98" r="46" fill="#48604F"/><circle cx="244" cy="98" r="24" fill="#6F7B58"/>` + pic('seat-side', 30, 30, 150 * SIDE, 150) + `<path d="M84 53L230 94" stroke="#D9C79C" stroke-width="1.8" stroke-dasharray="3 6"/><rect x="238" y="112" width="12" height="54" rx="2" fill="${C}"/><path d="M244 84C252 96 252 106 244 110C236 106 236 96 244 84Z" fill="#E6BE6A"/><path d="M226 168h36" stroke="${O}" stroke-width="5" stroke-linecap="round"/>`),
  'surya-namaskara': () => wrap('#E1E9DF', `<image href="/fig/surya/card.webp" x="0" y="0" width="320" height="200"/>`),
  ashtanga: () => wrap('#E3E8DC', ground() + place('utthita-trikonasana', -34, 14, 200, 178) + place('urdhva-mukha-svanasana', 150, 78, 190, 116)),
  'yoga-nidra-15': () => night(0.16), 'yoga-nidra-30': () => night(0.5), 'yoga-nidra-45': () => night(0.78), 'yoga-nidra-60': () => night(1), 'yoga-nidra': () => night(0.5),
  'jnana-mudra': () => wrap('#F1E9D8', full('hand-jnana')),
  'dhyana-mudra': () => wrap('#E3E8DC', full('hand-dhyana')),
  'anjali-mudra': () => wrap('#EFE6D4', full('hand-anjali')),
  'mula-bandha': () => wrap(L, body(2)), 'uddiyana-bandha': () => wrap('#E7E2D4', ground() + place('uddiyana', -24, -12, 340, 212)), 'jalandhara-bandha': () => wrap('#F1E9D8', pic('jalandhara', 160 - 88 * JAL, 12, 176 * JAL, 176)),
  asana: () => wrap(L, ground() + place('vrksasana', -10, 6, 200, 186) + place('trikonasana', 122, 20, 200, 172)),
  sequences: () => wrap('#E7E2D4', ground() + place('tadasana', -36, 34, 190, 157) + place('adho-mukha-svanasana', 62, 60, 170, 130) + place('sukhasana', 196, 88, 126, 102)),
  practice: () => wrap(L, `<circle cx="160" cy="92" r="72" fill="#EFE3C6"/>` + ground() + place('virabhadrasana-2', 20, 4, 280, 184)),
  knowledge: () => wrap('#EFE6D4', `<g fill="#E0CFA8" stroke="${B}" stroke-width="1.6">${[0, 1, 2, 3].map((i) => `<rect x="34" y="${44 + i * 31}" width="252" height="23" rx="3"/>`).join('')}</g><g fill="${B}">${[0, 1, 2, 3].map((i) => `<circle cx="112" cy="${55.5 + i * 31}" r="2.6"/><circle cx="208" cy="${55.5 + i * 31}" r="2.6"/>`).join('')}</g><path d="M112 34V166M208 34V166" stroke="${G2}" stroke-width="1.8"/>`),
  courses: () => wrap('#E3E8DC', `<path d="M46 150H110V118H174V86H238V54H286" fill="none" stroke="${O}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><g fill="${C}" stroke="${G}" stroke-width="3"><circle cx="78" cy="150" r="10"/><circle cx="142" cy="118" r="10"/><circle cx="206" cy="86" r="10"/></g><circle cx="270" cy="54" r="13" fill="${G}"/><path d="M264 54l4.500 5l8-9.500" fill="none" stroke="${C}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>`),
  'foundations-of-hatha-yoga': () => wrap(L, ground() + place('tadasana', -24, 14, 200, 177) + place('sukhasana', 122, 40, 190, 150)),
  'breath-and-pranayama': () => T['nadi-shodhana'](),
  'hatha-pradipika-study': () => wrap('#33493E', `<text x="160" y="122" text-anchor="middle" font-family="Noto Serif Devanagari, serif" font-size="62" fill="#E5D3A3">हठ</text><path d="M70 152H250" stroke="${O}" stroke-width="2"/>`),
  'anatomy-for-yoga': () => wrap(L, defs + plain(160, -34, 330) + lungs(true) + arrow('M160 162V180')),
  'paths-of-the-gita': () => wrap(L, `<text x="160" y="122" text-anchor="middle" font-family="Noto Serif Devanagari, serif" font-size="62" fill="${G}">गीता</text><path d="M70 152H250" stroke="${O}" stroke-width="2"/>`),
  'reading-the-classics': () => wrap('#EFE6D4', `<text x="160" y="122" text-anchor="middle" font-family="Noto Serif Devanagari, serif" font-size="62" fill="${G}">सूत्र</text><path d="M70 152H250" stroke="${O}" stroke-width="2"/>`),
};
T.pranayama = T['nadi-shodhana']; T.meditation = T['breath-awareness']; T.mudra = T['jnana-mudra']; T.bandha = T['mula-bandha'];
const live = (n) => () => wrap('#DCEBFA', `<image href="/fig/hatha/${n}.webp" x="0" y="0" width="320" height="200"/>`); // the 3D yogi of the Haṭha Yoga Pradīpikā section
Object.assign(T, { 'hatha-pradipika': live('card'), 'hatha-yoga-pradipika': live('hp-siddhasana'), 'hatha-pradipika-postures': live('hp-matsyendrasana'), 'hatha-pradipika-breath': live('hp-nadi-shodhana'), 'hatha-pradipika-complete': live('hp-mahamudra') });
const get = (k) => T[k] ?? (/^hp-(?!chapter)/.test(k) ? live(k) : undefined);
export const hasTile = (k) => !!get(k);
export const tile = (k) => get(k)().replaceAll('url(#ah)', `url(#ah-${k})`).replaceAll('id="ah"', `id="ah-${k}"`);
// The breathing hand on the face, in the same frame as the face picture: 'r' closes the right nostril, 'l' the left.
const hand = (c) => { const [x, w] = c === 'r' ? [-0.2116, 0.4342] : [-0.2121, 0.4347]; return pic('nadi-' + c, 160 + x * 526, 20, w * 526, 0.3905 * 526); };
/** Four faces showing one round of alternate-nostril breathing. side is the side of the picture where the air moves. */
export const nostril = (side, out) => { const id = `n${side}${out ? 1 : 0}`, x = side === 'left' ? 1 : -1, p = (dx, y) => `${160 + x * dx} ${y}`;
  return `<svg class="art" viewBox="60 48 200 140" aria-hidden="true">${defs.replace('"ah"', `"${id}"`)}${hand(side === 'left' ? 'r' : 'l')}${arrow(out ? `M${p(18, 110)}C${p(34, 118)} ${p(54, 138)} ${p(60, 168)}` : `M${p(60, 168)}C${p(54, 138)} ${p(34, 118)} ${p(18, 110)}`).replace('#ah', '#' + id)}</svg>`; };
