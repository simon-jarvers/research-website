// All seven varieties and the bag in live 3D. Blender's models with baked textures, its two lamps and its colour look; the path of
// camera and pralines is the approved film's, everything that opens, flies or turns is worked out here for any moment.
import * as T from 'three';
import { RectAreaLightTexturesLib } from 'three/addons/lights/RectAreaLightTexturesLib.js';
const $ = i => document.getElementById(i), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, st = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, V = (x, y, z) => new T.Vector3(x, y, z);
const Z = new URLSearchParams(location.search), JE = 40, LETZT = 426, ENDE = 10.65, T0 = 1.9, F = 8.9, N = 7, start = i => T0 + i;
const hole = async (u, art) => { for (let v = 0; ; v++) try { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); return await r[art](); } catch (e) { if (v > 3) throw e; await new Promise(f => setTimeout(f, 500 * 2 ** v)); } };
// phones and tablets get pictures a quarter the size, fewer shadow samples and a calmer resolution: far less memory and heat, hardly visible on a small screen
const KL = Z.has('klein') || !Z.has('gross') && matchMedia('(hover: none) and (pointer: coarse)').matches, ORDNER = KL ? 'k/' : 'm/';
const [S, basis] = await Promise.all([hole(KL ? 'szene_k.json' : 'szene.json', 'json'), hole(ORDNER + 'basis.bin', 'arrayBuffer')]), lut = new Uint8Array(basis, S.netze.lut, 33 ** 3 * 4);

const ren = new T.WebGLRenderer({ canvas: $('bild'), antialias: true, alpha: false, powerPreference: 'high-performance' }); ren.setClearColor(0, 0); ren.toneMapping = T.NoToneMapping;
RectAreaLightTexturesLib.init(); for (const k of ['LTC_FLOAT_1', 'LTC_FLOAT_2', 'LTC_HALF_1', 'LTC_HALF_2']) T.UniformsLib[k] = RectAreaLightTexturesLib[k];
const szene = new T.Scene(), kam = new T.PerspectiveCamera(30, 1, .5, 160);

