// Blocking: the low-res models stand in for the final assets while camera, positions, timing and text are decided.
// World: x right, y up, the camera looks along -z and stays upright. The bag opens, all seven pralines rise and hang close above it,
// in the arrangement of the first one-shot. The camera moves in, goes from one to the next and back out. Around the praline it is
// looking at, the group opens up like under a lens, so the neighbours are out of frame; the lens travels with the camera.
import * as T from './three.module.min.js';
import { praline, zutaten, tuetenModell, BAG, stoff, ganz, rng } from './modelle.js';
import { texte, blau, anfang, ende } from './texte.js';
const $ = i => document.getElementById(i),
  clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  lerp = (a, b, t) => a + (b - a) * t;
const st = (a, b, x) => {
    x = clamp((x - a) / (b - a));
    return x * x * (3 - 2 * x);
  },
  V = (x, y, z) => new T.Vector3(x, y, z);
const N = 7,
  T0 = 1.9,
  F = T0 + N,
  ENDE = F + 1.75,
  start = i => T0 + i;

/* ---------- what can be directed ---------- */
const STANDARD = { dist: 12.5, arc: 0.09, tilt: 0.05, gap: 1, spread: 1, open: 0.36, text: 1, turn: 1, side: 1 };
const REGLER = {
  dist: ['Camera distance', 8, 20, 0.5],
  arc: ['Camera turn', 0, 0.5, 0.01],
  tilt: ['Camera height', -0.4, 0.4, 0.01],
  gap: ['Halves apart', 0.6, 1.6, 0.05],
  turn: ['Halves turned away', 0, 1.6, 0.05],
  spread: ['Ingredient spread', 0.6, 1.6, 0.05],
  open: ['Opening length', 0.15, 0.6, 0.01],
  text: ['Text size', 0.6, 1.5, 0.05],
};
const frisch = () => ({
  scroll: 2.4,
  scenes: texte.map((_, i) => ({
    ...STANDARD,
    side: i % 2 ? 1 : -1,
    arc: i % 2 ? 0.09 : -0.09,
    tilt: [0.04, -0.1, 0.1, -0.14, 0.03, 0.14, 0.02][i],
  })),
});
let R = frisch();
try {
  let g = JSON.parse(localStorage.getItem('blocking-5'));
  if (!g && (g = JSON.parse(localStorage.getItem('blocking-4'))))
    g.scenes.forEach(r => {
      r.side *= -1;
      r.arc *= -1;
    });
  if (g?.scenes?.length === N) {
    R = g;
    R.scenes.forEach(r => {
      r.turn ??= 1;
    });
  }
} catch {}

// How each praline breaks: the cut runs along the line of sight and the praline opens like a book, hinged at the back, but never evenly.
// One half leads and shows its inside, the other hangs back. Per half, left then right:
// [turn of the inside to us, lean to its side, tip towards (+) or away (-), height, nearness], then the gap between them.
const LIEGT = { 5: 250 / 57.2958, 6: 0.35 },
  SCHWEBT = { 5: -0.35 + 2 * Math.PI, 6: -0.35 }; // turn of the two marzipans in the bag and in the group
const RAD = [1.06, 1.06, 1.06, 1.06, 1.06, 1.45, 1.2]; // room each one needs while flying
const POSE = [
  { l: [1.16, 0.05, 0.06, 0.16, 0.25], r: [0.66, 0.42, -0.22, -0.26, -0.35], g: 0.2 },
  { l: [0.58, 0.1, 0.26, 0.3, -0.45], r: [1.14, 0.24, -0.1, -0.18, 0.3], g: 0.16 },
  { l: [1.1, 0.3, -0.16, -0.2, 0.2], r: [0.74, -0.04, 0.28, 0.26, -0.4], g: 0.22 },
  { l: [0.7, 0.46, -0.12, -0.3, -0.2], r: [1.18, 0.02, 0.1, 0.14, 0.15], g: 0.18 },
  { l: [1.2, -0.04, 0.14, 0.06, 0.3], r: [0.54, 0.3, 0.2, 0.3, -0.5], g: 0.2 },
  { l: [0.72, 0.02, 0.1, 0.34, -0.3], r: [1.08, 0.24, -0.12, -0.24, 0.3], g: 0.16 },
  { l: [1.12, 0.22, 0.08, -0.18, 0.25], r: [0.62, 0.06, -0.24, 0.28, -0.35], g: 0.24 },
];

/* ---------- stage ---------- */
const hinten = $('hinten'),
  vorn = $('vorn'),
  ch = hinten.getContext('2d'),
  cv = vorn.getContext('2d');
const ren = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
ren.toneMapping = T.NeutralToneMapping;
ren.setClearColor(0, 0);
const szene = new T.Scene(),
  kam = new T.PerspectiveCamera(30, 1, 0.3, 260),
  strom = new T.Group(),
  tuete = new T.Group();
