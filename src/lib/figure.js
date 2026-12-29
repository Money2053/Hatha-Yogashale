// The yoga student in every pose. The pictures in public/fig are rendered from a posed 3D body (see README, "Pictures").
// src/data/figures.json holds, for each pose, the place of the picture and the joints, so that muscle areas and
// alignment lines lie exactly on the body. Heights are measured from the floor.
import data from '../data/figures.json' with { type: 'json' };
const D = Math.PI / 180, Y = 250, f = (n) => Math.round(n * 10) / 10, S = (p) => [p[0], Y - p[1]];
const at = (p, a, r) => [p[0] + r * Math.cos(a * D), p[1] + r * Math.sin(a * D)];
export const hasFigure = (id) => !!data[id];
export const joints = (id) => data[id];
const picture = (id, [x, y, w, h]) => `<image href="/fig/${id}.webp" x="${x}" y="${y}" width="${w}" height="${h}"/>`;
function capsule(p, r1, q, r2) {
  [p, q] = [S(p), S(q)]; const d = Math.hypot(q[0] - p[0], q[1] - p[1]);
  if (d < Math.abs(r1 - r2) + 0.1) return `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${Math.max(r1, r2)}"/>`;
  const a = Math.atan2(q[1] - p[1], q[0] - p[0]), b = Math.acos((r1 - r2) / d), pt = (c, r, t) => `${f(c[0] + r * Math.cos(t))} ${f(c[1] + r * Math.sin(t))}`;
  return `<path d="M${pt(p, r1, a + b)}A${r1} ${r1} 0 1 1 ${pt(p, r1, a - b)}L${pt(q, r2, a - b)}A${r2} ${r2} 0 0 1 ${pt(q, r2, a + b)}Z"/>`;
}
// Joints that a teacher checks in standing: ankle, knee, hip, shoulder and ear, with the line of gravity.
function plumb(J) {
  const ps = [J.head, J.armF[0], J.sp[0], J.legF[1], J.legF[2]], x = f(J.legF[2][0] + 6);
  return `<path class="plumb" d="M${x} ${f(S(J.head)[1] - 26)}V${Y}"/><path class="bones" d="M${ps.slice(1).map((p) => S(p).map(f).join(' ')).join('L')}"/>` + ps.map((p) => `<circle class="joint" cx="${f(S(p)[0])}" cy="${f(S(p)[1])}" r="4.2"/>`).join('');
}
// Muscle groups as areas along a body segment. side 1 is the front of the body, -1 the back, 0 the whole segment.
const M = { quads: ['thigh', 1], hamstrings: ['thigh', -1], glutes: ['hip', -1], calves: ['shin', -1], back: ['spine', -1], front: ['spine', 1], chest: ['chest', 1], shoulders: ['upper', 0], legs: ['thigh', 0], side: ['spine', -1] };
function muscle(name, J, cls) {
  const [seg, s0] = M[name], side = J.mirror ? -s0 : s0, hip = J.sp[0], ta = Math.atan2(J.legF[1][1] - hip[1], J.legF[1][0] - hip[0]) / D;
  const lines = { thigh: [[J.legF[0], J.legF[1]]], shin: [[J.legF[1], J.legF[2]]], hip: [[hip, at(hip, ta, 26)]], spine: [[J.sp[0], J.sp[1]], [J.sp[1], J.sp[2]], [J.sp[2], J.sp[3]]], chest: [[J.sp[2], J.sp[3]]], upper: [[J.armF[0], J.armF[1]]] }[seg];
  return `<g class="${cls}">` + lines.map(([a, b]) => { const flip = seg === 'spine' || seg === 'chest' ? -1 : 1, d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = [-(b[1] - a[1]) / d * side * flip, (b[0] - a[0]) / d * side * flip], o = side ? (seg === 'shin' ? 3.5 : seg === 'hip' ? 9 : 5.5) : 0, w = seg === 'shin' ? 4.4 : seg === 'hip' ? 8 : side ? 6 : 7; const m = (t) => [a[0] + (b[0] - a[0]) * t + n[0] * o, a[1] + (b[1] - a[1]) * t + n[1] * o]; return capsule(m(0.12), w, m(0.88), w * 0.78); }).join('') + '</g>';
}
export function figure(id, { label = '', ground = true, works = [], stretches = [], align = false, wide = false } = {}) {
  const P = data[id]; if (!P) return ''; if (P.above) ground = false; // seen from above: no mat
  // poses near the floor are shown closer, unless a picture places several people on one scale
  const low = !wide && !P.ast && P.box[1] > 95 && P.box[0] > 48 && P.box[0] + P.box[2] < 352 && P.view.endsWith('400 250'), view = low ? '40 65 320 200' : P.view, [vx, , vw] = view.split(' ').map(Number), mx = Math.max(30, vx + 8), mw = Math.min(370, vx + vw - 8) - mx;
  return `<svg class="fig" viewBox="${view}" ${label ? `role="img" aria-label="${label}"` : 'aria-hidden="true"'}>` +
    (ground ? `<rect class="mat" x="${mx}" y="${Y - 8}" width="${mw}" height="17" rx="6"/><path class="edge" d="M${mx + 5} ${Y + 8}h${mw - 10}"/>` : '') +
    picture(id, P.box) + stretches.map((m) => muscle(m, P, 'mst')).join('') + works.map((m) => muscle(m, P, 'mwk')).join('') + (align ? plumb(P) : '') + '</svg>';
}
/** The plain body from the front, for anatomy pictures. cx is the middle, top the crown of the head, s the units for one metre. */
export const plain = (cx, top, s) => { const p = data['body-plain'].place; return picture('body-plain', [f(cx + p.x * s), f(top), f(p.w * s), f(p.h * s)]); };
