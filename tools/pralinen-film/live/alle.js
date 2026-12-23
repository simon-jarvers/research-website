// All seven varieties and the bag in live 3D. Blender's models with baked textures, its two lamps and its colour look; the path of
// camera and pralines is the approved film's, everything that opens, flies or turns is worked out here for any moment.
import * as T from 'three';
import { RectAreaLightTexturesLib } from 'three/addons/lights/RectAreaLightTexturesLib.js';
const $ = i => document.getElementById(i),
  clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  lerp = (a, b, u) => a + (b - a) * u,
  st = (a, b, x) => {
    x = clamp((x - a) / (b - a));
    return x * x * (3 - 2 * x);
  },
  V = (x, y, z) => new T.Vector3(x, y, z);
self.laden.stand(0.15); // the program has arrived
const Z = new URLSearchParams(location.search),
  JE = 40,
  LETZT = 426,
  ENDE = 10.65,
  T0 = 1.9,
  F = 8.9,
  N = 7,
  start = i => T0 + i;
// the page shows how far the start is and lets people choose the photos instead (self.laden, see index.html)
const { signal } = self.laden.abbruch,
  weiter = x => self.laden.stand(x);
const hole = async (u, art, stand) => {
  for (let v = 0; ; v++)
    try {
      const r = await fetch(new URL(u, import.meta.url), { signal });
      if (!r.ok) throw Error(u + ' ' + r.status);
      if (!stand || !r.body) return await r[art]();
      const teile = [],
        leser = r.body.getReader();
      for (let n = 0; ;) {
        const { done, value } = await leser.read();
        if (done) return await new Blob(teile)[art]();
        teile.push(value);
        stand((n += value.length));
      }
    } catch (e) {
      if (v > 3 || signal.aborted) throw e;
      await new Promise(f => setTimeout(f, 500 * 2 ** v));
    }
};
// phones and tablets get pictures a quarter the size, fewer shadow samples and a calmer resolution: far less memory and heat, hardly visible on a small screen
const KL = Z.has('klein') || (!Z.has('gross') && matchMedia('(hover: none) and (pointer: coarse)').matches),
  ORDNER = KL ? 'k/' : 'm/';
const [S, basis] = await Promise.all([
    hole(KL ? 'szene_k.json' : 'szene.json', 'json'),
    hole(ORDNER + 'basis.bin', 'arrayBuffer', n => weiter(0.15 + (0.65 * n) / (KL ? 3.41e6 : 4.02e6))),
  ]),
  lut = new Uint8Array(basis, S.netze.lut, 33 ** 3 * 4);

const ren = new T.WebGLRenderer({ canvas: $('bild'), antialias: true, alpha: false, powerPreference: 'high-performance' });
ren.setClearColor(0, 0);
ren.toneMapping = T.NoToneMapping;
RectAreaLightTexturesLib.init();
for (const k of ['LTC_FLOAT_1', 'LTC_FLOAT_2', 'LTC_HALF_1', 'LTC_HALF_2']) T.UniformsLib[k] = RectAreaLightTexturesLib[k];
const szene = new T.Scene(),
  kam = new T.PerspectiveCamera(30, 1, 0.5, 160);

/* ---------- light: Blender's two area lamps and its grey surroundings ---------- */
const rig = new T.Group();
szene.add(rig);
const RAUM = 'vec3(.252, .250, .2475)'; // the grey room is the same from all sides, so it is a number and needs no picture
const LAMPEN = [
  [V(9, 12, 5), 11, 11, 1500 * 1.35, [0.97, 0.985, 1]],
  [V(-10, 2.2, 8), 2.6, 3.4, 1150 * 1.35, [1, 0.965, 0.91]],
].map(([p, w, h, P, c]) => {
  const l = new T.RectAreaLight(new T.Color(...c), P / (Math.PI * w * h), w, h);
  l.position.copy(p);
  l.lookAt(0, 0, 0);
  rig.add(l);
  l.staerke = l.intensity;
  return l;
});
// soft shadows: one depth picture per lamp, blurred more the further away the thing is that throws it
const G = KL ? 384 : 512,
  WEIT = 5.2,
  schatten = LAMPEN.map((l, i) => {
    const z = new T.WebGLRenderTarget(G, G, { depthTexture: new T.DepthTexture(G, G, T.UnsignedIntType), colorWrite: false }),
      k = new T.OrthographicCamera(-WEIT, WEIT, WEIT, -WEIT, 1, 40);
    z.depthTexture.minFilter = z.depthTexture.magFilter = T.NearestFilter;
    k.up.set(0, 1, 0);
    return { z, k, m: new T.Matrix4(), gr: [(0.5 * 11) / 15.8, (0.5 * 3) / 13][i] };
  });
const tiefe = new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide });
const t3 = new T.Data3DTexture(lut, 33, 33, 33);
t3.format = T.RGBAFormat;
t3.minFilter = t3.magFilter = T.LinearFilter;
t3.wrapS = t3.wrapT = t3.wrapR = T.ClampToEdgeWrapping;
t3.unpackAlignment = 1;
t3.needsUpdate = true;
const U = {
  tabelle: { value: t3 },
  sm0: { value: schatten[0].z.depthTexture },
  sm1: { value: schatten[1].z.depthTexture },
  sM: { value: schatten.map(s => s.m) },
  sG: { value: schatten.map(s => s.gr) },
  sK: { value: 1 },
  hell: { value: 1 },
  bei: { value: 0 },
}; // bei: 1 while the bag is in view: darker room, stronger lamp reflections, as in the film
const RUHE = KL ? '.0014' : '.0009'; // how far something has to stand off a surface to shade it: keeps rough fillings from speckling themselves
const TEXT = `
uniform highp sampler3D tabelle; uniform highp sampler2D sm0, sm1; uniform mat4 sM[2]; uniform float sG[2], sK, hell, bei; varying vec3 vWelt; varying vec3 vWN;
vec2 kreis(int i, float d, float n){ float r = sqrt((float(i) + .5) / n), a = float(i) * 2.399963 + d; return r * vec2(cos(a), sin(a)); }
float lichtweg(highp sampler2D s, mat4 M, float gr){ vec3 p = (M * vec4(vWelt + normalize(vWN) * ${KL ? '.075' : '.05'}, 1.)).xyz; if (any(greaterThan(abs(p - .5), vec3(.499)))) return 1.;
  float d = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) * 6.2831, lang = 39. * sK, breit = ${(2 * WEIT).toFixed(2)} * sK, z = 0., n = 0.;
  for (int i = 0; i < ${KL ? 5 : 8}; i++) { float q = texture(s, p.xy + kreis(i, d, ${KL ? '5.' : '8.'}) * gr * 1.1 / breit).r; if (q < p.z - ${RUHE}) { z += q; n++; } }
  if (n < .5) return 1.; float r = clamp((p.z - z / n) * lang * gr, .03, 1.1) / breit, l = 0.;
  for (int i = 0; i < ${KL ? 10 : 18}; i++) { vec2 k = kreis(i, d, ${KL ? '10.' : '18.'}) * r; l += step(p.z - ${RUHE} - length(k) * breit / lang * .35, texture(s, p.xy + k).r); } return l / ${KL ? '10.' : '18.'}; }
vec3 bildlook(vec3 c){ vec3 x = (log2(max(c * hell, vec3(1e-6))) + 11.) / 18.; return texture(tabelle, (clamp(x, 0., 1.) * 32. + .5) / 33.).rgb; }
`;
const rechteck = T.ShaderChunk.lights_fragment_begin.replace(
  /RE_Direct_RectArea\( rectAreaLight,/,
  'rectAreaLight.color *= UNROLLED_LOOP_INDEX == 0 ? licht0 : licht1;\n\t\tRE_Direct_RectArea( rectAreaLight,',
);
if (!rechteck.includes('licht0')) throw Error('light code changed');
// The smooth skin of the whole praline lies over both halves, cut along the line of the break. "spalt" lets the crack run across it, "weg" then draws the skin back.
const RISS = `uniform sampler2D bruch; uniform float rw, spalt, weg, seite; uniform vec4 lauf4; varying vec3 vOrt;
void haut(){ float y = vOrt.y - texture2D(bruch, vec2(vOrt.x, vOrt.z) / rw * .5 + .5).r, lauf = spalt * lauf4.w - (lauf4.z - dot(vOrt.xz, lauf4.xy)), e = .016 * smoothstep(0., .7, lauf) + weg * 2.; if (y * seite < (e > 0. ? e : -.004)) discard; }`;
// golden sugar: clear amber facets. What lies behind a facet is made up: the view ray bends into the crystal, meets the far faces and brings back more or less light, deeper amber where its way is long
const GOLD = `#include <emissivemap_fragment>
{ vec3 e = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); e *= sign(dot(e, vViewPosition)); vec3 V_ = normalize(vViewPosition); normal = normalize(mix(e, normal, .30)); clearcoatNormal = normal;
  vec3 R_ = inverseTransformDirection(refract(-V_, normal, .65), viewMatrix); float in_ = 0.; vec3 a_ = normalize(R_ + .75 * inverseTransformDirection(normalize(vNormal), viewMatrix)); for (int i = 0; i < 3; i++) { vec3 n_ = normalize(vec3(sin(float(i) * 2.1 + 1.), cos(float(i) * 1.7), sin(float(i) * 3.3 + .4))); a_ = a_ - 2. * max(dot(a_, n_), 0.) * n_; in_ += smoothstep(.05, .30, a_.y + .35 * a_.z) * (.52 - .12 * float(i)); }
  float rand = pow(1. - max(dot(normal, V_), 0.), 2.), hin = clamp(in_ * (1. - .55 * rand), 0., 1.); totalEmissiveRadiance += mix(mix(vec3(.050, .008, .0), vec3(.36, .092, .0), smoothstep(0., .5, hin)), vec3(1.05, .46, .012), smoothstep(.45, 1., hin)); diffuseColor.rgb *= vec3(.22, .15, .04); roughnessFactor = .13; }`;
function stoff(o, glanz, seite = 0, riss = null) {
  // glanz: smooth parts (chocolate) carry the glossy coat, rough crumbs do not
  const innen = glanz === 'halb' || glanz === 'nass',
    m = new T.MeshPhysicalMaterial({ roughness: 1, metalness: 0, clearcoat: 0.2, clearcoatRoughness: 0.27, ...o });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, seite ? { ...riss, seite: { value: seite } } : {});
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWelt; varying vec3 vWN;')
      .replace(
        '#include <project_vertex>',
        '#include <project_vertex>\nvWelt = (modelMatrix * vec4(transformed, 1.)).xyz; vWN = mat3(modelMatrix) * objectNormal;',
      );
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\n' + TEXT)
      .replace(
        '#include <lights_physical_fragment>',
        `#include <lights_physical_fragment>\n{ float g = ${glanz ? '1. - smoothstep(.44, .52, roughnessFactor)' : '.4'}; material.clearcoat *= g${innen ? ' * (1. - .9 * fu)' : ''}; float k = mix(${glanz ? 'mix(1.05, .4, smoothstep(.6, .75, roughnessFactor))' : '.8'}, .92, g) * .8;${innen ? ' k *= 1. - .35 * fu;' : ''} k *= 1. - .1 * bei; material.clearcoat *= 1. - .1 * bei; material.specularColorBlended *= k; material.specularF90 *= k; }`,
      )
      .replace(
        '#include <normal_fragment_maps>',
        `#include <normal_fragment_maps>\n#ifdef USE_NORMALMAP_OBJECTSPACE\n${glanz ? '{ float g = smoothstep(.44, .5, roughnessFactor) * (1. - smoothstep(.6, .7, roughnessFactor))' + (innen ? ' * (1. - fu)' : '') + '; normal = normalize(mix(normalize(vNormal), normal, 1. + .45 * g)); }' : ''}\n#endif`,
      )
      .replace(
        '#include <lights_fragment_begin>',
        'float licht0 = lichtweg(sm0, sM[0], sG[0]);\n#if NUM_RECT_AREA_LIGHTS > 1\nfloat licht1 = lichtweg(sm1, sM[1], sG[1]);\n#else\nfloat licht1 = 1.;\n#endif\n' +
          rechteck,
      )
      .replace(
        '#include <lights_fragment_maps>',
        `float zi = 1. - .35 * bei; irradiance += PI * zi * ${RAUM}; radiance += zi * zi * ${RAUM};\n#ifdef USE_CLEARCOAT\nclearcoatRadiance += zi * zi * ${RAUM};\n#endif`,
      )
      .replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb = bildlook(gl_FragColor.rgb);')
      .replace('#include <colorspace_fragment>', '');
    if (innen)
      s.fragmentShader = s.fragmentShader.replace(
        '#include <roughnessmap_fragment>',
        `#include <roughnessmap_fragment>\nfloat fu = smoothstep(.3, .7, texelRoughness.b); roughnessFactor = mix(roughnessFactor, max(roughnessFactor, ${glanz === 'nass' ? '.42' : '.45'}), fu);`,
      ); // the filling: more matt than the chocolate, fruit keeps a little gloss
    if (glanz === 'gold') s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', GOLD);
    if (seite) {
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vOrt; uniform vec3 lo; uniform float gw;')
        .replace('vWelt =', 'vOrt = lo + position * gw; gl_Position.z -= .00007 * gl_Position.w; vWelt =');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\n' + RISS)
        .replace('void main() {', 'void main() {\nhaut();');
    }
  };
  m.customProgramCacheKey = () => 'p' + glanz + !!seite;
  return m;
}

