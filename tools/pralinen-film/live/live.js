// The Spekulatius scene in live 3D: the Blender models with baked textures, lit by the same two lamps, moved by the approved film's own path.
import * as T from 'three';
import { RectAreaLightTexturesLib } from 'three/addons/lights/RectAreaLightTexturesLib.js';
const $ = i => document.getElementById(i), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, st = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const Z = new URLSearchParams(location.search), AB = 1.74, BIS = 3.02, FARBEN = [['#d3e6fa', '#86b4e5'], ['#fa9d66', '#e8703a']];
const S = await (await fetch('szene.json')).json(), buf = await (await fetch('m/netze.bin')).arrayBuffer(), lut = new Uint8Array(await (await fetch('m/lut.bin')).arrayBuffer());

const ren = new T.WebGLRenderer({ canvas: $('bild'), antialias: true, alpha: true, powerPreference: 'high-performance' }); ren.setClearColor(0, 0); ren.toneMapping = T.NoToneMapping;
RectAreaLightTexturesLib.init(); T.UniformsLib.LTC_FLOAT_1 = RectAreaLightTexturesLib.LTC_FLOAT_1; T.UniformsLib.LTC_FLOAT_2 = RectAreaLightTexturesLib.LTC_FLOAT_2; T.UniformsLib.LTC_HALF_1 = RectAreaLightTexturesLib.LTC_HALF_1; T.UniformsLib.LTC_HALF_2 = RectAreaLightTexturesLib.LTC_HALF_2;
const szene = new T.Scene(), kam = new T.PerspectiveCamera(30, 1, .5, 120), V = (x, y, z) => new T.Vector3(x, y, z);

