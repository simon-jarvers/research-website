// Scroll-driven praline scene. One number, T, runs the whole film:
// 0–1 bag opens and everything flies up, 1–8 one unit per praline, 8–9 back into the bag.
import * as T from './vendor/three.module.min.js';
import { sorten, tuete } from './sorten.js';
import { praline, zutaten, tuetenModell, schleife, BAG, rng } from './modelle.js';

const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
const root = document.documentElement, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const step = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const raus = x => 1 - (1 - clamp(x)) ** 3.2;

const canvas = $('#buehne');
const klein = Math.min(innerWidth, innerHeight) < 700;
const ren = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
ren.toneMapping = T.NeutralToneMapping; ren.toneMappingExposure = 1.02;
ren.shadowMap.enabled = true; ren.shadowMap.type = T.PCFShadowMap;
const szene = new T.Scene(), kam = new T.PerspectiveCamera(30, 1, .5, 120);

/* ---------- light: a tall window on the left, as in the photos ---------- */
{
  const e = new T.Scene(), wand = (c, k, w, h, p) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(...p); m.lookAt(0, 0, 0); e.add(m); };
  e.background = new T.Color('#5d5a58');
  wand('#fff8f0', 9, 3.2, 7, [-8, 3.5, 4]); wand('#fff8f0', 7, 2.2, 7, [-8.6, 3.5, -.6]);
  wand('#ffffff', 3.2, 9, 5, [1, 10, 1]); wand('#dfeaff', 4.5, 1.4, 8, [9, 2, -4]); wand('#ffd9b0', 1.6, 8, 3, [4, -7, 5]); wand('#ffffff', 2.2, 1.2, 5, [6.5, 3, 7]);
  const pm = new T.PMREMGenerator(ren); szene.environment = pm.fromScene(e, .015).texture; szene.environmentIntensity = .95;
}
const sonne = new T.DirectionalLight('#fff0dc', 2.5), hemi = new T.HemisphereLight('#ffffff', '#88aadd', .75);
sonne.castShadow = true; sonne.shadow.mapSize.setScalar(klein ? 1024 : 2048); sonne.shadow.bias = -.0006; sonne.shadow.normalBias = .025; sonne.shadow.radius = 5;
szene.add(sonne, sonne.target, hemi);
const boden = new T.Mesh(new T.PlaneGeometry(60, 60), new T.ShadowMaterial({ color: '#17304e', opacity: .3 })); boden.rotation.x = -Math.PI / 2; boden.position.y = -.03; boden.receiveShadow = true; szene.add(boden);

/* ---------- cast ---------- */
const P = sorten.map((s, i) => { const p = praline(s, i); p.zu = zutaten(s, i); szene.add(p.root, p.zu); return p; });
const film = tuetenModell(), band = schleife(); szene.add(film, band.g);

// Settle the seven in the bag once (tiny deterministic relaxation). The flat
// lozenge lies level; everything else lands at a random but topping-up tilt.
{
  const r = rng(29), order = [5, 0, 6, 1, 3, 2, 4], d = new T.Vector3(), rad = P.map((p, i) => i === 5 ? 1.12 : i === 6 ? 1.12 : 1.02);
  const X = P.map((p, i) => { const k = order.indexOf(i); return new T.Vector3((k % 2 ? 1 : -1) * (.6 + r() * .9), 1 + k * 1.1, (k % 3 - 1) * .9); });
  const flach = (i, j) => (i === 5 || j === 5) ? .62 : 1; // the lozenge is only half as tall
  for (let k = 0; k < 3200; k++) { X.forEach(v => v.y -= .01);
    for (let q = 0; q < 4; q++) { for (let i = 0; i < 7; i++) for (let j = 0; j < i; j++) { d.subVectors(X[i], X[j]); const s = flach(i, j); d.y /= s; const l = d.length() || 1, m = rad[i] + rad[j] - l; if (m > 0) { d.multiplyScalar(m / l / 2); d.y *= s; X[i].add(d); X[j].sub(d); } }
      X.forEach((v, i) => { const R = i === 5 ? 1.5 : rad[i] + .1, Rz = i === 5 ? 1 : R; v.x = clamp(v.x, -BAG.a + R, BAG.a - R); v.z = clamp(v.z, -BAG.d + Rz, BAG.d - Rz); v.y = Math.max(v.y, i === 5 ? .42 : i === 6 ? .66 : 1); }); } }
  P.forEach((p, i) => { p.pack = X[i]; const f = i > 4 ? .12 : 1; p.packQ = new T.Quaternion().setFromEuler(new T.Euler((.45 + (r() - .5) * .8) * f, i > 4 ? (r() - .5) * .3 : r() * 6, (r() - .5) * f, 'YXZ')); p.achse = new T.Vector3(r() - .5, r() - .5, r() - .5).normalize(); p.dreh = 1 + Math.floor(r() * 2); });
  [...P].sort((a, b) => b.pack.y - a.pack.y).forEach((p, k) => p.rang = k);
}

