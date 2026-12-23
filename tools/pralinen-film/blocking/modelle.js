// Procedural models: pralines (cut in two along z = 0), toppings,
// loose ingredients, cellophane bag and ribbon. No external assets.
import * as T from './vendor/three.module.min.js';

/* ---------- noise ---------- */
const fract = x => x - Math.floor(x);
const hash = (x, y, z) => fract(Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453);
const mix = (a, b, t) => a + (b - a) * t;
export function noise(x, y, z) {
  const X = Math.floor(x),
    Y = Math.floor(y),
    Z = Math.floor(z);
  let u = x - X,
    v = y - Y,
    w = z - Z;
  u = u * u * (3 - 2 * u);
  v = v * v * (3 - 2 * v);
  w = w * w * (3 - 2 * w);
  return (
    mix(
      mix(mix(hash(X, Y, Z), hash(X + 1, Y, Z), u), mix(hash(X, Y + 1, Z), hash(X + 1, Y + 1, Z), u), v),
      mix(mix(hash(X, Y, Z + 1), hash(X + 1, Y, Z + 1), u), mix(hash(X, Y + 1, Z + 1), hash(X + 1, Y + 1, Z + 1), u), v),
      w,
    ) *
      2 -
    1
  );
}
export function rng(seed) {
  let s = seed;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
}

/* ---------- material: physical + object-space bump, specks, powder ---------- */
const GLSL_NOISE = `
  float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  const mat3 DREH = mat3(.36,.48,-.8, -.8,.6,0., .48,.64,.6);
  float n3(vec3 x){ x = DREH * x + 57.31; vec3 i = floor(x), f = fract(x); f = f*f*(3.-2.*f);
    return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
export function stoff({
  color,
  rough = 0.5,
  coat = 0,
  coatRough = 0.3,
  bump = 0,
  scale = 8,
  speck = color,
  speckAmt = 0,
  speckScale = 10,
  powder = 0,
  glow = 0,
  ...rest
}) {
  const m = new T.MeshPhysicalMaterial({ color, roughness: rough, clearcoat: coat, clearcoatRoughness: coatRough, ...rest });
  if (glow) {
    m.emissive = new T.Color(color);
    m.emissiveIntensity = glow;
  }
  const u = {
    uBump: { value: bump },
    uScale: { value: scale },
    uSpeck: { value: new T.Color(speck) },
    uSpeckAmt: { value: speckAmt },
    uSpeckScale: { value: speckScale },
    uPowder: { value: powder },
  };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vO;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvO = position;');
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>
      varying vec3 vO; uniform mat3 normalMatrix;
      uniform float uBump, uScale, uSpeckAmt, uSpeckScale, uPowder; uniform vec3 uSpeck;
      float gPow = 0.;
      ${GLSL_NOISE}
      float hoehe(vec3 p){ float a = n3(p * uScale) + .5 * n3(p * uScale * 2.7);
        a += .3 * n3(DREH * p * uScale * 5.3); return a + gPow * 3. * n3(p * 26.); }`,
      )
      .replace(
        '#include <color_fragment>',
        `#include <color_fragment>
        if (uSpeckAmt > 0.) { float k = n3(vO * uSpeckScale) * .6 + n3(DREH * vO * uSpeckScale * 2.3) * .28 + n3(vO * uSpeckScale * 5.9) * .12;
          diffuseColor.rgb = mix(diffuseColor.rgb, uSpeck, smoothstep(.54, .7, k) * uSpeckAmt);
          diffuseColor.rgb *= .9 + .2 * n3(vO * 3.); }
        if (uPowder > 0.) {
          float edge = smoothstep(-.35, .75, vO.y + .35 * (n3(vO * 3.) - .5));
          gPow = edge * smoothstep(.62 - edge * .5, .72 - edge * .3, n3(vO * 21.)) * uPowder;
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.155, .036, .014) * (.6 + .9 * n3(vO * 40.)), gPow); }`,
      )
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .95, gPow);')
      .replace(
        '#include <normal_fragment_maps>',
        `#include <normal_fragment_maps>
        if (uBump > 0.) {
          float fade = 1. - smoothstep(.25, .9, length(fwidth(vO)) * uScale * 1.5);
          float e = .25 / uScale, h0 = hoehe(vO);
          vec3 g = vec3(hoehe(vO + vec3(e,0,0)), hoehe(vO + vec3(0,e,0)), hoehe(vO + vec3(0,0,e))) - h0;
          g = normalMatrix * (g / e) * uBump * fade;
          normal = normalize(normal - (g - dot(g, normal) * normal)); }`,
      )
      .replace(
        '#include <clearcoat_normal_fragment_begin>',
        '#include <clearcoat_normal_fragment_begin>\n#ifdef USE_CLEARCOAT\nclearcoatNormal = normalize(mix(clearcoatNormal, normal, .8));\n#endif',
      );
  };
  m.customProgramCacheKey = () => 'stoff';
  return m;
}