szene.add(strom, tuete);
{
  const e = new T.Scene(),
    wand = (c, k, w, h, p) => {
      const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: 2 }));
      m.position.set(...p);
      m.lookAt(0, 0, 0);
      e.add(m);
    };
  e.background = new T.Color('#5d5a58');
  wand('#fff8f0', 9, 3.2, 7, [-8, 3.5, 4]);
  wand('#ffffff', 3.2, 9, 5, [1, 10, 1]);
  wand('#dfeaff', 4.5, 1.4, 8, [9, 2, -4]);
  wand('#ffd9b0', 1.6, 8, 3, [4, -7, 5]);
  szene.environment = new T.PMREMGenerator(ren).fromScene(e, 0.015).texture;
}
const sonne = new T.DirectionalLight('#fff0dc', 2.2);
szene.add(sonne, sonne.target, new T.HemisphereLight('#ffffff', '#99aacc', 0.7));
const P = texte.map((s, i) => {
  const p = praline(s, i);
  p.zu = zutaten(s, i);
  const z = rng(700 + i * 31),
    sm = new T.MeshPhysicalMaterial({ color: '#2b1209', roughness: 0.4 });
  p.splitter = [...Array(6)].map((_, k) => {
    const m = new T.Mesh(
      ganz((x, y, q) => 1 / Math.max(Math.abs(x) / 0.24 + Math.abs(y) / 0.5, Math.abs(y) / 0.17, Math.abs(q) / 0.045), 2),
      sm,
    );
    m.userData = { d: V((z() - 0.5) * 2.2, -0.9 - z() * 1.3, 0.2 + z() * 1.2), s: [z() * 6, z() * 6, z() * 6], k: 0.6 + z() * 0.9 };
    p.root.add(m);
    return m;
  });
  strom.add(p.root, p.zu);
  return p;
});
{
  // stand-in mango: one whole fruit, one cheek
  const haut = stoff({ color: '#b8402c', rough: 0.4, coat: 0.2, speck: '#7f8a2c', speckAmt: 1, speckScale: 1.1 }),
    fl = stoff({ color: '#ffa51e', rough: 0.4, coat: 0.2 }),
    ei = ganz((x, y, z) => 1 / Math.sqrt((x / 0.85) ** 2 + (y / 0.58) ** 2 + (z / 0.56) ** 2), 6),
    g = P[1].zu;
  const m = new T.Mesh(ei, haut);
  m.userData = { ziel: V(1.5, 2.5, -4), spin: [0.3, 0.4, 0.2], v: 0.12, k: 1 };
  const c = new T.Mesh(ei, fl);
  c.scale.set(1, 1, 0.45);
  const cg = new T.Group();
  cg.add(c);
  cg.userData = { ziel: V(2.7, -1.9, 0.4), spin: [0.5, -0.4, 0.3], v: 0.15, k: 0.8 };
  g.add(m, cg);
}
const film = tuetenModell();
film.material.envMapIntensity = 0.5;
tuete.add(film);
{
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const x = c.getContext('2d'),
    g = x.createRadialGradient(64, 64, 8, 64, 64, 64);
  g.addColorStop(0, 'rgba(20,40,70,.5)');
  g.addColorStop(1, 'rgba(20,40,70,0)');
  x.fillStyle = g;
  x.fillRect(0, 0, 128, 128);
  const b = new T.Mesh(
    new T.PlaneGeometry(9.5, 7.5),
    new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false }),
  );
  b.rotation.x = -Math.PI / 2;
  b.position.set(0.5, -0.03, -0.1);
  film.boden = b;
  tuete.add(b);
}
// clip: middle plate, two shoulders, two tips; only the creases bend
const clip = new T.Group(),
  falz = [];
{
  const m = new T.MeshStandardMaterial({ color: '#e0a93a', metalness: 1, roughness: 0.25, side: 2 }),
    platte = w => new T.Mesh(new T.BoxGeometry(w, 0.5, 0.03), m);
  clip.add(platte(0.6));
  for (const s of [-1, 1]) {
    const a = new T.Group(),
      b = new T.Group(),
      p = platte(0.38),
      q = platte(0.34);
    a.position.x = s * 0.3;
    p.position.x = s * 0.19;
    b.position.x = s * 0.38;
    q.position.x = s * 0.17;
    b.add(q);
    a.add(p, b);
    clip.add(a);
    falz.push([a, b, s]);
  }
  tuete.add(clip);
}
{
  // six in the bag, stacked as in the first small bag (pack() in tuete.py), marzipan turned by t_pack.py so that it touches nobody; the two marzipans share one place, because a bag holds one of them
  const r = rng(29),
    X = [
      [0.08, 2.43, 0.79],
      [-0.4, 1.0, -0.8],
      [1.39, 1.9, -0.74],
      [-1.39, 2.7, -0.66],
      [-1.39, 1.0, 0.86],
      [1.23, 0.52, 0.5],
      [1.23, 0.6, 0.73],
    ].map(a => V(...a));
  P.forEach((p, i) => {
    p.pack = X[i];
    const f = i > 4 ? 0.12 : 1;
    p.q0 = new T.Quaternion().setFromEuler(
      new T.Euler((0.45 + (r() - 0.5) * 0.8) * f, i > 4 ? (r() - 0.5) * 0.3 : (r() - 0.5) * 1.5, (r() - 0.5) * f, 'YXZ'),
    );
    p.achse = V(r() - 0.5, r() - 0.5, r() - 0.5).normalize();
  });
  // tipped towards the viewer as in the review picture, so the toppings show
  [
    [0.3916, 0.0846, 0.0725, 0.9134],
    [0.391, -0.113, -0.141, 0.9025],
    [0.2446, -0.037, -0.1448, 0.958],
    [0.4584, 0.0672, 0.0216, 0.8859],
    [0.3828, 0.0737, -0.1955, 0.8999],
  ].forEach((q, i) => P[i].q0.set(...q));
  P[5].q0.setFromEuler(new T.Euler(0.15, LIEGT[5], 0, 'XYZ'));
  P[6].q0.setFromEuler(new T.Euler(0, LIEGT[6], 0));
  [...P].sort((a, b) => b.pack.y - a.pack.y).forEach((p, k) => (p.rang = k));
  P[5].rang = P[6].rang = Math.min(5, P[5].rang, P[6].rang);
  P.forEach(p => {
    if (p.rang > 5) p.rang = 5;
  });
}

const NAH = [1, 0.9, 1.06, 0.87, 1.04, 0.93, 1];

