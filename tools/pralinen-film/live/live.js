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
function stoff(o, glanz) { // glanz: smooth parts (chocolate) carry the glossy coat, rough crumbs do not
  const m = new T.MeshPhysicalMaterial({ roughness: 1, metalness: 0, clearcoat: .2, clearcoatRoughness: .27, ...o });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWelt; varying vec3 vWN;').replace('#include <project_vertex>', '#include <project_vertex>\nvWelt = (modelMatrix * vec4(transformed, 1.)).xyz; vWN = mat3(modelMatrix) * objectNormal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + TEXT)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n{ float g = ${glanz ? '1. - smoothstep(.44, .52, roughnessFactor)' : '.4'}; material.clearcoat *= g; float k = mix(${glanz ? 'mix(1.05, .4, smoothstep(.6, .75, roughnessFactor))' : '.8'}, .92, g) * .8; material.specularColorBlended *= k; material.specularF90 *= k; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n#ifdef USE_NORMALMAP_OBJECTSPACE\n${glanz ? '{ float g = smoothstep(.44, .5, roughnessFactor) * (1. - smoothstep(.6, .7, roughnessFactor)); normal = normalize(mix(normalize(vNormal), normal, 1. + .45 * g)); }' : ''}\n#endif`)
      .replace('#include <lights_fragment_begin>', 'float licht0 = lichtweg(sm0, sM[0], sG[0]);\n#if NUM_RECT_AREA_LIGHTS > 1\nfloat licht1 = lichtweg(sm1, sM[1], sG[1]);\n#else\nfloat licht1 = 1.;\n#endif\n' + rechteck)
      .replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb = bildlook(gl_FragColor.rgb);').replace('#include <colorspace_fragment>', ''); };
  m.customProgramCacheKey = () => 'p' + glanz; return m;
}

/* ---------- models ---------- */
const lader = new T.TextureLoader(), warte = [], anis = Math.min(8, ren.capabilities.getMaxAnisotropy());
const bildchen = (n, farbe) => { const t = lader.load(n, () => gut()), p = new Promise(r => gut_.push(r)); warte.push(p); t.flipY = true; t.colorSpace = farbe ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = anis; return t; }, gut_ = []; let fertig = 0; const gut = () => gut_[fertig++]();
function netz(n, teil) { const e = S.netze[n], g = new T.BufferGeometry(), roh = new Uint16Array(buf, e.v, e.n * 4);
  g.setAttribute('position', new T.BufferAttribute(roh, 4, true)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buf, e.nn, e.n * 4), 4, true)); g.setAttribute('uv', new T.BufferAttribute(new Uint16Array(buf, e.uv, e.n * 2), 2, true));
  g.setIndex(new T.BufferAttribute(e.k === 2 ? new Uint16Array(buf, e.f, e.i) : new Uint32Array(buf, e.f, e.i), 1)); if (teil) g.setDrawRange(...teil); return g; }
// The numbers are packed as 0..1; this node unpacks them and turns Blender's z-up into y-up.
function koerper(n, m, teil) { const e = S.netze[n], o = new T.Mesh(netz(n, teil), m), h = new T.Group(); o.frustumCulled = false; o.position.set(...e.lo); o.scale.setScalar(e.w); h.add(o); return h; }
const texturiert = (n, glanz) => koerper(n, stoff({ map: bildchen(`m/${n}_f.webp`, true), normalMap: bildchen(`m/${n}_n.avif`), normalMapType: T.ObjectSpaceNormalMap, ...(r => ({ roughnessMap: r, aoMap: r }))(bildchen(`m/${n}_r.webp`)) }, glanz));
const zUp = o => { o.rotation.x = -Math.PI / 2; return o; }, gruppe = (...o) => { const g = new T.Group(); g.add(...o); return g; };
const ganz = zUp(texturiert('ganz', true)), hh = zUp(texturiert('h', true)), vv = zUp(texturiert('v', true)), H = gruppe(hh), HV = gruppe(vv), wurzel = gruppe(ganz, H, HV);
const schoko = stoff({ color: new T.Color(.028, .010, .0052), roughness: .38 }, true), splitter = S.netze.splitter.teil.map(t => { const g = gruppe(zUp(koerper('splitter', schoko, t))); wurzel.add(g); return g; });
const zutaten = ['zimt1', 'zimt2', 'zeste1', 'zeste2', 'vanille1', 'vanille2'].map(n => { const g = texturiert(n, false); g.rotation.order = 'ZYX'; return g; }), feld = zUp(gruppe(...zutaten)); szene.add(wurzel, feld);