/* ---------- star-shaped bodies: F(x,y,z of a unit direction) -> radius ---------- */
function normalAt(F, p, out) {
  const g = (x, y, z) => {
    const l = Math.hypot(x, y, z) || 1e-6;
    return l - F(x / l, y / l, z / l);
  };
  const e = 0.012,
    [x, y, z] = p;
  out.set(g(x + e, y, z) - g(x - e, y, z), g(x, y + e, z) - g(x, y - e, z), g(x, y, z + e) - g(x, y, z - e)).normalize();
}
function geo(pos, nor, idx) {
  const b = new T.BufferGeometry();
  b.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  b.setAttribute('normal', new T.Float32BufferAttribute(nor, 3));
  if (idx) b.setIndex(idx);
  return b;
}
export function ganz(F, detail = 12) {
  const b = new T.IcosahedronGeometry(1, detail),
    P = b.attributes.position,
    N = b.attributes.normal,
    n = new T.Vector3();
  for (let i = 0; i < P.count; i++) {
    const v = new T.Vector3().fromBufferAttribute(P, i).normalize(),
      r = F(v.x, v.y, v.z);
    v.multiplyScalar(r);
    normalAt(F, [v.x, v.y, v.z], n);
    P.setXYZ(i, v.x, v.y, v.z);
    N.setXYZ(i, n.x, n.y, n.z);
  }
  b.deleteAttribute('uv');
  return b;
}
// One half. s = -1: behind the cut (keeps facing the viewer), s = 1: in front.
function halb(F, s, seg = 112, rings = 44) {
  const pos = [],
    nor = [],
    idx = [],
    n = new T.Vector3();
  for (let j = 0; j <= rings; j++)
    for (let i = 0; i <= seg; i++) {
      const a = (i / seg) * Math.PI * 2,
        f = ((j / rings) * Math.PI) / 2;
      const d = [Math.cos(a) * Math.sin(f), Math.sin(a) * Math.sin(f), s * Math.cos(f)],
        r = F(...d);
      const p = d.map(c => c * r);
      normalAt(F, p, n);
      pos.push(...p);
      nor.push(n.x, n.y, n.z);
      if (j < rings && i < seg) {
        const q = j * (seg + 1) + i,
          w = q + seg + 1;
        s > 0 ? idx.push(q, w, q + 1, q + 1, w, w + 1) : idx.push(q, q + 1, w, q + 1, w + 1, w);
      }
    }
  return geo(pos, nor, idx);
}
// The cut face between two inner fractions of the outline (absolute wall thickness).
function schnitt(F, s, wall, part, seg = 112) {
  const pos = [],
    nor = [],
    idx = [];
  const rows = part === 'wand' ? [0, 0.5, 1] : part === 'voll' ? [0, 0.5, 1] : [0, 0.2, 0.4, 0.6, 0.8, 0.93, 1];
  rows.forEach((k, j) => {
    for (let i = 0; i <= seg; i++) {
      const a = (i / seg) * Math.PI * 2,
        c = Math.cos(a),
        q = Math.sin(a),
        R = F(c, q, 0);
      const w = wall * (1 + 0.35 * noise(c * 2.2 + 5, q * 2.2, wall * 40));
      const r = part === 'wand' ? mix(R - w, R, k) : part === 'voll' ? R * k : (R - w) * k;
      // the filling stands a hair proud of the wall, with a soft rounded rim
      const dome = part === 'kern' ? 0.028 * (1 - k ** 8) + 0.012 * noise(c * r * 5, q * r * 5, 2) * (1 - k ** 8) : 0;
      pos.push(c * r, q * r, -s * dome);
      nor.push(part === 'kern' && k === 1 ? c * 0.5 : 0, part === 'kern' && k === 1 ? q * 0.5 : 0, -s);
      if (j < rows.length - 1 && i < seg) {
        const p = j * (seg + 1) + i,
          t = p + seg + 1;
        s < 0 ? idx.push(p, t, p + 1, p + 1, t, t + 1) : idx.push(p, p + 1, t, p + 1, t + 1, t);
      }
    }
  });
  return geo(pos, nor, idx);
}
// ray/implicit radius for bodies given as a signed distance
const strahl = sdf => (x, y, z) => {
  let a = 0,
    b = 3.2;
  for (let i = 0; i < 22; i++) {
    const m = (a + b) / 2;
    sdf(x * m, y * m, z * m) < 0 ? (a = m) : (b = m);
  }
  return (a + b) / 2;
};
const rbox = (x, y, z, a, b, c, r) => {
  const X = Math.abs(x) - a + r,
    Y = Math.abs(y) - b + r,
    Z = Math.abs(z) - c + r;
  return Math.hypot(Math.max(X, 0), Math.max(Y, 0), Math.max(Z, 0)) + Math.min(Math.max(X, Y, Z), 0) - r;
};