/* ---------- light: Blender's two area lamps and its grey surroundings ---------- */
const rig = new T.Group(); szene.add(rig);
{ const e = new T.Scene(); e.background = new T.Color(.252, .250, .2475); szene.environment = new T.PMREMGenerator(ren).fromScene(e).texture; }
const LAMPEN = [[V(9, 12, 5), 11, 11, 1500 * 1.35, [.97, .985, 1]], [V(-10, 2.2, 8), 2.6, 3.4, 1150 * 1.35, [1, .965, .91]]].map(([p, w, h, P, c]) => { const l = new T.RectAreaLight(new T.Color(...c), P / (Math.PI * w * h), w, h); l.position.copy(p); l.lookAt(0, 0, 0); rig.add(l); l.staerke = l.intensity; return l; });
// soft shadows: one depth picture per lamp, blurred more the further away the thing is that throws it
const G = 512, WEIT = 5.2, schatten = LAMPEN.map((l, i) => { const z = new T.WebGLRenderTarget(G, G, { depthTexture: new T.DepthTexture(G, G, T.UnsignedIntType), colorWrite: false }), k = new T.OrthographicCamera(-WEIT, WEIT, WEIT, -WEIT, 1, 40); z.depthTexture.minFilter = z.depthTexture.magFilter = T.NearestFilter; k.up.set(0, 1, 0); return { z, k, m: new T.Matrix4(), gr: [.5 * 11 / 15.8, .5 * 3 / 13][i] }; });
const tiefe = new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide });
const t3 = new T.Data3DTexture(lut, 33, 33, 33); t3.format = T.RGBAFormat; t3.minFilter = t3.magFilter = T.LinearFilter; t3.wrapS = t3.wrapT = t3.wrapR = T.ClampToEdgeWrapping; t3.unpackAlignment = 1; t3.needsUpdate = true;
const U = { tabelle: { value: t3 }, sm0: { value: schatten[0].z.depthTexture }, sm1: { value: schatten[1].z.depthTexture }, sM: { value: schatten.map(s => s.m) }, sG: { value: schatten.map(s => s.gr) } };
const TEXT = `
uniform highp sampler3D tabelle; uniform highp sampler2D sm0, sm1; uniform mat4 sM[2]; uniform float sG[2]; varying vec3 vWelt; varying vec3 vWN;
vec2 kreis(int i, float d, float n){ float r = sqrt((float(i) + .5) / n), a = float(i) * 2.399963 + d; return r * vec2(cos(a), sin(a)); }
float lichtweg(highp sampler2D s, mat4 M, float gr){ vec3 p = (M * vec4(vWelt + normalize(vWN) * .035, 1.)).xyz; if (any(greaterThan(abs(p - .5), vec3(.499)))) return 1.;
  float d = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) * 6.2831, lang = 39., breit = ${(2 * WEIT).toFixed(2)}, z = 0., n = 0.;
  for (int i = 0; i < 8; i++) { float q = texture(s, p.xy + kreis(i, d, 8.) * gr * 1.1 / breit).r; if (q < p.z - .0006) { z += q; n++; } }
  if (n < .5) return 1.; float r = clamp((p.z - z / n) * lang * gr, .03, 1.1) / breit, l = 0.;
  for (int i = 0; i < 18; i++) { vec2 k = kreis(i, d, 18.) * r; l += step(p.z - .0006 - length(k) * breit / lang * .35, texture(s, p.xy + k).r); } return l / 18.; }
vec3 bildlook(vec3 c){ vec3 x = (log2(max(c, vec3(1e-6))) + 11.) / 18.; return texture(tabelle, (clamp(x, 0., 1.) * 32. + .5) / 33.).rgb; }
`;
const rechteck = T.ShaderChunk.lights_fragment_begin.replace(/RE_Direct_RectArea\( rectAreaLight,/, 'rectAreaLight.color *= UNROLLED_LOOP_INDEX == 0 ? licht0 : licht1;\n\t\tRE_Direct_RectArea( rectAreaLight,');
if (!rechteck.includes('licht0')) throw Error('light code changed');
const riss = { bruch: { value: null }, rw: { value: S.bruch.w }, spalt: { value: 0 }, weg: { value: 0 }, lo: { value: V(...S.netze.ganz.lo) }, gw: { value: S.netze.ganz.w } };
{ const n = S.bruch.n, a = new Int16Array(buf, S.bruch.p, n * n), h = new Uint16Array(n * n); for (let i = 0; i < h.length; i++) h[i] = T.DataUtils.toHalfFloat(a[i] / 1e5); const t = new T.DataTexture(h, n, n, T.RedFormat, T.HalfFloatType); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; riss.bruch.value = t; }
// The smooth skin of the whole praline lies over both halves, cut along the line of the break. "spalt" lets the crack run from top to bottom, "weg" then draws the skin back.
const RISS = `uniform sampler2D bruch; uniform float rw, spalt, weg, seite; varying vec3 vOrt;
void haut(){ float y = vOrt.y - texture2D(bruch, vec2(vOrt.x, vOrt.z) / rw * .5 + .5).r, lauf = spalt * 2.9 - (1.12 - vOrt.z) - .25 * vOrt.x, e = .016 * smoothstep(0., .7, lauf) + weg * 2.; if (y * seite < (e > 0. ? e : -.004)) discard; }`;
function stoff(o, glanz, seite = 0) { // glanz: smooth parts (chocolate) carry the glossy coat, rough crumbs do not
  const m = new T.MeshPhysicalMaterial({ roughness: 1, metalness: 0, clearcoat: .2, clearcoatRoughness: .27, ...o });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U, seite ? { ...riss, seite: { value: seite } } : {});
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWelt; varying vec3 vWN;').replace('#include <project_vertex>', '#include <project_vertex>\nvWelt = (modelMatrix * vec4(transformed, 1.)).xyz; vWN = mat3(modelMatrix) * objectNormal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + TEXT)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n{ float g = ${glanz ? '1. - smoothstep(.44, .52, roughnessFactor)' : '.4'}; material.clearcoat *= g; float k = mix(${glanz ? 'mix(1.05, .4, smoothstep(.6, .75, roughnessFactor))' : '.8'}, .92, g) * .8; material.specularColorBlended *= k; material.specularF90 *= k; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n#ifdef USE_NORMALMAP_OBJECTSPACE\n${glanz ? '{ float g = smoothstep(.44, .5, roughnessFactor) * (1. - smoothstep(.6, .7, roughnessFactor)); normal = normalize(mix(normalize(vNormal), normal, 1. + .45 * g)); }' : ''}\n#endif`)
      .replace('#include <lights_fragment_begin>', 'float licht0 = lichtweg(sm0, sM[0], sG[0]);\n#if NUM_RECT_AREA_LIGHTS > 1\nfloat licht1 = lichtweg(sm1, sM[1], sG[1]);\n#else\nfloat licht1 = 1.;\n#endif\n' + rechteck)
      .replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb = bildlook(gl_FragColor.rgb);').replace('#include <colorspace_fragment>', '');
    if (seite) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOrt; uniform vec3 lo; uniform float gw;').replace('vWelt =', 'vOrt = lo + position * gw; gl_Position.z -= .00007 * gl_Position.w; vWelt ='); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + RISS).replace('void main() {', 'void main() {\nhaut();'); } };
  m.customProgramCacheKey = () => 'p' + glanz + !!seite; return m;
}

/* ---------- models ---------- */
const lader = new T.TextureLoader(), warte = [], anis = Math.min(8, ren.capabilities.getMaxAnisotropy());
const bildchen = (n, farbe) => { const t = lader.load(n, () => gut()), p = new Promise(r => gut_.push(r)); warte.push(p); t.flipY = true; t.colorSpace = farbe ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = anis; return t; }, gut_ = []; let fertig = 0; const gut = () => gut_[fertig++]();
function netz(n, teil) { const e = S.netze[n], g = new T.BufferGeometry(), roh = new Uint16Array(buf, e.v, e.n * 4);
  g.setAttribute('position', new T.BufferAttribute(roh, 4, true)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buf, e.nn, e.n * 4), 4, true)); g.setAttribute('uv', new T.BufferAttribute(new Uint16Array(buf, e.uv, e.n * 2), 2, true));
  g.setIndex(new T.BufferAttribute(e.k === 2 ? new Uint16Array(buf, e.f, e.i) : new Uint32Array(buf, e.f, e.i), 1)); if (teil) g.setDrawRange(...teil); return g; }