/* ---------- layout, rebuilt on resize ---------- */
let quer, B, H, tasten = [];
const V = (x, y, z) => new T.Vector3(x, y, z);
function layout() {
  B = innerWidth; H = innerHeight; quer = B / H > .95;
  ren.setPixelRatio(Math.min(devicePixelRatio, klein ? 1.75 : 2) * qual); ren.setSize(B, H, false); kam.aspect = B / H;
  const breit = [[-5.6, 17.4, 0], [-3.1, 14.1, 1.4], [-1.2, 18.6, -1.6], [.7, 15.1, .8], [2.6, 18.2, 0], [4.6, 14.4, -1], [6.4, 17.3, 1]];
  const hoch = [[-1.5, 25, 0], [1.4, 23.2, .6], [-1.1, 20.8, 1], [1.7, 18.8, -.6], [-1.6, 16.4, .4], [1.2, 14.4, .8], [-1.0, 12, 0]];
  P.forEach((p, i) => { p.luft = V(...(quer ? breit : hoch)[i]);
    p.bahn = new T.CatmullRomCurve3([p.pack, V(p.pack.x * .45, Math.max(p.pack.y + 1.4, 5.4), p.pack.z * .4), V(p.luft.x * .12, 8.2, p.luft.z * .3), V(p.luft.x * .72, p.luft.y + .5, p.luft.z), p.luft], false, 'centripetal'); });
  // camera keys: T, look-at, distance, elevation, subject shift in screen fractions (x right, y up)
  const s = quer ? { x: .14, y: -.012 } : { x: 0, y: .066 };
  const nah = quer ? Math.max(10.2, 16.2 / kam.aspect) : Math.max(11.5, 7.1 / kam.aspect);
  const bag = quer ? [20.5, .16, .2, -.015] : [Math.max(25, 12.8 / kam.aspect), .16, 0, -.115];
  const all = quer ? [0, 16.2, 0, Math.max(21, 33 / kam.aspect)] : [0, 18.4, 0, Math.max(39, 14.5 / kam.aspect)];
  const K = (t, x, y, z, d, el, sx, sy, az = 0) => ({ t, look: V(x, y, z), d, el, sx, sy, az });
  tasten = [K(0, 0, 3.6, 0, bag[0], bag[1], bag[2], bag[3], -.12), K(.3, 0, 4.2, 0, bag[0] * .96, bag[1], bag[2], bag[3], 0), K(.5, 0, 8.4, 0, bag[0] * 1.12, -.1, bag[2] * .5, 0, .1), K(.78, ...all, -.13, 0, quer ? .03 : .06, .06), K(.96, ...all.slice(0, 3), all[3] * .96, -.05, 0, quer ? .03 : .06, 0)];
  P.forEach((p, i) => { const l = p.luft, a = i % 2 ? .12 : -.12; tasten.push(K(1.24 + i, l.x, l.y, l.z, nah * 1.06, .1, s.x, s.y, a), K(1.84 + i, l.x, l.y, l.z, nah * .96, .05, s.x, s.y, -a)); });
  tasten.push(K(8.2, ...all, .02, 0, 0, 0), K(8.32, ...all.slice(0, 3), all[3], .0, 0, 0), K(8.56, 0, 6, 0, bag[0] * 1.15, .1, bag[2] * .5, 0, .1), K(8.76, 0, 3.8, 0, bag[0], bag[1], bag[2], bag[3], .05), K(9, 0, 3.6, 0, bag[0] * .97, bag[1], bag[2], bag[3], -.1));
  messen();
}

/* ---------- scroll -> T ---------- */
const teile = $$('[data-von]'); let marken = [], ziel = 0, t = 0;
function messen() { marken = teile.map(e => ({ y: e.getBoundingClientRect().top + scrollY, h: e.offsetHeight, a: +e.dataset.von, b: +e.dataset.bis })); }
function lesen() { const y = scrollY; let T0 = 0; for (const m of marken) if (y >= m.y - 1) T0 = lerp(m.a, m.b, clamp((y - m.y) / m.h)); return T0; }
addEventListener('scroll', () => { ziel = lesen(); }, { passive: true });