/* ---------- shapes ---------- */
const kugel = seed => (x, y, z) => 1 + 0.012 * noise(x * 1.7 + seed, y * 1.7, z * 1.7) - (y < -0.86 ? (-0.86 - y) * 0.9 : 0);
const fuss = seed => (x, y, z) => {
  // the puddle the praline set on: thin, ragged, slightly squared
  const a = Math.atan2(z, x),
    R = 0.66 + 0.16 * noise(Math.cos(a) * 1.6 + seed, Math.sin(a) * 1.6, seed) + 0.07 * noise(Math.cos(a) * 5, Math.sin(a) * 5, seed);
  return y > 0 ? 1 / (Math.hypot(x, z) / R + y / 0.2) : 1 / Math.pow(Math.pow(Math.hypot(x, z) / R, 3) + Math.pow(-y / 0.09, 3), 1 / 3);
};
const raute = strahl(
  (x, y, z) => rbox(x + 0.42 * z, y + 0.03 * Math.cos(x * 2), z, 1.22, 0.36, 0.82, 0.17) + 0.02 * noise(x * 2, y * 2, z * 2 + 4),
);
const quader = strahl((x, y, z) => {
  const k = 1 + 0.13 * (y + 0.55);
  return (
    rbox(x * k, y - 0.05 * Math.cos(x * 1.6) * Math.cos(z * 1.6), z * k, 0.98, 0.6, 0.95, 0.26) + 0.022 * noise(x * 2 + 3, y * 2, z * 2)
  );
});
const mandel =
  (L = 0.52) =>
  (x, y, z) => {
    // pointed at +x
    const t = 1 - 0.2 * x,
      r = 1 / Math.sqrt((x / L) ** 2 + (y / (0.27 * t)) ** 2 + (z / (0.35 * t)) ** 2);
    const a = Math.atan2(z, y);
    return r * (1 + 0.022 * Math.sin(a * 13 + x * 2) + 0.02 * noise(x * 6, y * 6, z * 6));
  };
const pistazie = (x, y, z) =>
  (1 / Math.sqrt((x / 0.44) ** 2 + (y / 0.22) ** 2 + (z / 0.27) ** 2)) * (1 + 0.05 * noise(x * 3, y * 3, z * 3) - 0.06 * x);
const brocken =
  (seed, r = 1, k = 0.3) =>
  (x, y, z) =>
    r * (1 + k * noise(x * 1.7 + seed, y * 1.7, z * 1.7) + k * 0.5 * noise(x * 4 + seed, y * 4, z * 4));

/* ---------- materials ---------- */
const M = {
  schoko: () =>
    stoff({
      color: '#2b1209',
      rough: 0.36,
      coat: 0.28,
      coatRough: 0.3,
      bump: 0.012,
      scale: 5,
      sheen: 0.35,
      sheenColor: '#8a4a22',
      sheenRoughness: 0.55,
    }),
  wand: stoff({ color: '#381a0d', rough: 0.62, bump: 0.012, scale: 9, specularIntensity: 0.25 }),
  himbeere: stoff({
    color: '#c4152c',
    rough: 0.5,
    coat: 0.35,
    bump: 0.09,
    scale: 14,
    speck: '#ee5a5a',
    speckAmt: 0.5,
    speckScale: 9,
    glow: 0.1,
  }),
  kristall: stoff({ color: '#b4620a', rough: 0.08, coat: 1, coatRough: 0.04, glow: 0.18 }),
  broesel: stoff({ color: '#c08040', rough: 0.9, bump: 0.16, scale: 5, speck: '#7c4417', speckAmt: 0.8, speckScale: 3, glow: 0.05 }),
  nuss: stoff({ color: '#d6ac74', rough: 0.75, bump: 0.09, scale: 9, speck: '#9a6634', speckAmt: 0.7, speckScale: 6 }),
  mandelhaut: stoff({ color: '#94542a', rough: 0.72, bump: 0.03, scale: 14, speck: '#6c3411', speckAmt: 0.7, speckScale: 11 }),
  mandelkern: stoff({ color: '#f0ddb8', rough: 0.6, bump: 0.03, scale: 14 }),
  pistazie: stoff({ color: '#a7a83a', rough: 0.55, coat: 0.15, bump: 0.02, scale: 7, speck: '#7f5a4a', speckAmt: 0.75, speckScale: 5 }),
  pistazienkern: stoff({ color: '#d3d655', rough: 0.5, bump: 0.04, scale: 12, glow: 0.06 }),
  bohne: stoff({ color: '#3d1c0d', rough: 0.38, coat: 0.3, bump: 0.04, scale: 9 }),
  zimt: stoff({ color: '#9b4f22', rough: 0.85, bump: 0.03, scale: 11, speck: '#5f2a0e', speckAmt: 0.7, speckScale: 8, side: T.DoubleSide }),
  anis: stoff({ color: '#6e2f13', rough: 0.7, bump: 0.035, scale: 14, speck: '#3a1606', speckAmt: 0.6, speckScale: 12 }),
  kern: stoff({ color: '#1d0f0a', rough: 0.18, coat: 1, coatRough: 0.08 }),
  fruchtschale: stoff({ color: '#5a2140', rough: 0.55, coat: 0.2, bump: 0.08, scale: 9, speck: '#8d4a4a', speckAmt: 0.5, speckScale: 5 }),
  fruchtweiss: stoff({ color: '#f7dfcf', rough: 0.8, bump: 0.04, scale: 12 }),
  fruchtfleisch: stoff({ color: '#f3a30c', rough: 0.15, coat: 1, coatRough: 0.08, bump: 0.2, scale: 5, glow: 0.18 }),
  haselnuss: stoff({ color: '#8f4a1c', rough: 0.4, coat: 0.25, bump: 0.008, scale: 8, speck: '#b9783a', speckAmt: 0.45, speckScale: 3 }),
};
const mesh = (g, m) => {
  const o = new T.Mesh(g, m);
  o.castShadow = o.receiveShadow = true;
  return o;
};