/* ---------- words: ordinary HTML, placed in the scene with the camera's own matrix ---------- */
let sprache = 'de';
try {
  sprache = localStorage.getItem('blocking-lang') || 'de';
} catch {}
const worte = [...Array(N + 2)].map((_, i) => {
  const e = document.createElement('div');
  e.className = 'wort';
  $('worte').append(e);
  const o = new T.Object3D();
  (i && i <= N ? strom : szene).add(o);
  return { e, o };
});
function schreibe() {
  document.documentElement.lang = sprache;
  const zeile = (t, h) =>
    t.map((x, k) => {
      const n = document.createElement(k ? 'p' : h);
      n.textContent = x;
      if (k > 1 && h === 'h2') n.className = 'klein';
      return n;
    });
  worte.forEach((w, i) =>
    w.e.replaceChildren(...zeile(i === 0 ? anfang[sprache] : i > N ? ende[sprache] : texte[i - 1][sprache], i ? 'h2' : 'h1')),
  );
}

/* ---------- layout and camera keys ---------- */
let W,
  H,
  quer,
  Q,
  tasten = [],
  ruhe = [];

function baue() {
  const d = $('buehne');
  W = d.clientWidth;
  H = d.clientHeight;
  quer = W / H > 0.9;
  Q = Math.min(devicePixelRatio || 1, 1.5);
  if (W * Q > 1700) Q = 1700 / W;
  ren.setPixelRatio(1);
  ren.setSize(Math.round(W * Q), Math.round(H * Q), false);
  for (const c of [hinten, vorn]) {
    c.width = Math.round(W * Q);
    c.height = Math.round(H * Q);
  }
  kam.aspect = W / H;
  kam.updateProjectionMatrix();
  $('film').style.height = `calc(${ENDE * R.scroll * 100}vh + 100vh)`;
  const f = quer ? Math.max(1, 1.62 / kam.aspect) : Math.max(1.35, 0.72 / kam.aspect);
  const breit = [
      [-5.6, 15.2, 0],
      [-3.1, 11.9, 1.4],
      [-1.2, 16.4, -1.6],
      [0.7, 12.9, 0.8],
      [2.6, 16, 0],
      [4.6, 12.2, -1],
      [6.4, 15.1, 1],
    ],
    hoch = [
      [-1.5, 23.6, 0],
      [1.4, 21.8, 0.6],
      [-1.1, 19.4, 1],
      [1.7, 17.4, -0.6],
      [-1.6, 15, 0.4],
      [1.2, 13, 0.8],
      [-1, 10.7, 0],
    ],
    ORT = i => V(...(quer ? breit : hoch)[i]);
  ruhe = texte.map((_, i) => {
    const r = R.scenes[i],
      s = r.side,
      pr = quer ? V(s * 2.45, 0, 0) : V(s * 0.15, 1.75, 0);
    return { ...r, d: r.dist * f * (quer ? NAH[i] : i === 5 ? 1.12 : Math.max(1, NAH[i])), c: ORT(i).sub(pr), s, pr };
  });
  P.forEach((p, i) => {
    const r = ruhe[i],
      a = p.pack;
    const o = (p.ort = ORT(i));
    p.bahn = new T.CatmullRomCurve3(
      [a, V(a.x * 0.6, 5.4, a.z * 0.5), V(o.x * 0.12, 8.2, o.z * 0.3), V(o.x * 0.72, o.y + 0.5, o.z), o],
      false,
      'centripetal',
    );
  });
  // time, x y z, pitch of the whole view, then turn (a) and height (b) around the subject, roll
  const bx = quer ? -3.1 : 0,
    bz = quer ? 25 * f : (33 * f) / 1.35,
    by = quer ? 5.1 : 7.4,
    mitte = quer ? 12.7 : 16.2,
    gz = quer ? Math.max(27, 40 / kam.aspect) : Math.max(41, (15.2 / kam.aspect) * 1.25),
    // stored as the point the camera looks at, its distance and its angles, so the aim stays steady while it moves
    K = (t, x, y, z, el, a = 0, b = 0, D = z) => {
      const p = el + b;
      tasten.push([t, x - Math.sin(a) * Math.cos(p) * D, y + Math.sin(p) * D, z - Math.cos(a) * Math.cos(p) * D, D, a, p]);
    };
  tasten = [];
  const B = (t, x, k, a) =>
    quer ? K(t, x, 4.8 + Math.sin(0.17) * 25.4 * k, Math.cos(0.17) * 25.4 * k, -0.17, a) : K(t, x, by, bz * k, -0.05, a); // the bag, seen slightly from above
  B(0, bx - 0.4, 1, -0.02);
  B(0.45, bx + 0.2, 1, 0.01);
  K(1.0, 0, mitte, gz, -0.01);
  K(1.36, 0, mitte, gz * 0.98, 0);
  ruhe.forEach((r, i) => {
    const pos = (al, be, k) => [
      r.c.x + r.d * k * Math.sin(al) * Math.cos(be),
      r.c.y + r.d * k * Math.sin(be),
      r.c.z + r.d * k * Math.cos(al) * Math.cos(be),
    ];
    K(start(i) + 0.2, ...pos(r.arc, r.tilt, 1.03), 0, r.arc, -r.tilt, r.d * 1.03);
    K(start(i) + 0.84, ...pos(-r.arc, r.tilt * 0.5, 0.97), 0, -r.arc, -r.tilt * 0.5, r.d * 0.97);
  });
  K(F + 0.4, 0, mitte, gz * 0.98, 0);
  K(F + 0.72, 0, mitte, gz, -0.01);
  B(F + 1.25, bx, 1, 0);
  B(ENDE, bx - 0.3, 0.99, -0.01);
  // words
  const k = 0.01;
  worte.forEach(({ o, e }, i) => {
    let g = 1;
    if (i === 0 || i > N) {
      g = quer ? 1.95 : 1.55;
      e.style.width = quer ? '460px' : '430px';
      o.position.set(quer ? bx - 9.4 : -3.4, quer ? 5.3 : 13.2, quer ? 0 : -1);
      o.rotation.set(quer ? -0.13 : 0, quer ? 0.16 : 0, 0);
    } else {
      const r = ruhe[i - 1];
      g = r.text * (quer ? 1 : 0.92);
      e.style.width = quer ? '400px' : '370px';
      o.position.copy(r.c).add(quer ? V(r.s > 0 ? -4.55 : 0.72, 0, -0.3) : V(-1.72, -2.85, 0.2));
      o.rotation.set(0, quer ? r.s * 0.2 : 0, 0);
    }
    o.scale.setScalar(k * g);
    o.ruhe = o.position.clone();
  });
  // ingredients: far ones near the words, near ones only on the outer side
  P.forEach((p, i) => {
    const r = ruhe[i],
      tief = [-3.5, 2.6, -1.6, 1.4, -5.5, 3.4, -2.6, 0.8, -4.4, 1.9, -6];
    p.zu.position.copy(p.ort);
    p.zu.children.forEach((o, n) => {
      const u = o.userData;
      let x = u.ziel.x * r.s * (quer ? 1.12 : 0.62),
        y = u.ziel.y * (quer ? 1.12 : 1.25),
        z = tief[n % 11];
      if (x * r.s < 0.4 || !quer) z = -Math.abs(z);
      if (z > 0) {
        x *= 1.15;
        y *= 1.1;
        if (quer && n === 1 && i % 2) {
          z = r.d * 0.42;
          x *= 1.12;
          y *= 1.05;
        }
      }
      if (n === 3 && quer) {
        x = -r.s * 4.3;
        y = 1.75;
        z = 1.6;
      }
      const q = 1 - z / r.d;
      u.z2 = V(x * q, y * q, z).multiplyScalar(r.spread);
    });
  });
  karte(true);
  zeichne();
}
function kamera(t) {
  // smooth curve through all keys, so the camera never stops dead
  let k = 0;
  while (k < tasten.length - 2 && t > tasten[k + 1][0]) k++;
  const A = tasten[Math.max(0, k - 1)],
    B = tasten[k],
    C = tasten[k + 1],
    D = tasten[Math.min(tasten.length - 1, k + 2)],
    h = C[0] - B[0],
    u = clamp((t - B[0]) / h),
    o = [];
  for (let j = 1; j < 7; j++) {
    const s1 = (B[j] - A[j]) / (B[0] - A[0] || 1),
      s2 = (C[j] - B[j]) / h,
      s3 = (D[j] - C[j]) / (D[0] - C[0] || 1),
      m = (a, b) => (a * b <= 0 ? 0 : (2 * a * b) / (a + b)),
      m1 = k ? m(s1, s2) : 0,
      m2 = k < tasten.length - 2 ? m(s2, s3) : 0,
      u2 = u * u,
      u3 = u2 * u;
    o.push((2 * u3 - 3 * u2 + 1) * B[j] + (u3 - 2 * u2 + u) * h * m1 + (3 * u2 - 2 * u3) * C[j] + (u3 - u2) * h * m2);
  }
  const [x, y, z, weit, a, p] = o;
  return [x + Math.sin(a) * Math.cos(p) * weit, y - Math.sin(p) * weit, z + Math.cos(a) * Math.cos(p) * weit, 0, a, p, 0];
}