/* ---------- text and pointer lines ---------- */
const tafeln = sorten.map((s, i) => { const e = $('#' + s.id); return { e: e.querySelector('.tafel'), z: [...e.querySelectorAll('dl div')], l: [...document.querySelectorAll(`#linien g:nth-child(${i + 1}) path`)], c: [...document.querySelectorAll(`#linien g:nth-child(${i + 1}) circle`)] }; });
const auftakt = $('#auftakt .tafel'), sieben = $('#sieben'), schluss = $('#schluss .tafel'), flut = $('#flut'), nav = $$('nav a');
const zeig = (e, o, y = 0) => { e.style.opacity = o.toFixed(3); e.style.transform = `translate3d(0,${y.toFixed(1)}px,0)`; e.classList.toggle('weg', o < .02); };
const proj = new T.Vector3();
const schirm = v => { proj.copy(v).project(kam); return [(proj.x + 1) / 2 * B, (1 - proj.y) / 2 * H]; };

/* ---------- one frame ---------- */
const farben = [tuete, ...sorten.map(s => s.flut), tuete].map(c => new T.Color(c)), farbe = new T.Color();
const q1 = new T.Quaternion(), q2 = new T.Quaternion(), v1 = new T.Vector3(), e1 = new T.Euler(), look = new T.Vector3();
const maus = { x: 0, y: 0, tx: 0, ty: 0 };
if (matchMedia('(hover: hover)').matches && !ruhig) addEventListener('pointermove', e => { maus.tx = e.clientX / B - .5; maus.ty = e.clientY / H - .5; });