/* ---------- pralines ---------- */
function streu(n, seed, test) {
  // scattered points on the dome, denser towards the top
  const r = rng(seed),
    out = [];
  while (out.length < n) {
    const a = r() * Math.PI * 2,
      f = test(r(), r);
    out.push([Math.cos(a) * Math.sin(f), Math.cos(f), Math.sin(a) * Math.sin(f), r(), r(), r()]);
  }
  return out;
}
function verteilt(halves, geoFn, mat, pts, size, lift) {
  [
    [-1, halves[0]],
    [1, halves[1]],
  ].forEach(([s, g]) => {
    const own = pts.filter(p => (p[2] < 0 ? -1 : 1) === s);
    if (!own.length) return;
    const im = new T.InstancedMesh(geoFn, mat, own.length),
      o = new T.Object3D();
    im.castShadow = im.receiveShadow = true;
    own.forEach((p, i) => {
      const k = size(p);
      o.position.set(p[0], p[1], p[2]).multiplyScalar(1 + lift(p, k));
      // keep grains clear of the cut so none pokes through the face
      if (Math.abs(o.position.z) < k * 0.8) o.position.z = s * k * 0.8;
      o.rotation.set(p[3] * 6, p[4] * 6, p[5] * 6);
      o.scale.set(k, k * (0.7 + p[4] * 0.5), k * (0.7 + p[5] * 0.6));
      o.updateMatrix();
      im.setMatrixAt(i, o.matrix);
    });
    g.add(im);
  });
}
export function praline(s, i) {
  const root = new T.Group(),
    hinten = new T.Group(),
    vorne = new T.Group(),
    H = [hinten, vorne];
  root.add(hinten, vorne);
  const rund = i < 5,
    F = rund ? kugel(i * 7 + 1) : i === 5 ? raute : quader,
    schoko = M.schoko();
  if (s.id === 'kaffee') {
    schoko.dispose();
  }
  const haut = s.id === 'kaffee' ? stoff({ color: '#2b1209', rough: 0.4, coat: 0.1, bump: 0.045, scale: 7, powder: 1 }) : schoko;
  const marzipan = i > 4;
  const kern = stoff({
    color: s.fuellung,
    rough: marzipan ? 0.74 : i < 2 ? 0.3 : 0.5,
    coat: marzipan ? 0 : i < 2 ? 0.22 : 0.08,
    coatRough: 0.25,
    bump: marzipan ? 0.09 : 0.035,
    scale: marzipan ? 13 : 6,
    speck: s.sprenkel,
    speckAmt: marzipan ? 0.55 : 0.5,
    speckScale: marzipan ? 13 : 9,
    glow: 0.12,
    specularIntensity: 0.22,
  });
  const teil = (Fn, mat, innen, wall, x = 0, y = 0, rz = 0) =>
    H.forEach((g, h) => {
      const sd = h ? 1 : -1;
      const grp = new T.Group();
      grp.position.set(x, y, Fn === F ? 0 : -sd * 0.014);
      grp.rotation.z = rz;
      grp.add(mesh(halb(Fn, sd), mat));
      if (wall) grp.add(mesh(schnitt(Fn, sd, wall, 'wand'), M.wand), mesh(schnitt(Fn, sd, wall, 'kern'), innen));
      else grp.add(mesh(schnitt(Fn, sd, 0.1, 'voll'), innen));
      g.add(grp);
    });
  teil(F, haut, kern, rund ? 0.085 : 0.075);
  if (rund) teil(fuss(i * 3 + 2), schoko, M.wand, 0, i % 2 ? 0.06 : -0.05, -0.93);
  let top = 1;
  if (s.id === 'himbeer') {
    teil(brocken(3, 0.2, 0.5), M.himbeere, M.himbeere, 0, -0.02, 1.07);
    teil(brocken(9, 0.13, 0.5), M.himbeere, M.himbeere, 0, 0.19, 1.03);
    top = 1.15;
  }
  if (s.id === 'maracuja')
    verteilt(
      H,
      new T.BoxGeometry(1, 0.75, 0.8),
      M.kristall,
      streu(13, 41, r => 0.04 + r * 0.4),
      p => 0.085 + p[3] * 0.055,
      () => 0.035,
    );
  if (s.id === 'kaffee')
    verteilt(
      H,
      ganz(brocken(2), 1),
      stoff({ color: '#5c2412', rough: 1 }),
      streu(420, 17, r => Math.sqrt(r) * 1.25),
      p => 0.008 + p[3] * 0.013,
      () => 0.002,
    );
  if (s.id === 'lebkuchen') {
    verteilt(
      H,
      ganz(brocken(5, 1, 0.5), 3),
      M.broesel,
      streu(150, 23, r => r ** 1.4 * 1.25),
      p => 0.022 + p[3] ** 3 * 0.085,
      (p, k) => k * 0.5,
    );
    verteilt(
      H,
      ganz(brocken(8, 1, 0.5), 4),
      M.broesel,
      streu(16, 91, r => r * 0.34),
      p => 0.07 + p[3] * 0.07,
      p => 0.06 + p[4] * 0.13,
    );
    top = 1.15;
  }
  if (s.id === 'nougat') {
    teil(brocken(14, 0.19, 0.45), M.nuss, M.mandelkern, 0, 0.02, 1.06);
    top = 1.12;
  }
  if (s.id === 'mandel-marzipan') {
    teil(mandel(0.56), M.mandelhaut, M.mandelkern, 0.03, -0.02, 0.53, 0.02);
    top = 0.62;
  }
  if (s.id === 'pistazien-marzipan') {
    teil(pistazie, M.pistazie, M.pistazienkern, 0.02, -0.08, 0.7, 0.04);
    top = 0.78;
  }
  const anker = { oben: new T.Object3D(), huelle: new T.Object3D(), innen: new T.Object3D() };
  const rx = F(-1, 0, 0);
  anker.oben.position.set(-0.08, top, 0.02);
  anker.huelle.position.set(-F(-0.94, 0.34, 0) * 0.9, F(-0.94, 0.34, 0) * 0.33, 0.02);
  anker.innen.position.set(-rx * 0.5, rund ? -0.25 : -0.12, 0.04);
  hinten.add(...Object.values(anker));
  return { root, hinten, vorne, anker, rund, r: rund ? 1 : i === 5 ? 0.85 : 0.95 };
}