/* ---------- one frame ---------- */
let t = 0,
  ziel = 0;
const q1 = new T.Quaternion(),
  q2 = new T.Quaternion(),
  q3 = new T.Quaternion(),
  e1 = new T.Euler(),
  v1 = V(0, 0, 0),
  ACHSX = V(1, 0, 0),
  ACHSY = V(0, 1, 0),
  ACHSZ = V(0, 0, 1);
function verlauf([a, b], x, y) {
  const g = ch.createRadialGradient(x, y, 0, x, y, Math.hypot(W, H) * Q * 0.62);
  g.addColorStop(0, a);
  g.addColorStop(1, b);
  return g;
}
function zeichne() {
  const [x, y, z, el, a, b, r] = kamera(t);
  kam.position.set(x, y, z);
  kam.quaternion
    .setFromAxisAngle(ACHSX, el)
    .multiply(q1.setFromAxisAngle(ACHSY, a))
    .multiply(q1.setFromAxisAngle(ACHSX, b))
    .multiply(q1.setFromAxisAngle(ACHSZ, r));
  sonne.position.copy(v1.set(-5, 7, 9).applyQuaternion(kam.quaternion)).add(kam.position);
  sonne.target.position.copy(v1.set(0, 0, -10).applyQuaternion(kam.quaternion)).add(kam.position);
  szene.environmentRotation.setFromQuaternion(kam.quaternion);
  // clip: tips unfold, then the shoulders, then it slips off and drops beside the bag
  const E = F - 0.2,
    auf = t < 5 ? st(0.16, 0.4, t) : 1 - st(E + 1.62, E + 1.84, t),
    fort = t < 5 ? st(0.38, 0.72, t) : 1 - st(E + 1.42, E + 1.68, t);
  for (const [A, B, s] of falz) {
    B.rotation.y = -s * lerp(1.95, 0.85, st(0, 0.6, auf));
    A.rotation.y = -s * lerp(1.58, 0.95, st(0.3, 1, auf));
  }
  clip.position.set(0.05 + 4.6 * fort, BAG.hals + 1.5 * fort - 7.4 * fort * fort, -0.28 + 3.2 * fort);
  clip.rotation.set(5 * fort, Math.PI * 1.0 + 0.6 + 1.5 * fort, 2.4 * fort);
  clip.children.forEach(c => c.scale.set(1, 1, 1));
  film.morphTargetInfluences[0] = t < 5 ? st(0.4, 0.62, t) : 1 - st(E + 1.42, E + 1.66, t);
  clip.visible = fort < 0.995;
  // pralines
  const vi = clamp(Math.floor(t - T0 - 0.84), -1, N - 2),
    blick = P[Math.max(0, vi)].ort.clone(),
    weite = st(T0 - 0.5, T0 + 0.16, t) * (1 - st(F - 0.14, F + 0.36, t));
  if (vi >= 0) blick.lerp(P[vi + 1].ort, st(start(vi) + 0.84, start(vi) + 1.2, t));
  const unterwegs = vi >= 0 && vi < N - 1 ? Math.sin(Math.PI * clamp((t - start(vi) - 0.84) / 0.36)) : 0; // between two stops the leaving and the arriving praline are pushed less, so the picture is never empty
  tuete.position.y = quer ? 0 : -8 * weite;
  const linse = ((quer ? 8.2 : 9) * Math.max(...ruhe.map(r => r.d))) / (quer ? 13.2 : 20);
  // where each one is on its way out of the bag (or back); then they push each other aside, so that none passes through another
  P.forEach((p, i) => (p.da = i === 5 ? t < start(6) + 0.3 : i === 6 ? t > start(5) + 0.5 : true)); // the bag opens with the almond one and is refilled with the pistachio one
  const weg = P.map((p, i) => {
    const s0 = 0.47 + p.rang * 0.062,
      z = F + 0.44 + (6 - p.rang) * 0.06,
      runter = clamp((t - z) / 0.46),
      g1 = t < 5 ? st(s0, s0 + 0.5, t) : 1 - (0.4 * runter * runter * (3 - 2 * runter) + 0.6 * runter ** 1.6);
    p.g1 = g1;
    const o = p.bahn.getPointAt(clamp(g1));
    o.y += Math.sin(t * 2.2 + i * 1.7) * 0.14 * st(0.7, 1, g1);
    return o;
  });
  if (P.some(p => p.g1 > 0.001 && p.g1 < 0.999))
    for (let k = 0; k < 40; k++)
      for (let i = 0; i < N; i++)
        for (let j = 0; j < i; j++) {
          if (!P[i].da || !P[j].da) continue;
          const soll = Math.min(RAD[i] + RAD[j], P[i].pack.distanceTo(P[j].pack));
          v1.subVectors(weg[i], weg[j]);
          const l = v1.length() || 0.01;
          if (l >= soll) continue;
          const a = P[i].g1 > 0.001 ? 1 : 0,
            b = P[j].g1 > 0.001 ? 1 : 0;
          if (!(a + b)) continue;
          v1.multiplyScalar((soll - l) / l / (a + b));
          weg[i].addScaledVector(v1, a);
          weg[j].addScaledVector(v1, -b);
        }
  P.forEach((p, i) => {
    const w = ruhe[i],
      ti = start(i);
    let o,
      fokus = 0,
      oeffnen = 0;
    p.root.visible = p.da;
    p.root.scale.setScalar(1);
    // out of the bag and up to a fixed place in the group; at the end the same way back
    const g1 = p.g1;
    fokus = st(ti - 0.02, ti + 0.22, t) * (1 - st(ti + 0.82, ti + 0.98, t));
    oeffnen = Math.min(clamp((t - ti - 0.2) / w.open), 1 - clamp((t - ti - 0.66) / 0.24));
    p.fokus = fokus;
    p.root.position.copy(weg[i]);
    // the lens: everything further than a praline's width from the point of attention moves outwards
    if (weite > 0.001) {
      v1.subVectors(p.root.position, blick);
      const z = v1.z;
      v1.z = 0;
      const l = v1.length() || 1;
      p.root.position.addScaledVector(v1, (weite * linse * (i === vi || i === vi + 1 ? 1 - 0.82 * unterwegs : 1) * st(0.5, 3.2, l)) / l);
    }
    q1.setFromAxisAngle(p.achse, (i > 5 ? 0 : g1 * Math.PI * 2) + 0.22 * Math.sin(t * 1.6 + i * 2) * st(0.6, 1, g1));
    p.root.quaternion.copy(q1).multiply(p.q0);
    if (i > 4) {
      const heim = i > 5 && !quer ? st(F, F + 0.16, t) : 0;
      e1.set(0.3, SCHWEBT[i] - LIEGT[i] + 0.35 * heim, i > 5 ? 0.1 : -0.08, 'XYZ');
      q2.setFromEuler(e1);
      q3.identity().slerp(q2, st(0.55, 1, g1));
      p.root.quaternion.premultiply(q3);
    } // tilted, so the flat sides do not mirror the lamp
    // calm opening: a crack, then both halves drift apart and the front one turns its face to us
    const spalt = st(0, 0.22, oeffnen),
      dr = st(0.1, 1, oeffnen),
      s = w.s,
      G = w.gap * (p.rund ? 1 : 0.95);
    e1.set(
      lerp(0.34, p.rund ? 0.2 : 0.36, dr),
      (quer ? -w.s * 0.19 : 0) + lerp(-1.1, 0, st(ti - 0.3, ti + 0.24, t)) + 0.1 - (t - ti - 0.5) * 0.22,
      0,
    );
    q3.setFromEuler(e1).multiply(q1.setFromAxisAngle(ACHSY, Math.PI / 2));
    p.root.quaternion.slerp(q3, fokus);
    // in the praline's own frame its cut faces +-z, and the praline itself is turned by a quarter: -z is left, +z is right, -x is nearer
    const po = POSE[i],
      dreh = 0.1 * dr + 0.9 * st(0.12, 1, oeffnen),
      gap = (0.05 * spalt + po.g * dr) * G,
      tief = p.rund ? 0.97 : i === 5 ? 1.3 : 0.95,
      eng = quer ? 1 : 0.84;
    for (const [o, sg, [a0, k, n, h, v]] of [
      [p.hinten, -1, po.l],
      [p.vorne, 1, po.r],
    ]) {
      // hinge at the far edge: turn about it, then lean and tip
      const a = a0 * dreh * lerp(1.15, 1, w.turn),
        aus2 = Math.sin(a) * tief * lerp(1, G, dr) + gap / 2 + (0.06 + 0.5 * Math.max(0, 0.85 - a0)) * dr;
      o.position.set(tief * (1 - Math.cos(a)) * 0.8 - v * dr, h * dr * (quer ? 1 : 1.3), sg * aus2 * lerp(1, eng, dr));
      q1.setFromAxisAngle(ACHSX, sg * k * dr);
      q2.setFromAxisAngle(ACHSZ, n * dr);
      q1.multiply(q2);
      q2.setFromAxisAngle(ACHSY, sg * a);
      o.quaternion.copy(q1).multiply(q2);
    }
    p.splitter.forEach(m => {
      const u = m.userData,
        g = 1 - (1 - clamp((oeffnen - 0.03) / 0.8)) ** 2,
        f = Math.max(0, t - ti - 0.3);
      m.visible = oeffnen > 0.02;
      m.position.set(-u.d.z * g * 0.8, u.d.y * g * 1.15, u.d.x * g * 1.15);
      m.position.y -= 0.5 * f * g;
      m.scale.setScalar(u.k * st(0, 0.12, oeffnen));
      m.rotation.set(u.s[0] + g * 3 + f, u.s[1] + g * 2, u.s[2] + f);
    });
    p.auf = oeffnen;
    p.zu.visible = oeffnen > 0.03;
    if (p.zu.visible)
      p.zu.children.forEach((o2, n) => {
        const u = o2.userData,
          x2 = clamp((oeffnen - 0.08 - n * 0.022) / 0.72),
          g = 1 - (1 - x2) ** 2.4,
          nach = Math.max(0, t - ti - 0.3);
        o2.position.copy(u.z2).multiplyScalar(g * (1 + 0.05 * nach));
        o2.scale.setScalar(Math.max(0.001, u.k * st(0, 0.4, x2) * (quer ? 1 : 0.8)));
        o2.rotation.set(u.spin[0] + nach * u.v * 3, u.spin[1] + nach * u.v * 2.4, u.spin[2] + nach * 0.3);
      });
  });
  szene.updateMatrixWorld();
  kam.updateMatrixWorld();
  // colour floods in from the praline
  let n = 0;
  for (let i = 0; i < N; i++) if (t > start(i) - 0.06) n = i + 1;
  if (t > F - 0.02) n = N + 1;
  const farbe = k => (k && k <= N ? texte[k - 1].flut : blau),
    seit = n > N ? F - 0.02 : start(n - 1) - 0.06,
    f = n ? clamp((t - seit) / 0.32) : 1;
  const mx = (W * Q) / 2,
    my = (H * Q) / 2;
  let cx = mx,
    cy = my;
  if (n && n <= N) {
    P[n - 1].root.getWorldPosition(v1).project(kam);
    cx = (v1.x + 1) * mx;
    cy = (1 - v1.y) * my;
  } else if (n) {
    v1.set(0, 6, 0).project(kam);
    cx = (v1.x + 1) * mx;
    cy = (1 - v1.y) * my;
  }
  ch.fillStyle = verlauf(farbe(f < 1 ? n - 1 : n), mx, my);
  ch.fillRect(0, 0, hinten.width, hinten.height);
  if (f < 1) {
    ch.save();
    ch.beginPath();
    ch.arc(cx, cy, Math.hypot(mx, my) * 2 * (f * f * (3 - 2 * f)), 0, 7);
    ch.clip();
    ch.fillStyle = verlauf(farbe(n), mx, my);
    ch.fillRect(0, 0, hinten.width, hinten.height);
    ch.restore();
  }
  // words in space
  const fpx = H / 2 / Math.tan((kam.fov * Math.PI) / 360);
  let schnitt = 0;
  worte.forEach(({ e, o }, i) => {
    let op;
    if (!i) op = 1 - st(0.66, 0.86, t);
    else if (i > N) op = st(F + 1.25, F + 1.5, t);
    else {
      const ti = start(i - 1),
        an = st(ti + 0.14, ti + 0.42, t);
      op = an * (1 - st(ti + 0.74, ti + 0.9, t));
      o.position.copy(o.ruhe);
      o.position.z -= (1 - an) * 3;
      o.updateMatrixWorld();
    }
    if (op > 0.01) {
      v1.setFromMatrixPosition(o.matrixWorld).applyMatrix4(kam.matrixWorldInverse);
      const d = -v1.z;
      op *= st(2.2, 5, d);
      if (op > 0.01 && d > 1) {
        schnitt = d;
        const c = kam.matrixWorldInverse.elements,
          m = o.matrixWorld.elements,
          F = v => v.toFixed(6);
        e.style.transform = `translateZ(${fpx}px) matrix3d(${[c[0], -c[1], c[2], c[3], c[4], -c[5], c[6], c[7], c[8], -c[9], c[10], c[11], c[12], -c[13], c[14], c[15]].map(F)}) matrix3d(${[m[0], m[1], m[2], m[3], -m[4], -m[5], -m[6], -m[7], m[8], m[9], m[10], m[11], m[12], m[13], m[14], m[15]].map(F)}) translate(0,-50%)`;
      }
    }
    e.style.opacity = op;
    e.style.visibility = op > 0.01 ? 'visible' : 'hidden';
  });
  $('worte').style.perspective = fpx + 'px';
  // scene behind the words, then what flies in front of them
  const pass = (c, nahe, weit) => {
    kam.near = nahe;
    kam.far = weit;
    kam.updateProjectionMatrix();
    ren.render(szene, kam);
    c.drawImage(ren.domElement, 0, 0);
  };
  cv.clearRect(0, 0, vorn.width, vorn.height);
  pass(ch, schnitt || 0.3, 260);
  if (schnitt > 0.4) pass(cv, 0.3, schnitt);
  karte();
  const k = szeneBei(t);
  if (k !== aktiv) {
    aktiv = k;
    [...$('marken').children].forEach((m, i) => m.toggleAttribute('aria-current', i === k));
    if ($('folgen').checked) waehle(k);
  }
  $('zeit').value = t;
}