/* ---------- models ---------- */
const anis = Math.min(KL ? 4 : 8, ren.capabilities.getMaxAnisotropy());
const attr = (g, n, a, k) => g.setAttribute(n, new T.BufferAttribute(a, k, true));
function netz(e, b, teil) {
  const g = new T.BufferGeometry();
  attr(g, 'position', new Uint16Array(b, e.v, e.n * 4), 4);
  attr(g, 'normal', new Int8Array(b, e.nn, e.n * 4), 4);
  attr(g, 'uv', new Uint16Array(b, e.uv, e.n * 2), 2);
  g.setIndex(new T.BufferAttribute(e.k === 2 ? new Uint16Array(b, e.f, e.i) : new Uint32Array(b, e.f, e.i), 1));
  if (teil) g.setDrawRange(...teil);
  return g;
}
// The numbers are packed as 0..1; this node unpacks them. zUp turns Blender's z-up into y-up.
const huelle = (e, o) => {
    const h = new T.Group();
    o.frustumCulled = false;
    o.position.set(...e.lo);
    o.scale.setScalar(e.w);
    h.add(o);
    return h;
  },
  koerper = (e, g, m) => huelle(e, new T.Mesh(g, m));
const zUp = o => {
    o.rotation.x = -Math.PI / 2;
    return o;
  },
  gruppe = (...o) => {
    const g = new T.Group();
    g.add(...o);
    return g;
  };
const vorrat = new Map(),
  blob = n => {
    let p = vorrat.get(n);
    if (!p) {
      vorrat.set(n, (p = hole((/quer|hoch/.test(n) ? 'm/' : ORDNER) + n, 'arrayBuffer')));
      p.then(
        () => {
          da_.add(n);
          wecke();
        },
        () => vorrat.delete(n),
      );
    }
    return p;
  },
  da_ = new Set(['basis.bin']);
const wo = {};
for (const [k, v] of Object.entries(S.bilder)) wo[k] = ['basis', ...v];
for (const e of S.sorten) for (const [k, v] of Object.entries(e.bilder)) wo[k] = [e.name, ...v];
vorrat.set('basis.bin', Promise.resolve(basis)); // where each picture lies inside the files
async function stueck(n) {
  const [f, a, l] = wo[n];
  return new Blob([new Uint8Array(await blob(f + '.bin'), a, l)], { type: n.endsWith('avif') ? 'image/avif' : 'image/webp' });
}
async function bild(n, farbe) {
  const b = await createImageBitmap(await stueck(n), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }),
    t = new T.Texture(b);
  t.flipY = false;
  t.colorSpace = farbe ? T.SRGBColorSpace : T.NoColorSpace;
  t.anisotropy = anis;
  t.needsUpdate = true;
  await luft();
  ren.initTexture(t);
  t.onUpdate = null;
  b.close();
  return t;
}
const luft = () => new Promise(r => (document.hidden ? setTimeout(r, 0) : requestAnimationFrame(() => setTimeout(r, 0)))); // one picture per frame goes to the graphics chip, so scrolling does not stutter
async function flaeche(n) {
  const [map, normalMap, r] = [await bild(n + '_f.webp', true), await bild(n + '_n.avif'), await bild(n + '_r.webp')];
  return { map, normalMap, normalMapType: T.ObjectSpaceNormalMap, roughnessMap: r, aoMap: r };
}

const welt = new T.Group();
szene.add(welt); // everything that turns together while the bag or the whole group is in view
const FORM = [
  [0, 1, 1],
  [0, 1, 1],
  [0, 1, 1],
  [0, 1, 1],
  [0, 1, 1],
  [1, 0.42, 1.35],
  [2, 0.55, 0.92],
]; // body, half height and half depth, for the splinters
const P = S.sorten.map((e, i) => {
  const n = S.netze[e.name],
    a = new Int16Array(basis, e.bruch, S.rn ** 2),
    h = new Uint16Array(a.length);
  for (let k = 0; k < h.length; k++) h[k] = T.DataUtils.toHalfFloat(a[k] / 1e4);
  const t = new T.DataTexture(h, S.rn, S.rn, T.RedFormat, T.HalfFloatType);
  t.minFilter = t.magFilter = T.LinearFilter;
  t.needsUpdate = true;
  const root = new T.Group();
  welt.add(root);
  return {
    i,
    e,
    n,
    root,
    g: n && netz(n, basis),
    halb: null,
    auf: 0,
    laedt: false,
    rund: i < 5,
    riss: {
      bruch: { value: t },
      rw: { value: S.rw },
      spalt: { value: 0 },
      weg: { value: 0 },
      lo: { value: V(...n.lo) },
      gw: { value: n.w },
      lauf4: { value: new T.Vector4(...(i < 5 ? [-0.25, 1, 1.12, 2.9] : i === 5 ? [0.95, 0.3, 1.85, 4.4] : [0.9, 0.4, 1.15, 3.1])) },
    },
  };
});
async function grundform(p) {
  const f = await flaeche(p.e.name + '_zu');
  p.fl = f;
  p.ganz = zUp(koerper(p.n, p.g, stoff(f, true)));
  p.root.add(p.ganz);
  neu = true;
  wecke();
}
const schoko = stoff({ color: new T.Color(0.028, 0.01, 0.0052), roughness: 0.38 }, true),
  zufall = s => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646,
  NS = 7;