// The numbers are packed as 0..1; this node unpacks them and turns Blender's z-up into y-up.
function koerper(n, m, teil) { const e = S.netze[n], o = new T.Mesh(netz(n, teil), m), h = new T.Group(); o.frustumCulled = false; o.position.set(...e.lo); o.scale.setScalar(e.w); h.add(o); return h; }
const texturiert = (n, glanz, ...seiten) => { const o = { map: bildchen(`m/${n}_f.webp`, true), normalMap: bildchen(`m/${n}_n.avif`), normalMapType: T.ObjectSpaceNormalMap, ...(r => ({ roughnessMap: r, aoMap: r }))(bildchen(`m/${n}_r.webp`)) }; return seiten.length ? seiten.map(x => koerper(n, stoff(o, glanz, x))) : koerper(n, stoff(o, glanz)); };
const zUp = o => { o.rotation.x = -Math.PI / 2; return o; }, gruppe = (...o) => { const g = new T.Group(); g.add(...o); return g; };
const haeute = texturiert('ganz', true, 1, -1).map(zUp); haeute.forEach(o => o.children[0].layers.set(1)); kam.layers.enable(1); // the skin throws no shadow of its own
const H = gruppe(zUp(texturiert('h', true)), haeute[0]), HV = gruppe(zUp(texturiert('v', true)), haeute[1]), wurzel = gruppe(H, HV);
const schoko = stoff({ color: new T.Color(.028, .010, .0052), roughness: .38 }, true), zufall = s => () => ((s = s * 16807 % 2147483647) - 1) / 2147483646, NS = 12, splitter = [...Array(NS)].map((_, i) => gruppe(koerper('splitter', schoko, S.netze.splitter.teil[i % 6]))), streu = gruppe(...splitter); szene.add(streu);
const zutaten = ['zimt1', 'zimt2', 'zeste1', 'zeste2', 'vanille1', 'vanille2'].map(n => { const g = texturiert(n, false); g.rotation.order = 'ZYX'; return g; }), feld = zUp(gruppe(...zutaten)); szene.add(wurzel, feld);