/* ---------- map: the set from above, camera at the bottom looking up ---------- */
const kc = $('karte'),
  kx = kc.getContext('2d');
let weg;
function karte(neu) {
  const w = kc.clientWidth,
    h = kc.clientHeight;
  if (!w) return;
  if (neu) {
    kc.width = w * 2;
    kc.height = h * 2;
    weg = [];
    for (let i = 0; i <= 500; i++) weg.push(kamera((i / 500) * ENDE));
  }
  const breite = Math.max(12, ...weg.map(p => Math.abs(p[0]) + 4)),
    mm = (w - 24) / breite / 2,
    px = x => (12 + (x + breite) * mm) * 2,
    py = z => (22 + (z + 2) * Math.min(mm, (h - 34) / 48)) * 2;
  kx.clearRect(0, 0, kc.width, kc.height);
  kx.lineWidth = 3;
  kx.strokeStyle = '#24110a55';
  kx.beginPath();
  weg.forEach((p, i) => (i ? kx.lineTo(px(p[0]), py(p[2])) : kx.moveTo(px(p[0]), py(p[2]))));
  kx.stroke();
  kx.fillStyle = '#86b4e5';
  for (const x of [0]) kx.fillRect(px(x - 2.6), py(-2), px(2.6) - px(-2.6), py(2) - py(-2));
  P.forEach((p, i) => {
    if (!p.root.visible) return;
    p.root.getWorldPosition(v1);
    kx.fillStyle = texte[i].flut[1];
    kx.beginPath();
    kx.arc(px(v1.x), py(v1.z), 7, 0, 7);
    kx.fill();
  });
  v1.set(0, 0, -1).applyQuaternion(kam.quaternion);
  const an = Math.atan2(v1.z, v1.x),
    X = px(kam.position.x),
    Y = py(kam.position.z);
  kx.fillStyle = '#24110a';
  kx.beginPath();
  kx.moveTo(X, Y);
  for (const d of [-0.32, 0.32]) kx.lineTo(X + Math.cos(an + d) * 40, Y + Math.sin(an + d) * 40);
  kx.fill();
  kx.beginPath();
  kx.arc(X, Y, 8, 0, 7);
  kx.fill();
}

