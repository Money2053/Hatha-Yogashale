// Draws an original yoga figure from body measurements and joint targets.
// y is height above the mat; every limb keeps its length, so poses stay in proportion.
import poses from '../data/poses.json' with { type: 'json' };
const D = Math.PI / 180, L = { thigh: 62, shin: 58, ua: 42, fa: 38, seg: 27 };
const at = (p, a, r) => [p[0] + r * Math.cos(a * D), p[1] + r * Math.sin(a * D)];
function ik(a, t, l1, l2, bend) {
  let dx = t[0] - a[0], dy = t[1] - a[1], d = Math.hypot(dx, dy) || 1;
  const max = l1 + l2 - 0.5;
  if (d > max) { t = [a[0] + dx / d * max, a[1] + dy / d * max]; dx = t[0] - a[0]; dy = t[1] - a[1]; d = max; }
  const c = Math.max(-1, Math.min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)));
  const j = at(a, Math.atan2(dy, dx) / D + bend * Math.acos(c) / D, l1);
  return [a, j, t];
}
const Y = 250, f = (n) => Math.round(n * 10) / 10;
const S = (p) => [p[0], Y - p[1]];
function capsule(p, r1, q, r2) {
  [p, q] = [S(p), S(q)];
  const d = Math.hypot(q[0] - p[0], q[1] - p[1]);
  if (d < Math.abs(r1 - r2) + 0.1) return `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${Math.max(r1, r2)}"/>`;
  const a = Math.atan2(q[1] - p[1], q[0] - p[0]), b = Math.acos((r1 - r2) / d);
  const pt = (c, r, t) => `${f(c[0] + r * Math.cos(t))} ${f(c[1] + r * Math.sin(t))}`;
  return `<path d="M${pt(p, r1, a + b)}A${r1} ${r1} 0 1 1 ${pt(p, r1, a - b)}L${pt(q, r2, a - b)}A${r2} ${r2} 0 0 1 ${pt(q, r2, a + b)}Z"/>`;
}
// Front view of a cross-legged seat; hands rest on the knees, in the lap or at the heart.
function seated(P, label) {
  const c = (...n) => [1, -1].map((m) => { const [x1, y1, r1, x2, y2, r2] = n; return capsule([200 + m * x1, y1], r1, [200 + m * x2, y2], r2); }).join('');
  const arms = { knees: c(29, 100, 8, 43, 62, 6) + c(43, 62, 6, 72, 33, 4) + c(72, 33, 4, 82, 29, 3.5), lap: c(29, 100, 8, 45, 60, 6) + c(45, 60, 6, 14, 36, 4) + capsule([184, 34], 5, [216, 34], 5), heart: c(29, 100, 8, 44, 62, 6) + c(44, 62, 6, 4, 80, 4) + c(3, 78, 4, 1, 96, 2.5) }[P.hands ?? 'knees'];
  return `<svg class="fig" viewBox="${P.view}" ${label ? `role="img" aria-label="${label}"` : 'aria-hidden="true"'}><path class="mat" d="M75 ${Y + 1}H325"/>` +
    `<g class="hair"><circle cx="200" cy="96" r="8"/><ellipse cx="200" cy="114" rx="14.5" ry="14"/></g><g class="legs">${c(12, 24, 16, 80, 15, 10)}</g><g class="back">${capsule([274, 13], 8, [212, 9], 6)}${capsule([212, 9], 5, [190, 8], 4)}</g><g class="legs">${capsule([126, 13], 9, [190, 10], 6.5)}</g><g class="skin">${capsule([190, 10], 5.5, [212, 8], 4)}</g>` +
    `<g class="top">${capsule([200, 26], 19, [200, 60], 16)}${capsule([200, 60], 16, [200, 88], 20)}${c(0, 98, 11, 27, 101, 8)}${c(8, 80, 13, 14, 96, 11)}</g><g class="skin">${capsule([200, 104], 7, [200, 118], 6.5)}<ellipse cx="200" cy="119" rx="12.5" ry="16"/>${arms}</g></svg>`;
}
export function hasFigure(id) { return !!poses[id]; }
// Joints that a teacher checks in standing: ankle, knee, hip, shoulder and ear, with the line of gravity.
function plumb(J) {
  const ps = [J.head, J.sh, J.sp[0], J.legF[1], J.legF[2]], x = f(J.legF[2][0] + 5);
  return `<path class="plumb" d="M${x} ${f(S(J.head)[1] - 24)}V${Y}"/><path class="bones" d="M${ps.slice(1).map((p) => S(p).map(f).join(' ')).join('L')}"/>` + ps.map((p) => `<circle class="joint" cx="${f(S(p)[0])}" cy="${f(S(p)[1])}" r="4.2"/>`).join('');
}
export { capsule };
// Muscle groups as strips along a body segment. side 1 is the front of the body, -1 the back, 0 the whole segment.
const M = { quads: ['thigh', 1], hamstrings: ['thigh', -1], glutes: ['hip', -1], calves: ['shin', -1], back: ['spine', -1], front: ['spine', 1], chest: ['chest', 1], shoulders: ['upper', 0], legs: ['thigh', 0], side: ['spine', -1] };
function muscle(name, J, cls) {
  const [seg, side] = M[name], lines = { thigh: [J.legF], shin: [[J.legF[1], J.legF[2]]], hip: [[J.sp[0], at(J.sp[0], Math.atan2(J.legF[1][1] - J.sp[0][1], J.legF[1][0] - J.sp[0][0]) / D, 26)]], spine: [[J.sp[0], J.sp[1]], [J.sp[1], J.sp[2]], [J.sp[2], J.sp[3]]], chest: [[J.sp[2], J.sp[3]]], upper: [[J.armF[0], J.armF[1]]] }[seg];
  return `<g class="${cls}">` + lines.map(([a, b]) => { const flip = seg === 'spine' || seg === 'chest' ? -1 : 1, d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = [-(b[1] - a[1]) / d * side * flip, (b[0] - a[0]) / d * side * flip], o = side ? (seg === 'shin' ? 3.5 : 6) : 0, w = seg === 'shin' ? 3.6 : side ? 5 : 6.5; const m = (t) => [a[0] + (b[0] - a[0]) * t + n[0] * o, a[1] + (b[1] - a[1]) * t + n[1] * o]; return capsule(m(0.12), w, m(0.86), w * 0.8); }).join('') + '</g>';
}
export function figure(id, { label = '', ground = true, works = [], stretches = [], align = false } = {}) {
  const P = poses[id]; if (!P) return '';
  if (P.front) return seated(P, label);
  const hip = P.hip, sp = [hip];
  P.spine.forEach((a) => sp.push(at(sp.at(-1), a, L.seg)));
  const sh = sp[3], neck = at(sh, P.neck, 15), head = at(neck, P.head ?? P.neck, 13);
  const limb = (o, root, l1, l2, r, end) => {
    if (!o) return '';
    const base = o.from ? [root[0] + o.from[0], root[1] + o.from[1]] : root;
    const [a, j, t] = o.ang ? (() => { const j = at(base, o.ang[0], l1); return [base, j, at(j, o.ang[1], l2)]; })() : ik(base, o.to, l1, l2, o.bend ?? 1);
    if (o === P.legF) J.legF = [a, j, t]; if (o === P.armF) J.armF = [a, j, t];
    return capsule(a, r[0], j, r[1]) + capsule(j, r[1], t, r[2]) + (o.end == null ? '' : capsule(t, r[2], at(t, o.end, end), r[3]));
  };
  const J = { sp, sh, head };
  const leg = (o) => limb(o, hip, L.thigh, L.shin, [13, 9, 5.5, 3.5], 19);
  const arm = (o) => limb(o, sh, L.ua, L.fa, [7.5, 5.5, 4, 3], 12);
  const bun = at(head, (P.head ?? P.neck) + (P.bun ?? 115), P.bunR ?? 15);
  const torso = capsule(sp[0], 14, sp[1], 11.5) + capsule(sp[1], 11.5, sp[2], 13) + capsule(sp[2], 13, sp[3], 10);
  const top = capsule(sp[1], 11.5, sp[2], 13) + capsule(sp[2], 13, sp[3], 10) + capsule(sp[3], 10, sp[3], 9);
  return `<svg class="fig" viewBox="${P.view ?? '0 20 400 250'}" ${label ? `role="img" aria-label="${label}"` : 'aria-hidden="true"'}>` +
    (ground ? `<path class="mat" d="M30 ${Y + 1}H370"/>` : '') +
    (P.props ?? []).map(([x, y, w, h]) => `<rect class="prop" x="${x}" y="${Y - y - h}" width="${w}" height="${h}" rx="3"/>`).join('') +
    `<g class="back">${leg(P.legB)}${arm(P.armB)}</g><g class="skin">${capsule(sh, 6.5, neck, 5.5)}<ellipse cx="${f(S(head)[0])}" cy="${f(S(head)[1])}" rx="12.5" ry="14.5" transform="rotate(${f(90 - (P.head ?? P.neck))} ${f(S(head)[0])} ${f(S(head)[1])})"/></g>` +
    `<g class="hair"><circle cx="${f(S(bun)[0])}" cy="${f(S(bun)[1])}" r="6.5"/></g>` +
    `<g class="legs">${capsule(sp[0], 14, sp[1], 11.5)}${leg(P.legF)}</g><g class="top">${top}</g><g class="skin">${arm(P.armF)}</g>${stretches.map((m) => muscle(m, J, 'mst')).join('')}${works.map((m) => muscle(m, J, 'mwk')).join('')}${align ? plumb(J) : ''}</svg>`;
}