/* ---------- movement: between two recorded moments a smooth curve, so there are no steps ---------- */
const cr = (L, x, aus) => { const k = clamp(Math.floor(x), 0, L.length - 2), u = x - k, b = L[k], c = L[k + 1], a = L[k - 1] ?? b, d = L[k + 2] ?? c; for (let j = 0; j < b.length; j++) aus[j] = .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u * u * u); return aus; };
// mixed around the praline: [place taken over from, turn, size, shift right, shift up], in the order of the ingredient list
const PLATZ = [[2, [.25, -.80, .2], .76, .04, .56], [5, [.1, -1.32, .3], .95, .2, 0], [4, [.5, .5, 0], .95, .1, 0], [1, [1.2, -.7, .5], 1, -.1, 0], [0, [0, -.55, .2], .9, -.22, .1], [3, [.4, .45, -.1], .9, .34, 0]];
for (const a of ['quer', 'hoch']) { const alt = S[a].zu; S[a].zu = alt.map((x, j) => { const [p, r, k, dx, dz] = PLATZ[j], [px, py, pz] = alt[p][0]; return [[px + dx * (a === 'hoch' ? 1.6 : 1), py, pz + dz], x[1] * k, r]; }); }
for (const a of ['quer', 'hoch']) { const s = S[a], glatt = L => { for (let i = 1; i < L.length; i++) if (L[i][3] * L[i - 1][3] + L[i][4] * L[i - 1][4] + L[i][5] * L[i - 1][5] + L[i][6] * L[i - 1][6] < 0) for (let j = 3; j < 7; j++) L[i][j] *= -1; }; [s.kam, s.root].forEach(glatt); }
const A8 = Array(8).fill(0), setze = (o, a, k = a[7]) => { o.position.set(a[0], a[1], a[2]); o.quaternion.set(a[3], a[4], a[5], a[6]).normalize(); o.scale.setScalar(Math.max(1e-4, k)); };
let art = '', VW, VH, W, HH, Q, D, t = AB, ziel = AB, lampen = 2, film = false, maus = [0, 0], blick = [0, 0], zug = [0, 0], tempo = [0, 0], zieht = null, heim = false, guete = 1; const v1 = V(0, 0, 0), v2 = V(0, 0, 0), q1 = new T.Quaternion(), e1 = new T.Euler();
const POSE = { l: [1.16, .05, .06, .16, .25], r: [.66, .42, -.22, -.26, -.35], g: .20 }, TI = 1.9, weich = x => x * x * x * (x * (6 * x - 15) + 10), gerade = (a, b, x) => clamp((x - a) / (b - a)), AX = V(1, 0, 0), AY = V(0, 1, 0), AZ = V(0, 0, 1), q2 = new T.Quaternion(), qf = new T.Quaternion(), qr = new T.Quaternion(), QZ = new T.Quaternion().setFromAxisAngle(AX, -Math.PI / 2);
function haelften(o) { const dr = weich(o), dreh = .10 * dr + .90 * weich(gerade(.03, 1, o)), gap = .05 * st(0, .5, o) + POSE.g * dr, eng = art === 'quer' ? 1 : .84;
  for (const [g, sg, [a0, k, n, h, v]] of [[H, -1, POSE.l], [HV, 1, POSE.r]]) { const a = a0 * dreh, aus = Math.sin(a) * .97 + gap / 2 + (.06 + .5 * Math.max(0, .85 - a0)) * dr;
    g.position.set(.97 * (1 - Math.cos(a)) * .8 - v * dr, h * dr * (art === 'quer' ? 1 : 1.3), sg * aus * lerp(1, eng, dr)); g.quaternion.setFromAxisAngle(AX, sg * k * dr).multiply(q2.setFromAxisAngle(AZ, n * dr)).multiply(q2.setFromAxisAngle(AY, sg * a)); } }