/* ---------- loose ingredients that spill out when a praline opens ---------- */
const einmal = fn => {
  let g;
  return () => (g ??= fn());
};
const vorlage = {
  himbeere: einmal(() => {
    const g = new T.Group(),
      r = rng(5),
      dr = new T.SphereGeometry(1, 14, 10),
      rows = [
        [0.0, 1, 0.5],
        [0.16, 6, 0.43],
        [0.28, 9, 0.27],
        [0.345, 11, 0.09],
        [0.37, 12, -0.1],
        [0.36, 11, -0.28],
        [0.31, 10, -0.44],
      ];
    const n = rows.reduce((a, b) => a + b[1], 0),
      im = new T.InstancedMesh(dr, stoff({ color: '#d01c3c', rough: 0.42, coat: 0.5, coatRough: 0.25, glow: 0.12 }), n),
      o = new T.Object3D();
    let k = 0;
    rows.forEach(([R, c, y], j) => {
      for (let i = 0; i < c; i++) {
        const a = ((i + j * 0.5) / c) * Math.PI * 2;
        o.position.set(Math.cos(a) * R, y + (r() - 0.5) * 0.03, Math.sin(a) * R);
        o.scale.set(0.108 + r() * 0.015, 0.1, 0.108 + r() * 0.015);
        o.updateMatrix();
        im.setMatrixAt(k++, o.matrix);
      }
    });
    im.castShadow = im.receiveShadow = true;
    g.add(im, mesh(new T.SphereGeometry(0.27, 16, 12), M.himbeere));
    g.children[1].scale.y = 1.35;
    return g;
  }),
  maracuja: einmal(() => {
    const g = new T.Group(),
      F = (x, y, z) => 0.62 * (1 + 0.02 * noise(x * 3, y * 3, z * 3)),
      r = rng(8);
    g.add(
      mesh(halb(F, -1, 64, 24), M.fruchtschale),
      mesh(schnitt(F, -1, 0.1, 'wand', 64), M.fruchtweiss),
      mesh(schnitt(F, -1, 0.1, 'kern', 64), M.fruchtfleisch),
    );
    const sg = ganz((x, y, z) => 1 / Math.sqrt((x / 0.075) ** 2 + (y / 0.05) ** 2 + (z / 0.035) ** 2), 4);
    for (let i = 0; i < 15; i++) {
      const a = i * 2.4,
        R = 0.43 * Math.sqrt((i + 0.5) / 15);
      const pulp = mesh(new T.SphereGeometry(0.1, 14, 10), M.fruchtfleisch);
      pulp.scale.set(1.15, 0.85, 0.7);
      const se = mesh(sg, M.kern);
      pulp.position.set(Math.cos(a) * R, Math.sin(a) * R, 0.02);
      pulp.rotation.z = se.rotation.z = a;
      se.position.copy(pulp.position).setZ(0.075 + r() * 0.02);
      g.add(pulp, se);
    }
    return g;
  }),
  bohne: einmal(() =>
    mesh(
      ganz((x, y, z) => {
        const r = 1 / Math.sqrt((x / 0.42) ** 2 + (y / 0.3) ** 2 + (z / (z > 0 ? 0.14 : 0.24)) ** 2);
        const d = Math.abs(y * r - 0.035 * Math.sin(x * r * 8));
        return z > 0 ? r * (1 - 0.42 * Math.exp(-((d / 0.035) ** 2))) : r;
      }, 40),
      M.bohne,
    ),
  ),
  zimt: einmal(() => {
    const g = new T.Group();
    [1, -1].forEach(sg => {
      const p = [];
      for (let i = 0; i <= 40; i++) {
        const a = (i / 40) * Math.PI * 2.7,
          R = 0.15 - (i / 40) * 0.085;
        p.push([Math.cos(a) * R * sg + sg * 0.125, Math.sin(a) * R + 0.125]);
      }
      const pos = [],
        idx = [];
      p.forEach(([x, y], i) => {
        for (let j = 0; j <= 12; j++)
          pos.push(
            x * (1 + 0.06 * noise(j, i * 0.2, 1)),
            y * (1 + 0.06 * noise(j, i * 0.2, 4)),
            (j / 12 - 0.5) * 1.7 + 0.03 * noise(i * 0.7, j ? 9 : 2, sg),
          );
      });
      for (let i = 0; i < 40; i++)
        for (let j = 0; j < 12; j++) {
          const a = i * 13 + j;
          idx.push(a, a + 13, a + 1, a + 1, a + 13, a + 14);
        }
      const b = new T.BufferGeometry();
      b.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
      b.setIndex(idx);
      b.computeVertexNormals();
      g.add(mesh(b, M.zimt));
    });
    return g;
  }),
  anis: einmal(() => {
    const g = new T.Group(),
      r = rng(3);
    const boot = ganz((x, y, z) => {
      const q = 1 / Math.sqrt((x / 0.3) ** 2 + (y / (0.115 * (1 + 0.5 * x))) ** 2 + (z / 0.1) ** 2);
      return z > 0 ? q * (1 - 0.55 * Math.exp(-(((y * q) / 0.045) ** 2))) : q;
    }, 16);
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2,
        p = new T.Group();
      p.rotation.z = a;
      const b = mesh(boot, M.anis);
      b.position.x = 0.3;
      b.rotation.y = -0.16;
      b.scale.setScalar(0.92 + r() * 0.2);
      const s = mesh(new T.SphereGeometry(0.06, 12, 8), M.kern);
      s.scale.set(1.3, 0.75, 0.7);
      s.position.set(0.36, 0, 0.06);
      p.add(b, s);
      g.add(p);
    }
    return g;
  }),
  haselnuss: einmal(() => {
    const g = new T.Group();
    g.add(
      mesh(
        ganz((x, y, z) => 0.4 * (1 + 0.16 * Math.max(0, y) ** 7 + 0.005 * Math.sin(Math.atan2(z, x) * 16)), 14),
        M.haselnuss,
      ),
    );
    const c = mesh(
      ganz((x, y, z) => (1 / Math.sqrt((Math.hypot(x, z) / 0.3) ** 2 + (y / 0.1) ** 2)) * (1 + 0.03 * noise(x * 6, y * 6, z * 6)), 8),
      M.nuss,
    );
    c.position.y = -0.325;
    g.add(c);
    return g;
  }),
  mandel: einmal(() => mesh(ganz(mandel(0.6), 22), M.mandelhaut)),
  pistazie: einmal(() => mesh(ganz(pistazie, 16), M.pistazie)),
};
const dazu = {
  himbeer: ['himbeere'],
  maracuja: ['maracuja'],
  kaffee: ['bohne'],
  lebkuchen: ['anis', 'zimt'],
  nougat: ['haselnuss'],
  'mandel-marzipan': ['mandel'],
  'pistazien-marzipan': ['pistazie'],
};
export function zutaten(s, i) {
  const r = rng(100 + i * 13),
    n = s.id === 'maracuja' ? 5 : s.id === 'kaffee' ? 11 : 7,
    g = new T.Group();
  // ring around the praline; the left middle stays free for the text and pointer lines
  const w = [1.35, 0.35, -0.45, -1.2, -2.0, 0.95, 2.2, -0.05, -1.6, 1.75, -0.85];
  for (let k = 0; k < n; k++) {
    const o = vorlage[dazu[s.id][k % dazu[s.id].length]]().clone(),
      a = w[k] + (r() - 0.5) * 0.25,
      R = 2.25 + r() * 0.7;
    o.userData = {
      ziel: new T.Vector3(Math.cos(a) * R * 1.12, Math.sin(a) * R * 0.82, -2.6 + r() * 2.7),
      spin: [r() * 6, r() * 6, r() * 6],
      v: 0.15 + r() * 0.25,
      k: 0.68 + r() * 0.42,
    };
    g.add(o);
  }
  return g;
}