const splitter = [...Array(NS)].map((_, i) =>
    gruppe(koerper(S.netze.splitter, netz(S.netze.splitter, basis, S.netze.splitter.teil[i % 6]), schoko)),
  ),
  streu = gruppe(...splitter);
szene.add(streu);
// the two halves and the ingredients of one variety: fetched early, on the graphics chip only while they are near
async function lade(p) {
  if (p.halb || p.laedt || !p.e.da || !p.ganz) return;
  p.laedt = true;
  const geo = [],
    mat = [],
    tex = [],
    stand = leben;
  try {
    const n = p.e.netze,
      b = await blob(p.e.name + '.bin'),
      M = (g, m) => {
        geo.push(g);
        mat.push(m);
        return [g, m];
      },
      bau = {};
    for (const k of Object.keys(n)) {
      const halb = k === 'h' || k === 'v',
        f = await flaeche(halb ? `${p.e.name}_${k}` : k);
      tex.push(f.map, f.normalMap, f.roughnessMap);
      bau[k] = M(netz(n[k], b), stoff(f, /^zucker/.test(k) ? 'gold' : halb && (p.i === 1 || p.i === 3) ? 'nass' : halb && 'halb'));
    }
    const gh = p.g.clone();
    gh.setDrawRange(0, p.n.ganz);
    const haut = [1, -1].map(x => {
      const [g, m] = M(gh, stoff(p.fl, true, x, p.riss)),
        o = zUp(koerper(p.n, g, m));
      o.children[0].layers.set(1);
      return o;
    }); // the skin throws no shadow of its own
    const H = gruppe(zUp(koerper(n.h, ...bau.h)), haut[0]),
      HV = gruppe(zUp(koerper(n.v, ...bau.v)), haut[1]),
      zu = S.quer.ruhe[p.i].zu.map(([m]) => {
        const g = koerper(n[m], ...bau[m]);
        g.rotation.order = 'ZYX';
        return g;
      }),
      feld = gruppe(...zu);
    p.root.add(H, HV);
    szene.add(feld);
    feld.visible = H.visible = HV.visible = false;
    p.halb = {
      H,
      HV,
      haut,
      zu,
      feld,
      weg() {
        p.root.remove(H, HV);
        szene.remove(feld);
        geo.forEach(g => g.dispose());
        mat.forEach(m => m.dispose());
        tex.forEach(t => t.dispose());
      },
    };
    if (ren.compileAsync) {
      H.visible = HV.visible = feld.visible = true;
      await Promise.race([
        ren.compileAsync(p.root, kam, szene).then(() => ren.compileAsync(feld, kam, szene)),
        new Promise(r => setTimeout(r, 2500)),
      ]);
    }
    if (stand !== leben) throw Error('graphics were reset');
  } catch (e) {
    console.warn(p.e.name, e.message);
    if (p.halb) p.halb.weg();
    else [...geo, ...mat, ...tex].forEach(x => x.dispose());
    p.halb = null;
    p.pause = performance.now() + 1200;
    setTimeout(wecke, 1300);
  }
  p.laedt = false;
  neu = true;
  wecke();
}
// the nearest variety first; if its file is still on the way, another one that is already here does not have to wait for it
let reihe = false,
  leben = 0;
async function pflege() {
  if (reihe || weg_ || vorbei || (KL && ziel < 0.1)) return;
  reihe = true;
  try {
    for (;;) {
      const x = clamp(t - T0, -0.4, N - 0.5),
        ab = p => Math.abs(p.i + 0.5 - x),
        da = p => da_.has(p.e.name + '.bin');
      for (const p of P)
        if (p.halb && ab(p) > 1.75) {
          p.halb.weg();
          p.halb = null;
          p.auf = 0;
        }
      const nah = P.filter(p => p.ganz && p.e.da && !p.halb && ab(p) < 1.45 && !(p.pause > performance.now())).sort(
        (a, b) => ab(a) - ab(b),
      );
      if (nah[0] && !da(nah[0])) blob(nah[0].e.name + '.bin').catch(() => {});
      const soll = nah.find(da);
      if (!soll) break;
      await lade(soll);
    }
  } finally {
    reihe = false;
  }
}
// a phone may take the graphics memory away (many tabs, another app): everything is then built again from the files already here
let weg_ = false;
$('bild').addEventListener('webglcontextlost', e => {
  e.preventDefault();
  weg_ = true;
  leben++;
  $('bild').style.opacity = 0;
});
$('bild').addEventListener('webglcontextrestored', async () => {
  leben++;
  const L = leben;
  for (const p of P) {
    if (p.halb) p.halb.weg();
    p.halb = null;
    p.auf = 0;
    p.pause = 0;
  }
  weg_ = false;
  for (const p of P) {
    if (L !== leben) return;
    const f = await flaeche(p.e.name + '_zu');
    Object.assign(p.fl, f);
    Object.assign(p.ganz.children[0].material, f);
    neu = true;
    wecke();
  }
  $('bild').style.opacity = '';
  neu = true;
  wecke();
});

/* ---------- the bag: clear film that mirrors the window, and its gold clip ---------- */
const SPIEGEL = `uniform float wb;
// what the film and the clip mirror: a cold window with a cross bar on the left, a big soft lamp on the right, grey room around
float feld(vec3 p, vec3 r, vec3 m, float w, float h, float weich){ vec3 n = normalize(vec3(0., 2.6, 0.) - m), a = normalize(cross(vec3(0., 1., 0.), n)), b = cross(n, a); float d = dot(r, -n); if (d < .02) return 0.; float l = dot(m - p, -n) / d; if (l < 0.) return 0.; vec3 q = p + r * l - m; float s = weich * l + .02; vec2 e = smoothstep(vec2(-s), vec2(s), vec2(w, h) * .5 - abs(vec2(dot(q, a), dot(q, b)))); return e.x * e.y; }
float fenster(vec3 p, vec3 r, float weich){ float f = 0.; for (int i = 0; i < 4; i++) f += feld(p, r, vec3(-8.2 + (i < 2 ? -.94 : .94), (i & 1) == 0 ? 4.6 : 8.3, i < 2 ? .43 : -2.83), 2.6, 3.2, weich); return f; }
vec3 spiegel(vec3 p, vec3 r, float weich, float glas){ float f = fenster(p, r, weich);
  return vec3(.19) + .06 * r.y + f * glas * vec3(15., 14.8, 14.2) + feld(p, r, vec3(9., 13., 6.), 11., 11., weich) * vec3(2.6, 2.65, 2.75) + feld(p, r, vec3(-26., 10., 18.8), 6.2, 8., weich) * vec3(10., 9.6, 9.1) + feld(p, r, vec3(18., 33., 11.8), 26., 26., weich) * vec3(1.); }`;
const tuete = new T.Group(),
  T_ = S.netze.tuete,
  offen = { value: 0 },
  zeigt = { value: 1 };