// splinters: evenly around the praline, each as far as possible from the others, the ingredients and the words
function verteile() { const r = zufall(41), quer = art === 'quer', s = S[art], d = quer ? 12.5 : 18, belegt = s.zu.map(([z]) => { const q = d / (d + z[1]); return [z[0] * q, z[2] * q, .75]; }), L = [];
  for (let i = 0; i < NS; i++) { const u = .70 + .32 * ((i * .618) % 1); let b = null, bw = -9; for (let k = 0; k < 260; k++) { const x = (r() * 2 - 1) * (quer ? 3.15 : 2.1) * u, y = (r() * 2 - 1) * (quer ? 2.8 : 2.7) * u; if ((x / (quer ? 2.0 : 1.8)) ** 2 + (y / (quer ? 1.12 : 1.35)) ** 2 < 1 || quer && x > 2.75 && Math.abs(y) < 1.5) continue;
      const w = Math.min(...belegt.map(([a, c, e]) => Math.hypot(a - x, c - y) - e), 9); if (w > bw) { bw = w; b = [x, y]; } } belegt.push([...b, .0]); const z = i % 4 === 1 ? 1 + r() * 1.6 : -r() * 2.6, q = 1 - z / d; L.push({ z: V(b[0] * q, b[1] * q, z), k: [.20, .085, .13, .06][i % 4] * (.85 + r() * .4), dreh: [r() * 6, r() * 6, r() * 6], v: [(r() - .5) * 3, (r() - .5) * 3, (r() - .5) * 2], spaet: r() * .10 }); }
  return L; }
let teile = {};
function stelle() {
  const s = S[art], x = clamp(t * S.je - S.ab, 0, s.kam.length - 1.001); setze(kam, cr(s.kam, x, A8), 1);
  // the point looked at lies in the plane of the pralines; the lamps travel with it
  v1.set(0, 0, -1).applyQuaternion(kam.quaternion); const weit = kam.position.z / -v1.z; v2.copy(kam.position).addScaledVector(v1, weit); const kk = Math.max(1, weit / 10.8); rig.position.copy(v2); rig.scale.setScalar(kk);
  LAMPEN[0].width = LAMPEN[0].height = 11 * kk; LAMPEN[1].width = 2.6 * kk; LAMPEN[1].height = 3.4 * kk;
  setze(wurzel, cr(s.root, x, A8));
  // turning: dragging moves everything, the pointer alone turns the praline more than its surroundings
  const O = v2.set(...s.ort); qr.setFromEuler(e1.set(blick[1] * .20 + zug[1], blick[0] * .42 + zug[0], 0, 'XYZ')); qf.setFromEuler(e1.set(blick[1] * .10 + zug[1], blick[0] * .13 + zug[0], 0, 'XYZ'));
  wurzel.position.sub(O).applyQuaternion(qr).add(O); wurzel.quaternion.premultiply(qr);
  const z = t - TI, o = Math.min(gerade(.17, .58, z), 1 - gerade(.65, .97, z)), nach = Math.max(0, z - .3); riss.spalt.value = Math.min(st(.08, .25, z), 1 - st(.93, 1.06, z)); riss.weg.value = st(.02, .5, o); haeute.forEach(h => h.visible = o < .5); haelften(o);
  const flug = x => 1 - (1 - x * x * (3 - 2 * x)) ** 1.8, L = teile[art] ??= verteile(); streu.position.copy(O); streu.quaternion.copy(qf);
  splitter.forEach((g, i) => { const p = L[i], x2 = clamp((o - .03 - p.spaet) / .80), f = flug(x2); g.visible = x2 > 0; g.position.set(p.z.x * .12, p.z.y * .25, .75).lerp(p.z, f * (1 + .04 * nach)); g.scale.setScalar(Math.max(1e-4, p.k * st(0, .25, x2))); g.rotation.set(...p.dreh.map((a, j) => a + p.v[j] * (f * 1.6 + nach) + (j < 2 ? blick[1 - j] * .5 : 0))); });
  feld.position.copy(O); feld.quaternion.copy(qf).multiply(QZ); zutaten.forEach((g, j) => { const [p, k, r] = s.zu[j], x2 = clamp((o - .07 - j * .022) / .76), f = flug(x2), w = nach * (j % 2 ? 1 : -1); g.visible = x2 > .001; g.position.set(p[0] * .3, 1.5, p[2] * .3).lerp(v1.set(...p).multiplyScalar(1 + .05 * nach), f); g.scale.setScalar(Math.max(1e-4, k * st(0, .4, x2))); g.rotation.set(r[0] + 1.5 * (1 - f) + .35 * w + blick[1] * .25, r[1] - .6 * (1 - f) - .08 * w, r[2] + 1.2 * (1 - f) + .28 * w + blick[0] * .3); });
}
function zeichneSchatten() { szene.overrideMaterial = tiefe; schatten.forEach((s, i) => { if (i >= lampen) return; const p = LAMPEN[i].position; s.k.position.copy(p).normalize().multiplyScalar(20).add(rig.position); s.k.lookAt(rig.position); s.k.updateMatrixWorld(); ren.setRenderTarget(s.z); ren.clear(); ren.render(szene, s.k); s.m.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(s.k.projectionMatrix).multiply(s.k.matrixWorldInverse); }); ren.setRenderTarget(null); szene.overrideMaterial = null; }