/* ---------- cellophane bag ---------- */
export const BAG = { a: 2.65, d: 1.95, hals: 5.9 };
function huelleForm(offen) {
  const U = 180,
    V = 90,
    pos = [];
  const se = (a, n) => [
    Math.sign(Math.cos(a)) * Math.abs(Math.cos(a)) ** (2 / n),
    Math.sign(Math.sin(a)) * Math.abs(Math.sin(a)) ** (2 / n),
  ];
  for (let j = 0; j <= V; j++)
    for (let i = 0; i <= U; i++) {
      const v = j / V,
        a = (i / U) * Math.PI * 2,
        c = Math.cos(a),
        q = Math.sin(a);
      if (v < 0.08) {
        const k = v / 0.08,
          [x, z] = se(a, 3.6);
        pos.push(x * BAG.a * k, 0.02 * noise(x * 3, z * 3, 1), z * BAG.d * k);
        continue;
      }
      const t = (v - 0.08) / 0.92,
        y = t * 7.6;
      let rx, rz, pleat, n;
      const st = (e0, e1, x) => {
        x = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
        return x * x * (3 - 2 * x);
      };
      if (offen) {
        rx = BAG.a * (1 + 0.1 * st(3, 7.3, y));
        rz = BAG.d * (1 + 0.28 * st(3, 7.3, y));
        pleat = 0.03 + 0.05 * st(4, 7.3, y);
        n = 3.4 - st(3, 7.3, y) * 1.1;
      } else {
        const g = st(3.9, BAG.hals, y),
          f = st(BAG.hals, 7.6, y);
        rx = mix(BAG.a, 0.24, g) + f * 1.35;
        rz = mix(BAG.d, 0.22, g) + f * 0.42;
        pleat = 0.025 + 0.17 * g - 0.02 * f;
        n = 3.4 - g * 1.4;
      }
      const [ex, ez] = se(a, n),
        kn = noise(c * 2.6, y * 0.9, q * 2.6) + 0.6 * noise(c * 6, y * 2.1, q * 6);
      const p = 1 + pleat * (0.55 * Math.sin(a * 17 + 2 * noise(c * 2, y * 0.4, q * 2)) + 0.45 * Math.sin(a * 29 + 1)) + 0.035 * kn;
      pos.push(ex * rx * p, y + (t > 0.98 ? 0.12 * noise(c * 5, 3, q * 5) : 0) + (offen ? 0 : 0.05 * kn), ez * rz * p);
    }
  const idx = [];
  for (let j = 0; j < V; j++)
    for (let i = 0; i < U; i++) {
      const p = j * (U + 1) + i,
        w = p + U + 1;
      idx.push(p, w, p + 1, p + 1, w, w + 1);
    }
  const b = new T.BufferGeometry();
  b.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  b.setIndex(idx);
  b.computeVertexNormals();
  return b;
}
export function tuetenModell() {
  const g = huelleForm(false),
    o = huelleForm(true);
  g.morphAttributes.position = [o.attributes.position];
  g.morphAttributes.normal = [o.attributes.normal];
  const m = new T.MeshPhysicalMaterial({
    color: '#ffffff',
    roughness: 0.07,
    metalness: 0,
    transparent: true,
    depthWrite: false,
    side: T.DoubleSide,
    blending: T.CustomBlending,
    blendSrc: T.OneFactor,
    blendDst: T.OneMinusSrcAlphaFactor,
    blendSrcAlpha: T.OneFactor,
    blendDstAlpha: T.OneMinusSrcAlphaFactor,
    envMapIntensity: 1.25,
    ior: 1.6,
  });
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vO;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvO = position;');
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>
      varying vec3 vO; uniform mat3 normalMatrix; ${GLSL_NOISE}
      float falte(vec3 p){ // sharp creases, the way film folds
        vec3 q = p + .5 * vec3(n3(p * 1.3), n3(p * 1.3 + 7.), n3(p * 1.3 + 13.));
        float a = abs(n3(q * vec3(1.5, .8, 1.5)) - .5), b = abs(n3(q * vec3(3.4, 1.8, 3.4) + 4.) - .5);
        return -a * 1.0 - b * .42; }`,
      )
      .replace(
        '#include <normal_fragment_maps>',
        `#include <normal_fragment_maps>
        { float e = .02, h0 = falte(vO); vec3 g = vec3(falte(vO+vec3(e,0,0)), falte(vO+vec3(0,e,0)), falte(vO+vec3(0,0,e))) - h0;
          g = normalMatrix * (g / e) * .42; normal = normalize(normal - (g - dot(g, normal) * normal)); }`,
      )
      .replace(
        '#include <opaque_fragment>',
        `
        vec3 sp = reflectedLight.directSpecular * .8 + reflectedLight.indirectSpecular;
        float fr = pow(1. - abs(dot(normalize(vViewPosition), normal)), 2.5);
        float al = clamp(.035 + .2 * fr + dot(sp, vec3(.33)), 0., .92);
        gl_FragColor = vec4(sp + vec3(.95, .98, 1.) * (.03 + .16 * fr), al);`,
      )
      .replace('#include <premultiplied_alpha_fragment>', '');
  };
  const film = new T.Mesh(g, m);
  film.renderOrder = 5;
  film.frustumCulled = false;
  film.morphTargetInfluences = [0];
  return film;
}

/* ---------- ribbon ---------- */
function band(punkte, breite, quer) {
  // flat strip along a curve
  const c = new T.CatmullRomCurve3(punkte.map(p => new T.Vector3(...p))),
    N = 60,
    pos = [],
    idx = [];
  for (let i = 0; i <= N; i++) {
    const p = c.getPoint(i / N),
      q = quer(i / N);
    for (const s of [-1, 0, 1]) pos.push(p.x + q[0] * s * breite, p.y + q[1] * s * breite, p.z + q[2] * s * breite + (s ? 0 : 0.02));
  }
  for (let i = 0; i < N; i++)
    for (let k = 0; k < 2; k++) {
      const a = i * 3 + k;
      idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4);
    }
  const b = new T.BufferGeometry();
  b.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  b.setIndex(idx);
  b.computeVertexNormals();
  return b;
}
export function schleife() {
  const m = stoff({ color: '#c3122b', rough: 0.34, coat: 0.35, coatRough: 0.35, sheen: 0.6, sheenColor: '#ff8a8a', side: T.DoubleSide });
  const g = new T.Group(),
    ring = mesh(new T.CylinderGeometry(0.36, 0.36, 0.26, 48, 1, true), m),
    knoten = mesh(
      ganz((x, y, z) => 1 / Math.pow(Math.abs(x / 0.2) ** 3 + Math.abs(y / 0.2) ** 3 + Math.abs(z / 0.14) ** 3, 1 / 3), 10),
      m,
    );
  knoten.position.z = 0.42;
  const l = new T.Group(),
    enden = new T.Group();
  l.position.z = enden.position.z = 0.42;
  for (const s of [-1, 1]) {
    l.add(
      mesh(
        band(
          [
            [0, 0, 0],
            [s * 0.55, 0.42, 0.16],
            [s * 1.15, 0.5, 0.12],
            [s * 1.38, 0.16, 0.02],
            [s * 1.0, -0.12, -0.06],
            [s * 0.45, -0.08, -0.02],
            [0, 0, 0],
          ],
          0.19,
          t => [0, 0.55 + 0.45 * Math.abs(2 * t - 1) * 0 + 0.25, 0.75],
        ),
        m,
      ),
    );
    enden.add(
      mesh(
        band(
          [
            [0, 0, 0.02],
            [s * 0.28, -0.5, 0.3],
            [s * 0.42, -1.2, 0.62],
            [s * 0.74, -1.85, 0.72],
            [s * 0.72, -2.5, 0.86],
          ],
          0.17,
          t => [Math.cos(t * 2.2 * s) * 0.95, 0.25 * s, Math.sin(t * 2.2 * s) * 0.6],
        ),
        m,
      ),
    );
  }
  g.add(ring, knoten, l, enden);
  g.position.y = BAG.hals;
  return { g, l, enden, ring, knoten };
}