welt.add(tuete);
{
  const g = new T.BufferGeometry();
  attr(g, 'position', new Uint16Array(basis, T_.a, T_.n * 4), 4);
  attr(g, 'b', new Uint16Array(basis, T_.b, T_.n * 4), 4);
  attr(g, 'na', new Int8Array(basis, T_.na, T_.n * 4), 4);
  attr(g, 'nb', new Int8Array(basis, T_.nb, T_.n * 4), 4);
  g.setIndex(new T.BufferAttribute(new Uint16Array(basis, T_.f, T_.i), 1));
  const m = side =>
    new T.ShaderMaterial({
      side,
      transparent: true,
      depthWrite: false,
      blending: T.CustomBlending,
      blendSrc: T.OneFactor,
      blendDst: T.OneMinusSrcAlphaFactor,
      blendSrcAlpha: T.OneFactor,
      blendDstAlpha: T.OneMinusSrcAlphaFactor,
      uniforms: { ...U, offen, zeigt },
      vertexShader: `attribute vec3 b, na, nb; uniform float offen; varying vec3 vWelt, vWN; void main(){ vec4 w = modelMatrix * vec4(mix(position, b, offen), 1.); vWelt = w.xyz; vWN = mat3(modelMatrix) * mix(na, nb, offen); gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader:
        TEXT +
        SPIEGEL +
        `uniform float zeigt; void main(){ vec3 n = normalize(vWN), v = normalize(vWelt - cameraPosition); if (dot(n, v) > 0.) n = -n; float facing = 1. - abs(dot(n, v)), k = clamp(pow(facing, 3.4) * .80 + .022, 0., 1.); vec3 r = reflect(v, n); k *= 1. - .85 * smoothstep(.10, .45, length(fwidth(n))); float weich = .14 + 2.5 * min(length(fwidth(r)), 1.); // the film covers what lies behind it with the grey of the room, more so where a fold is seen edge-on; the window adds a milky sheen, never a hard white patch
      float a = 1. - (1. - k * .85) * .955, s = .36 * (1. - exp(-k * 42. * fenster(vWelt, r, weich))); vec3 grau = bildlook(vec3(.19, .21, .24) + .07 * r.y); gl_FragColor = vec4(a * grau + (1. - a) * s * vec3(.80, .85, .90), 1. - (1. - a) * (1. - s)) * zeigt; }`,
    });
  [T.BackSide, T.FrontSide].forEach((s, k) => {
    const o = new T.Mesh(g, m(s));
    o.layers.set(1);
    o.renderOrder = 5 + k;
    tuete.add(zUp(huelle(T_, o)));
  });
}
// clip as bought: one stiff strip with wired edges; only its creases bend (same rule as clip() in tuete.py)
const clip = new T.Group();
tuete.add(zUp(gruppe(clip)));
let clipForm;
{
  const MI = 0.58,
    SC = 0.37,
    SP = 0.35,
    R = 0.045,
    hh = 0.25,
    L = [
      ...new Set(
        [
          ...[...Array(33)].map((_, i) => (i / 16 - 1) * (MI / 2 + SC + SP)),
          ...[-MI / 2 - SC, -MI / 2, MI / 2, MI / 2 + SC].flatMap(x => [...Array(7)].map((_, i) => x + (i / 3 - 1) * R)),
        ].map(x => +x.toFixed(5)),
      ),
    ].sort((a, b) => a - b),
    n = L.length,
    knick = x => clamp((x + R) / (2 * R)),
    rad = x => (x * Math.PI) / 180;
  const pos = new Float32Array(n * 25 * 3),
    f = [];
  for (let i = 0; i < n - 1; i++) {
    for (let k = 0; k < 8; k++) f.push(i * 9 + k, i * 9 + 9 + k, i * 9 + 10 + k, i * 9 + k, i * 9 + 10 + k, i * 9 + k + 1);
    for (const o of [n * 9, n * 17])
      for (let k = 0; k < 8; k++) {
        const a = o + i * 8 + k,
          b = o + i * 8 + ((k + 1) % 8);
        f.push(a, b, b + 8, a, b + 8, a + 8);
      }
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(pos, 3));
  g.setIndex(f);
  let war = -1;
  clipForm = a => {
    if (Math.abs(a - war) < 0.002) return;
    war = a;
    const sp = st(0, 0.62, a),
      sc = st(0.22, 1, a),
      w = (zu, auf, t) => rad(zu + (auf - zu) * t),
      th = L.map(
        l =>
          w(87, 55, sc) * knick(l - MI / 2) +
          w(96, 50, sp) * knick(l - MI / 2 - SC) -
          w(83, 52, sc) * knick(-l - MI / 2) -
          w(92, 46, sp) * knick(-l - MI / 2 - SC) +
          0.24 * clamp(l, -0.29, 0.29),
      ),
      x = [0],
      y = [0]; // bent by hand: a slight bow, uneven sides, ends that do not meet exactly
    for (let i = 1; i < n; i++) {
      const d = L[i] - L[i - 1];
      x[i] = x[i - 1] + ((Math.cos(th[i]) + Math.cos(th[i - 1])) / 2) * d;
      y[i] = y[i - 1] - ((Math.sin(th[i]) + Math.sin(th[i - 1])) / 2) * d;
    }
    let m = 0;
    L.forEach((l, i) => {
      if (Math.abs(l) < Math.abs(L[m])) m = i;
    });
    const x0 = x[m],
      y0 = y[m] - 0.21;
    let p = 0;
    const nx = i => Math.sin(th[i]),
      ny = i => Math.cos(th[i]);
    for (let i = 0; i < n; i++)
      for (let k = 0; k < 9; k++) {
        const q = k / 4 - 1;
        pos[p++] = x[i] - x0 + nx(i) * 0.022 * q * q;
        pos[p++] = y[i] - y0 + ny(i) * 0.022 * q * q;
        pos[p++] = q * hh + 0.06 * L[i];
      }
    for (const h of [-1, 1])
      for (let i = 0; i < n; i++)
        for (let k = 0; k < 8; k++) {
          const c = 0.022 + 0.021 * Math.cos((k * Math.PI) / 4);
          pos[p++] = x[i] - x0 + nx(i) * c;
          pos[p++] = y[i] - y0 + ny(i) * c;
          pos[p++] = h * hh + 0.06 * L[i] + 0.021 * Math.sin((k * Math.PI) / 4);
        }
    g.attributes.position.needsUpdate = true;
    g.computeVertexNormals();
  };
  clipForm(0);
  const o = new T.Mesh(
    g,
    new T.ShaderMaterial({
      side: T.DoubleSide,
      uniforms: { ...U },
      vertexShader: `varying vec3 vWelt, vWN; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vWelt = w.xyz; vWN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader:
        TEXT +
        SPIEGEL +
        `void main(){ vec3 n = normalize(vWN), v = normalize(vWelt - cameraPosition); if (dot(n, v) > 0.) n = -n; vec3 r = reflect(v, n), c = vec3(.80, .44, .085) * (spiegel(vWelt, r, .22, .5) * .62 + .75 * smoothstep(.1, .95, r.z) * smoothstep(-.5, .4, r.y) + .8 * smoothstep(.1, -.7, r.x) + .03); gl_FragColor = vec4(bildlook(c), 1.); }`,
    }),
  );
  o.frustumCulled = false;
  clip.add(o);
}
// floor: nothing but shadow, all of it worked out from where the pralines and the clip are (as balls), so it is smooth and follows them.
// Two parts, as in the film: close to the ground each one keeps the light of the room away, nearly black where it touches; and the window on the left throws a long soft shadow to the right, wider and paler the higher the thing is.
const nahe = { value: Array.from({ length: 8 }, () => new T.Vector4(0, 99, 0, 0)) },
  dreht = { value: new T.Vector2(1, 0) },
  voll = { value: 1 },
  sonne = { value: V(0, 1, 0) },
  FENSTER = V(-8.2, 5.6, -3.1).normalize();