/* ---------- light: Blender's two area lamps and its grey surroundings ---------- */
const rig = new T.Group(); szene.add(rig);
const RAUM = 'vec3(.252, .250, .2475)'; // the grey room is the same from all sides, so it is a number and needs no picture
const LAMPEN = [[V(9, 12, 5), 11, 11, 1500 * 1.35, [.97, .985, 1]], [V(-10, 2.2, 8), 2.6, 3.4, 1150 * 1.35, [1, .965, .91]]].map(([p, w, h, P, c]) => { const l = new T.RectAreaLight(new T.Color(...c), P / (Math.PI * w * h), w, h); l.position.copy(p); l.lookAt(0, 0, 0); rig.add(l); l.staerke = l.intensity; return l; });
// soft shadows: one depth picture per lamp, blurred more the further away the thing is that throws it
const G = KL ? 384 : 512, WEIT = 5.2, schatten = LAMPEN.map((l, i) => { const z = new T.WebGLRenderTarget(G, G, { depthTexture: new T.DepthTexture(G, G, T.UnsignedIntType), colorWrite: false }), k = new T.OrthographicCamera(-WEIT, WEIT, WEIT, -WEIT, 1, 40); z.depthTexture.minFilter = z.depthTexture.magFilter = T.NearestFilter; k.up.set(0, 1, 0); return { z, k, m: new T.Matrix4(), gr: [.5 * 11 / 15.8, .5 * 3 / 13][i] }; });
const tiefe = new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide });
const t3 = new T.Data3DTexture(lut, 33, 33, 33); t3.format = T.RGBAFormat; t3.minFilter = t3.magFilter = T.LinearFilter; t3.wrapS = t3.wrapT = t3.wrapR = T.ClampToEdgeWrapping; t3.unpackAlignment = 1; t3.needsUpdate = true;
const U = { tabelle: { value: t3 }, sm0: { value: schatten[0].z.depthTexture }, sm1: { value: schatten[1].z.depthTexture }, sM: { value: schatten.map(s => s.m) }, sG: { value: schatten.map(s => s.gr) }, sK: { value: 1 }, hell: { value: 1 } };
const TEXT = `
uniform highp sampler3D tabelle; uniform highp sampler2D sm0, sm1; uniform mat4 sM[2]; uniform float sG[2], sK, hell; varying vec3 vWelt; varying vec3 vWN;
vec2 kreis(int i, float d, float n){ float r = sqrt((float(i) + .5) / n), a = float(i) * 2.399963 + d; return r * vec2(cos(a), sin(a)); }
float lichtweg(highp sampler2D s, mat4 M, float gr){ vec3 p = (M * vec4(vWelt + normalize(vWN) * .035, 1.)).xyz; if (any(greaterThan(abs(p - .5), vec3(.499)))) return 1.;
  float d = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) * 6.2831, lang = 39. * sK, breit = ${(2 * WEIT).toFixed(2)} * sK, z = 0., n = 0.;
  for (int i = 0; i < ${KL ? 5 : 8}; i++) { float q = texture(s, p.xy + kreis(i, d, ${KL ? '5.' : '8.'}) * gr * 1.1 / breit).r; if (q < p.z - .0006) { z += q; n++; } }
  if (n < .5) return 1.; float r = clamp((p.z - z / n) * lang * gr, .03, 1.1) / breit, l = 0.;
  for (int i = 0; i < ${KL ? 10 : 18}; i++) { vec2 k = kreis(i, d, ${KL ? '10.' : '18.'}) * r; l += step(p.z - .0006 - length(k) * breit / lang * .35, texture(s, p.xy + k).r); } return l / ${KL ? '10.' : '18.'}; }
vec3 bildlook(vec3 c){ vec3 x = (log2(max(c * hell, vec3(1e-6))) + 11.) / 18.; return texture(tabelle, (clamp(x, 0., 1.) * 32. + .5) / 33.).rgb; }
`;
const rechteck = T.ShaderChunk.lights_fragment_begin.replace(/RE_Direct_RectArea\( rectAreaLight,/, 'rectAreaLight.color *= UNROLLED_LOOP_INDEX == 0 ? licht0 : licht1;\n\t\tRE_Direct_RectArea( rectAreaLight,');
if (!rechteck.includes('licht0')) throw Error('light code changed');
// The smooth skin of the whole praline lies over both halves, cut along the line of the break. "spalt" lets the crack run across it, "weg" then draws the skin back.
const RISS = `uniform sampler2D bruch; uniform float rw, spalt, weg, seite; uniform vec4 lauf4; varying vec3 vOrt;
void haut(){ float y = vOrt.y - texture2D(bruch, vec2(vOrt.x, vOrt.z) / rw * .5 + .5).r, lauf = spalt * lauf4.w - (lauf4.z - dot(vOrt.xz, lauf4.xy)), e = .016 * smoothstep(0., .7, lauf) + weg * 2.; if (y * seite < (e > 0. ? e : -.004)) discard; }`;
function stoff(o, glanz, seite = 0, riss = null) { // glanz: smooth parts (chocolate) carry the glossy coat, rough crumbs do not
  const m = new T.MeshPhysicalMaterial({ roughness: 1, metalness: 0, clearcoat: .2, clearcoatRoughness: .27, ...o });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U, seite ? { ...riss, seite: { value: seite } } : {});
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWelt; varying vec3 vWN;').replace('#include <project_vertex>', '#include <project_vertex>\nvWelt = (modelMatrix * vec4(transformed, 1.)).xyz; vWN = mat3(modelMatrix) * objectNormal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + TEXT)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n{ float g = ${glanz ? '1. - smoothstep(.44, .52, roughnessFactor)' : '.4'}; material.clearcoat *= g; float k = mix(${glanz ? 'mix(1.05, .4, smoothstep(.6, .75, roughnessFactor))' : '.8'}, .92, g) * .8;${glanz === 'nass' ? ' k *= 1. - .62 * smoothstep(.06, .14, diffuseColor.r) * smoothstep(.22, .25, roughnessFactor);' : ''} material.specularColorBlended *= k; material.specularF90 *= k; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n#ifdef USE_NORMALMAP_OBJECTSPACE\n${glanz ? '{ float g = smoothstep(.44, .5, roughnessFactor) * (1. - smoothstep(.6, .7, roughnessFactor)); normal = normalize(mix(normalize(vNormal), normal, 1. + .45 * g)); }' : ''}\n#endif`)
      .replace('#include <lights_fragment_begin>', 'float licht0 = lichtweg(sm0, sM[0], sG[0]);\n#if NUM_RECT_AREA_LIGHTS > 1\nfloat licht1 = lichtweg(sm1, sM[1], sG[1]);\n#else\nfloat licht1 = 1.;\n#endif\n' + rechteck)
      .replace('#include <lights_fragment_maps>', `irradiance += PI * ${RAUM}; radiance += ${RAUM};\n#ifdef USE_CLEARCOAT\nclearcoatRadiance += ${RAUM};\n#endif`)
      .replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb = bildlook(gl_FragColor.rgb);').replace('#include <colorspace_fragment>', '');
    if (seite) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOrt; uniform vec3 lo; uniform float gw;').replace('vWelt =', 'vOrt = lo + position * gw; gl_Position.z -= .00007 * gl_Position.w; vWelt ='); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + RISS).replace('void main() {', 'void main() {\nhaut();'); } };
  m.customProgramCacheKey = () => 'p' + glanz + !!seite; return m;
}


/* ---------- models ---------- */
const anis = Math.min(KL ? 4 : 8, ren.capabilities.getMaxAnisotropy());
const attr = (g, n, a, k) => g.setAttribute(n, new T.BufferAttribute(a, k, true));
function netz(e, b, teil) { const g = new T.BufferGeometry(); attr(g, 'position', new Uint16Array(b, e.v, e.n * 4), 4); attr(g, 'normal', new Int8Array(b, e.nn, e.n * 4), 4); attr(g, 'uv', new Uint16Array(b, e.uv, e.n * 2), 2);
  g.setIndex(new T.BufferAttribute(e.k === 2 ? new Uint16Array(b, e.f, e.i) : new Uint32Array(b, e.f, e.i), 1)); if (teil) g.setDrawRange(...teil); return g; }
// The numbers are packed as 0..1; this node unpacks them. zUp turns Blender's z-up into y-up.
const huelle = (e, o) => { const h = new T.Group(); o.frustumCulled = false; o.position.set(...e.lo); o.scale.setScalar(e.w); h.add(o); return h; }, koerper = (e, g, m) => huelle(e, new T.Mesh(g, m));
const zUp = o => { o.rotation.x = -Math.PI / 2; return o; }, gruppe = (...o) => { const g = new T.Group(); g.add(...o); return g; };
const vorrat = new Map(), blob = n => { let p = vorrat.get(n); if (!p) { vorrat.set(n, p = hole((/quer|hoch/.test(n) ? 'm/' : ORDNER) + n, 'arrayBuffer')); p.then(() => { da_.add(n); wecke(); }, () => vorrat.delete(n)); } return p; }, da_ = new Set(['basis.bin']);
const wo = {}; for (const [k, v] of Object.entries(S.bilder)) wo[k] = ['basis', ...v]; for (const e of S.sorten) for (const [k, v] of Object.entries(e.bilder)) wo[k] = [e.name, ...v]; vorrat.set('basis.bin', Promise.resolve(basis)); // where each picture lies inside the files
async function stueck(n) { const [f, a, l] = wo[n]; return new Blob([new Uint8Array(await blob(f + '.bin'), a, l)], { type: n.endsWith('avif') ? 'image/avif' : 'image/webp' }); }
async function bild(n, farbe) { const b = await createImageBitmap(await stueck(n), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new T.Texture(b); t.flipY = false; t.colorSpace = farbe ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = anis; t.needsUpdate = true; await luft(); ren.initTexture(t); t.onUpdate = null; b.close(); return t; }
const luft = () => new Promise(r => document.hidden ? setTimeout(r, 0) : requestAnimationFrame(() => setTimeout(r, 0))); // one picture per frame goes to the graphics chip, so scrolling does not stutter
async function flaeche(n) { const [map, normalMap, r] = [await bild(n + '_f.webp', true), await bild(n + '_n.avif'), await bild(n + '_r.webp')]; return { map, normalMap, normalMapType: T.ObjectSpaceNormalMap, roughnessMap: r, aoMap: r }; }

const welt = new T.Group(); szene.add(welt); // everything that turns together while the bag or the whole group is in view
const FORM = [[0, 1, 1], [0, 1, 1], [0, 1, 1], [0, 1, 1], [0, 1, 1], [1, .42, 1.35], [2, .55, .92]]; // body, half height and half depth, for the splinters
const P = S.sorten.map((e, i) => { const n = S.netze[e.name], a = new Int16Array(basis, e.bruch, S.rn ** 2), h = new Uint16Array(a.length); for (let k = 0; k < h.length; k++) h[k] = T.DataUtils.toHalfFloat(a[k] / 1e4); const t = new T.DataTexture(h, S.rn, S.rn, T.RedFormat, T.HalfFloatType); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true;
  const root = new T.Group(); welt.add(root); return { i, e, n, root, g: n && netz(n, basis), halb: null, auf: 0, laedt: false, rund: i < 5, riss: { bruch: { value: t }, rw: { value: S.rw }, spalt: { value: 0 }, weg: { value: 0 }, lo: { value: V(...n.lo) }, gw: { value: n.w }, lauf4: { value: new T.Vector4(...(i < 5 ? [-.25, 1, 1.12, 2.9] : i === 5 ? [.95, .3, 1.85, 4.4] : [.9, .4, 1.15, 3.1])) } } }; });
async function grundform(p) { const f = await flaeche(p.e.name + '_zu'); p.fl = f; p.ganz = zUp(koerper(p.n, p.g, stoff(f, true))); p.root.add(p.ganz); neu = true; wecke(); }
const schoko = stoff({ color: new T.Color(.028, .010, .0052), roughness: .38 }, true), zufall = s => () => ((s = s * 16807 % 2147483647) - 1) / 2147483646, NS = 7;
const splitter = [...Array(NS)].map((_, i) => gruppe(koerper(S.netze.splitter, netz(S.netze.splitter, basis, S.netze.splitter.teil[i % 6]), schoko))), streu = gruppe(...splitter); szene.add(streu);
// the two halves and the ingredients of one variety: fetched early, on the graphics chip only while they are near
async function lade(p) { if (p.halb || p.laedt || !p.e.da || !p.ganz) return; p.laedt = true; const geo = [], mat = [], tex = [], stand = leben; try { const n = p.e.netze, b = await blob(p.e.name + '.bin'), M = (g, m) => { geo.push(g); mat.push(m); return [g, m]; }, bau = {};
    for (const k of Object.keys(n)) { const halb = k === 'h' || k === 'v', f = await flaeche(halb ? `${p.e.name}_${k}` : k); tex.push(f.map, f.normalMap, f.roughnessMap); bau[k] = M(netz(n[k], b), stoff(f, halb && (p.i === 1 || p.i === 3) ? 'nass' : halb)); }
    const gh = p.g.clone(); gh.setDrawRange(0, p.n.ganz); const haut = [1, -1].map(x => { const [g, m] = M(gh, stoff(p.fl, true, x, p.riss)), o = zUp(koerper(p.n, g, m)); o.children[0].layers.set(1); return o; }); // the skin throws no shadow of its own
    const H = gruppe(zUp(koerper(n.h, ...bau.h)), haut[0]), HV = gruppe(zUp(koerper(n.v, ...bau.v)), haut[1]), zu = S.quer.ruhe[p.i].zu.map(([m]) => { const g = koerper(n[m], ...bau[m]); g.rotation.order = 'ZYX'; return g; }), feld = gruppe(...zu);
    p.root.add(H, HV); szene.add(feld); feld.visible = H.visible = HV.visible = false; p.halb = { H, HV, haut, zu, feld, weg() { p.root.remove(H, HV); szene.remove(feld); geo.forEach(g => g.dispose()); mat.forEach(m => m.dispose()); tex.forEach(t => t.dispose()); } }; if (ren.compileAsync) { H.visible = HV.visible = feld.visible = true; await Promise.race([ren.compileAsync(p.root, kam, szene).then(() => ren.compileAsync(feld, kam, szene)), new Promise(r => setTimeout(r, 2500))]); }
    if (stand !== leben) throw Error('graphics were reset');
  } catch (e) { console.warn(p.e.name, e.message); if (p.halb) p.halb.weg(); else [...geo, ...mat, ...tex].forEach(x => x.dispose()); p.halb = null; p.pause = performance.now() + 1200; setTimeout(wecke, 1300); } p.laedt = false; neu = true; wecke(); }
// the nearest variety first; if its file is still on the way, another one that is already here does not have to wait for it
let reihe = false, leben = 0; async function pflege() { if (reihe || weg_) return; reihe = true; try { for (;;) { const x = clamp(t - T0, -.4, N - .5), ab = p => Math.abs(p.i + .5 - x), da = p => da_.has(p.e.name + '.bin');
    for (const p of P) if (p.halb && ab(p) > 1.75) { p.halb.weg(); p.halb = null; p.auf = 0; }
    const nah = P.filter(p => p.ganz && p.e.da && !p.halb && ab(p) < 1.45 && !(p.pause > performance.now())).sort((a, b) => ab(a) - ab(b)); if (nah[0] && !da(nah[0])) blob(nah[0].e.name + '.bin').catch(() => {}); const soll = nah.find(da); if (!soll) break; await lade(soll); } } finally { reihe = false; } }
// a phone may take the graphics memory away (many tabs, another app): everything is then built again from the files already here
let weg_ = false; $('bild').addEventListener('webglcontextlost', e => { e.preventDefault(); weg_ = true; leben++; $('bild').style.opacity = 0; });
$('bild').addEventListener('webglcontextrestored', async () => { leben++; const L = leben; for (const p of P) { if (p.halb) p.halb.weg(); p.halb = null; p.auf = 0; p.pause = 0; } weg_ = false; for (const p of P) { if (L !== leben) return; const f = await flaeche(p.e.name + '_zu'); Object.assign(p.fl, f); Object.assign(p.ganz.children[0].material, f); neu = true; wecke(); } $('bild').style.opacity = ''; neu = true; wecke(); });

/* ---------- the bag: clear film that mirrors the window, and its gold clip ---------- */
const SPIEGEL = `uniform float wb;
// what the film and the clip mirror: a cold window with a cross bar on the left, a big soft lamp on the right, grey room around
float feld(vec3 p, vec3 r, vec3 m, float w, float h, float weich){ vec3 n = normalize(vec3(0., 2.6, 0.) - m), a = normalize(cross(vec3(0., 1., 0.), n)), b = cross(n, a); float d = dot(r, -n); if (d < .02) return 0.; float l = dot(m - p, -n) / d; if (l < 0.) return 0.; vec3 q = p + r * l - m; float s = weich * l + .02; vec2 e = smoothstep(vec2(-s), vec2(s), vec2(w, h) * .5 - abs(vec2(dot(q, a), dot(q, b)))); return e.x * e.y; }
vec3 spiegel(vec3 p, vec3 r, float weich){ float f = 0.; for (int i = 0; i < 4; i++) f += feld(p, r, vec3(-8.2 + (i < 2 ? -.94 : .94), (i & 1) == 0 ? 4.6 : 8.3, i < 2 ? .43 : -2.83), 2.6, 3.2, weich);
  return vec3(.19) + .06 * r.y + f * vec3(15., 14.8, 14.2) + feld(p, r, vec3(9., 13., 6.), 11., 11., weich) * vec3(2.6, 2.65, 2.75) + feld(p, r, vec3(-26., 10., 18.8), 6.2, 8., weich) * vec3(10., 9.6, 9.1) + feld(p, r, vec3(18., 33., 11.8), 26., 26., weich) * vec3(1.); }`;
const tuete = new T.Group(), T_ = S.netze.tuete, offen = { value: 0 }, zeigt = { value: 1 }; welt.add(tuete);
{ const g = new T.BufferGeometry(); attr(g, 'position', new Uint16Array(basis, T_.a, T_.n * 4), 4); attr(g, 'b', new Uint16Array(basis, T_.b, T_.n * 4), 4); attr(g, 'na', new Int8Array(basis, T_.na, T_.n * 4), 4); attr(g, 'nb', new Int8Array(basis, T_.nb, T_.n * 4), 4); g.setIndex(new T.BufferAttribute(new Uint16Array(basis, T_.f, T_.i), 1));
  const m = side => new T.ShaderMaterial({ side, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneMinusSrcAlphaFactor, uniforms: { ...U, offen, zeigt },
    vertexShader: `attribute vec3 b, na, nb; uniform float offen; varying vec3 vWelt, vWN; void main(){ vec4 w = modelMatrix * vec4(mix(position, b, offen), 1.); vWelt = w.xyz; vWN = mat3(modelMatrix) * mix(na, nb, offen); gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: TEXT + SPIEGEL + `uniform float zeigt; void main(){ vec3 n = normalize(vWN), v = normalize(vWelt - cameraPosition); if (dot(n, v) > 0.) n = -n; float facing = 1. - abs(dot(n, v)), k = clamp(pow(facing, 4.6) * .72 + .022, 0., 1.); vec3 r = reflect(v, n); vec3 c = k * .6 * spiegel(vWelt, r, .06); float a = 1. - (1. - k) * .985; gl_FragColor = vec4(bildlook(c), a) * zeigt; }` });
  [T.BackSide, T.FrontSide].forEach((s, k) => { const o = new T.Mesh(g, m(s)); o.layers.set(1); o.renderOrder = 5 + k; tuete.add(zUp(huelle(T_, o))); }); }
// clip as bought: one stiff strip with wired edges; only its creases bend (same rule as clip() in tuete.py)
const clip = new T.Group(); tuete.add(zUp(gruppe(clip))); let clipForm;
{ const MI = .58, SC = .37, SP = .35, R = .045, hh = .25, L = [...new Set([...[...Array(33)].map((_, i) => (i / 16 - 1) * (MI / 2 + SC + SP)), ...[-MI / 2 - SC, -MI / 2, MI / 2, MI / 2 + SC].flatMap(x => [...Array(7)].map((_, i) => x + (i / 3 - 1) * R))].map(x => +x.toFixed(5)))].sort((a, b) => a - b), n = L.length, knick = x => clamp((x + R) / (2 * R)), rad = x => x * Math.PI / 180;
  const pos = new Float32Array(n * 25 * 3), f = []; for (let i = 0; i < n - 1; i++) { for (let k = 0; k < 8; k++) f.push(i * 9 + k, i * 9 + 9 + k, i * 9 + 10 + k, i * 9 + k, i * 9 + 10 + k, i * 9 + k + 1); for (const o of [n * 9, n * 17]) for (let k = 0; k < 8; k++) { const a = o + i * 8 + k, b = o + i * 8 + (k + 1) % 8; f.push(a, b, b + 8, a, b + 8, a + 8); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setIndex(f); let war = -1;
  clipForm = a => { if (Math.abs(a - war) < .002) return; war = a; const sp = st(0, .62, a), sc = st(.22, 1, a), w = (zu, auf, t) => rad(zu + (auf - zu) * t), th = L.map(l => w(87, 55, sc) * knick(l - MI / 2) + w(96, 50, sp) * knick(l - MI / 2 - SC) - w(83, 52, sc) * knick(-l - MI / 2) - w(92, 46, sp) * knick(-l - MI / 2 - SC) + .24 * clamp(l, -.29, .29)), x = [0], y = [0]; // bent by hand: a slight bow, uneven sides, ends that do not meet exactly
    for (let i = 1; i < n; i++) { const d = L[i] - L[i - 1]; x[i] = x[i - 1] + (Math.cos(th[i]) + Math.cos(th[i - 1])) / 2 * d; y[i] = y[i - 1] - (Math.sin(th[i]) + Math.sin(th[i - 1])) / 2 * d; } let m = 0; L.forEach((l, i) => { if (Math.abs(l) < Math.abs(L[m])) m = i; }); const x0 = x[m], y0 = y[m] - .21; let p = 0; const nx = i => Math.sin(th[i]), ny = i => Math.cos(th[i]);
    for (let i = 0; i < n; i++) for (let k = 0; k < 9; k++) { const q = k / 4 - 1; pos[p++] = x[i] - x0 + nx(i) * .022 * q * q; pos[p++] = y[i] - y0 + ny(i) * .022 * q * q; pos[p++] = q * hh + .06 * L[i]; }
    for (const h of [-1, 1]) for (let i = 0; i < n; i++) for (let k = 0; k < 8; k++) { const c = .022 + .021 * Math.cos(k * Math.PI / 4); pos[p++] = x[i] - x0 + nx(i) * c; pos[p++] = y[i] - y0 + ny(i) * c; pos[p++] = h * hh + .06 * L[i] + .021 * Math.sin(k * Math.PI / 4); } g.attributes.position.needsUpdate = true; g.computeVertexNormals(); };
  clipForm(0); const o = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...U }, vertexShader: `varying vec3 vWelt, vWN; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vWelt = w.xyz; vWN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: TEXT + SPIEGEL + `void main(){ vec3 n = normalize(vWN), v = normalize(vWelt - cameraPosition); if (dot(n, v) > 0.) n = -n; vec3 r = reflect(v, n), c = vec3(.70, .40, .105) * (spiegel(vWelt, r, .30) * .8 + vec3(.5, .52, .56) * smoothstep(-.2, .9, r.z) + .25); gl_FragColor = vec4(bildlook(c), 1.); }` })); o.frustumCulled = false; clip.add(o); }
// floor: nothing but shadow. Close to the ground each praline darkens it by how much light it really keeps away there (a ball above a plane), so the dark spot fades as it rises; the clear film adds only a hint, and turns with the bag
const nahe = { value: Array.from({ length: 7 }, () => new T.Vector4(0, 99, 0, 0)) }, dreht = { value: new T.Vector2(1, 0) };
const boden = new T.Mesh(new T.PlaneGeometry(60, 40).rotateX(-Math.PI / 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, zeigt, nahe, dreht }, vertexShader: `varying vec3 vWelt, vWN, vO; void main(){ vO = position; vec4 w = modelMatrix * vec4(position, 1.); vWelt = w.xyz; vWN = vec3(0., 1., 0.); gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: TEXT + `varying vec3 vO; uniform float zeigt; uniform vec4 nahe[7]; uniform vec2 dreht; void main(){ vec2 f = vec2(vO.x * dreht.x - vO.z * dreht.y, vO.x * dreht.y + vO.z * dreht.x); float d = max(length(max(abs(f) - vec2(1.2, .6), 0.)) - 1., 0.), frei = 1. - .10 * exp(-d * 1.6), weit = 1. - smoothstep(4., 11., length(vO.xz)); for (int i = 0; i < 7; i++) { vec3 k = nahe[i].xyz - vec3(vO.x, 0., vO.z); float r = nahe[i].w, h = max(k.y, r * .8); frei *= 1. - .62 * min(1., r * r * h / pow(h * h + dot(k.xz, k.xz), 1.5)); } float a = 1. - frei * (1. - weit * .07 * (1. - lichtweg(sm0, sM[0], sG[0]))) * (1. - weit * .42 * (1. - lichtweg(sm1, sM[1], .34))); gl_FragColor = vec4(vec3(.05, .10, .19) * a, a) * zeigt; }`, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor })); boden.layers.set(1); boden.renderOrder = -1; szene.add(boden);
kam.layers.enable(1);

/* ---------- movement ---------- */
const bahnen = {}, B = 66, zeile = (k, b) => b.subarray(k * B, k * B + B);
async function bahn(a) { if (bahnen[a]) return; const b = new Float32Array(await blob(a + '.bin')); const gl = o => { for (let k = 1; k <= LETZT; k++) { const p = k * B + o, q = p - B; if (b[p] * b[q] + b[p + 1] * b[q + 1] + b[p + 2] * b[q + 2] + b[p + 3] * b[q + 3] < 0) for (let j = 0; j < 4; j++) b[p + j] *= -1; } }; gl(3); for (let i = 0; i < N; i++) gl(10 + i * 8 + 4); bahnen[a] = b; }
const J = new Float32Array(B); // the moment, on a smooth curve between two recorded ones
function moment(x, b) { const k = clamp(Math.floor(x), 0, LETZT - 1), u = x - k, A = zeile(Math.max(0, k - 1), b), C = zeile(k, b), D = zeile(k + 1, b), E = zeile(Math.min(LETZT, k + 2), b); for (let j = 0; j < B; j++) J[j] = .5 * (2 * C[j] + (D[j] - A[j]) * u + (2 * A[j] - 5 * C[j] + 4 * D[j] - E[j]) * u * u + (3 * C[j] - A[j] - 3 * D[j] + E[j]) * u * u * u); for (let i = 0; i < N; i++) J[10 + i * 8] = u < .5 ? C[10 + i * 8] : D[10 + i * 8]; }
const setze = (o, j) => { o.position.set(J[j], J[j + 1], J[j + 2]); o.quaternion.set(J[j + 3], J[j + 4], J[j + 5], J[j + 6]).normalize(); };
const POSE = [
  { l: [1.16, .05, .06, .16, .25], r: [.66, .42, -.22, -.26, -.35], g: .20 }, { l: [.58, .10, .26, .30, -.45], r: [1.14, .24, -.10, -.18, .30], g: .16 },
  { l: [1.10, .30, -.16, -.20, .20], r: [.74, -.04, .28, .26, -.40], g: .22 }, { l: [.70, .46, -.12, -.30, -.20], r: [1.18, .02, .10, .14, .15], g: .18 },
  { l: [1.20, -.04, .14, .06, .30], r: [.54, .30, .20, .30, -.50], g: .20 }, { l: [.72, .02, .10, .34, -.30], r: [1.08, .24, -.12, -.24, .30], g: .16 },
  { l: [1.12, .22, .08, -.18, .25], r: [.62, .06, -.24, .28, -.35], g: .24 }];
let art = '', VW, VH, t = 0, ziel = 0, maus = [0, 0], blick = [0, 0], zug = [0, 0], tempo = [0, 0], zieht = null, heim = false, guete = 1, Q = 1, W, HH;
const v1 = V(0, 0, 0), v2 = V(0, 0, 0), O = V(0, 0, 0), e1 = new T.Euler(), q2 = new T.Quaternion(), qf = new T.Quaternion(), qr = new T.Quaternion(), qw = new T.Quaternion(), QZ = new T.Quaternion().setFromAxisAngle(V(1, 0, 0), -Math.PI / 2), AX = V(1, 0, 0), AY = V(0, 1, 0), AZ = V(0, 0, 1);
const LINKS = Z.get('l')?.split(',').map(Number) ?? [-8.3, 3, 9.7]; const weich = x => x * x * x * (x * (6 * x - 15) + 10), gerade = (a, b, x) => clamp((x - a) / (b - a)), flug = x => 1 - (1 - x * x * (3 - 2 * x)) ** 1.8;
function haelften(p, o) { const po = POSE[p.i], G = p.rund ? 1 : .95, tief = p.rund ? .97 : p.i === 5 ? 1.3 : .95, dr = weich(o), dreh = .10 * dr + .90 * weich(gerade(.03, 1, o)), gap = (.05 * st(0, .5, o) + po.g * dr) * G, eng = art === 'quer' ? 1 : .84;
  for (const [g, sg, [a0, k, n, h, v]] of [[p.halb.H, -1, po.l], [p.halb.HV, 1, po.r]]) { const a = a0 * dreh, aus = Math.sin(a) * tief * lerp(1, G, dr) + gap / 2 + (.06 + .5 * Math.max(0, .85 - a0)) * dr;
    g.position.set(tief * (1 - Math.cos(a)) * .8 - v * dr, h * dr * (art === 'quer' ? 1 : 1.3), sg * aus * lerp(1, eng, dr)); g.quaternion.setFromAxisAngle(AX, sg * k * dr).multiply(q2.setFromAxisAngle(AZ, n * dr)).multiply(q2.setFromAxisAngle(AY, sg * a)); } }
// splinters: few and small, they leave the crack itself and spread evenly, away from the ingredients and the words
const teile = {}; function verteile(i) { const r = zufall(41 + i * 13), quer = art === 'quer', w = S[art].ruhe[i], d = w.d, [, hy, hz] = FORM[i], belegt = w.zu.map(([, z]) => { const q = d / (d + z[1]); return [z[0] * q, z[2] * q, .75]; }), L = [];
  for (let k = 0; k < NS; k++) { const u = .72 + .26 * ((k * .618) % 1); let b = null, bw = -9; for (let n = 0; n < 220; n++) { const x = (r() * 2 - 1) * (quer ? 2.6 : 1.9) * u, y = (r() * 2 - 1) * (quer ? 2.6 : 2.5) * u; if ((x / (quer ? 1.9 : 1.7)) ** 2 + (y / (quer ? 1.15 : 1.35)) ** 2 < 1 || quer && -x * w.s > 2.5 && Math.abs(y) < 1.5) continue;
      const m = Math.min(...belegt.map(([a, c, e]) => Math.hypot(a - x, c - y) - e), 9); if (m > bw) { bw = m; b = [x, y]; } } belegt.push([...b, 0]);
    const z = k % 3 === 1 ? .8 + r() * 1.2 : -r() * 1.6, q = 1 - z / d, wi = clamp(b[1] / 2.4, -1, 1) * 1.45, ab = V(-Math.cos(wi) * hz, Math.sin(wi) * hy, -S.sorten[i].ab); L.push({ ab, z: V(b[0] * q, b[1] * q, z), k: [.105, .055, .08, .045][k % 4] * (.9 + r() * .3), dreh: [r() * 6, r() * 6, r() * 6], v: [(r() - .5) * 4, (r() - .5) * 4, (r() - .5) * 3], spaet: (1 - Math.sin(wi)) * .05 }); } return L; }
function stelle(dt) {
  moment(clamp(t * JE, 0, LETZT), bahnen[art]); setze(kam, 0); const quer = art === 'quer', R = S[art].ruhe;
  // the point looked at lies in the plane of the pralines; the lamps travel with it. Near the bag the window takes over from the small lamp.
  const wb = t < 5 ? 1 - st(1.45, 2, t) : st(F, F + .45, t); v1.set(0, 0, -1).applyQuaternion(kam.quaternion); const weit = kam.position.z / -v1.z; v2.copy(kam.position).addScaledVector(v1, weit); const kk = Math.max(1, weit / 10.8); rig.position.copy(v2); rig.scale.setScalar(kk); U.sK.value = kk; U.hell.value = 2 ** (.30 * wb);
  LAMPEN[0].width = LAMPEN[0].height = 11 * kk; LAMPEN[1].position.set(lerp(LINKS[0], -11, wb), lerp(LINKS[1], 6, wb), lerp(LINKS[2], 3.4, wb)); LAMPEN[1].lookAt(rig.position); LAMPEN[1].width = lerp(2.6, 4, wb) * kk; LAMPEN[1].height = lerp(3.4, 5, wb) * kk; LAMPEN[1].intensity = LAMPEN[1].staerke * lerp(1, .75, wb);
  // turning: dragging moves everything, the pointer alone turns the praline more than its surroundings
  qr.setFromEuler(e1.set(blick[1] * .20 + zug[1], blick[0] * .42 + zug[0], 0, 'XYZ')); qf.setFromEuler(e1.set(blick[1] * .10 + zug[1], blick[0] * .13 + zug[0], 0, 'XYZ'));
  const alle = t < 5 ? 1 - st(1.5, 1.85, t) : st(F + .05, F + .35, t), hoch = t < 5 ? st(.35, 1, t) : 1 - st(F + .6, F + 1.2, t), kipp = clamp(blick[1] * .05 + zug[1], lerp(-.12, -.6, hoch), lerp(.35, .6, hoch)) * alle, my = lerp(2.6, quer ? 12.7 : 16.2, hoch); qw.setFromEuler(e1.set(kipp, (blick[0] * .28 + zug[0]) * alle, 0, 'XYZ')); O.set(0, my, 0); welt.quaternion.copy(qw); welt.position.copy(O).sub(v1.copy(O).applyQuaternion(qw));
  boden.quaternion.setFromAxisAngle(AX, kipp); boden.position.copy(O).sub(v1.copy(O).applyQuaternion(boden.quaternion)); boden.position.y -= .02;
  const an = t < 2.02 || t > 8.95; tuete.visible = boden.visible = an; if (an) { zeigt.value = t < 5 ? 1 - st(1.75, 2, t) : st(F + .06, F + .3, t);
    // the clip's open side faces the back: it unfolds behind the neck, slips off towards the viewer and only then turns, sails down in a bow while tumbling, bounces and rocks to rest; the bag opens once it is clear. At the end the same way back, with hardly a bounce. (clipnah.py checks these numbers against the film)
    const u = t < 5 ? t : (F + 1.72 - t) * 1.35 + .10, m = clamp((u - .27) / .39), LA = .70, x = Math.min(1, m * m / (m + .07) / (LA * LA / (LA + .07))), y = clamp((m - LA) / (1 - LA)), huepf = t < 5 ? 1 : .3, bo = (a, b) => { const q = clamp((y - a) / (b - a)); return 4 * q * (1 - q); };
    const [zx, zy, K, ex] = quer ? [5.3, .6, 2.25, 1.4] : [3.45, -2.2, 1.55, 1.25], aus = 1 - (1 - y) ** 2, e = x ** ex, v = clamp((x - .16) / .84); offen.value = .13 * st(.30, .43, u) + .87 * st(.40, .63, u); clipForm(st(.12, .29, u) + .10 * Math.sin(m * 26) * (1 - m) ** 2 * st(.15, .3, x));
    const vor = K * (1 - (1 - x) ** 3) * (1 - x), SITZ = -2.72, SCHIEF = .10; clip.position.set(zx * (e + .09 * aus) - Math.sin(SITZ) * vor, zy * e + Math.cos(SITZ) * vor, .24 + 5.38 * (1 - x * x) + 4.4 * x * (1 - x) * st(.05, .4, x) + huepf * (.62 * bo(0, .58) + .13 * bo(.58, .86)));
    clip.quaternion.setFromAxisAngle(AZ, SITZ + 1.3 * st(.1, 1, x) + .25 * aus).multiply(q2.setFromAxisAngle(AY, -SCHIEF * (1 - x) + .75 * Math.sin(Math.PI * v) + huepf * .30 * Math.sin(y * 10) * (1 - y) ** 1.5)).multiply(q2.setFromAxisAngle(AX, .04 * (1 - x) - Math.PI * 2.5 * (.35 * v + .65 * v * v) - huepf * .35 * Math.sin(y * 8) * (1 - y) ** 1.5)); }
  let offenDa = false; const tan = Math.tan(kam.fov * Math.PI / 360);
  for (const p of P) { const j = 10 + p.i * 8, z = t - start(p.i), w = R[p.i]; p.root.visible = J[j] > .5; if (p.halb) p.halb.feld.visible = false; if (!p.root.visible) continue; setze(p.root, j + 1);
    const foc = st(-.35, -.05, z) * (1 - st(1.02, 1.3, z)); if (foc > 0) { O.set(...w.ort); q2.identity().slerp(qr, foc); p.root.position.sub(O).applyQuaternion(q2).add(O); p.root.quaternion.premultiply(q2); }
    v1.copy(p.root.position).applyQuaternion(welt.quaternion).add(welt.position).sub(kam.position).applyQuaternion(q2.copy(kam.quaternion).invert()); const h = -v1.z * tan; p.root.visible = v1.z < -.5 && Math.abs(v1.y) < h + 3.4 && Math.abs(v1.x) < h * kam.aspect + 3.4; if (!p.root.visible) continue;
    const da = p.halb && z > -.12 && z < 1.12; if (p.halb && z > .1 && z < 1.05) p.auf = Math.min(1, p.auf + (dt || 1) * 1.6); else if (p.halb) p.auf = 1; // pictures that arrive late: the praline opens as soon as they are there
    if (p.ganz) p.ganz.visible = !da; if (p.halb) p.halb.H.visible = p.halb.HV.visible = da; if (!da) continue; if (p.auf < 1) neu = true;
    const o = Math.min(gerade(.17, .58, z), 1 - gerade(.65, .97, z)) * p.auf, nach = Math.max(0, z - .3), U_ = p.riss; U_.spalt.value = Math.min(st(.08, .25, z), 1 - st(.93, 1.06, z)) * p.auf; U_.weg.value = st(.02, .5, o); p.halb.haut.forEach(h => h.visible = o < .5); haelften(p, o); if (o <= .0001) continue;
    offenDa = true; O.set(...w.ort); const L = (teile[art] ??= [])[p.i] ??= verteile(p.i); streu.position.copy(O); streu.quaternion.copy(qf);
    splitter.forEach((g, i) => { const a = L[i], x2 = clamp((o - .02 - a.spaet) / .86), f = flug(x2), u = 1 - f; g.visible = x2 > 0; v1.copy(a.ab).applyQuaternion(p.root.quaternion); g.position.set(0, 0, 0).addScaledVector(v1, .9 * u * u + 1.5 * 2 * u * f).addScaledVector(a.z, .1 * u * f).addScaledVector(a.z, f * f * (1 + .04 * nach)); g.scale.setScalar(Math.max(1e-4, a.k * st(0, .16, x2))); g.rotation.set(...a.dreh.map((c, k) => c + a.v[k] * (f * 1.6 + nach) + (k < 2 ? blick[1 - k] * .5 : 0))); });
    const fe = p.halb.feld; fe.visible = true; fe.position.copy(O); fe.quaternion.copy(qf).multiply(QZ); const M = p.halb.zu.length;
    p.halb.zu.forEach((g, i) => { const [, a, k, r] = w.zu[i], x2 = clamp((o - .07 - i * .13 / M) / .76), f = flug(x2), q = nach * (i % 2 ? 1 : -1); g.visible = x2 > .001; g.position.set(a[0] * .3, 1.5, a[2] * .3 * FORM[p.i][1]).lerp(v1.set(...a).multiplyScalar(1 + .05 * nach), f); g.scale.setScalar(Math.max(1e-4, k * st(0, .4, x2))); g.rotation.set(r[0] + 1.5 * (1 - f) + .35 * q + blick[1] * .25, r[1] - .6 * (1 - f) - .08 * q, r[2] + 1.2 * (1 - f) + .28 * q + blick[0] * .3); }); }
  streu.visible = offenDa;
  if (an) { const yaw = (blick[0] * .28 + zug[0]) * alle; dreht.value.set(Math.cos(yaw), Math.sin(yaw)); q2.copy(boden.quaternion).invert(); P.forEach((p, i) => { const n = nahe.value[i]; if (J[10 + p.i * 8] > .5) { v1.copy(p.root.position).applyQuaternion(welt.quaternion).add(welt.position).sub(boden.position).applyQuaternion(q2); n.set(v1.x, v1.y, v1.z, 1.1); } else n.set(0, 99, 0, 0); }); }
}
function zeichneSchatten() { szene.overrideMaterial = tiefe; schatten.forEach((s, i) => { const p = LAMPEN[i].position, k = U.sK.value; Object.assign(s.k, { left: -WEIT * k, right: WEIT * k, top: WEIT * k, bottom: -WEIT * k, near: k, far: 40 * k }); s.k.updateProjectionMatrix(); s.k.position.copy(p).normalize().multiplyScalar(20 * k).add(rig.position); s.k.lookAt(rig.position); s.k.updateMatrixWorld(); ren.setRenderTarget(s.z); ren.clear(); ren.render(szene, s.k); s.m.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(s.k.projectionMatrix).multiply(s.k.matrixWorldInverse); }); ren.setRenderTarget(null); szene.overrideMaterial = null; }

/* ---------- page: colour flood, words, picture ---------- */
const worte = [...document.querySelectorAll('.wort')]; let gAlt = -1;
// background: two soft gradients with a clean round edge between them, worked out for every pixel of the picture. The slight noise keeps the gradients from showing steps.
const farbe = c => { const n = parseInt(c.slice(1), 16); return new T.Vector3(n >> 16, n >> 8 & 255, n & 255).divideScalar(255); }, TON = FARBEN.map(p => p.map(farbe)), GU = { alt: { value: TON[0] }, jung: { value: TON[0] }, mass: { value: new T.Vector4(1, 1, 1, 1) }, kreis: { value: new T.Vector3() } };
const flaeche_ = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: GU, vertexShader: 'void main(){ gl_Position = vec4(position.xy, 1., 1.); }',
  fragmentShader: `uniform vec3 alt[2], jung[2], kreis; uniform vec4 mass; void main(){ vec2 p = vec2(gl_FragCoord.x, mass.y - gl_FragCoord.y); float u = min(1., distance(p, vec2(mass.x * .5, mass.z)) / mass.w), e = kreis.z > 0. ? clamp(kreis.z - distance(p, kreis.xy) + .5, 0., 1.) : 0.; vec3 c = mix(mix(alt[0], alt[1], u), mix(jung[0], jung[1], u), e); gl_FragColor = vec4(c + (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255., 1.); }` })); flaeche_.frustumCulled = false; flaeche_.renderOrder = -10; flaeche_.layers.set(1); szene.add(flaeche_);
function zeichne(dt = 0) {
  if (!bahnen[art] || weg_) return; const x = clamp(t * JE, 0, LETZT), spur = S[art].spur; let n = 0; for (let i = 0; i < N; i++) if (t > start(i) - .06) n = i + 1; if (t > F - .02) n = 8; const f = n ? clamp((t - (n > 7 ? F - .02 : start(n - 1) - .06)) / .32) : 1;
  GU.alt.value = TON[f < 1 ? n - 1 : n]; GU.jung.value = TON[n]; if (f < 1) { const r = Math.floor(x), m = spur.mitte[r] ?? spur.mitte[r + 1] ?? spur.mitte[r - 1] ?? [.5, .5], m2 = spur.mitte[r + 1] ?? m, a = x - r, G_ = $('bild'); GU.kreis.value.set(((VW - W) / 2 + lerp(m[0], m2[0], a) * W) * Q, ((VH - HH) / 2 + lerp(m[1], m2[1], a) * HH) * Q, Math.hypot(G_.width, G_.height) * 1.2 * f * f * (3 - 2 * f)); } else GU.kreis.value.z = 0;
  if (n !== gAlt) { gAlt = n; $('grund').style.background = `radial-gradient(circle farthest-corner, ${FARBEN[n]})`; } // seen only while loading or while the graphics are away
  stelle(dt); szene.updateMatrixWorld(); zeichneSchatten(); ren.render(szene, kam); pflege();
  document.body.classList.toggle('mitten', t > T0 - .3 && t < F + .15); const wo_ = clamp(Math.floor(t - T0 + .06), 0, N - 1); punkte.forEach((b, i) => b.toggleAttribute('aria-current', i === wo_));
  const k = Math.floor(x), u = x - k; worte.forEach((e, i) => { const s = spur.worte[i], p = k - s.ab, M = s.m[p], N = s.m[p + 1] ?? M, o = M ? lerp(s.o[p], s.o[p + 1] ?? (k < LETZT ? 0 : s.o[p]), u) : 0; if (o > .01) { e.style.transform = `matrix3d(${M.map((v, j) => lerp(v, N[j], u).toFixed(6))})`; e.style.opacity = o; e.style.visibility = 'visible'; } else e.style.visibility = 'hidden'; });
}
let gebaut = '';
async function baue() {
  const mass_ = [$('buehne').clientWidth, $('mass').offsetHeight, $('buehne').clientHeight, devicePixelRatio, guete].join(); if (mass_ === gebaut) return; gebaut = mass_; // a phone's address bar reports a new size although nothing changed
  VW = $('buehne').clientWidth; VH = $('mass').offsetHeight; const ganz = $('buehne').clientHeight; art = VW / VH < .9 ? 'hoch' : 'quer'; const a = art === 'hoch' ? .5 : 16 / 9; W = art === 'hoch' ? Math.min(VH * a, VW * 1.09) : Math.min(Math.max(VW, VH * a), Math.min(VW, VH * a) * (VW / VH > a ? 1.12 : 1.05)); HH = W / a;
  const viel = KL ? 1.5e6 : 5e6; Q = Math.min(devicePixelRatio || 1, KL ? 1.75 : 2); if (VW * ganz * Q * Q > viel) Q = Math.sqrt(viel / VW / ganz); Q *= guete;
  ren.setPixelRatio(1); ren.setSize(Math.round(VW * Q), Math.round(ganz * Q), false); GU.mass.value.set($('bild').width, $('bild').height, VH * Q / 2, Math.hypot($('bild').width, $('bild').height) * .62); kam.fov = 2 * Math.atan(Math.tan(Math.PI / 12) * VH / HH) * 180 / Math.PI; kam.aspect = VW / VH; if (ganz !== VH) kam.setViewOffset(VW, VH, 0, 0, VW, ganz); else kam.clearViewOffset(); kam.updateProjectionMatrix(); // behind a phone's address bar the picture simply goes on
  const b = $('worte').style, k = HH / 900; b.width = (art === 'hoch' ? 450 : 1600) + 'px'; b.height = '900px'; b.transform = `translate(${(VW - W) / 2}px,${(VH - HH) / 2}px) scale(${k})`; b.perspective = S[art].spur.persp + 'px'; $('worte').className = art; worte.forEach((e, i) => e.style.width = S[art].spur.breite[i] + 'px'); await bahn(art); neu = true; wecke();
}

/* ---------- running ---------- */
const strecke = () => $('film').offsetHeight - $('buehne').offsetHeight, geh = x => scrollTo(0, clamp(x / ENDE) * strecke()), ruhig = matchMedia('(prefers-reduced-motion:reduce)');
// Slow phone: a little less resolution. If that does not help (a phone in battery saver only ever draws 30 pictures a second), it goes back and stays.
let abschnitt = -2, wunsch = 0, probeLauf = 0, vorher = 0, fertig = Z.has('fest'); function tempoCheck(m) { if (fertig || wunsch || reihe) return; if (probeLauf) { if (--probeLauf) return; if (m > vorher * .9) { wunsch = Math.min(1, guete / .82); fertig = true; return; } } if (m > 24 && guete > .6) { vorher = m; wunsch = guete * .82; } }
let laeuft = false, uhr = 0, neu = false, spielt = false; const zeiten = [];
function wecke() { if (!laeuft) { laeuft = true; uhr = 0; requestAnimationFrame(takt); } }
function takt(ms) { const roh = uhr ? ms - uhr : 0, dt = Math.min(.05, roh / 1000 || 1 / 60); uhr = ms;
  if (spielt) { t = ziel = Math.min(ENDE, t + dt * .3); geh(t); if (t >= ENDE) stopp(); } else { const d = ziel - t; t = Math.abs(d) < .0004 || ruhig.matches ? ziel : t + d * (1 - Math.exp(-dt * 9)); }
  if (spielt || Math.abs(ziel - t) > .004) heim = true; let b = 0; if (!zieht) { // after letting go it runs on a little and stays; scrolling on brings it back to the front
    for (let i = 0; i < 2; i++) { zug[i] += tempo[i] * dt; tempo[i] *= Math.exp(-dt * 3.2); if (Math.abs(tempo[i]) < .01) tempo[i] = 0; }
    if (heim) { zug[0] = ((zug[0] + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; zug = zug.map(x => Math.abs(x) < .0005 ? 0 : x * Math.exp(-dt * 3.5)); tempo = [0, 0]; if (!zug[0] && !zug[1]) heim = false; }
    zug[1] = clamp(zug[1], -1.2, 1.2); b = !!(tempo[0] || tempo[1] || heim); }
  for (let i = 0; i < 2; i++) { const d = maus[i] - blick[i]; blick[i] = Math.abs(d) < .002 ? maus[i] : blick[i] + d * (1 - Math.exp(-dt * 5)); b ||= blick[i] !== maus[i]; }
  if (roh > 0) { zeiten.push(roh); if (zeiten.length > 45) { const m = [...zeiten].sort((a, b) => a - b)[22]; $('stand').textContent = Math.round(1000 / m) + ' fps'; zeiten.length = 0; tempoCheck(m); } }
  const ab = Math.floor(t - T0 - .02); if (ab !== abschnitt && (abschnitt = ab, wunsch)) { guete = wunsch; wunsch = 0; probeLauf = 2; baue(); } // only while the colour floods the picture, where nobody sees it
  neu = false; zeichne(dt); if (spielt || t !== ziel || b || neu) requestAnimationFrame(takt); else { laeuft = false; zeiten.length = 0; } }
const de = () => document.documentElement.lang === 'de', schilder = () => { $('spiel').textContent = spielt ? (de() ? 'Anhalten' : 'Pause') : de() ? 'Abspielen' : 'Play'; $('sprache').textContent = de() ? 'English' : 'Deutsch'; $('sprache').lang = de() ? 'en' : 'de'; };
function stopp() { if (spielt) { spielt = false; ziel = t; schilder(); wecke(); } }
$('spiel').onclick = () => { if (spielt) return stopp(); if (t > ENDE - .05) { t = ziel = 0; geh(0); } spielt = true; schilder(); wecke(); };
$('sprache').onclick = () => { document.documentElement.lang = de() ? 'en' : 'de'; schilder(); };
addEventListener('scroll', () => { if (!spielt) { ziel = clamp(scrollY / strecke()) * ENDE; wecke(); } }, { passive: true }); addEventListener('resize', baue);
addEventListener('wheel', stopp, { passive: true }); addEventListener('touchstart', e => { if (!e.target.closest('#leiste')) stopp(); }, { passive: true });
const buehne = $('buehne'); let letzte = 0;
buehne.addEventListener('pointerdown', e => { if (e.button || e.pointerType !== 'mouse') return; zieht = [e.clientX, e.clientY]; tempo = [0, 0]; heim = false; letzte = e.timeStamp; buehne.setPointerCapture(e.pointerId); buehne.classList.add('zieht'); });
buehne.addEventListener('pointermove', e => { if (!zieht) return; const k = 5.2 / Math.min(VW, VH * 1.4), dx = (e.clientX - zieht[0]) * k, dy = (e.clientY - zieht[1]) * k, d = Math.max(.004, (e.timeStamp - letzte) / 1000); zieht = [e.clientX, e.clientY]; letzte = e.timeStamp; zug[0] += dx; zug[1] = clamp(zug[1] + dy, -1.2, 1.2); tempo = [lerp(tempo[0], dx / d, .4), lerp(tempo[1], dy / d, .4)].map(x => clamp(x, -9, 9)); neu = true; wecke(); });
for (const n of ['pointerup', 'pointercancel']) buehne.addEventListener(n, e => { if (!zieht) return; zieht = null; if (ruhig.matches || e.timeStamp - letzte > 90) tempo = [0, 0]; buehne.classList.remove('zieht'); neu = true; wecke(); });
addEventListener('keydown', e => { if (/^(ArrowUp|ArrowDown|Page|Home|End)/.test(e.key)) stopp(); const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { heim = false; tempo[0] = d * 1.6; wecke(); } });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !zieht && !ruhig.matches) { maus = [clamp(e.clientX / VW * 2 - 1, -1, 1), clamp(e.clientY / VH * 2 - 1, -1, 1)]; wecke(); } }); document.documentElement.addEventListener('pointerleave', () => { maus = [0, 0]; wecke(); });
{ let u; const zeig = () => { document.body.classList.remove('still'); clearTimeout(u); u = setTimeout(() => document.body.classList.add('still'), 3500); }; for (const n of ['click', 'keydown', 'touchend']) addEventListener(n, zeig, { passive: true }); addEventListener('pointermove', e => e.pointerType === 'mouse' && zeig()); zeig(); }
$('leiste').addEventListener('click', e => { if (e.detail) document.activeElement.blur(); });
// dots on the right: where we are, and a way to jump there
const punkte = [...document.querySelectorAll('#punkte button')]; let nameUhr = 0; const nameAn = b => { clearTimeout(nameUhr); punkte.forEach(p => p.classList.toggle('name', p === b)); };
punkte.forEach((b, i) => { b.onclick = () => { if (spielt) stopp(); geh(start(i) + .6); nameAn(b); nameUhr = setTimeout(nameAn, 1600); }; // the name shows briefly after a tap; with a mouse also while it rests on the dot
  b.onpointerenter = e => { if (e.pointerType === 'mouse') nameAn(b); }; b.onpointerleave = e => { if (e.pointerType === 'mouse') nameAn(); }; });
schilder(); t = ziel = clamp(scrollY / strecke()) * ENDE; await baue(); for (const p of P) if (p.n) await grundform(p); document.body.classList.add('da'); neu = true; wecke();
// afterwards the rest is fetched quietly, in the order of the film, so that it is there before it is needed
(async () => { for (const p of P) if (p.e.da) await blob(p.e.name + '.bin').catch(() => {}); })();
self.probe = { schwach: m => tempoCheck(m), scharf: () => fertig = false, guete: () => [guete, wunsch, fertig, Q],  geh: x => { t = ziel = x; geh(x); zeichne(); }, bereit: async x => { t = ziel = x; geh(x); zeichne(); for (let k = 0; k < 400; k++) { const i = clamp(Math.floor(x - T0 + .1), 0, 6); if (!P[i].e.da || P[i].halb && !P[i].laedt) break; await new Promise(r => setTimeout(r, 50)); } P.forEach(p => p.auf = 1); t = ziel = x; zeichne(); }, ren, blick: (a, b) => { maus = [a, b]; blick = [a, b]; zeichne(); }, zug: (a, b) => { zug = [a, b]; tempo = [0, 0]; zeichne(); }, wo: () => [...zug], farbe: () => { zeichne(); const q = ren.getContext(), b = new Uint8Array(4); q.readPixels(3, $('bild').height >> 1, 1, 1, q.RGBA, q.UNSIGNED_BYTE, b); return [...b]; }, stand: () => ({ t, art, KL, geladen: P.map(p => +!!p.halb).join(''), ...ren.info.render, ...ren.info.memory, prog: ren.info.programs.length }) };