/* ---------- movement: between two recorded moments a smooth curve, so there are no steps ---------- */
const cr = (L, x, aus) => { const k = clamp(Math.floor(x), 0, L.length - 2), u = x - k, b = L[k], c = L[k + 1], a = L[k - 1] ?? b, d = L[k + 2] ?? c; for (let j = 0; j < b.length; j++) aus[j] = .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u * u * u); return aus; };
for (const a of ['quer', 'hoch']) { const s = S[a], glatt = L => { for (let i = 1; i < L.length; i++) if (L[i][3] * L[i - 1][3] + L[i][4] * L[i - 1][4] + L[i][5] * L[i - 1][5] + L[i][6] * L[i - 1][6] < 0) for (let j = 3; j < 7; j++) L[i][j] *= -1; }; [s.kam, s.root, s.h, s.v].forEach(glatt); for (let k = 0; k < 6; k++) { const L = s.s.map(x => x[k]); glatt(L); } s.auf = s.auf.map(x => [x]); s.nach = s.nach.map(x => [x]); s.s = [...Array(6)].map((_, k) => s.s.map(x => x[k])); }
const A8 = Array(8).fill(0), A1 = [0], setze = (o, a, k = a[7]) => { o.position.set(a[0], a[1], a[2]); o.quaternion.set(a[3], a[4], a[5], a[6]).normalize(); o.scale.setScalar(Math.max(1e-4, k)); };
let art = '', VW, VH, W, HH, Q, D, t = AB, ziel = AB, lampen = 2, film = false, maus = [0, 0], blick = [0, 0], guete = 1; const v1 = V(0, 0, 0), v2 = V(0, 0, 0), q1 = new T.Quaternion(), e1 = new T.Euler();
function stelle() {
  const s = S[art], x = clamp(t * S.je - S.ab, 0, s.kam.length - 1.001); setze(kam, cr(s.kam, x, A8), 1);
  // the point looked at lies in the plane of the pralines; the lamps travel with it
  v1.set(0, 0, -1).applyQuaternion(kam.quaternion); const weit = kam.position.z / -v1.z; v2.copy(kam.position).addScaledVector(v1, weit); const kk = Math.max(1, weit / 10.8); rig.position.copy(v2); rig.scale.setScalar(kk);
  LAMPEN[0].width = LAMPEN[0].height = 11 * kk; LAMPEN[1].width = 2.6 * kk; LAMPEN[1].height = 3.4 * kk;
  setze(wurzel, cr(s.root, x, A8));
  // looking around a little with the pointer
  if (blick[0] || blick[1]) { v1.copy(wurzel.position); kam.position.sub(v1).applyQuaternion(q1.setFromEuler(e1.set(blick[1] * .07, blick[0] * .12, 0, 'YXZ'))).add(v1); kam.quaternion.premultiply(q1); }
  setze(H, cr(s.h, x, A8)); setze(HV, cr(s.v, x, A8)); const auf = cr(s.auf, x, A1)[0], nach = Math.max(0, cr(s.nach, x, A1)[0]), zu = auf <= .004;
  ganz.visible = zu; for (const [o, n] of [[hh, 'h'], [vv, 'v']]) o.children[0].geometry.setDrawRange(0, zu ? S.netze[n].kr : Infinity); splitter.forEach((o, k) => { o.visible = auf > .02; if (o.visible) { const a = cr(s.s[k], x, A8); setze(o, a, a[7] * .115); } });
  feld.position.set(...s.ort); zutaten.forEach((o, j) => { const [z, k, r] = s.zu[j], x2 = clamp((auf - .08 - j * .022) / .72), g = 1 - (1 - x2) ** 2.4, w = nach * (j % 2 ? 1 : -1); o.visible = x2 > .001; o.position.set(...z).multiplyScalar(g * (1 + .05 * nach)); o.scale.setScalar(Math.max(1e-4, k * st(0, .4, x2))); o.rotation.set(r[0] + 1.5 * (1 - g) + .35 * w, r[1] - .6 * (1 - g) - .08 * w, r[2] + 1.2 * (1 - g) + .28 * w); });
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
  let b = 0; for (let i = 0; i < 2; i++) { const d = maus[i] - blick[i]; blick[i] = Math.abs(d) < .002 ? maus[i] : blick[i] + d * (1 - Math.exp(-dt * 5)); b ||= blick[i] !== maus[i]; }
  if (roh > 0) { zeiten.push(roh); if (zeiten.length > 45) { const m = [...zeiten].sort((a, b) => a - b)[22]; $('rate').textContent = Math.round(1000 / m) + ' fps'; zeiten.length = 0; if (!film && m > 24 && guete > .5 && !Z.has('fest')) { guete *= .8; baue(); } } }
  neu = false; zeichne(); if (spielt || t !== ziel || b || neu) requestAnimationFrame(takt); else { laeuft = false; zeiten.length = 0; } }