/* ---------- page: colour flood, words, picture ---------- */
const grund = $('grund'), g = grund.getContext('2d'), wort = $('wort'), alt = $('alt'), ag = alt.getContext('2d'), filme = {}; let gAlt = '';
function verlauf([a, c]) { const x = grund.width / 2, y = grund.height / 2, v = g.createRadialGradient(x, y, 0, x, y, Math.hypot(x, y) * 1.24); v.addColorStop(0, a); v.addColorStop(1, c); return v; }
function zeichne() {
  const s = S[art], x = t * S.je - S.ab, f = clamp((t - 1.84) / .32), k = Math.floor(clamp(t * S.je, S.ab, S.ab + s.kam.length - 1));
  if (gAlt !== f + art + grund.width) { gAlt = f + art + grund.width; g.fillStyle = verlauf(FARBEN[f < 1 ? 0 : 1]); g.fillRect(0, 0, grund.width, grund.height); if (f > 0 && f < 1) { const m = s.mitte[k] ?? s.mitte[k + 1] ?? [.5, .5]; g.save(); g.beginPath(); g.arc(((VW - W) / 2 + m[0] * W) / 4, ((VH - HH) / 2 + m[1] * HH) / 4, Math.hypot(grund.width, grund.height) * 1.2 * f * f * (3 - 2 * f), 0, 7); g.clip(); g.fillStyle = verlauf(FARBEN[1]); g.fillRect(0, 0, grund.width, grund.height); g.restore(); } }
  if (film) { const b = filme[art]?.[k - S.ab]; ag.clearRect(0, 0, alt.width, alt.height); if (b) ag.drawImage(b, 0, 0, alt.width, alt.height); }
  else { stelle(); szene.updateMatrixWorld(); zeichneSchatten(); ren.render(szene, kam); }
  const w = s.wort, y = t * S.je - w.ab, p = Math.floor(y), u = y - p, M = w.m[p], N = w.m[p + 1] ?? M, o = M ? lerp(w.o[p], w.o[p + 1] ?? 0, u) : 0; wort.style.visibility = o > .01 ? 'visible' : 'hidden'; if (o > .01) { wort.style.transform = `matrix3d(${M.map((v, j) => lerp(v, N[j], u).toFixed(6))})`; wort.style.opacity = o; }
}
function baue() {
  VW = $('buehne').clientWidth; VH = $('buehne').clientHeight; art = VW / VH < .9 ? 'hoch' : 'quer'; const a = art === 'hoch' ? .5 : 16 / 9; W = art === 'hoch' ? Math.min(VH * a, VW * 1.09) : Math.min(Math.max(VW, VH * a), Math.min(VW, VH * a) * (VW / VH > a ? 1.12 : 1.05)); HH = W / a;
  grund.width = Math.ceil(VW / 4); grund.height = Math.ceil(VH / 4); Q = Math.min(devicePixelRatio || 1, 2) * guete; if (VW * VH * Q * Q > 5e6) Q = Math.sqrt(5e6 / VW / VH);
  ren.setPixelRatio(1); ren.setSize(Math.round(VW * Q), Math.round(VH * Q), false); kam.fov = 2 * Math.atan(Math.tan(Math.PI / 12) * VH / HH) * 180 / Math.PI; kam.aspect = VW / VH; kam.updateProjectionMatrix();
  alt.width = art === 'hoch' ? 800 : 1600; alt.height = art === 'hoch' ? 1600 : 900; Object.assign(alt.style, { width: W + 'px', height: HH + 'px', left: (VW - W) / 2 + 'px', top: (VH - HH) / 2 + 'px' });
  const b = $('worte').style, k = HH / 900; b.width = (art === 'hoch' ? 450 : 1600) + 'px'; b.height = '900px'; b.transform = `translate(${(VW - W) / 2}px,${(VH - HH) / 2}px) scale(${k})`; b.perspective = S[art].persp + 'px'; wort.style.width = S[art].breite + 'px'; if (film) ladeFilm(); neu = true; wecke();
}
async function ladeFilm() { const a = art; if (filme[a]) return; filme[a] = []; const L = await (await fetch(`film_${a}.json`)).json(); await Promise.all(L.map(async (x, i) => { filme[a][i] = await createImageBitmap(new Blob([Uint8Array.from(atob(x), c => c.charCodeAt(0))], { type: 'image/webp' })); })); neu = true; wecke(); }