/* ---------- controls ---------- */
const SZ = [
  ['Bag opens', 0],
  ['Floating above the bag', 1.3],
  ...texte.map((s, i) => [s.en[0], start(i) + 0.6]),
  ['Back into the bag', F + 0.5],
  ['Closed', ENDE],
];
let aktiv = -1,
  gewaehlt = 2,
  spielt = 0;
const szeneBei = x => (x < 0.6 ? 0 : x < T0 - 0.1 ? 1 : x < F ? 2 + clamp(Math.floor(x - T0 + 0.1), 0, 6) : x < F + 1.2 ? 9 : 10);
const strecke = () => $('film').offsetHeight - H,
  geh = (x, weich) => scrollTo({ top: $('film').offsetTop + clamp(x / ENDE) * strecke(), behavior: weich ? 'smooth' : 'auto' });
$('marken').innerHTML = SZ.map(([n]) => `<button type="button">${n}</button>`).join('');
[...$('marken').children].forEach((b, i) =>
  b.addEventListener('click', () => {
    stopp();
    geh(SZ[i][1]);
  }),
);
$('zeit').max = ENDE;
$('zeit').addEventListener('input', e => {
  stopp();
  geh(+e.target.value);
});
const stopp = () => {
  spielt = 0;
  $('spiel').textContent = 'Play';
};
$('spiel').addEventListener('click', () => {
  if (spielt) return stopp();
  if (t > ENDE - 0.05) {
    geh(0);
    t = 0;
  }
  spielt = 1;
  $('spiel').textContent = 'Pause';
  uhr = 0;
  los();
});
addEventListener('wheel', stopp, { passive: true });
addEventListener(
  'touchstart',
  e => {
    if (!e.target.closest('#pult,#leiste')) stopp();
  },
  { passive: true },
);
$('regler').innerHTML = Object.entries(REGLER)
  .map(
    ([k, [n, a, b, s]]) =>
      `<label for="r-${k}"><span>${n}</span><output id="o-${k}"></output><input type="range" id="r-${k}" min="${a}" max="${b}" step="${s}"></label>`,
  )
  .join('');