addEventListener('scroll', () => { if (!spielt) { ziel = lerp(AB, BIS, clamp(scrollY / strecke())); wecke(); } }, { passive: true }); addEventListener('resize', baue);
const stopp = () => { if (spielt) { spielt = 0; ziel = t; $('spiel').textContent = 'Play'; } }; addEventListener('wheel', stopp, { passive: true }); addEventListener('touchstart', e => { if (!e.target.closest('#leiste')) stopp(); }, { passive: true });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !ruhig.matches) { maus = [clamp(e.clientX / VW * 2 - 1, -1, 1), clamp(e.clientY / VH * 2 - 1, -1, 1)]; wecke(); } }); document.documentElement.addEventListener('pointerleave', () => { maus = [0, 0]; wecke(); });
$('spiel').onclick = () => { if (spielt) stopp(); else { spielt = t > BIS - .02 ? -1 : 1; $('spiel').textContent = 'Pause'; wecke(); } };
const druck = () => { for (const [i, a] of [['a3d', !film], ['afilm', film], ['l2', lampen === 2], ['l1', lampen === 1]]) $(i).setAttribute('aria-pressed', a); $('l1').disabled = $('l2').disabled = film; };
const zeige = f => { film = f; if (f) ladeFilm(); $('bild').hidden = f; alt.hidden = !f; zeiten.length = 0; druck(); neu = true; wecke(); }, licht = n => { lampen = n; LAMPEN[1].visible = n > 1; LAMPEN[0].intensity = LAMPEN[0].staerke * (n > 1 ? 1 : 1.7); zeiten.length = 0; druck(); neu = true; wecke(); };
$('a3d').onclick = () => zeige(false); $('afilm').onclick = () => zeige(true); $('l1').onclick = () => licht(1); $('l2').onclick = () => licht(2);
baue(); druck(); await Promise.all(warte); document.body.classList.add('da'); ziel = lerp(AB, BIS, clamp(scrollY / strecke())); neu = true; wecke();
window.probe = { geh: x => { t = ziel = x; zeichne(); }, zeige, licht, ren, blick: (a, b) => { maus = [a, b]; blick = [a, b]; zeichne(); }, stand: () => ({ t, ...ren.info.render, prog: ren.info.programs.length }) };