function bild(z) { // z: seconds, for idle motion only
  if (ruhig) z = 0;
  /* camera */
  let k = 0; while (k < tasten.length - 2 && t > tasten[k + 1].t) k++;
  const a = tasten[k], b = tasten[k + 1], f = step(a.t, b.t, t), L = n => lerp(a[n], b[n], f);
  look.lerpVectors(a.look, b.look, f); const el = L('el') + maus.y * .1, az = L('az') + maus.x * .22, d = L('d');
  kam.position.set(look.x + Math.sin(az) * Math.cos(el) * d, look.y + Math.sin(el) * d, look.z + Math.cos(az) * Math.cos(el) * d); kam.lookAt(look);
  kam.setViewOffset(B, H, -L('sx') * B, L('sy') * H, B, H); kam.updateMatrixWorld();

  /* bag and ribbon */
  const zu1 = 1 - step(.05, .16, t), zu2 = step(8.88, 8.96, t), knoten = Math.max(zu1, zu2);
  const offen = t < 5 ? raus((t - .15) / .13) * (1 + .06 * Math.sin(clamp((t - .15) / .2) * 9) * (1 - clamp((t - .15) / .2))) : 1 - step(8.76, 8.9, t);
  film.morphTargetInfluences[0] = offen;
  let huepf = 0;
  const inBag = t < 1.05 || t > 8.15; film.visible = band.g.visible = boden.visible = inBag;

  /* pralines */
  const fokus = P.map((p, i) => step(1.02 + i, 1.22 + i, t) * (1 - step(1.86 + i, 2.06 + i, t)));
  const fi = clamp(Math.floor(t - 1), 0, 6), stark = Math.max(...fokus), fm = fokus.indexOf(stark);
  P.forEach((p, i) => {
    let flug, landung = 0;
    if (t < 5) { const s = .23 + p.rang * .035; flug = raus((t - s) / .42); }
    else { const s = 8.3 + (6 - p.rang) * .036, x = clamp((t - s) / .24); flug = 1 - x ** 1.9; landung = clamp((t - s - .24) / .09); if (landung > 0 && landung < 1) huepf += Math.sin(landung * Math.PI * 2) * (1 - landung) * .035; }
    p.bahn.getPoint(flug, p.root.position);
    if (landung > 0 && landung < 1) p.root.position.y += Math.abs(Math.sin(landung * Math.PI * 1.5)) * (1 - landung) * .22;
    const w = fokus[i], frei = step(.75, 1, flug) * (1 - w);
    p.root.position.y += Math.sin(z * .9 + i * 1.7) * .16 * frei + Math.sin(z * .8) * .04 * w;
    // the others drift out and back to leave the stage to the one in focus
    if (i !== fm && stark > 0) { v1.subVectors(p.luft, P[fm].luft); v1.z *= .2; const l = Math.hypot(v1.x, v1.y) || 1; p.root.position.addScaledVector(v1, stark * (2.4 + 7 / l)); p.root.position.z -= stark * 7; }
    // orientation: packed pose + whole turns in flight, then a composed pose in focus
    q1.setFromAxisAngle(p.achse, flug * Math.PI * 2 * p.dreh + (z * .22 + t * 1.3) * step(.7, 1, flug)); p.root.quaternion.copy(q1).multiply(p.packQ);
    const auf = step(1.27 + i, 1.5 + i, t) * (1 - step(1.8 + i, 1.95 + i, t)), wieg = Math.sin(z * .7) * .05;
    e1.set(lerp(.62, p.rund ? .2 : .42, auf) + Math.cos(z * .6) * .03, lerp(-1.7, -.16, step(1.02 + i, 1.42 + i, t)) + wieg + (t - 1.6 - i) * -.35, 0); q2.setFromEuler(e1);
    p.root.quaternion.slerp(q2, w);
    // the cut: first a clean split, then the front half swings round to show its face
    const spalt = step(0, .3, auf), dreh = step(.18, 1, auf), g = p.rund ? 1 : .92;
    p.hinten.position.set((quer ? -.62 * g : -.42) * dreh, (quer ? .16 : .92) * dreh, -.06 * spalt);
    p.vorne.position.set((.35 * Math.sin(dreh * Math.PI) + (quer ? 1.24 : i === 5 ? .16 : .45) * dreh) * g, (quer ? -.62 : p.rund ? -1.3 : -1.0) * dreh, .32 * spalt + .75 * Math.sin(dreh * Math.PI) + .1 * dreh);
    p.vorne.rotation.set(-.28 * dreh, 2.8 * dreh, .3 * dreh);
    p.auf = auf;

    /* loose ingredients burst from the cut */
    const raus1 = auf; p.zu.visible = raus1 > .01;
    if (p.zu.visible) { p.zu.position.copy(p.root.position); p.zu.children.forEach((o, n) => { const u = o.userData, x = raus(clamp(raus1 * 1.35 - n * .035));
      o.position.copy(u.ziel); if (!quer) { const s = n % 2 ? -1 : 1, m = n >> 1; o.position.set(s * (1.25 - .55 * (m % 2) + .1 * m), s * (1 + .62 * (m % 3)) + (s > 0 ? .15 : -.2), -1.2 - m * .35); } else if (o.position.x < -1) o.position.z = Math.min(o.position.z, -1.2);
      o.position.multiplyScalar(x); o.position.y += Math.sin(z * .8 + n * 2) * .07 * x; o.scale.setScalar(Math.max(.001, u.k * x * (quer ? 1 : .72)));
      o.rotation.set(u.spin[0] + z * u.v + x * 2, u.spin[1] + z * u.v * .7 + t, u.spin[2]); if (sorten[i].id === 'maracuja') o.rotation.set(-.35 + .5 * Math.sin(u.spin[0]), .6 * Math.sin(u.spin[1] + z * .3), u.spin[2]); }); }
  });
  film.scale.set(1 - huepf * .7, 1 + huepf, 1 - huepf * .7); film.position.y = 0;

  /* ribbon: loops pull out, then the whole ribbon drops away */
  const fall = t < 5 ? step(.12, .27, t) : 1 - step(8.8, 8.9, t);
  band.l.scale.set(Math.max(.02, knoten), Math.max(.02, knoten), Math.max(.02, knoten)); band.knoten.scale.setScalar(Math.max(.02, lerp(.3, 1, knoten)));
  band.enden.scale.set(1, lerp(1.35, 1, knoten), 1);
  const weit = 1 + fall * 2.2; band.ring.scale.set(weit, 1, weit); band.g.position.set(fall * 1.8, BAG.hals - fall ** 1.7 * 9, fall * 4.5); band.g.rotation.set(fall * 1.1, fall * .7, -fall * .9); band.g.visible = inBag && fall < .99;

  /* light follows the subject */
  sonne.target.position.copy(look); sonne.position.set(look.x - lerp(7, 5.5, stark), look.y + lerp(11, 7, stark), look.z + lerp(8, 12, stark));
  const weite = lerp(inBag ? 10 : 5, 4.2, stark); const sc = sonne.shadow.camera; sonne.intensity = lerp(2.5, 1.9, stark); sc.left = sc.bottom = -weite; sc.right = sc.top = weite; sc.near = 1; sc.far = 40; sc.updateProjectionMatrix();

  /* colour flood: starts at the cut, covers the room, stays until the next cut */
  const n = t < 1.27 ? 0 : t >= 8.2 ? 8 : clamp(Math.floor(t - .27), 1, 7);
  const start = n === 8 ? 8.2 : 1.27 + (n - 1), x = n ? clamp((t - start) / .24) : 0;
  const alt = farben[Math.max(0, n - 1)], neu = farben[n];
  root.style.setProperty('--grund', '#' + alt.getHexString()); root.style.setProperty('--flut', '#' + neu.getHexString());
  let cx = B / 2, cy = H; if (n > 0 && n < 8) [cx, cy] = schirm(P[n - 1].root.position);
  flut.style.clipPath = `circle(${(x ** 1.7 * Math.hypot(B, H) * 1.05).toFixed(0)}px at ${cx.toFixed(0)}px ${cy.toFixed(0)}px)`;
  farbe.copy(alt).lerp(neu, step(.1, .8, x)); hemi.groundColor.copy(farbe); hemi.intensity = .9;

  /* words */
  zeig(auftakt, 1 - step(.03, .14, t), -40 * step(.03, .14, t));
  zeig(sieben, step(.7, .8, t) * (1 - step(1.0, 1.1, t)));
  zeig(schluss, step(8.86, 8.97, t), 24 * (1 - step(8.86, 8.97, t)));
  tafeln.forEach((f2, i) => { const o = step(1.3 + i, 1.42 + i, t) * (1 - step(1.82 + i, 1.92 + i, t)); zeig(f2.e, o, 36 * (1 - step(1.3 + i, 1.46 + i, t)) - 36 * step(1.8 + i, 1.92 + i, t));
    const an = quer && B > 899 && o > .02; f2.l[0].parentNode.style.display = an ? '' : 'none';
    if (an) { szene.updateMatrixWorld(); ['oben', 'huelle', 'innen'].forEach((n2, j) => { const zug = step(1.44 + i + j * .03, 1.56 + i + j * .03, t) * o; P[i].anker[n2].getWorldPosition(v1); const [x2, y2] = schirm(v1), r = f2.z[j].getBoundingClientRect(), x1 = r.right + 14, y1 = r.top + r.height / 2;
      const kn = Math.max(x1 + 20, x2 - Math.abs(y2 - y1) * .9 - 30); f2.l[j].setAttribute('d', `M${x1} ${y1}L${kn} ${y1}L${x2} ${y2}`); f2.l[j].style.strokeDashoffset = 1 - zug; f2.c[j].setAttribute('cx', x2); f2.c[j].setAttribute('cy', y2); f2.c[j].setAttribute('r', 4.5 * step(.8, 1, zug)); }); } });
  nav.forEach((e, i) => { const an = t > 1.15 + i && t < 2.1 + i; if (an !== (e.getAttribute('aria-current') === 'true')) an ? e.setAttribute('aria-current', 'true') : e.removeAttribute('aria-current'); });
  root.classList.toggle('mittendrin', t > .9 && t < 8.15);
  ren.render(szene, kam);
}

