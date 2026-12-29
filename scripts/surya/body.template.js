// The yogi of the Sun Salutation: one body, one skeleton, every position of the round, drawn live with WebGL2.
//   const y = await yogi(canvas); y.draw(place, {yaw, pitch, mirror}); place: 0 to 11, whole numbers are the twelve positions
// The body comes from MakeHuman (CC0). The postures are written in scripts/figures/surya.py.
export const START = { yaw: 0.42, pitch: 0.10 };
export async function yogi(cv, url = '/surya/body.bin') {
  const res = await fetch(url); if (!res.ok) throw new Error('body ' + res.status);
  let ab = await res.arrayBuffer(); if (new Uint8Array(ab, 0, 2).join() === '31,139') ab = await new Response(new Blob([ab]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const hl = new DataView(ab).getUint32(0, true), D = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 4, hl))), buf = ab; let at = 4 + hl;
  const N = D.n, NB = D.nb, T = D.t, BN = D.bones, B = BN.length, F = D.f, STEP = D.steps;
  const i16 = (n) => { const v = new Int16Array(buf.slice(at, at + n * 2)); at += n * 2; return v; }, u8 = (n) => { const v = new Uint8Array(buf.slice(at, at + n)); at += n; return v; };
  const r0 = i16(N * 3), r1 = i16(N * 3), wi = u8(N * 4), wb = u8(N * 4), tri = new Uint16Array(buf.slice(at, at + T * 6)); at += T * 6; const PQ = i16(F * B * 7);
  const ref = Float32Array.from(r0, (v) => v / 18000), rest = Float32Array.from(r1, (v) => v / 16000), ww = Float32Array.from(wb, (v) => v / 255), head = BN.indexOf('head'); for (let i = 0; i < N; i++) if (!wb[i * 4]) { wi[i * 4] = head; ww[i * 4] = 1; }
  const part = BN.map((n) => n.split('_')[0]), HAND = ['hand', 'thumb', 'index', 'middle', 'ring', 'pinky'], ARMP = ['upperarm', 'lowerarm', ...HAND], armw = new Float32Array(N); for (let i = 0; i < N; i++) for (let j = 0; j < 4; j++) if (ARMP.includes(part[wi[i * 4 + j]])) armw[i] += ww[i * 4 + j];
  // neighbours, for the soft folds at the joints
  const nb = Array.from({ length: N }, () => new Set()); for (let i = 0; i < T * 3; i += 3) { const [a, b, c] = [tri[i], tri[i + 1], tri[i + 2]]; nb[a].add(b).add(c); nb[b].add(a).add(c); nb[c].add(a).add(b); }
  const nS = new Uint32Array(N + 1), nL = []; for (let i = 0; i < N; i++) { nS[i] = nL.length; nL.push(...nb[i]); } nS[N] = nL.length; const nA = Uint16Array.from(nL);
  const mixv = new Float32Array(N); for (let i = 0; i < NB; i++) { const m = Math.max(ww[i * 4], ww[i * 4 + 1], ww[i * 4 + 2], ww[i * 4 + 3]); mixv[i] = ref[i * 3 + 2] > 1.38 || HAND.includes(part[wi[i * 4]]) || part[wi[i * 4]] === 'ball' ? 0 : Math.min(1, (1 - m) * 5); }
  for (let k = 0; k < 2; k++) { const c = mixv.slice(); for (let i = 0; i < NB; i++) { let s = 0; for (let j = nS[i]; j < nS[i + 1]; j++) s += c[nA[j]]; if (ref[i * 3 + 2] < 1.36 && armw[i] < 1.01 && !HAND.includes(part[wi[i * 4]])) mixv[i] = (c[i] + s / (nS[i + 1] - nS[i])) / 2; } }
  // every triangle is divided into four on a smooth surface (Loop), so outlines and edges of clothes are soft
  const em = new Map(), eg = [], fi = new Uint32Array(T * 12); const edge = (a, b, c) => { const k = a < b ? a * 65536 + b : b * 65536 + a; let i = em.get(k); if (i === undefined) { i = eg.length; em.set(k, i); eg.push([a, b, c, -1]); } else eg[i][3] = c; return N + i; };
  for (let i = 0; i < T; i++) { const a = tri[i * 3], b = tri[i * 3 + 1], c = tri[i * 3 + 2], x = edge(a, b, c), y = edge(b, c, a), z = edge(c, a, b); fi.set([a, x, z, x, b, y, z, y, c, x, y, z], i * 12); } em.clear();
  const NE = eg.length, NF = N + NE, eA = Uint16Array.from(eg.flatMap((e) => [e[0], e[1], e[2], e[3] < 0 ? e[2] : e[3]])), rim = new Uint8Array(N), rimE = new Uint8Array(NE), rn = Array.from({ length: N }, () => []); eg.forEach((e, i) => { if (e[3] < 0) { rim[e[0]] = rim[e[1]] = 1; rimE[i] = 1; rn[e[0]].push(e[1]); rn[e[1]].push(e[0]); } });
  function finer(p, out) {
    for (let i = 0; i < N; i++) { const s = nS[i], n = nS[i + 1] - s; if (rim[i]) { const [a, b] = rn[i]; for (let c = 0; c < 3; c++) out[i * 3 + c] = b === undefined ? p[i * 3 + c] : p[i * 3 + c] * .75 + (p[a * 3 + c] + p[b * 3 + c]) * .125; continue; } const be = n === 3 ? .1875 : .375 / n, g = 1 - n * be; let x = 0, y = 0, z = 0; for (let j = s; j < s + n; j++) { const q = nA[j] * 3; x += p[q]; y += p[q + 1]; z += p[q + 2]; } out[i * 3] = p[i * 3] * g + x * be; out[i * 3 + 1] = p[i * 3 + 1] * g + y * be; out[i * 3 + 2] = p[i * 3 + 2] * g + z * be; }
    for (let i = 0; i < NE; i++) { const a = eA[i * 4] * 3, b = eA[i * 4 + 1] * 3, c = eA[i * 4 + 2] * 3, d = eA[i * 4 + 3] * 3, o = (N + i) * 3; for (let k = 0; k < 3; k++) out[o + k] = rimE[i] ? (p[a + k] + p[b + k]) / 2 : (p[a + k] + p[b + k]) * .375 + (p[c + k] + p[d + k]) * .125; }
  }
  const pit = new Float32Array(N); for (let i = 0; i < NB; i++) { const x = Math.abs(ref[i * 3]), y = ref[i * 3 + 1], z = ref[i * 3 + 2]; pit[i] = Math.max(0, 1 - Math.hypot((x - .150) / .095, y / .12, (z - 1.20) / .13) ** 2) * .9; const gr = Math.max(0, 1 - Math.hypot((x - .095) / .13, (y + .01) / .16, (z - .855) / .13) ** 2) * .8; pit[i] = Math.max(pit[i], gr); mixv[i] = Math.max(mixv[i], pit[i]); }
  const fp = new Float32Array(NF * 3), fn = new Float32Array(NF * 3), fr = new Float32Array(NF * 3); finer(ref, fr); for (let i = NB; i < N; i++) for (let c = 0; c < 3; c++) fr[i * 3 + c] = ref[i * 3 + c];
  const rsm = new Float32Array(N * 3), pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), rot = new Float32Array(N * 4);
  function normals(p, n) {
    n.fill(0); for (let i = 0; i < T * 3; i += 3) { const a = tri[i] * 3, b = tri[i + 1] * 3, c = tri[i + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; n[a] += x; n[a + 1] += y; n[a + 2] += z; n[b] += x; n[b + 1] += y; n[b + 2] += z; n[c] += x; n[c + 1] += y; n[c + 2] += z; }
    for (let i = 0; i < N * 3; i += 3) { const l = Math.hypot(n[i], n[i + 1], n[i + 2]) || 1; n[i] /= l; n[i + 1] /= l; n[i + 2] /= l; }
  }
  const tmp = new Float32Array(N * 3);
  function smooth(src, out) { out.set(src); for (let k = 0; k < 14; k++) { tmp.set(out); for (let i = 0; i < NB; i++) { const m = k < 5 ? mixv[i] : pit[i]; if (m < .01) continue; let a = 0, b = 0, c = 0; const s = nS[i], e = nS[i + 1]; for (let j = s; j < e; j++) { const q = nA[j] * 3; a += tmp[q]; b += tmp[q + 1]; c += tmp[q + 2]; } const f = m * .75 / (e - s), g = 1 - m * .75; out[i * 3] = tmp[i * 3] * g + a * f; out[i * 3 + 1] = tmp[i * 3 + 1] * g + b * f; out[i * 3 + 2] = tmp[i * 3 + 2] * g + c * f; } } }
  smooth(rest, rsm); const smp = new Float32Array(N * 3), dq = new Float32Array(B * 8), Qn = new Float32Array(B * 7);
  /** Bones between two stored positions, then the skin that follows them. */
  function pose(p) {
    const f = ((p * STEP) % F + F) % F, k = Math.floor(f), t = f - k, a0 = k * B * 7, b0 = ((k + 1) % F) * B * 7;
    for (let b = 0; b < B; b++) {
      const A = a0 + b * 7, C = b0 + b * 7, g = PQ[A] * PQ[C] + PQ[A + 1] * PQ[C + 1] + PQ[A + 2] * PQ[C + 2] + PQ[A + 3] * PQ[C + 3] < 0 ? -t : t, m = (i) => PQ[A + i] * (1 - t) + PQ[C + i] * g; let w = m(0), x = m(1), y = m(2), z = m(3); const l = Math.hypot(w, x, y, z); w /= l; x /= l; y /= l; z /= l;
      const h = (i) => (PQ[A + i] * (1 - t) + PQ[C + i] * t) / (32000 / 3), a = h(4), c = h(5), d = h(6); Qn.set([w, x, y, z, a, c, d], b * 7); dq.set([w, x, y, z, -.5 * (a * x + c * y + d * z), .5 * (a * w + c * z - d * y), .5 * (-a * z + c * w + d * x), .5 * (a * y - c * x + d * w)], b * 8);
    }
    for (let i = 0; i < N; i++) {
      let w = 0, x = 0, y = 0, z = 0, W = 0, X = 0, Y = 0, Z = 0; const o = wi[i * 4] * 8; for (let j = 0; j < 4; j++) { let f = ww[i * 4 + j]; if (!f) continue; const b = wi[i * 4 + j] * 8; if (dq[o] * dq[b] + dq[o + 1] * dq[b + 1] + dq[o + 2] * dq[b + 2] + dq[o + 3] * dq[b + 3] < 0) f = -f; w += f * dq[b]; x += f * dq[b + 1]; y += f * dq[b + 2]; z += f * dq[b + 3]; W += f * dq[b + 4]; X += f * dq[b + 5]; Y += f * dq[b + 6]; Z += f * dq[b + 7]; }
      const l = 1 / Math.hypot(w, x, y, z); w *= l; x *= l; y *= l; z *= l; W *= l; X *= l; Y *= l; Z *= l; rot[i * 4] = w; rot[i * 4 + 1] = x; rot[i * 4 + 2] = y; rot[i * 4 + 3] = z; const p0 = rest[i * 3], p1 = rest[i * 3 + 1], p2 = rest[i * 3 + 2], c0 = 2 * (y * p2 - z * p1), c1 = 2 * (z * p0 - x * p2), c2 = 2 * (x * p1 - y * p0);
      pos[i * 3] = p0 + w * c0 + y * c2 - z * c1 + 2 * (w * X - x * W + y * Z - z * Y); pos[i * 3 + 1] = p1 + w * c1 + z * c0 - x * c2 + 2 * (w * Y - y * W + z * X - x * Z); pos[i * 3 + 2] = p2 + w * c2 + x * c1 - y * c0 + 2 * (w * Z - z * W + x * Y - y * X);
    }
    smooth(pos, smp); for (let i = 0; i < NB; i++) { if (mixv[i] < .01) continue; const a = rest[i * 3] - rsm[i * 3], b = rest[i * 3 + 1] - rsm[i * 3 + 1], c = rest[i * 3 + 2] - rsm[i * 3 + 2], w = rot[i * 4], x = rot[i * 4 + 1], y = rot[i * 4 + 2], z = rot[i * 4 + 3], c0 = 2 * (y * c - z * b), c1 = 2 * (z * a - x * c), c2 = 2 * (x * b - y * a); pos[i * 3] = smp[i * 3] + a + w * c0 + y * c2 - z * c1; pos[i * 3 + 1] = smp[i * 3 + 1] + b + w * c1 + z * c0 - x * c2; pos[i * 3 + 2] = smp[i * 3 + 2] + c + w * c2 + x * c1 - y * c0; }
    normals(pos, nor); flex();
  }
  // How strongly a muscle works follows from the angle of its joint: 0 relaxed, 1 tight.
  const bi = Object.fromEntries(BN.map((n, i) => [n, i])), along = (n, v) => { const o = bi[n] * 7, [w, x, y, z] = Qn.subarray(o, o + 4), [a, b, c] = v, p = 2 * (y * c - z * b), q = 2 * (z * a - x * c), r = 2 * (x * b - y * a); return [a + w * p + y * r - z * q, b + w * q + z * p - x * r, c + w * r + x * q - y * p]; };
  const dir = (n, m) => { const o = [0, 0, 0]; const v = AX[n + m]; return along(n + m, v) || o; }, AX = {}; { // the direction of the long bones at rest, from the skin around them
    const ends = { upperarm: ['clavicle', 'lowerarm'], lowerarm: ['upperarm', 'hand'], thigh: ['pelvis', 'calf'], calf: ['thigh', 'foot'], spine_03: ['spine_01', 'neck_01'], pelvis: ['thigh_l', 'spine_02'] }, mean = (test) => { const s = [0, 0, 0]; let n = 0; for (let i = 0; i < NB; i++) if (test(i)) { for (let c = 0; c < 3; c++) s[c] += rest[i * 3 + c]; n++; } return s.map((x) => x / Math.max(1, n)); }, mid = (n, m) => mean((i) => wi[i * 4] === bi[n] && wi[i * 4 + 1] === bi[m] && ww[i * 4 + 1] > .3);
    for (const s of ['_l', '_r']) { const E = mid('upperarm' + s, 'lowerarm' + s), W = mid('lowerarm' + s, 'hand' + s), S0 = mid('upperarm' + s, 'clavicle' + s), K = mid('thigh' + s, 'calf' + s), H = mid('thigh' + s, 'pelvis'), A = mid('calf' + s, 'foot' + s), u = (a, b) => { const d = [0, 1, 2].map((c) => b[c] - a[c]), l = Math.hypot(...d) || 1; return d.map((x) => x / l); }; AX['upperarm' + s] = u(S0, E); AX['lowerarm' + s] = u(E, W); AX['thigh' + s] = u(H, K); AX['calf' + s] = u(K, A); }
    AX.spine_03 = [0, 0, 1]; AX.pelvis = [0, 0, 1]; AX.spine_01 = [0, 0, 1];
  }
  const fx = new Float32Array(16), fr3 = (n) => along(n, [0, -1, 0]), dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cl = (x) => Math.max(0, Math.min(1, x));
  /** 0 biceps, 1 triceps, 2 thigh front, 3 thigh back, 4 calf, 5 belly, 6 back, 7 chest; left in 0-7, right in 8-15 */
  function flex() {
    const up = along('spine_03', [0, 0, 1]), pl = along('pelvis', [0, 0, 1]), bend = fr3('pelvis').reduce((s, x, i) => s + x * up[i], 0); // over 0: folded forward
    ['_l', '_r'].forEach((s, k) => { const o = k * 8, el = Math.acos(cl((dt(dir('upperarm', s), dir('lowerarm', s)) + 1) / 2) * 2 - 1), kn = Math.acos(cl((dt(dir('thigh', s), dir('calf', s)) + 1) / 2) * 2 - 1), ra = dt(dir('upperarm', s), up), low = Math.abs(up[2]) < .8 ? 1 : 0, press = cl(1 - Math.abs(up[2]));
      fx[o] = cl((el - .3) / 1.2); fx[o + 1] = cl(press * 1.1 * (1 - .4 * fx[o])); fx[o + 2] = cl(1 - kn / 1.2) * .8 + .2; fx[o + 3] = cl(-bend * 1.5) * .7 + .15; fx[o + 4] = .35 + .6 * cl(low); fx[o + 5] = cl(.35 + press * .6 + bend * .6); fx[o + 6] = cl(.25 - bend * 1.4 + .35 * cl(ra)); fx[o + 7] = cl(.35 + press * .6); });
  }

  // ---------- muscles: soft hills and valleys on the resting body (centre, height in mm, direction, length, width, which flexes) ----------
  const MUS = [], mus = (c, h, u, l, w, k = -1) => { const n = Math.hypot(...u); MUS.push([...c, h * 2 / 1000, ...u.map((x) => x / n), l, w, k]); };
/*MUSCLES*/
  const MA = new Float32Array(MUS.flatMap((m) => m.slice(0, 4))), MB = new Float32Array(MUS.flatMap((m) => m.slice(4, 8))), MC = new Float32Array(MUS.flatMap((m) => m.slice(8, 10)));

  // ---------- drawing ----------
  const gl = cv.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' }); if (!gl) throw new Error('no webgl2'); let ok = true; cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); ok = false; });
  const HEAD = '#version 300 es\nprecision highp float;';
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const q = gl.createShader(t); gl.shaderSource(q, HEAD + s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); gl.attachShader(p, q); } ['p', 'n', 'r'].forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const a = gl.getActiveUniform(p, i); u[a.name.replace('[0]', '')] = gl.getUniformLocation(p, a.name); } return { p, u }; };
  const VS = 'in vec3 p,n,r;uniform mat4 m,lm;uniform float fl;out vec3 R,Nn,Lp,Pw;void main(){vec3 P=vec3(p.x,p.y*fl,p.z);Nn=vec3(n.x,n.y*fl,n.z);R=r;Pw=P;Lp=(lm*vec4(P,1.)).xyz*.5+.5;gl_Position=m*vec4(P,1.);}';
  const SH = 'float shade(sampler2D sm,vec3 q,float b,float w){if(q.x<0.||q.x>1.||q.y<0.||q.y>1.||q.z>1.)return 0.;float s=0.;for(int i=-2;i<3;i++)for(int j=-2;j<3;j++)s+=texture(sm,q.xy+vec2(i,j)*w).r+b<q.z?1.:0.;return s/25.;}';
  const FS = `in vec3 R,Nn,Lp,Pw;out vec4 O;uniform sampler2D sm;uniform vec3 skin,hair,bot,eye;uniform float fx[16];uniform vec4 ma[NM],mb[NM];uniform vec2 mc[NM];${SH}
float S(float a,float b,float x){return smoothstep(a,b,x);}
float ln(float x,float y){float z;if(y<-.095)z=1.542;else if(y<-.07)z=mix(1.541,1.524,(y+.095)/.025);else if(y<-.052)z=mix(1.524,1.492,(y+.07)/.018);else if(y<-.042)z=mix(1.492,1.468,(y+.052)/.01);else if(y<-.03)z=mix(1.468,1.462,(y+.042)/.012);else if(y<-.012)z=mix(1.462,1.445,(y+.03)/.018);else if(y<.004)z=mix(1.445,1.428,(y+.012)/.016);else if(y<.018)z=mix(1.428,1.413,(y-.004)/.014);else if(y<.045)z=mix(1.413,1.392,(y-.018)/.027);else z=1.39;return z-(y<-.05?.019*pow(abs(x)/.06,2.4):0.);}
void main(){float h=0.;vec3 g=vec3(0.);vec3 c=skin;float x=abs(R.x),y=R.y,z=R.z,sp=.055;
if(y>.9){float d=length(vec2(R.x,R.z-.0005));c=y>1.2?skin:d<.0026?vec3(.07,.05,.04):d<.0062?vec3(.34,.22,.14):vec3(.93,.91,.88);sp=.2;}else{
 if(z>1.35){float lip=length(vec2(x/.0245,(z-1.4132)/.0095));if(y<-.09)c=mix(c,skin*vec3(.90,.76,.73),1.-S(.8,1.1,lip));
  c=mix(c,skin*vec3(1.05,.9,.86),(y<-.05?.3:0.)*(1.-S(.2,1.,length(vec2((x-.043)/.022,(z-1.4447)/.02)))));
  float t=(x-(EX-.017))/.040;if(y<-.06&&t>0.&&t<1.){float bz=1.5002+.0052*sin(3.14*min(1.,t))-.0045*t;float h=.0040*(1.-.62*t);c=mix(hair*.8,c,S(h*.7,h*1.2,abs(z-bz)));}
  t=(x-(EX-.0135))/.0285;if(y<-.05&&t>0.&&t<1.){float lz=1.4752-.0035*sin(3.14*t);c=mix(vec3(.05,.03,.03),c,S(.0006,.0015,abs(z-lz)));}
  if(y<-.09&&x<.022)c=mix(skin*.45,c,S(.0004,.0014,abs(z-(1.4125+5.*x*x))));
  {float low=1.366+.03*S(-.105,-.05,y),tz=1.428+.03*S(.03,.066,x);bool a=z<tz&&z>low&&y<-.045&&x<.062;if(x<.034&&z>1.4205&&z<1.432&&y<-.085)a=true;if(length(vec2(x/.027,(z-1.4132)/.0105))<1.05)a=false;if(a)c=mix(c,hair,.70);}
  {float e=x>.034?length(vec2((y+.041)/.024,(z-1.46)/.034)):9.;if(e>1.&&z>ln(R.x,y)){float s=sin(atan(R.x,z-1.556)*34.+y*30.);c=hair*(1.+.10*s);sp=.10;}}}
 vec3 q0=vec3(x,y,z);float al=dot(q0-vec3(.1539,-.0207,1.2532),vec3(.6776,-.0167,-.7353));bool arm=x>(z<1.02?.2:.165)&&al>0.&&z>.7,cloth=false;
 if(y<.9&&!arm&&z<.952&&z>.655){c=bot;sp=.02;cloth=true;if(z>.925)c=bot*.82;if(z<.664)c=bot*.86;}
 // relief of the muscles
 if(y<.9&&!cloth&&z<1.37){int o=R.x>0.?0:8;for(int i=0;i<NM;i++){vec3 d=q0-ma[i].xyz;float t=dot(d,mb[i].xyz);vec3 e=d-mb[i].xyz*t;float L=mb[i].w*mb[i].w,W=mc[i].x*mc[i].x,k=t*t/L+dot(e,e)/W;if(k<6.){float a=ma[i].w*exp(-k);int j=int(mc[i].y);if(j>=0)a*=.55+.75*fx[o+j];h+=a;g-=2.*a*(mb[i].xyz*(t/L)+e/W);}}
  if(R.x<0.)g.x=-g.x;
  float nip=length(vec3(x-.079,(y+.13)*.3,z-1.163));c=mix(vec3(.36,.20,.15)*(skin.r/.59),c,S(.0065,.0105,nip));}
}
vec3 n=normalize(Nn);if(h!=0.){vec3 px=dFdx(Pw),py=dFdy(Pw),rx=dFdx(R),ry=dFdy(R);float hx=dot(g,rx),hy=dot(g,ry);vec3 r1=cross(py,n),r2=cross(n,px);float det=dot(px,r1);vec3 sg=sign(det)*(hx*r1+hy*r2);n=normalize(abs(det)*n-sg);c*=1.+clamp(h*34.,-.24,.08);}
vec3 l1=normalize(vec3(-.30,-.62,.74)),l2=normalize(vec3(.9,-.25,.25)),l3=normalize(vec3(-.6,.7,.35)),vd=normalize(eye-Pw);float nl=dot(n,l1),sh=nl>0.?shade(sm,Lp,.0035+.006*(1.-nl),.0013):0.;
float a=max(0.,(nl+.14)/1.14)*(1.-.68*sh),b=max(0.,dot(n,l2)),b3=max(0.,dot(n,l3));vec3 l=vec3(.23,.22,.215)+vec3(.22,.23,.23)*(n.z*.5+.5)+vec3(.98,.90,.80)*a+vec3(.22,.21,.20)*b+vec3(.18,.19,.20)*b3;
float hv=pow(max(0.,dot(n,normalize(l1+vd))),24.)*sp*1.7*(1.-sh),rm=pow(1.-max(0.,dot(n,vd)),3.)*.07;O=vec4(pow(pow(c,vec3(2.2))*l*1.08+hv+rm*(n.z*.5+.5),vec3(1./2.2)),1.);}`.replace(/NM/g, MUS.length).replace(/EX/g, D.ex.toFixed(4));
  const P1 = prog(VS, FS), P2 = prog(VS, 'in vec3 R,Nn,Lp,Pw;out vec4 O;void main(){O=vec4(1);}');
  const P3 = prog('in vec3 p;uniform mat4 m,lm;out vec3 Lp,W;void main(){vec3 P=vec3(p.xy*9.-4.5,0.);W=P;Lp=(lm*vec4(P,1.)).xyz*.5+.5;gl_Position=m*vec4(P,1.);}', `in vec3 Lp,W;out vec4 O;uniform sampler2D sm;uniform vec3 bg,mat_;${SH}void main(){vec2 d=abs(W.xy-vec2(-.44,0.))-vec2(.98,.36);float e=length(max(d+.03,0.))-.03,f=fwidth(e),m=1.-smoothstep(-f,f,e),line=1.-smoothstep(0.,.004+f,abs(e+.025));vec3 c=mix(bg,mat_*(1.-.10*line),m);float r=length(W.xy-vec2(-.44,0.));c*=1.-.42*shade(sm,Lp,.002,.0032)*(1.-smoothstep(1.5,2.4,r));O=vec4(c,1.);}`);
  const mk = (a, t = gl.ARRAY_BUFFER) => { const b = gl.createBuffer(); gl.bindBuffer(t, b); if (a) gl.bufferData(t, a, gl.STATIC_DRAW); return b; }, bp = mk(), bn = mk(), br = mk(fr), bt = mk(fi, gl.ELEMENT_ARRAY_BUFFER), quad = mk(new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0]));
  const SM = 1536, tex = gl.createTexture(), fb = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, SM, SM, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, tex, 0); gl.drawBuffers([gl.NONE]); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
  const ld = norm([-.30, -.62, .74]), lr = norm(crs([0, 0, 1], ld)), lu = crs(ld, lr), C = [-.42, 0, .74], LM = (() => { const h = 1.32, z = 1.8; return new Float32Array([lr[0] / h, lu[0] / h, -ld[0] / z, 0, lr[1] / h, lu[1] / h, -ld[1] / z, 0, lr[2] / h, lu[2] / h, -ld[2] / z, 0, -dot(lr, C) / h, -dot(lu, C) / h, dot(ld, C) / z, 1]); })();
  let look = { skin: '#96694C', hair: '#1B1412', bot: '#263F34', bg: '#E1E9DF', mat: '#B9C9BC' }, last = null, lastF = 0;
  function draw(p, { yaw = START.yaw, pitch = START.pitch, mirror = false, zoom = 1, aim = [-.14, 0, .94] } = {}) {
    if (!ok) return false; const w = cv.width, h = cv.height; if (p !== last) { last = p; pose(p); finer(pos, fp); finer(nor, fn); gl.bindBuffer(gl.ARRAY_BUFFER, bp); gl.bufferData(gl.ARRAY_BUFFER, fp, gl.DYNAMIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, bn); gl.bufferData(gl.ARRAY_BUFFER, fn, gl.DYNAMIC_DRAW); }
    const fl = mirror ? -1 : 1, body = (P) => { gl.uniform1f(P.u.fl, fl); [bp, bn, br].forEach((q, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 0, 0); }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bt); gl.drawElements(gl.TRIANGLES, T * 12, gl.UNSIGNED_INT, 0); };
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.useProgram(P2.p); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, SM, SM); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(P2.u.m, false, LM); body(P2); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    // camera: a long lens, always the whole mat and the raised arms in the picture
    const e = Math.max(0.02, pitch), d = [Math.sin(yaw) * Math.cos(e), -Math.cos(yaw) * Math.cos(e), Math.sin(e)], r = [Math.cos(yaw), Math.sin(yaw), 0], u = crs(d, r), as = w / h, half = Math.max(1.06, (.93 * Math.abs(r[0]) + .42 * Math.abs(r[1]) + .06) / as) / zoom, f = 1 / Math.tan(.19), dist = half * f, c = aim, E = [0, 1, 2].map((i) => c[i] + d[i] * dist), n = Math.max(.15, dist - 2.4), q = dist + 5;
    const X = -dot(r, E), Y = -dot(u, E), Z = -dot(d, E), a = f / as, k = -(q + n) / (q - n), o = -2 * q * n / (q - n), M = new Float32Array([r[0] * a, u[0] * f, d[0] * k, -d[0], r[1] * a, u[1] * f, d[1] * k, -d[1], r[2] * a, u[2] * f, d[2] * k, -d[2], X * a, Y * f, Z * k + o, -Z]);
    const bg = rgb(look.bg); gl.viewport(0, 0, w, h); gl.clearColor(...bg, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.useProgram(P3.p); gl.uniform1i(P3.u.sm, 0); gl.uniformMatrix4fv(P3.u.m, false, M); gl.uniformMatrix4fv(P3.u.lm, false, LM); gl.uniform3fv(P3.u.bg, bg); gl.uniform3fv(P3.u.mat_, rgb(look.mat)); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 60); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.useProgram(P1.p); const U = P1.u; gl.uniform1i(U.sm, 0); gl.uniformMatrix4fv(U.m, false, M); gl.uniformMatrix4fv(U.lm, false, LM); gl.uniform3fv(U.skin, rgb(look.skin)); gl.uniform3fv(U.hair, rgb(look.hair)); gl.uniform3fv(U.bot, rgb(look.bot)); gl.uniform3fv(U.eye, E); gl.uniform1fv(U.fx, fx); gl.uniform4fv(U.ma, MA); gl.uniform4fv(U.mb, MB); gl.uniform2fv(U.mc, MC); body(P1); return true;
  }
  return { draw, flexes: fx, low: () => { let m = 9; for (let i = 2; i < NB * 3; i += 3) m = Math.min(m, pos[i]); return m; } };
}