$('auswahl').innerHTML =
  '<option value="-1">All pralines</option>' + texte.map((s, i) => `<option value="${i}">${s.en[0]}</option>`).join('');
const betrifft = () => (+$('auswahl').value < 0 ? R.scenes : [R.scenes[$('auswahl').value]]),
  merke = () => {
    try {
      localStorage.setItem('blocking-5', JSON.stringify(R));
    } catch {}
  };
function zeigWerte() {
  const r = +$('auswahl').value < 0 ? R.scenes[0] : R.scenes[$('auswahl').value];
  for (const k in REGLER) {
    const v = k === 'arc' && +$('auswahl').value < 0 ? Math.abs(r[k]) : r[k];
    $('r-' + k).min = k === 'arc' && +$('auswahl').value >= 0 ? -0.5 : REGLER[k][1];
    $('r-' + k).value = v;
    $('o-' + k).textContent = (+v).toFixed(2).replace(/\.?0+$/, '');
  }
  $('r-scroll').value = R.scroll;
  $('o-scroll').textContent = R.scroll.toFixed(1);
  $('seite').textContent = +$('auswahl').value < 0 ? 'Swap all sides' : r.side > 0 ? 'Praline is right, swap' : 'Praline is left, swap';
}
function waehle(k) {
  const i = k - 2;
  if (i >= 0 && i < N && +$('auswahl').value >= 0) {
    $('auswahl').value = i;
    zeigWerte();
  }
}
$('auswahl').addEventListener('change', () => {
  zeigWerte();
  const v = +$('auswahl').value;
  if (v >= 0) {
    stopp();
    geh(start(v) + 0.6);
  }
});
for (const k in REGLER)
  $('r-' + k).addEventListener('input', e => {
    const v = +e.target.value,
      alle = +$('auswahl').value < 0;
    betrifft().forEach(r => (r[k] = k === 'arc' && alle ? v * Math.sign(r.arc || r.side) : v));
    merke();
    zeigWerte();
    baue();
  });