/* ---------- loop ---------- */
let qual = 1, vor = 0, langsam = 0;
// With reduced motion the film becomes nine stills that cross-fade.
const halt = [0, .97, ...sorten.map((_, i) => 1.65 + i), 9]; let still = -1;
function schritt(ms) {
  const dt = Math.min(.05, (ms - vor) / 1000 || .016);
  if (ms - vor > 34 && ms - vor < 400) { if (++langsam > 45 && qual > .55) { qual -= .2; langsam = 0; layout(); } } else langsam = Math.max(0, langsam - 1);
  vor = ms;
  if (ruhig) { let n = 0; halt.forEach((h, i) => { if (Math.abs(h - ziel) < Math.abs(halt[n] - ziel)) n = i; }); if (n !== still) { still = n; canvas.style.opacity = 0; setTimeout(() => { t = halt[n]; bild(0); canvas.style.opacity = 1; }, 180); } }
  else { t += (ziel - t) * (1 - Math.exp(-dt * 7)); if (Math.abs(ziel - t) < 1e-4) t = ziel; maus.x += (maus.tx - maus.x) * dt * 3; maus.y += (maus.ty - maus.y) * dt * 3; bild(ms / 1000); }
  requestAnimationFrame(schritt);
}
layout(); addEventListener('resize', () => { if (innerWidth !== B || Math.abs(innerHeight - H) > 120 || quer) { layout(); ziel = lesen(); if (ruhig) bild(0); } });
document.fonts?.ready.then(messen);
ziel = t = lesen(); bild(0); root.classList.add('bereit');
if (location.search.includes('pruefen')) window.pruefen = (x, z = 2) => { t = x; bild(z); }; else requestAnimationFrame(schritt);