const boden = new T.Mesh(
  new T.PlaneGeometry(60, 40).rotateX(-Math.PI / 2),
  new T.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    uniforms: { zeigt, nahe, dreht, voll, sonne },
    vertexShader: `varying vec3 vO; void main(){ vO = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `varying vec3 vO; uniform float zeigt, voll; uniform vec4 nahe[8]; uniform vec2 dreht; uniform vec3 sonne; void main(){ vec2 f = vec2(vO.x * dreht.x - vO.z * dreht.y, vO.x * dreht.y + vO.z * dreht.x); float d = length(max(abs(f - vec2(.5, .45)) - vec2(1.35, 1.), 0.)), raum = 1. - (.05 + .47 * voll) / (1. + pow(d / .75, 3.)), licht = 1.;
    for (int i = 0; i < 8; i++) { float r = nahe[i].w; if (r <= 0.) continue; vec3 k = nahe[i].xyz - vec3(vO.x, 0., vO.z); float h = max(k.y, r * .8); raum *= 1. - .92 * pow(min(1., r * r * h / pow(h * h + dot(k.xz, k.xz), 1.5)), 1.35);
      float b = max(dot(k, sonne), 0.), q = length(k - sonne * dot(k, sonne)), w = .10 + .30 * b; licht *= 1. - .56 * (r * r / ((r + w * .5) * (r + w * .5))) * (1. - smoothstep(max(r - w, 0.), r + w, q)) * smoothstep(0., .6, b); }
    float rausch = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) / 255.; float a = clamp(1. - raum * mix(1., licht, .92) + rausch, 0., .96); gl_FragColor = vec4(vec3(.012, .016, .022) * a, a) * zeigt; }`,
    blending: T.CustomBlending,
    blendSrc: T.OneFactor,
    blendDst: T.OneMinusSrcAlphaFactor,
  }),
);
boden.layers.set(1);
boden.renderOrder = -1;
szene.add(boden);
kam.layers.enable(1);

/* ---------- movement ---------- */
const bahnen = {},
  B = 66,
  zeile = (k, b) => b.subarray(k * B, k * B + B);
async function bahn(a) {
  if (bahnen[a]) return;
  const b = new Float32Array(await blob(a + '.bin'));
  const gl = o => {
    for (let k = 1; k <= LETZT; k++) {
      const p = k * B + o,
        q = p - B;
      if (b[p] * b[q] + b[p + 1] * b[q + 1] + b[p + 2] * b[q + 2] + b[p + 3] * b[q + 3] < 0) for (let j = 0; j < 4; j++) b[p + j] *= -1;
    }
  };
  gl(3);
  for (let i = 0; i < N; i++) gl(10 + i * 8 + 4);
  bahnen[a] = b;
}
const J = new Float32Array(B); // the moment, on a smooth curve between two recorded ones
function moment(x, b) {
  const k = clamp(Math.floor(x), 0, LETZT - 1),
    u = x - k,
    A = zeile(Math.max(0, k - 1), b),
    C = zeile(k, b),
    D = zeile(k + 1, b),
    E = zeile(Math.min(LETZT, k + 2), b);
  for (let j = 0; j < B; j++)
    J[j] =
      0.5 *
      (2 * C[j] + (D[j] - A[j]) * u + (2 * A[j] - 5 * C[j] + 4 * D[j] - E[j]) * u * u + (3 * C[j] - A[j] - 3 * D[j] + E[j]) * u * u * u);
  for (let i = 0; i < N; i++) J[10 + i * 8] = u < 0.5 ? C[10 + i * 8] : D[10 + i * 8];
}
const setze = (o, j) => {
  o.position.set(J[j], J[j + 1], J[j + 2]);
  o.quaternion.set(J[j + 3], J[j + 4], J[j + 5], J[j + 6]).normalize();
};
const POSE = [
  { l: [1.16, 0.05, 0.06, 0.16, 0.25], r: [0.66, 0.42, -0.22, -0.26, -0.35], g: 0.2 },
  { l: [0.58, 0.1, 0.26, 0.3, -0.45], r: [1.14, 0.24, -0.1, -0.18, 0.3], g: 0.16 },
  { l: [1.1, 0.3, -0.16, -0.2, 0.2], r: [0.74, -0.04, 0.28, 0.26, -0.4], g: 0.22 },
  { l: [0.7, 0.46, -0.12, -0.3, -0.2], r: [1.18, 0.02, 0.1, 0.14, 0.15], g: 0.18 },
  { l: [1.2, -0.04, 0.14, 0.06, 0.3], r: [0.54, 0.3, 0.2, 0.3, -0.5], g: 0.2 },
  { l: [0.72, 0.02, 0.1, 0.34, -0.3], r: [1.08, 0.24, -0.12, -0.24, 0.3], g: 0.16 },
  { l: [1.12, 0.22, 0.08, -0.18, 0.25], r: [0.62, 0.06, -0.24, 0.28, -0.35], g: 0.24 },
];
let art = '',
  VW,
  VH,
  t = 0,
  ziel = 0,
  maus = [0, 0],
  blick = [0, 0],
  zug = [0, 0],
  tempo = [0, 0],
  zieht = null,
  heim = false,
  guete = 1,
  Q = 1,
  W,
  HH;
const v1 = V(0, 0, 0),
  v2 = V(0, 0, 0),
  O = V(0, 0, 0),
  e1 = new T.Euler(),
  q2 = new T.Quaternion(),
  qf = new T.Quaternion(),
  qr = new T.Quaternion(),
  qw = new T.Quaternion(),
  QZ = new T.Quaternion().setFromAxisAngle(V(1, 0, 0), -Math.PI / 2),
  AX = V(1, 0, 0),
  AY = V(0, 1, 0),
  AZ = V(0, 0, 1);
const LINKS = Z.get('l')?.split(',').map(Number) ?? [-8.3, 3, 9.7];
const weich = x => x * x * x * (x * (6 * x - 15) + 10),
  gerade = (a, b, x) => clamp((x - a) / (b - a)),
  flug = x => 1 - (1 - x * x * (3 - 2 * x)) ** 1.8;
function haelften(p, o) {
  const po = POSE[p.i],
    G = p.rund ? 1 : 0.95,
    tief = p.rund ? 0.97 : p.i === 5 ? 1.3 : 0.95,
    dr = weich(o),
    dreh = 0.1 * dr + 0.9 * weich(gerade(0.03, 1, o)),
    gap = (0.05 * st(0, 0.5, o) + po.g * dr) * G,
    eng = art === 'quer' ? 1 : 0.84;
  for (const [g, sg, [a0, k, n, h, v]] of [
    [p.halb.H, -1, po.l],
    [p.halb.HV, 1, po.r],
  ]) {
    const a = a0 * dreh,
      aus = Math.sin(a) * tief * lerp(1, G, dr) + gap / 2 + (0.06 + 0.5 * Math.max(0, 0.85 - a0)) * dr;
    g.position.set(tief * (1 - Math.cos(a)) * 0.8 - v * dr, h * dr * (art === 'quer' ? 1 : 1.3), sg * aus * lerp(1, eng, dr));
    g.quaternion
      .setFromAxisAngle(AX, sg * k * dr)
      .multiply(q2.setFromAxisAngle(AZ, n * dr))
      .multiply(q2.setFromAxisAngle(AY, sg * a));
  }
}
// splinters: few and small, they leave the crack itself and spread evenly, away from the ingredients and the words
// nougat and almond: seven places by hand, all the way around
const HAND = {
  quer: {
    4: [
      [-1.16, 1.76],
      [-0.45, 1.62],
      [1.8, 1.62],
      [1.66, -0.72],
      [0.25, -1.22],
      [-1.16, -1.62],
      [0.32, -2.12],
    ],
    5: [
      [-1.72, 1.65],
      [-1.08, 2.5],
      [1.1, 2.0],
      [1.42, 0.98],
      [-0.02, -1.02],
      [0.87, -1.65],
      [-1.75, -0.88],
    ],
  },
  hoch: {
    4: [
      [-1.02, 2.4],
      [0.22, 1.86],
      [1.23, 2.12],
      [-0.92, -1.15],
      [0, -1.4],
      [0.92, -0.92],
      [0.02, -2.35],
    ],
    5: [
      [-0.37, 2.06],
      [1.06, 1.35],
      [-1.68, 1.32],
      [-1.18, -0.62],
      [-0.06, -0.72],
      [0.76, -1.15],
      [-0.62, -1.28],
    ],
  },
};
const teile = {};
function verteile(i) {
  const r = zufall(41 + i * 13),
    quer = art === 'quer',
    w = S[art].ruhe[i],
    d = w.d,
    [, hy, hz] = FORM[i],
    belegt = w.zu.map(([m, z]) => {
      const q = d / (d + z[1]);
      return [z[0] * q, z[2] * q, m.startsWith('zucker') ? 0.25 : m === 'krokant' ? 0.4 : 0.75];
    }),
    L = [];
  const p = P[i],
    ruh = zeile(Math.round((start(i) + 0.5) * JE), bahnen[art]),
    rq = new T.Quaternion(...ruh.subarray(14 + i * 8, 18 + i * 8)).normalize();
  haelften(p, 1);
  for (const [g, sg] of [
    [p.halb.H, -1],
    [p.halb.HV, 1],
  ])
    for (const x of i < 5 ? [0] : [-0.55, 0.55]) {
      const m = V(x, 0, sg * 0.45)
        .applyQuaternion(g.quaternion)
        .add(g.position)
        .applyQuaternion(rq);
      belegt.push([m.x, m.y, i < 5 ? 1.05 : 0.8]);
    } // nor in front of the two halves
  for (let k = 0; k < NS; k++) {
    const u = 0.72 + 0.26 * ((k * 0.618) % 1);
    let b = HAND[art][i]?.[k] ?? null,
      bw = -9;
    for (let n = b ? 220 : 0; n < 220; n++) {
      const x = (r() * 2 - 1) * (quer ? 2.6 : 1.9) * u,
        y = (r() * 2 - 1) * (quer ? 2.6 : 2.5) * u;
      if ((x / (quer ? 1.9 : 1.7)) ** 2 + (y / (quer ? 1.15 : 1.35)) ** 2 < 1 || (quer && -x * w.s > 2.5 && Math.abs(y) < 1.5)) continue;
      const m = Math.min(...belegt.map(([a, c, e]) => Math.hypot(a - x, c - y) - e), 9);
      if (m > bw) {
        bw = m;
        b = [x, y];
      }
    }
    belegt.push([...b, 0]);
    const z = HAND[art][i] ? (((k * 0.37) % 1) - 0.5) * 0.8 : k % 3 === 1 ? 0.8 + r() * 1.2 : -r() * 1.6,
      q = 1 - z / d,
      wi = clamp(b[1] / 2.4, -1, 1) * 1.45,
      ab = V(-Math.cos(wi) * hz, Math.sin(wi) * hy, -S.sorten[i].ab);
    L.push({
      ab,
      z: V(b[0] * q, b[1] * q, z),
      k: [0.105, 0.055, 0.08, 0.045][k % 4] * (0.9 + r() * 0.3),
      dreh: [r() * 6, r() * 6, r() * 6],
      v: [(r() - 0.5) * 4, (r() - 0.5) * 4, (r() - 0.5) * 3],
      spaet: (1 - Math.sin(wi)) * 0.05,
    });
  }
  return L;
}
function stelle(dt) {
  moment(clamp(t * JE, 0, LETZT), bahnen[art]);
  setze(kam, 0);
  const quer = art === 'quer',
    R = S[art].ruhe;
  // the point looked at lies in the plane of the pralines; the lamps travel with it. Near the bag the window takes over from the small lamp.
  const wb = t < 5 ? 1 - st(1.45, 2, t) : st(F, F + 0.45, t);
  v1.set(0, 0, -1).applyQuaternion(kam.quaternion);
  const weit = kam.position.z / -v1.z;
  v2.copy(kam.position).addScaledVector(v1, weit);
  const kk = Math.max(1, weit / 10.8);
  rig.position.copy(v2);
  rig.scale.setScalar(kk);
  U.sK.value = kk;
  U.hell.value = 2 ** (0.3 * wb);
  U.bei.value = wb;
  LAMPEN[0].width = LAMPEN[0].height = 11 * kk;
  LAMPEN[1].position.set(lerp(LINKS[0], -11, wb), lerp(LINKS[1], 6, wb), lerp(LINKS[2], 3.4, wb));
  LAMPEN[1].lookAt(rig.position);
  LAMPEN[1].width = lerp(2.6, 4, wb) * kk;
  LAMPEN[1].height = lerp(3.4, 5, wb) * kk;
  LAMPEN[1].intensity = LAMPEN[1].staerke * lerp(1, 0.8, wb);
  // turning: dragging moves everything, the pointer alone turns the praline more than its surroundings
  qr.setFromEuler(e1.set(blick[1] * 0.2 + zug[1], blick[0] * 0.42 + zug[0], 0, 'XYZ'));
  qf.setFromEuler(e1.set(blick[1] * 0.1 + zug[1], blick[0] * 0.13 + zug[0], 0, 'XYZ'));
  const alle = t < 5 ? 1 - st(1.5, 1.85, t) : st(F + 0.05, F + 0.35, t),
    hoch = t < 5 ? st(0.35, 1, t) : 1 - st(F + 0.6, F + 1.2, t),
    kipp = clamp(blick[1] * 0.05 + zug[1], lerp(-0.12, -0.6, hoch), lerp(0.35, 0.6, hoch)) * alle,
    my = lerp(2.6, quer ? 12.7 : 16.2, hoch);
  qw.setFromEuler(e1.set(kipp, (blick[0] * 0.28 + zug[0]) * alle, 0, 'XYZ'));
  O.set(0, my, 0);
  welt.quaternion.copy(qw);
  welt.position.copy(O).sub(v1.copy(O).applyQuaternion(qw));
  boden.quaternion.setFromAxisAngle(AX, kipp);
  boden.position.copy(O).sub(v1.copy(O).applyQuaternion(boden.quaternion));
  boden.position.y -= 0.02;
  const an = t < 2.02 || t > 8.95;
  tuete.visible = boden.visible = an;
  if (an) {
    zeigt.value = t < 5 ? 1 - st(1.75, 2, t) : st(F + 0.06, F + 0.3, t);
    // the clip's open side faces the viewer, a little to the left: one sees it unfold, it slips off to the back right and only then turns, sails down in a bow while tumbling, bounces and rocks to rest; the bag opens once it is clear. At the end the same way back, with hardly a bounce. (clipnah.py checks these numbers against the film)
    const u = t < 5 ? t : (F + 1.72 - t) * 1.35 + 0.1,
      m = clamp((u - 0.27) / 0.39),
      LA = 0.7,
      x = Math.min(1, (m * m) / (m + 0.07) / ((LA * LA) / (LA + 0.07))),
      y = clamp((m - LA) / (1 - LA)),
      huepf = t < 5 ? 1 : 0.3,
      bo = (a, b) => {
        const q = clamp((y - a) / (b - a));
        return 4 * q * (1 - q);
      };
    const [zx, zy, K, ex] = quer ? [5.3, 0.6, 2.5, 1.4] : [3.45, -2.2, 3, 1.25],
      aus = 1 - (1 - y) ** 2,
      e = x ** ex,
      v = clamp((x - 0.16) / 0.84);
    offen.value = 0.13 * st(0.3, 0.43, u) + 0.87 * st(0.4, 0.63, u);
    clipForm(st(0.12, 0.29, u) + 0.1 * Math.sin(m * 26) * (1 - m) ** 2 * st(0.15, 0.3, x));
    const vor = K * (1 - (1 - x) ** 3) * (1 - x),
      SITZ = -0.6,
      SCHIEF = 0.1;
    clip.position.set(
      zx * (e + 0.09 * aus) - Math.sin(SITZ) * vor,
      zy * e + Math.cos(SITZ) * vor,
      0.24 + 5.38 * (1 - x * x) + 4.4 * x * (1 - x) * st(0.05, 0.4, x) + huepf * (0.62 * bo(0, 0.58) + 0.13 * bo(0.58, 0.86)),
    );
    clip.quaternion
      .setFromAxisAngle(AZ, SITZ - 0.82 * st(0.1, 1, x) + 0.25 * aus)
      .multiply(q2.setFromAxisAngle(AY, -SCHIEF * (1 - x) + 0.75 * Math.sin(Math.PI * v) + huepf * 0.3 * Math.sin(y * 10) * (1 - y) ** 1.5))
      .multiply(
        q2.setFromAxisAngle(
          AX,
          0.04 * (1 - x) - Math.PI * 2.5 * (0.35 * v + 0.65 * v * v) - huepf * 0.35 * Math.sin(y * 8) * (1 - y) ** 1.5,
        ),
      );
  }
  let offenDa = false;
  const tan = Math.tan((kam.fov * Math.PI) / 360);
  for (const p of P) {
    const j = 10 + p.i * 8,
      z = t - start(p.i),
      w = R[p.i];
    p.root.visible = J[j] > 0.5;
    if (p.halb) p.halb.feld.visible = false;
    if (!p.root.visible) continue;
    setze(p.root, j + 1);
    const foc = st(-0.35, -0.05, z) * (1 - st(1.02, 1.3, z));
    if (foc > 0) {
      O.set(...w.ort);
      q2.identity().slerp(qr, foc);
      p.root.position.sub(O).applyQuaternion(q2).add(O);
      p.root.quaternion.premultiply(q2);
    }
    v1.copy(p.root.position)
      .applyQuaternion(welt.quaternion)
      .add(welt.position)
      .sub(kam.position)
      .applyQuaternion(q2.copy(kam.quaternion).invert());
    const h = -v1.z * tan;
    p.root.visible = v1.z < -0.5 && Math.abs(v1.y) < h + 3.4 && Math.abs(v1.x) < h * kam.aspect + 3.4;
    if (!p.root.visible) continue;
    const da = p.halb && z > -0.12 && z < 1.12;
    if (p.halb && z > 0.1 && z < 1.05) p.auf = Math.min(1, p.auf + (dt || 1) * 1.6);
    else if (p.halb) p.auf = 1; // pictures that arrive late: the praline opens as soon as they are there
    if (p.ganz) p.ganz.visible = !da;
    if (p.halb) p.halb.H.visible = p.halb.HV.visible = da;
    if (!da) continue;
    if (p.auf < 1) neu = true;
    const o = Math.min(gerade(0.17, 0.58, z), 1 - gerade(0.65, 0.97, z)) * p.auf,
      nach = Math.max(0, z - 0.3),
      U_ = p.riss;
    U_.spalt.value = Math.min(st(0.08, 0.25, z), 1 - st(0.93, 1.06, z)) * p.auf;
    U_.weg.value = st(0.02, 0.5, o);
    p.halb.haut.forEach(h => (h.visible = o < 0.5));
    haelften(p, o);
    if (o <= 0.0001) continue;
    offenDa = true;
    O.set(...w.ort);
    const L = ((teile[art] ??= [])[p.i] ??= verteile(p.i));
    haelften(p, o);
    streu.position.copy(O);
    streu.quaternion.copy(qf);
    splitter.forEach((g, i) => {
      const a = L[i],
        x2 = clamp((o - 0.02 - a.spaet) / 0.86),
        f = flug(x2),
        u = 1 - f;
      g.visible = x2 > 0;
      v1.copy(a.ab).applyQuaternion(p.root.quaternion);
      g.position
        .set(0, 0, 0)
        .addScaledVector(v1, 0.9 * u * u + 1.5 * 2 * u * f)
        .addScaledVector(a.z, 0.1 * u * f)
        .addScaledVector(a.z, f * f * (1 + 0.04 * nach));
      g.scale.setScalar(Math.max(1e-4, a.k * st(0, 0.16, x2)));
      g.rotation.set(...a.dreh.map((c, k) => c + a.v[k] * (f * 1.6 + nach) + (k < 2 ? blick[1 - k] * 0.5 : 0)));
    });
    const fe = p.halb.feld;
    fe.visible = true;
    fe.position.copy(O);
    fe.quaternion.copy(qf).multiply(QZ);
    const M = p.halb.zu.length;
    p.halb.zu.forEach((g, i) => {
      const [, a, k, r] = w.zu[i],
        x2 = clamp((o - 0.07 - (i * 0.13) / M) / 0.76),
        f = flug(x2),
        q = nach * (i % 2 ? 1 : -1);
      g.visible = x2 > 0.001;
      g.position.set(a[0] * 0.3, 1.5, a[2] * 0.3 * FORM[p.i][1]).lerp(v1.set(...a).multiplyScalar(1 + 0.05 * nach), f);
      g.scale.setScalar(Math.max(1e-4, k * st(0, 0.4, x2)));
      g.rotation.set(
        r[0] + 1.5 * (1 - f) + 0.35 * q + blick[1] * 0.25,
        r[1] - 0.6 * (1 - f) - 0.08 * q,
        r[2] + 1.2 * (1 - f) + 0.28 * q + blick[0] * 0.3,
      );
    });
  }
  streu.visible = offenDa;
  if (an) {
    const yaw = (blick[0] * 0.28 + zug[0]) * alle;
    dreht.value.set(Math.cos(yaw), Math.sin(yaw));
    q2.copy(boden.quaternion).invert();
    voll.value = 0;
    P.forEach((p, i) => {
      const n = nahe.value[i];
      if (J[10 + p.i * 8] > 0.5) {
        v1.copy(p.root.position).applyQuaternion(welt.quaternion).add(welt.position).sub(boden.position).applyQuaternion(q2);
        n.set(v1.x, v1.y, v1.z, 1.1);
        voll.value += (1 - st(1.6, 6.5, v1.y)) / 6;
      } else n.set(0, 99, 0, 0);
    });
    clip.getWorldPosition(v1).sub(boden.position).applyQuaternion(q2);
    nahe.value[7].set(v1.x, v1.y, v1.z, 0.36);
    sonne.value.copy(FENSTER).applyQuaternion(q2);
  }
}
function zeichneSchatten() {
  szene.overrideMaterial = tiefe;
  schatten.forEach((s, i) => {
    const p = LAMPEN[i].position,
      k = U.sK.value;
    Object.assign(s.k, { left: -WEIT * k, right: WEIT * k, top: WEIT * k, bottom: -WEIT * k, near: k, far: 40 * k });
    s.k.updateProjectionMatrix();
    s.k.position
      .copy(p)
      .normalize()
      .multiplyScalar(20 * k)
      .add(rig.position);
    s.k.lookAt(rig.position);
    s.k.updateMatrixWorld();
    ren.setRenderTarget(s.z);
    ren.clear();
    ren.render(szene, s.k);
    s.m.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(s.k.projectionMatrix).multiply(s.k.matrixWorldInverse);
  });
  ren.setRenderTarget(null);
  szene.overrideMaterial = null;
}

/* ---------- page: colour flood, words, picture ---------- */
const worte = [...document.querySelectorAll('.wort')];
let gAlt = -1;
// background: two soft gradients with a clean round edge between them, worked out for every pixel of the picture. The slight noise keeps the gradients from showing steps.
const farbe = c => {
    const n = parseInt(c.slice(1), 16);
    return new T.Vector3(n >> 16, (n >> 8) & 255, n & 255).divideScalar(255);
  },
  TON = FARBEN.map(p => p.map(farbe)),
  GU = { alt: { value: TON[0] }, jung: { value: TON[0] }, mass: { value: new T.Vector4(1, 1, 1, 1) }, kreis: { value: new T.Vector3() } };
const flaeche_ = new T.Mesh(
  new T.PlaneGeometry(2, 2),
  new T.ShaderMaterial({
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
    uniforms: GU,
    vertexShader: 'void main(){ gl_Position = vec4(position.xy, 1., 1.); }',
    fragmentShader: `uniform vec3 alt[2], jung[2], kreis; uniform vec4 mass; void main(){ vec2 p = vec2(gl_FragCoord.x, mass.y - gl_FragCoord.y); float u = min(1., distance(p, vec2(mass.x * .5, mass.z)) / mass.w), e = kreis.z > 0. ? clamp(kreis.z - distance(p, kreis.xy) + .5, 0., 1.) : 0.; vec3 c = mix(mix(alt[0], alt[1], u), mix(jung[0], jung[1], u), e); gl_FragColor = vec4(c + (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255., 1.); }`,
  }),
);
flaeche_.frustumCulled = false;
flaeche_.renderOrder = -10;
flaeche_.layers.set(1);
szene.add(flaeche_);
function zeichne(dt = 0) {
  if (!bahnen[art] || weg_) return;
  const x = clamp(t * JE, 0, LETZT),
    spur = S[art].spur;
  let n = 0;
  for (let i = 0; i < N; i++) if (t > start(i) - 0.06) n = i + 1;
  if (t > F - 0.02) n = 8;
  const f = n ? clamp((t - (n > 7 ? F - 0.02 : start(n - 1) - 0.06)) / 0.32) : 1;
  GU.alt.value = TON[f < 1 ? n - 1 : n];
  GU.jung.value = TON[n];
  if (f < 1) {
    const r = Math.floor(x),
      m = spur.mitte[r] ?? spur.mitte[r + 1] ?? spur.mitte[r - 1] ?? [0.5, 0.5],
      m2 = spur.mitte[r + 1] ?? m,
      a = x - r,
      G_ = $('bild');
    GU.kreis.value.set(
      ((VW - W) / 2 + lerp(m[0], m2[0], a) * W) * Q,
      ((VH - HH) / 2 + lerp(m[1], m2[1], a) * HH) * Q,
      Math.hypot(G_.width, G_.height) * 1.2 * f * f * (3 - 2 * f),
    );
  } else GU.kreis.value.z = 0;
  if (n !== gAlt) {
    gAlt = n;
    $('grund').style.background = `radial-gradient(circle farthest-corner, ${FARBEN[n]})`;
  } // seen only while loading or while the graphics are away
  stelle(dt);
  szene.updateMatrixWorld();
  zeichneSchatten();
  ren.render(szene, kam);
  pflege();
  document.body.classList.toggle('anfang', t < 0.3);
  document.body.classList.toggle('mitten', t > T0 - 0.3 && t < F + 0.15);
  const wo_ = clamp(Math.floor(t - T0 + 0.06), 0, N - 1);
  punkte.forEach((b, i) => b.toggleAttribute('aria-current', i === wo_));
  const k = Math.floor(x),
    u = x - k;
  worte.forEach((e, i) => {
    const s = spur.worte[i],
      p = k - s.ab,
      M = s.m[p],
      N = s.m[p + 1] ?? M,
      o = M ? lerp(s.o[p], s.o[p + 1] ?? (k < LETZT ? 0 : s.o[p]), u) : 0;
    if (o > 0.01) {
      e.style.transform = `matrix3d(${M.map((v, j) => lerp(v, N[j], u).toFixed(6))})`;
      e.style.opacity = o;
      e.style.visibility = 'visible';
    } else e.style.visibility = 'hidden';
  });
}
let gebaut = '';
async function baue() {
  const mass_ = [$('buehne').clientWidth, $('mass').offsetHeight, $('buehne').clientHeight, devicePixelRatio, guete].join();
  if (mass_ === gebaut) return;
  gebaut = mass_; // a phone's address bar reports a new size although nothing changed
  VW = $('buehne').clientWidth;
  VH = $('mass').offsetHeight;
  const ganz = $('buehne').clientHeight;
  art = VW / VH < 0.9 ? 'hoch' : 'quer';
  const a = art === 'hoch' ? 0.5 : 16 / 9;
  W = art === 'hoch' ? Math.min(VH * a, VW * 1.09) : Math.min(Math.max(VW, VH * a), Math.min(VW, VH * a) * (VW / VH > a ? 1.12 : 1.05));
  HH = W / a;
  const viel = KL ? 1.5e6 : 5e6;
  Q = Math.min(devicePixelRatio || 1, KL ? 1.75 : 2);
  if (VW * ganz * Q * Q > viel) Q = Math.sqrt(viel / VW / ganz);
  Q *= guete;
  ren.setPixelRatio(1);
  ren.setSize(Math.round(VW * Q), Math.round(ganz * Q), false);
  GU.mass.value.set($('bild').width, $('bild').height, (VH * Q) / 2, Math.hypot($('bild').width, $('bild').height) * 0.62);
  kam.fov = (2 * Math.atan((Math.tan(Math.PI / 12) * VH) / HH) * 180) / Math.PI;
  kam.aspect = VW / VH;
  if (ganz !== VH) kam.setViewOffset(VW, VH, 0, 0, VW, ganz);
  else kam.clearViewOffset();
  kam.updateProjectionMatrix(); // behind a phone's address bar the picture simply goes on
  const b = $('worte').style,
    k = HH / 900;
  b.width = (art === 'hoch' ? 450 : 1600) + 'px';
  b.height = '900px';
  b.transform = `translate(${(VW - W) / 2}px,${(VH - HH) / 2}px) scale(${k})`;
  b.perspective = S[art].spur.persp + 'px';
  $('worte').className = art;
  worte.forEach((e, i) => (e.style.width = S[art].spur.breite[i] + 'px'));
  await bahn(art);
  neu = true;
  wecke();
}

/* ---------- running ---------- */
// the last screen of #film is for the photos sliding over the picture
const strecke = () => $('film').offsetHeight - 2 * $('buehne').offsetHeight,
  geh = x => scrollTo(0, clamp(x / ENDE) * strecke()),
  ruhig = matchMedia('(prefers-reduced-motion:reduce)');
// Slow phone: a little less resolution. If that does not help (a phone in battery saver only ever draws 30 pictures a second), it goes back and stays.
let abschnitt = -2,
  wunsch = 0,
  probeLauf = 0,
  vorher = 0,
  fertig = Z.has('fest');
function tempoCheck(m) {
  if (fertig || wunsch || reihe) return;
  if (probeLauf) {
    if (--probeLauf) return;
    if (m > vorher * 0.9) {
      wunsch = Math.min(1, guete / 0.82);
      fertig = true;
      return;
    }
  }
  if (m > 24 && guete > 0.6) {
    vorher = m;
    wunsch = guete * 0.82;
  }
}
let laeuft = false,
  uhr = 0,
  neu = false,
  spielt = false,
  vorbei = false; // the photos cover the whole picture: nothing to draw, nothing to load
const zeiten = [];
function wecke() {
  if (!laeuft) {
    laeuft = true;
    uhr = 0;
    requestAnimationFrame(takt);
  }
}
function takt(ms) {
  const roh = uhr ? ms - uhr : 0,
    dt = Math.min(0.05, roh / 1000 || 1 / 60);
  uhr = ms;
  if (vorbei) {
    t = ziel;
    laeuft = false;
    return;
  }
  if (spielt) {
    t = ziel = Math.min(ENDE, t + dt * 0.3);
    geh(t);
    if (t >= ENDE) stopp();
  } else {
    const d = ziel - t;
    t = Math.abs(d) < 0.0004 || ruhig.matches ? ziel : t + d * (1 - Math.exp(-dt * 9));
  }
  if (spielt || Math.abs(ziel - t) > 0.004) heim = true;
  let b = 0;
  if (!zieht) {
    // after letting go it runs on a little and stays; scrolling on brings it back to the front
    for (let i = 0; i < 2; i++) {
      zug[i] += tempo[i] * dt;
      tempo[i] *= Math.exp(-dt * 3.2);
      if (Math.abs(tempo[i]) < 0.01) tempo[i] = 0;
    }
    if (heim) {
      zug[0] = ((((zug[0] + Math.PI) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI)) - Math.PI;
      zug = zug.map(x => (Math.abs(x) < 0.0005 ? 0 : x * Math.exp(-dt * 3.5)));
      tempo = [0, 0];
      if (!zug[0] && !zug[1]) heim = false;
    }
    zug[1] = clamp(zug[1], -1.2, 1.2);
    b = !!(tempo[0] || tempo[1] || heim);
  }
  for (let i = 0; i < 2; i++) {
    const d = maus[i] - blick[i];
    blick[i] = Math.abs(d) < 0.002 ? maus[i] : blick[i] + d * (1 - Math.exp(-dt * 5));
    b ||= blick[i] !== maus[i];
  }
  if (roh > 0) {
    zeiten.push(roh);
    if (zeiten.length > 45) {
      const m = [...zeiten].sort((a, b) => a - b)[22];
      zeiten.length = 0;
      tempoCheck(m);
    }
  }
  const ab = Math.floor(t - T0 - 0.02);
  if (ab !== abschnitt && ((abschnitt = ab), wunsch)) {
    guete = wunsch;
    wunsch = 0;
    probeLauf = 2;
    baue();
  } // only while the colour floods the picture, where nobody sees it
  neu = false;
  zeichne(dt);
  if (spielt || t !== ziel || b || neu) requestAnimationFrame(takt);
  else {
    laeuft = false;
    zeiten.length = 0;
  }
}
const de = () => document.documentElement.lang === 'de',
  schilder = () => {
    $('spiel').textContent = spielt ? (de() ? 'Anhalten' : 'Pause') : de() ? 'Auto-Scroll' : 'Auto-scroll';
    $('sprache').textContent = de() ? 'English' : 'Deutsch';
    $('sprache').lang = de() ? 'en' : 'de';
  };
function stopp() {
  if (spielt) {
    spielt = false;
    ziel = t;
    schilder();
    wecke();
  }
}
$('spiel').onclick = () => {
  if (spielt) return stopp();
  if (t > ENDE - 0.05) {
    t = ziel = 0;
    geh(0);
  }
  spielt = true;
  schilder();
  wecke();
};
$('sprache').onclick = () => {
  document.documentElement.lang = de() ? 'en' : 'de';
  schilder();
};
const lage = () => document.body.classList.toggle('vorbei', (vorbei = scrollY > strecke() + $('buehne').offsetHeight * 0.95));
addEventListener(
  'scroll',
  () => {
    lage();
    if (!spielt) {
      ziel = clamp(scrollY / strecke()) * ENDE;
      wecke();
    }
  },
  { passive: true },
);
addEventListener('resize', baue);
addEventListener('wheel', stopp, { passive: true });
addEventListener(
  'touchstart',
  e => {
    if (!e.target.closest('#leiste')) stopp();
  },
  { passive: true },
);
const buehne = $('buehne');
let letzte = 0;
buehne.addEventListener('pointerdown', e => {
  if (e.button || e.pointerType !== 'mouse') return;
  zieht = [e.clientX, e.clientY];
  tempo = [0, 0];
  heim = false;
  letzte = e.timeStamp;
  buehne.setPointerCapture(e.pointerId);
  buehne.classList.add('zieht');
});
buehne.addEventListener('pointermove', e => {
  if (!zieht) return;
  const k = 5.2 / Math.min(VW, VH * 1.4),
    dx = (e.clientX - zieht[0]) * k,
    dy = (e.clientY - zieht[1]) * k,
    d = Math.max(0.004, (e.timeStamp - letzte) / 1000);
  zieht = [e.clientX, e.clientY];
  letzte = e.timeStamp;
  zug[0] += dx;
  zug[1] = clamp(zug[1] + dy, -1.2, 1.2);
  tempo = [lerp(tempo[0], dx / d, 0.4), lerp(tempo[1], dy / d, 0.4)].map(x => clamp(x, -9, 9));
  neu = true;
  wecke();
});
for (const n of ['pointerup', 'pointercancel'])
  buehne.addEventListener(n, e => {
    if (!zieht) return;
    zieht = null;
    if (ruhig.matches || e.timeStamp - letzte > 90) tempo = [0, 0];
    buehne.classList.remove('zieht');
    neu = true;
    wecke();
  });
addEventListener('keydown', e => {
  if (/^(ArrowUp|ArrowDown|Page|Home|End)/.test(e.key)) stopp();
  const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
  if (d) {
    heim = false;
    tempo[0] = d * 1.6;
    wecke();
  }
});
addEventListener('pointermove', e => {
  if (e.pointerType === 'mouse' && !zieht && !ruhig.matches) {
    maus = [clamp((e.clientX / VW) * 2 - 1, -1, 1), clamp((e.clientY / VH) * 2 - 1, -1, 1)];
    wecke();
  }
});
document.documentElement.addEventListener('pointerleave', () => {
  maus = [0, 0];
  wecke();
});
{
  let u;
  const zeig = () => {
    document.body.classList.remove('still');
    clearTimeout(u);
    u = setTimeout(() => document.body.classList.add('still'), 3500);
  };
  for (const n of ['click', 'keydown', 'touchend']) addEventListener(n, zeig, { passive: true });
  addEventListener('pointermove', e => e.pointerType === 'mouse' && zeig());
  zeig();
}
$('leiste').addEventListener('click', e => {
  if (e.detail) document.activeElement.blur();
});
// dots on the right: where we are, and a way to jump there
const punkte = [...document.querySelectorAll('#punkte button')];
let nameUhr = 0;
const nameAn = b => {
  clearTimeout(nameUhr);
  punkte.forEach(p => p.classList.toggle('name', p === b));
};
punkte.forEach((b, i) => {
  b.onclick = () => {
    if (spielt) stopp();
    geh(start(i) + 0.6);
    nameAn(b);
    nameUhr = setTimeout(nameAn, 1600);
  }; // the name shows briefly after a tap; with a mouse also while it rests on the dot
  b.onpointerenter = e => {
    if (e.pointerType === 'mouse') nameAn(b);
  };
  b.onpointerleave = e => {
    if (e.pointerType === 'mouse') nameAn();
  };
});
document.querySelector('#leiste a').onclick = stopp;
schilder();
lage();
t = ziel = clamp(scrollY / strecke()) * ENDE;
await baue();
weiter(0.88);
for (const p of P)
  if (p.n) {
    await grundform(p);
    weiter(0.88 + (0.12 * (P.indexOf(p) + 1)) / P.length);
  }
signal.throwIfAborted();
document.body.classList.add('da');
neu = true;
wecke();
// afterwards the rest is fetched quietly, in the order of the film, so that it is there before it is needed
// (phones wait until somebody scrolls: who only wants to see the photos should not pay for the rest)
const vorladen = async () => {
  for (const p of P) if (p.e.da && !vorbei) await blob(p.e.name + '.bin').catch(() => {});
};
if (!navigator.connection?.saveData) {
  if (!KL) vorladen();
  else {
    const los = () => {
      if (vorbei || ziel < 0.1) return;
      removeEventListener('scroll', los);
      vorladen();
    };
    addEventListener('scroll', los, { passive: true });
  }
}
// for the checking scripts only (?fest)
if (Z.has('fest'))
  self.probe = {
    schwach: m => tempoCheck(m),
    scharf: () => (fertig = false),
    guete: () => [guete, wunsch, fertig, Q],
    geh: x => {
      t = ziel = x;
      geh(x);
      zeichne();
    },
    bereit: async x => {
      t = ziel = x;
      geh(x);
      zeichne();
      for (let k = 0; k < 400; k++) {
        const i = clamp(Math.floor(x - T0 + 0.1), 0, 6);
        if (!P[i].e.da || (P[i].halb && !P[i].laedt)) break;
        await new Promise(r => setTimeout(r, 50));
      }
      P.forEach(p => (p.auf = 1));
      t = ziel = x;
      zeichne();
    },
    ren,
    blick: (a, b) => {
      maus = [a, b];
      blick = [a, b];
      zeichne();
    },
    zug: (a, b) => {
      zug = [a, b];
      tempo = [0, 0];
      zeichne();
    },
    wo: () => [...zug],
    farbe: () => {
      zeichne();
      const q = ren.getContext(),
        b = new Uint8Array(4);
      q.readPixels(3, $('bild').height >> 1, 1, 1, q.RGBA, q.UNSIGNED_BYTE, b);
      return [...b];
    },
    stand: () => ({
      t,
      art,
      KL,
      geladen: P.map(p => +!!p.halb).join(''),
      ...ren.info.render,
      ...ren.info.memory,
      prog: ren.info.programs.length,
    }),
  };