$('r-scroll').addEventListener('input', e => {
  const x = t;
  R.scroll = +e.target.value;
  merke();
  zeigWerte();
  baue();
  geh(x);
});
$('seite').addEventListener('click', () => {
  betrifft().forEach(r => {
    r.side *= -1;
    r.arc *= -1;
  });
  merke();
  zeigWerte();
  baue();
});
$('zurueck').addEventListener('click', () => {
  R = frisch();
  merke();
  zeigWerte();
  baue();
});
$('kopie').addEventListener('click', async () => {
  const s = JSON.stringify(R);
  $('text').value = s;
  $('text').hidden = false;
  try {
    await navigator.clipboard.writeText(s);
    $('kopie').textContent = 'Copied';
  } catch {
    $('text').select();
    $('kopie').textContent = 'Select and copy below';
  }
  setTimeout(() => ($('kopie').textContent = 'Copy settings'), 2500);
});
$('sprache').addEventListener('click', () => {
  sprache = sprache === 'de' ? 'en' : 'de';
  try {
    localStorage.setItem('blocking-lang', sprache);
  } catch {}
  schreibe();
  $('sprache').textContent = sprache === 'de' ? 'Text: German' : 'Text: English';
  wecke();
});
$('sprache').textContent = sprache === 'de' ? 'Text: German' : 'Text: English';
$('auf').addEventListener('click', () => {
  const z = $('pult').toggleAttribute('hidden');
  $('auf').setAttribute('aria-expanded', !z);
  if (!z) karte(true);
  wecke();
});
addEventListener('keydown', e => {
  if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  const d = { ArrowRight: 0.05, ArrowLeft: -0.05 }[e.key];
  if (d) {
    stopp();
    geh(ziel + d);
  }
});

/* ---------- loop ---------- */
let laeuft = 0,
  uhr = 0;
const lies = () => {
  ziel = clamp(scrollY / strecke()) * ENDE;
  wecke();
};
function wecke() {
  if (!laeuft) {
    laeuft = 1;
    requestAnimationFrame(takt);
  }
}
const los = wecke;
function takt(ms) {
  if (spielt) {
    const dt = uhr ? Math.min(0.05, (ms - uhr) / 1000) : 0;
    uhr = ms;
    ziel = t = Math.min(ENDE, t + dt * 0.24);
    geh(t);
    if (t >= ENDE) stopp();
  } else {
    const d = ziel - t;
    t = Math.abs(d) < 0.0005 ? ziel : t + d * 0.14;
  }
  zeichne();
  if (spielt || t !== ziel) requestAnimationFrame(takt);
  else laeuft = 0;
}
addEventListener(
  'scroll',
  () => {
    if (!spielt) lies();
  },
  { passive: true },
);
addEventListener('resize', () => {
  baue();
  lies();
});
schreibe();
zeigWerte();
$('pult').hidden = true;
$('auf').setAttribute('aria-expanded', false);
baue();
ziel = t = clamp(scrollY / strecke()) * ENDE;
zeichne();
document.body.classList.add('da');
const zustand = o => [...o.position.toArray(), ...o.quaternion.toArray(), o.scale.x],
  fest = a => a.map(x => +x.toFixed(5));
// everything the renderer needs for one moment of the film, so that the final pictures follow this scene exactly
self.block = {
  ausgabe: x => {
    ziel = t = x;
    zeichne();
    const n = t < T0 - 0.06 ? -1 : t > F - 0.02 ? 7 : clamp(Math.floor(t - T0 + 0.06), 0, 6);
    return {
      t: x,
      kam: fest(zustand(kam)),
      blick: fest(tasten.length ? kamera(t) : []),
      n,
      offen: fest([film.morphTargetInfluences[0]])[0],
      falz: [falz[0][0].rotation.y, falz[0][1].rotation.y],
      clip: [t < 5 ? st(0.16, 0.4, t) : 1 - st(F + 1.42, F + 1.64, t), t < 5 ? st(0.38, 0.72, t) : 1 - st(F + 1.22, F + 1.48, t)],
      p: P.map((p, i) => ({
        da: p.da !== false,
        auf: p.auf,
        nach: Math.max(0, t - start(i) - 0.3),
        root: fest(zustand(p.root)),
        h: fest(zustand(p.hinten)),
        v: fest(zustand(p.vorne)),
        s: p.splitter.map(m => fest(zustand(m))),
      })),
    };
  },
  ruhe: () => ruhe.map((r, i) => ({ s: r.s, d: r.d, spread: r.spread, ort: P[i].ort.toArray() })),
  ENDE,
  geh: x => {
    ziel = t = x;
    geh(x);
    zeichne();
  },
  stand: () => ({ t, ziel }),
};