/* ---------- running ---------- */
const strecke = () => $('film').offsetHeight - $('buehne').offsetHeight, geh = x => scrollTo(0, clamp((x - AB) / (BIS - AB)) * strecke()), ruhig = matchMedia('(prefers-reduced-motion:reduce)');
let laeuft = false, uhr = 0, neu = false, spielt = 0; const zeiten = [];
function wecke() { if (!laeuft) { laeuft = true; uhr = 0; requestAnimationFrame(takt); } }
function takt(ms) { const roh = uhr ? ms - uhr : 0, dt = Math.min(.05, roh / 1000 || 1 / 60); uhr = ms;
  if (spielt) { t += dt * .3 * spielt; if (t > BIS) { t = BIS; spielt = -1; } if (t < AB) { t = AB; spielt = 1; } ziel = t; geh(t); } else { const d = ziel - t; t = Math.abs(d) < .0004 || ruhig.matches ? ziel : t + d * (1 - Math.exp(-dt * 9)); }
  if (spielt || Math.abs(ziel - t) > .004) heim = true; let b = 0; if (!zieht) { // after letting go it runs on a little and stays; scrolling on brings it back to the front
    for (let i = 0; i < 2; i++) { zug[i] += tempo[i] * dt; tempo[i] *= Math.exp(-dt * 3.2); if (Math.abs(tempo[i]) < .01) tempo[i] = 0; }
    if (heim) { zug[0] = ((zug[0] + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; zug = zug.map(x => Math.abs(x) < .0005 ? 0 : x * Math.exp(-dt * 3.5)); tempo = [0, 0]; if (!zug[0] && !zug[1]) heim = false; }
    zug[1] = clamp(zug[1], -1.2, 1.2); b = !!(tempo[0] || tempo[1] || heim); }
  for (let i = 0; i < 2; i++) { const d = maus[i] - blick[i]; blick[i] = Math.abs(d) < .002 ? maus[i] : blick[i] + d * (1 - Math.exp(-dt * 5)); b ||= blick[i] !== maus[i]; }
  if (roh > 0) { zeiten.push(roh); if (zeiten.length > 45) { const m = [...zeiten].sort((a, b) => a - b)[22]; $('rate').textContent = Math.round(1000 / m) + ' fps'; zeiten.length = 0; if (!film && m > 24 && guete > .5 && !Z.has('fest')) { guete *= .8; baue(); } } }
  neu = false; zeichne(); if (spielt || t !== ziel || b || neu) requestAnimationFrame(takt); else { laeuft = false; zeiten.length = 0; } }
addEventListener('scroll', () => { if (!spielt) { ziel = lerp(AB, BIS, clamp(scrollY / strecke())); wecke(); } }, { passive: true }); addEventListener('resize', baue);
const stopp = () => { if (spielt) { spielt = 0; ziel = t; $('spiel').textContent = 'Play'; } }; addEventListener('wheel', stopp, { passive: true }); addEventListener('touchstart', e => { if (!e.target.closest('#leiste')) stopp(); }, { passive: true });
const buehne = $('buehne'); let letzte = 0;
buehne.addEventListener('pointerdown', e => { if (film || e.button) return; zieht = [e.clientX, e.clientY]; tempo = [0, 0]; heim = false; letzte = e.timeStamp; buehne.setPointerCapture(e.pointerId); buehne.classList.add('zieht'); });
buehne.addEventListener('pointermove', e => { if (!zieht) return; const k = 5.2 / Math.min(VW, VH * 1.4), dx = (e.clientX - zieht[0]) * k, dy = e.pointerType === 'mouse' ? (e.clientY - zieht[1]) * k : 0, d = Math.max(.004, (e.timeStamp - letzte) / 1000); zieht = [e.clientX, e.clientY]; letzte = e.timeStamp; zug[0] += dx; zug[1] = clamp(zug[1] + dy, -1.2, 1.2); tempo = [lerp(tempo[0], dx / d, .4), lerp(tempo[1], dy / d, .4)].map(x => clamp(x, -9, 9)); neu = true; wecke(); });
for (const n of ['pointerup', 'pointercancel']) buehne.addEventListener(n, e => { if (!zieht) return; zieht = null; if (ruhig.matches || e.timeStamp - letzte > 90) tempo = [0, 0]; buehne.classList.remove('zieht'); neu = true; wecke(); });
addEventListener('keydown', e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d && !film) { heim = false; tempo[0] = d * 1.6; wecke(); } });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !zieht && !ruhig.matches) { maus = [clamp(e.clientX / VW * 2 - 1, -1, 1), clamp(e.clientY / VH * 2 - 1, -1, 1)]; wecke(); } }); document.documentElement.addEventListener('pointerleave', () => { maus = [0, 0]; wecke(); });
$('spiel').onclick = () => { if (spielt) stopp(); else { spielt = t > BIS - .02 ? -1 : 1; $('spiel').textContent = 'Pause'; wecke(); } };
const druck = () => { for (const [i, a] of [['a3d', !film], ['afilm', film], ['l2', lampen === 2], ['l1', lampen === 1]]) $(i).setAttribute('aria-pressed', a); $('l1').disabled = $('l2').disabled = film; };
const zeige = f => { film = f; if (f) ladeFilm(); $('bild').hidden = f; alt.hidden = !f; zeiten.length = 0; druck(); neu = true; wecke(); }, licht = n => { lampen = n; LAMPEN[1].visible = n > 1; LAMPEN[0].intensity = LAMPEN[0].staerke * (n > 1 ? 1 : 1.7); zeiten.length = 0; druck(); neu = true; wecke(); };
$('a3d').onclick = () => zeige(false); $('afilm').onclick = () => zeige(true); $('l1').onclick = () => licht(1); $('l2').onclick = () => licht(2);
baue(); druck(); await Promise.all(warte); document.body.classList.add('da'); ziel = lerp(AB, BIS, clamp(scrollY / strecke())); neu = true; wecke();
window.probe = { geh: x => { t = ziel = x; zeichne(); }, zeige, licht, ren, blick: (a, b) => { maus = [a, b]; blick = [a, b]; zeichne(); }, zug: (a, b) => { zug = [a, b]; tempo = [0, 0]; zeichne(); }, wo: () => [...zug], stand: () => ({ t, ...ren.info.render, prog: ren.info.programs.length }) };
