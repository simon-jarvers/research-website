// Blocking: the low-res models stand in for the final assets while camera, positions, timing and text are decided.
// World: x right, y up, the camera looks along -z and stays upright. The bag opens, all seven pralines rise and hang close above it,
// in the arrangement of the first one-shot. The camera moves in, goes from one to the next and back out. Around the praline it is
// looking at, the group opens up like under a lens, so the neighbours are out of frame; the lens travels with the camera.
import * as T from './three.module.min.js';
import { praline, zutaten, tuetenModell, BAG, stoff, ganz, rng } from './modelle.js';
import { texte, blau, anfang, ende } from './texte.js';
const $ = i => document.getElementById(i), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const st = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, V = (x, y, z) => new T.Vector3(x, y, z);
const N = 7, T0 = 1.9, F = T0 + N, ENDE = F + 1.75, start = i => T0 + i;

/* ---------- what can be directed ---------- */
const STANDARD = { dist: 12.5, arc: .09, tilt: .05, gap: 1, spread: 1, open: .36, text: 1, turn: 1, side: 1 };
const REGLER = { dist: ['Camera distance', 8, 20, .5], arc: ['Camera turn', 0, .5, .01], tilt: ['Camera height', -.4, .4, .01], gap: ['Halves apart', .6, 1.6, .05], turn: ['Second half turned away', 0, 1.6, .05], spread: ['Ingredient spread', .6, 1.6, .05], open: ['Opening length', .15, .6, .01], text: ['Text size', .6, 1.5, .05] };
const frisch = () => ({ scroll: 2.4, scenes: texte.map((_, i) => ({ ...STANDARD, side: i % 2 ? 1 : -1, arc: i % 2 ? .09 : -.09, tilt: [.04, -.10, .10, -.14, .03, .14, .02][i] })) });
let R = frisch(); try { let g = JSON.parse(localStorage.getItem('blocking-5')); if (!g && (g = JSON.parse(localStorage.getItem('blocking-4')))) g.scenes.forEach(r => { r.side *= -1; r.arc *= -1; }); if (g?.scenes?.length === N) { R = g; R.scenes.forEach(r => { r.turn ??= 1; }); } } catch {}

// How each praline breaks: position and turn of the back half (h) and the front half (v). A front half at y = 3.0 shows its full face,
// around 2.1 a three-quarter view, around 1.7 almost only its edge. No two are alike.
const POSE = [
  { h: [-1.02, .28, 0], hr: [.04, .10, .06], v: [1.12, -.45, .5], vr: [-.10, 2.12, .22] },
  { h: [-1.10, .42, -.7], hr: [.02, .80, -.08], v: [.72, -.50, 1.0], vr: [-.08, 2.95, .14] },
  { h: [-.95, .34, .1], hr: [.06, .16, .10], v: [1.05, -.72, .3], vr: [-.95, 2.55, .30] },
  { h: [-.72, -.34, .7], hr: [.02, .26, -.10], v: [1.05, .62, -1.0], vr: [.10, 2.30, -.26] },
  { h: [-1.12, .10, 0], hr: [.05, .58, .14], v: [1.10, -.22, .2], vr: [-.05, 2.02, -.10] },
  { h: [-.90, .46, -.2], hr: [.30, .12, .10], v: [.95, -.62, .6], vr: [.12, 2.62, -.26] },
  { h: [-1.00, -.10, .3], hr: [.10, .14, .04], v: [1.18, .12, -.3], vr: [-.12, 1.82, .20] }];

/* ---------- stage ---------- */
const hinten = $('hinten'), vorn = $('vorn'), ch = hinten.getContext('2d'), cv = vorn.getContext('2d');
const ren = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); ren.toneMapping = T.NeutralToneMapping; ren.setClearColor(0, 0);
const szene = new T.Scene(), kam = new T.PerspectiveCamera(30, 1, .3, 260), strom = new T.Group(), tuete = new T.Group(); szene.add(strom, tuete);
{ const e = new T.Scene(), wand = (c, k, w, h, p) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: 2 })); m.position.set(...p); m.lookAt(0, 0, 0); e.add(m); };
  e.background = new T.Color('#5d5a58'); wand('#fff8f0', 9, 3.2, 7, [-8, 3.5, 4]); wand('#ffffff', 3.2, 9, 5, [1, 10, 1]); wand('#dfeaff', 4.5, 1.4, 8, [9, 2, -4]); wand('#ffd9b0', 1.6, 8, 3, [4, -7, 5]);
  szene.environment = new T.PMREMGenerator(ren).fromScene(e, .015).texture; }
const sonne = new T.DirectionalLight('#fff0dc', 2.2); szene.add(sonne, sonne.target, new T.HemisphereLight('#ffffff', '#99aacc', .7));
const P = texte.map((s, i) => { const p = praline(s, i); p.zu = zutaten(s, i); const z = rng(700 + i * 31), sm = new T.MeshPhysicalMaterial({ color: '#2b1209', roughness: .4 }); p.splitter = [...Array(6)].map((_, k) => { const m = new T.Mesh(ganz((x, y, q) => 1 / Math.max(Math.abs(x) / .24 + Math.abs(y) / .5, Math.abs(y) / .17, Math.abs(q) / .045), 2), sm); m.userData = { d: V((z() - .5) * 2.2, -.9 - z() * 1.3, .2 + z() * 1.2), s: [z() * 6, z() * 6, z() * 6], k: .6 + z() * .9 }; p.root.add(m); return m; }); strom.add(p.root, p.zu); return p; });
{ // stand-in mango: one whole fruit, one cheek
  const haut = stoff({ color: '#b8402c', rough: .4, coat: .2, speck: '#7f8a2c', speckAmt: 1, speckScale: 1.1 }), fl = stoff({ color: '#ffa51e', rough: .4, coat: .2 }), ei = ganz((x, y, z) => 1 / Math.sqrt((x / .85) ** 2 + (y / .58) ** 2 + (z / .56) ** 2), 6), g = P[1].zu;
  const m = new T.Mesh(ei, haut); m.userData = { ziel: V(1.5, 2.5, -4), spin: [.3, .4, .2], v: .12, k: 1 }; const c = new T.Mesh(ei, fl); c.scale.set(1, 1, .45); const cg = new T.Group(); cg.add(c); cg.userData = { ziel: V(2.7, -1.9, .4), spin: [.5, -.4, .3], v: .15, k: .8 }; g.add(m, cg); }
const film = tuetenModell(); film.material.envMapIntensity = .5; tuete.add(film);
{ const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 8, 64, 64, 64); g.addColorStop(0, 'rgba(20,40,70,.5)'); g.addColorStop(1, 'rgba(20,40,70,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const b = new T.Mesh(new T.PlaneGeometry(9.5, 7.5), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false })); b.rotation.x = -Math.PI / 2; b.position.set(.5, -.03, -.1); film.boden = b; tuete.add(b); }
// clip: middle plate, two shoulders, two tips; only the creases bend
const clip = new T.Group(), falz = []; { const m = new T.MeshStandardMaterial({ color: '#e0a93a', metalness: 1, roughness: .25, side: 2 }), platte = w => new T.Mesh(new T.BoxGeometry(w, .5, .03), m); clip.add(platte(.6));
  for (const s of [-1, 1]) { const a = new T.Group(), b = new T.Group(), p = platte(.38), q = platte(.34); a.position.x = s * .3; p.position.x = s * .19; b.position.x = s * .38; q.position.x = s * .17; b.add(q); a.add(p, b); clip.add(a); falz.push([a, b, s]); } tuete.add(clip); }
{ // all seven in the bag, settled once as in the first one-shot; the flat almond one lies level
  const r = rng(29), order = [5, 0, 6, 1, 3, 2, 4], d = V(0, 0, 0), rad = P.map((_, i) => i > 4 ? 1.12 : 1.02), flach = (i, j) => i === 5 || j === 5 ? .62 : 1;
  const X = P.map((_, i) => { const k = order.indexOf(i); return V((k % 2 ? 1 : -1) * (.6 + r() * .9), 1 + k * 1.1, (k % 3 - 1) * .9); });
  for (let k = 0; k < 3200; k++) { X.forEach(v => v.y -= .01); for (let q = 0; q < 4; q++) { for (let i = 0; i < 7; i++) for (let j = 0; j < i; j++) { d.subVectors(X[i], X[j]); const f = flach(i, j); d.y /= f; const l = d.length() || 1, m = rad[i] + rad[j] - l; if (m > 0) { d.multiplyScalar(m / l / 2); d.y *= f; X[i].add(d); X[j].sub(d); } }
    X.forEach((v, i) => { const a = i === 5 ? 1.5 : rad[i] + .1, b = i === 5 ? 1 : a; v.x = clamp(v.x, -BAG.a + a, BAG.a - a); v.z = clamp(v.z, -BAG.d + b, BAG.d - b); v.y = Math.max(v.y, i === 5 ? .42 : i === 6 ? .66 : 1); }); } }
  P.forEach((p, i) => { p.pack = X[i]; const f = i > 4 ? .12 : 1; p.q0 = new T.Quaternion().setFromEuler(new T.Euler((.45 + (r() - .5) * .8) * f, i > 4 ? (r() - .5) * .3 : r() * 6, (r() - .5) * f, 'YXZ')); p.achse = V(r() - .5, r() - .5, r() - .5).normalize(); });
  [...P].sort((a, b) => b.pack.y - a.pack.y).forEach((p, k) => p.rang = k); }

const NAH = [1, .9, 1.06, .87, 1.04, .93, 1];

/* ---------- words: ordinary HTML, placed in the scene with the camera's own matrix ---------- */
let sprache = 'de'; try { sprache = localStorage.getItem('blocking-lang') || 'de'; } catch {}
const worte = [...Array(N + 2)].map((_, i) => { const e = document.createElement('div'); e.className = 'wort'; $('worte').append(e); const o = new T.Object3D(); (i && i <= N ? strom : szene).add(o); return { e, o }; });
function schreibe() { document.documentElement.lang = sprache; const zeile = (t, h) => t.map((x, k) => { const n = document.createElement(k ? 'p' : h); n.textContent = x; if (k > 1 && h === 'h2') n.className = 'klein'; return n; });
  worte.forEach((w, i) => w.e.replaceChildren(...zeile(i === 0 ? anfang[sprache] : i > N ? ende[sprache] : texte[i - 1][sprache], i ? 'h2' : 'h1'))); }

/* ---------- layout and camera keys ---------- */
let W, H, quer, Q, tasten = [], ruhe = [];

function baue() {
  const d = $('buehne'); W = d.clientWidth; H = d.clientHeight; quer = W / H > .9; Q = Math.min(devicePixelRatio || 1, 1.5); if (W * Q > 1700) Q = 1700 / W;
  ren.setPixelRatio(1); ren.setSize(Math.round(W * Q), Math.round(H * Q), false); for (const c of [hinten, vorn]) { c.width = Math.round(W * Q); c.height = Math.round(H * Q); } kam.aspect = W / H; kam.updateProjectionMatrix();
  $('film').style.height = `calc(${ENDE * R.scroll * 100}vh + 100vh)`;
  const f = quer ? Math.max(1, 1.62 / kam.aspect) : Math.max(1.35, .72 / kam.aspect);
  const breit = [[-5.6, 15.2, 0], [-3.1, 11.9, 1.4], [-1.2, 16.4, -1.6], [.7, 12.9, .8], [2.6, 16, 0], [4.6, 12.2, -1], [6.4, 15.1, 1]], hoch = [[-1.5, 23.6, 0], [1.4, 21.8, .6], [-1.1, 19.4, 1], [1.7, 17.4, -.6], [-1.6, 15, .4], [1.2, 13, .8], [-1, 10.7, 0]], ORT = i => V(...(quer ? breit : hoch)[i]);
  ruhe = texte.map((_, i) => { const r = R.scenes[i], s = r.side, pr = quer ? V(s * 2.45, 0, 0) : V(s * .15, 1.75, 0); return { ...r, d: r.dist * f * (quer ? NAH[i] : Math.max(1, NAH[i])), c: ORT(i).sub(pr), s, pr }; });
  P.forEach((p, i) => { const r = ruhe[i], a = p.pack; const o = p.ort = ORT(i);
    p.bahn = new T.CatmullRomCurve3([a, V(a.x * .6, 5.4, a.z * .5), V(o.x * .12, 8.2, o.z * .3), V(o.x * .72, o.y + .5, o.z), o], false, 'centripetal'); });
  // time, x y z, pitch of the whole view, then turn (a) and height (b) around the subject, roll
  const bx = quer ? -3.1 : 0, bz = quer ? 25 * f : 33 * f / 1.35, by = quer ? 5.1 : 7.4, mitte = quer ? 12.7 : 16.2, gz = quer ? Math.max(27, 40 / kam.aspect) : Math.max(41, 15.2 / kam.aspect * 1.25), 
    // stored as the point the camera looks at, its distance and its angles, so the aim stays steady while it moves
    K = (t, x, y, z, el, a = 0, b = 0, D = z) => { const p = el + b; tasten.push([t, x - Math.sin(a) * Math.cos(p) * D, y + Math.sin(p) * D, z - Math.cos(a) * Math.cos(p) * D, D, a, p]); }; tasten = [];
  K(0, bx - .4, by, bz, -.05, -.02); K(.45, bx + .2, by + .3, bz, -.05, .01); K(1.0, 0, mitte, gz, -.01); K(1.36, 0, mitte, gz * .98, 0);
  ruhe.forEach((r, i) => { const pos = (al, be, k) => [r.c.x + r.d * k * Math.sin(al) * Math.cos(be), r.c.y + r.d * k * Math.sin(be), r.c.z + r.d * k * Math.cos(al) * Math.cos(be)];
    K(start(i) + .20, ...pos(r.arc, r.tilt, 1.03), 0, r.arc, -r.tilt, r.d * 1.03); K(start(i) + .84, ...pos(-r.arc, r.tilt * .5, .97), 0, -r.arc, -r.tilt * .5, r.d * .97); });
  K(F + .40, 0, mitte, gz * .98, 0); K(F + .72, 0, mitte, gz, -.01); K(F + 1.25, bx, by, bz, -.05); K(ENDE, bx - .3, by, bz * .99, -.05, -.01);
  // words
  const k = .01; worte.forEach(({ o, e }, i) => { let g = 1; if (i === 0 || i > N) { g = quer ? 1.95 : 1.55; e.style.width = quer ? '460px' : '430px'; o.position.set((quer ? bx - 9.4 : -3.4), quer ? 5.3 : 13.2, quer ? 0 : -1); o.rotation.set(0, quer ? .16 : 0, 0); }
    else { const r = ruhe[i - 1]; g = r.text * (quer ? 1 : .92); e.style.width = quer ? '400px' : '370px'; o.position.copy(r.c).add(quer ? V(r.s > 0 ? -4.55 : .72, 0, -.3) : V(-1.72, -2.85, .2)); o.rotation.set(0, quer ? r.s * .2 : 0, 0); } o.scale.setScalar(k * g); o.ruhe = o.position.clone(); });
  // ingredients: far ones near the words, near ones only on the outer side
  P.forEach((p, i) => { const r = ruhe[i], tief = [-3.5, 2.6, -1.6, 1.4, -5.5, 3.4, -2.6, .8, -4.4, 1.9, -6]; p.zu.position.copy(p.ort); p.zu.children.forEach((o, n) => { const u = o.userData; let x = u.ziel.x * r.s * (quer ? 1.12 : .62), y = u.ziel.y * (quer ? 1.12 : 1.25), z = tief[n % 11]; if (x * r.s < .4 || !quer) z = -Math.abs(z); if (z > 0) { x *= 1.15; y *= 1.1; if (quer && n === 1 && i % 2) { z = r.d * .42; x *= 1.12; y *= 1.05; } } if (n === 3 && quer) { x = -r.s * 4.3; y = 1.75; z = 1.6; } const q = 1 - z / r.d; u.z2 = V(x * q, y * q, z).multiplyScalar(r.spread); }); });
  karte(true); zeichne();
}
function kamera(t) { // smooth curve through all keys, so the camera never stops dead
  let k = 0; while (k < tasten.length - 2 && t > tasten[k + 1][0]) k++; const A = tasten[Math.max(0, k - 1)], B = tasten[k], C = tasten[k + 1], D = tasten[Math.min(tasten.length - 1, k + 2)], h = C[0] - B[0], u = clamp((t - B[0]) / h), o = [];
  for (let j = 1; j < 7; j++) { const s1 = (B[j] - A[j]) / (B[0] - A[0] || 1), s2 = (C[j] - B[j]) / h, s3 = (D[j] - C[j]) / (D[0] - C[0] || 1), m = (a, b) => a * b <= 0 ? 0 : 2 * a * b / (a + b), m1 = k ? m(s1, s2) : 0, m2 = k < tasten.length - 2 ? m(s2, s3) : 0, u2 = u * u, u3 = u2 * u; o.push((2 * u3 - 3 * u2 + 1) * B[j] + (u3 - 2 * u2 + u) * h * m1 + (3 * u2 - 2 * u3) * C[j] + (u3 - u2) * h * m2); }
  const [x, y, z, weit, a, p] = o; return [x + Math.sin(a) * Math.cos(p) * weit, y - Math.sin(p) * weit, z + Math.cos(a) * Math.cos(p) * weit, 0, a, p, 0];
}

/* ---------- one frame ---------- */
let t = 0, ziel = 0; const q1 = new T.Quaternion(), q2 = new T.Quaternion(), q3 = new T.Quaternion(), e1 = new T.Euler(), v1 = V(0, 0, 0), ACHSX = V(1, 0, 0), ACHSY = V(0, 1, 0), ACHSZ = V(0, 0, 1);
function verlauf([a, b], x, y) { const g = ch.createRadialGradient(x, y, 0, x, y, Math.hypot(W, H) * Q * .62); g.addColorStop(0, a); g.addColorStop(1, b); return g; }
function zeichne() {
  const [x, y, z, el, a, b, r] = kamera(t); kam.position.set(x, y, z); kam.quaternion.setFromAxisAngle(ACHSX, el).multiply(q1.setFromAxisAngle(ACHSY, a)).multiply(q1.setFromAxisAngle(ACHSX, b)).multiply(q1.setFromAxisAngle(ACHSZ, r));
  sonne.position.copy(v1.set(-5, 7, 9).applyQuaternion(kam.quaternion)).add(kam.position); sonne.target.position.copy(v1.set(0, 0, -10).applyQuaternion(kam.quaternion)).add(kam.position); szene.environmentRotation.setFromQuaternion(kam.quaternion);
  // clip: tips unfold, then the shoulders, then it slips off and drops beside the bag
  const E = F - .2, auf = t < 5 ? st(.16, .40, t) : 1 - st(E + 1.62, E + 1.84, t), fort = t < 5 ? st(.38, .72, t) : 1 - st(E + 1.42, E + 1.68, t);
  for (const [A, B, s] of falz) { B.rotation.y = -s * lerp(1.95, .85, st(0, .6, auf)); A.rotation.y = -s * lerp(1.58, .95, st(.3, 1, auf)); } clip.position.set(.05 + 4.6 * fort, BAG.hals + 1.5 * fort - 7.4 * fort * fort, -.28 + 3.2 * fort); clip.rotation.set(5 * fort, Math.PI * 1.0 + .6 + 1.5 * fort, 2.4 * fort); clip.children.forEach(c => c.scale.set(1, 1, 1));
  film.morphTargetInfluences[0] = t < 5 ? st(.40, .62, t) : 1 - st(E + 1.42, E + 1.66, t); clip.visible = fort < .995;
  // pralines
  const vi = clamp(Math.floor(t - T0 - .84), -1, N - 2), blick = P[Math.max(0, vi)].ort.clone(), weite = st(T0 - .5, T0 + .16, t) * (1 - st(F - .14, F + .36, t)); if (vi >= 0) blick.lerp(P[vi + 1].ort, st(start(vi) + .84, start(vi) + 1.2, t));
  tuete.position.y = quer ? 0 : -8 * weite;
  const linse = (quer ? 8.2 : 9) * Math.max(...ruhe.map(r => r.d)) / (quer ? 13.2 : 20);
  P.forEach((p, i) => { const w = ruhe[i], ti = start(i); let o, fokus = 0, oeffnen = 0; p.root.visible = true; p.root.scale.setScalar(1);
    // out of the bag and up to a fixed place in the group; at the end the same way back
    const s0 = .52 + p.rang * .045, z = F + .48 + (6 - p.rang) * .05, runter = clamp((t - z) / .46), g1 = t < 5 ? st(s0, s0 + .5, t) : 1 - (.4 * runter * runter * (3 - 2 * runter) + .6 * runter ** 1.6);
    fokus = st(ti - .02, ti + .22, t) * (1 - st(ti + .82, ti + .98, t)); oeffnen = Math.min(clamp((t - ti - .20) / w.open), 1 - clamp((t - ti - .66) / .24)); p.fokus = fokus;
    p.bahn.getPointAt(clamp(g1), p.root.position); p.root.position.y += Math.sin(t * 2.2 + i * 1.7) * .14 * st(.7, 1, g1);
    // the lens: everything further than a praline's width from the point of attention moves outwards
    if (weite > .001) { v1.subVectors(p.root.position, blick); const z = v1.z; v1.z = 0; const l = v1.length() || 1; p.root.position.addScaledVector(v1, weite * linse * st(.5, 3.2, l) / l); }
    q1.setFromAxisAngle(p.achse, (g1 * 2.2 + (t - s0) * .5) * st(0, .5, g1)); p.root.quaternion.copy(q1).multiply(p.q0);
    // calm opening: a crack, then both halves drift apart and the front one turns its face to us
    const spalt = st(0, .22, oeffnen), dr = st(.10, 1, oeffnen), s = w.s, G = w.gap * (p.rund ? 1 : .95); e1.set(lerp(.42, p.rund ? .16 : .34, dr), lerp(-1.3, -.14, st(ti - .3, ti + .5, t)) - (t - ti - .5) * .25 - (quer ? (w.s - (i % 2 ? -1 : 1)) * .2 : 0), 0); q3.setFromEuler(e1); p.root.quaternion.slerp(q3, fokus);
    const po = POSE[i], tn = w.turn, hq = (a, k) => quer ? a[k] : [a[0] * .42, a[0] < 0 ? .98 : -1.05, a[2]][k], gy = lerp(2.95, po.vr[1], tn), bogen = Math.sin(dr * Math.PI);
    p.hinten.position.set(hq(po.h, 0) * dr * G, hq(po.h, 1) * dr * G, po.h[2] * dr - .05 * spalt); p.hinten.rotation.set(po.hr[0] * dr, po.hr[1] * dr * tn, po.hr[2] * dr);
    p.vorne.position.set((hq(po.v, 0) * dr + .22 * bogen) * G, hq(po.v, 1) * dr * G, .22 * spalt + po.v[2] * dr + .9 * bogen); p.vorne.rotation.set(po.vr[0] * dr * tn, gy * dr, po.vr[2] * dr);
    p.splitter.forEach(m => { const u = m.userData, g = 1 - (1 - clamp((oeffnen - .03) / .8)) ** 2, f = Math.max(0, t - ti - .3); m.visible = oeffnen > .02; m.position.copy(u.d).multiplyScalar(g * 1.15); m.position.y -= .5 * f * g; m.scale.setScalar(u.k * st(0, .12, oeffnen)); m.rotation.set(u.s[0] + g * 3 + f, u.s[1] + g * 2, u.s[2] + f); });
    p.auf = oeffnen; p.zu.visible = oeffnen > .03; if (p.zu.visible) p.zu.children.forEach((o2, n) => { const u = o2.userData, x2 = clamp((oeffnen - .08 - n * .022) / .72), g = 1 - (1 - x2) ** 2.4, nach = Math.max(0, t - ti - .3); o2.position.copy(u.z2).multiplyScalar(g * (1 + .05 * nach)); o2.scale.setScalar(Math.max(.001, u.k * st(0, .4, x2) * (quer ? 1 : .8)));
      o2.rotation.set(u.spin[0] + nach * u.v * 3, u.spin[1] + nach * u.v * 2.4, u.spin[2] + nach * .3); }); });
  szene.updateMatrixWorld(); kam.updateMatrixWorld();
  // colour floods in from the praline
  let n = 0; for (let i = 0; i < N; i++) if (t > start(i) - .06) n = i + 1; if (t > F - .02) n = N + 1; const farbe = k => k && k <= N ? texte[k - 1].flut : blau, seit = n > N ? F - .02 : start(n - 1) - .06, f = n ? clamp((t - seit) / .32) : 1;
  const mx = W * Q / 2, my = H * Q / 2; let cx = mx, cy = my; if (n && n <= N) { P[n - 1].root.getWorldPosition(v1).project(kam); cx = (v1.x + 1) * mx; cy = (1 - v1.y) * my; } else if (n) { v1.set(0, 6, 0).project(kam); cx = (v1.x + 1) * mx; cy = (1 - v1.y) * my; }
  ch.fillStyle = verlauf(farbe(f < 1 ? n - 1 : n), mx, my); ch.fillRect(0, 0, hinten.width, hinten.height); if (f < 1) { ch.save(); ch.beginPath(); ch.arc(cx, cy, Math.hypot(mx, my) * 2 * (f * f * (3 - 2 * f)), 0, 7); ch.clip(); ch.fillStyle = verlauf(farbe(n), mx, my); ch.fillRect(0, 0, hinten.width, hinten.height); ch.restore(); }
  // words in space
  const fpx = H / 2 / Math.tan(kam.fov * Math.PI / 360); let schnitt = 0;
  worte.forEach(({ e, o }, i) => { let op; if (!i) op = 1 - st(.66, .86, t); else if (i > N) op = st(F + 1.25, F + 1.5, t); else { const ti = start(i - 1), an = st(ti + .14, ti + .42, t); op = an * (1 - st(ti + .74, ti + .90, t)); o.position.copy(o.ruhe); o.position.z -= (1 - an) * 3; o.updateMatrixWorld(); }
    if (op > .01) { v1.setFromMatrixPosition(o.matrixWorld).applyMatrix4(kam.matrixWorldInverse); const d = -v1.z; op *= st(2.2, 5, d); if (op > .01 && d > 1) { schnitt = d; const c = kam.matrixWorldInverse.elements, m = o.matrixWorld.elements, F = v => v.toFixed(6); e.style.transform = `translateZ(${fpx}px) matrix3d(${[c[0], -c[1], c[2], c[3], c[4], -c[5], c[6], c[7], c[8], -c[9], c[10], c[11], c[12], -c[13], c[14], c[15]].map(F)}) matrix3d(${[m[0], m[1], m[2], m[3], -m[4], -m[5], -m[6], -m[7], m[8], m[9], m[10], m[11], m[12], m[13], m[14], m[15]].map(F)}) translate(0,-50%)`; } }
    e.style.opacity = op; e.style.visibility = op > .01 ? 'visible' : 'hidden'; }); $('worte').style.perspective = fpx + 'px';
  // scene behind the words, then what flies in front of them
  const pass = (c, nahe, weit) => { kam.near = nahe; kam.far = weit; kam.updateProjectionMatrix(); ren.render(szene, kam); c.drawImage(ren.domElement, 0, 0); }; cv.clearRect(0, 0, vorn.width, vorn.height);
  pass(ch, schnitt || .3, 260); if (schnitt > .4) pass(cv, .3, schnitt);
  karte(); const k = szeneBei(t); if (k !== aktiv) { aktiv = k; [...$('marken').children].forEach((m, i) => m.toggleAttribute('aria-current', i === k)); if ($('folgen').checked) waehle(k); } $('zeit').value = t;
}

/* ---------- map: the set from above, camera at the bottom looking up ---------- */
const kc = $('karte'), kx = kc.getContext('2d'); let weg;
function karte(neu) { const w = kc.clientWidth, h = kc.clientHeight; if (!w) return; if (neu) { kc.width = w * 2; kc.height = h * 2; weg = []; for (let i = 0; i <= 500; i++) weg.push(kamera(i / 500 * ENDE)); }
  const breite = Math.max(12, ...weg.map(p => Math.abs(p[0]) + 4)), mm = (w - 24) / breite / 2, px = x => (12 + (x + breite) * mm) * 2, py = z => (22 + (z + 2) * Math.min(mm, (h - 34) / 48)) * 2; kx.clearRect(0, 0, kc.width, kc.height); kx.lineWidth = 3; kx.strokeStyle = '#24110a55'; kx.beginPath(); weg.forEach((p, i) => i ? kx.lineTo(px(p[0]), py(p[2])) : kx.moveTo(px(p[0]), py(p[2]))); kx.stroke();
  kx.fillStyle = '#86b4e5'; for (const x of [0]) kx.fillRect(px(x - 2.6), py(-2), px(2.6) - px(-2.6), py(2) - py(-2)); P.forEach((p, i) => { if (!p.root.visible) return; p.root.getWorldPosition(v1); kx.fillStyle = texte[i].flut[1]; kx.beginPath(); kx.arc(px(v1.x), py(v1.z), 7, 0, 7); kx.fill(); });
  v1.set(0, 0, -1).applyQuaternion(kam.quaternion); const an = Math.atan2(v1.z, v1.x), X = px(kam.position.x), Y = py(kam.position.z); kx.fillStyle = '#24110a'; kx.beginPath(); kx.moveTo(X, Y); for (const d of [-.32, .32]) kx.lineTo(X + Math.cos(an + d) * 40, Y + Math.sin(an + d) * 40); kx.fill(); kx.beginPath(); kx.arc(X, Y, 8, 0, 7); kx.fill(); }

/* ---------- controls ---------- */
const SZ = [['Bag opens', 0], ['Floating above the bag', 1.3], ...texte.map((s, i) => [s.en[0], start(i) + .60]), ['Back into the bag', F + .5], ['Closed', ENDE]]; let aktiv = -1, gewaehlt = 2, spielt = 0;
const szeneBei = x => x < .6 ? 0 : x < T0 - .1 ? 1 : x < F ? 2 + clamp(Math.floor(x - T0 + .1), 0, 6) : x < F + 1.2 ? 9 : 10;
const strecke = () => $('film').offsetHeight - H, geh = (x, weich) => scrollTo({ top: $('film').offsetTop + clamp(x / ENDE) * strecke(), behavior: weich ? 'smooth' : 'auto' });
$('marken').innerHTML = SZ.map(([n]) => `<button type="button">${n}</button>`).join(''); [...$('marken').children].forEach((b, i) => b.addEventListener('click', () => { stopp(); geh(SZ[i][1]); }));
$('zeit').max = ENDE; $('zeit').addEventListener('input', e => { stopp(); geh(+e.target.value); });
const stopp = () => { spielt = 0; $('spiel').textContent = 'Play'; }; $('spiel').addEventListener('click', () => { if (spielt) return stopp(); if (t > ENDE - .05) { geh(0); t = 0; } spielt = 1; $('spiel').textContent = 'Pause'; uhr = 0; los(); }); addEventListener('wheel', stopp, { passive: true }); addEventListener('touchstart', e => { if (!e.target.closest('#pult,#leiste')) stopp(); }, { passive: true });
$('regler').innerHTML = Object.entries(REGLER).map(([k, [n, a, b, s]]) => `<label for="r-${k}"><span>${n}</span><output id="o-${k}"></output><input type="range" id="r-${k}" min="${a}" max="${b}" step="${s}"></label>`).join('');
$('auswahl').innerHTML = '<option value="-1">All pralines</option>' + texte.map((s, i) => `<option value="${i}">${s.en[0]}</option>`).join('');
const betrifft = () => +$('auswahl').value < 0 ? R.scenes : [R.scenes[$('auswahl').value]], merke = () => { try { localStorage.setItem('blocking-5', JSON.stringify(R)); } catch {} };
function zeigWerte() { const r = +$('auswahl').value < 0 ? R.scenes[0] : R.scenes[$('auswahl').value]; for (const k in REGLER) { const v = k === 'arc' && +$('auswahl').value < 0 ? Math.abs(r[k]) : r[k]; $('r-' + k).min = k === 'arc' && +$('auswahl').value >= 0 ? -.5 : REGLER[k][1]; $('r-' + k).value = v; $('o-' + k).textContent = (+v).toFixed(2).replace(/\.?0+$/, ''); } $('r-scroll').value = R.scroll; $('o-scroll').textContent = R.scroll.toFixed(1); $('seite').textContent = +$('auswahl').value < 0 ? 'Swap all sides' : r.side > 0 ? 'Praline is right, swap' : 'Praline is left, swap'; }
function waehle(k) { const i = k - 2; if (i >= 0 && i < N && +$('auswahl').value >= 0) { $('auswahl').value = i; zeigWerte(); } }
$('auswahl').addEventListener('change', () => { zeigWerte(); const v = +$('auswahl').value; if (v >= 0) { stopp(); geh(start(v) + .60); } });
for (const k in REGLER) $('r-' + k).addEventListener('input', e => { const v = +e.target.value, alle = +$('auswahl').value < 0; betrifft().forEach(r => r[k] = k === 'arc' && alle ? v * Math.sign(r.arc || r.side) : v); merke(); zeigWerte(); baue(); });
$('r-scroll').addEventListener('input', e => { const x = t; R.scroll = +e.target.value; merke(); zeigWerte(); baue(); geh(x); }); $('seite').addEventListener('click', () => { betrifft().forEach(r => { r.side *= -1; r.arc *= -1; }); merke(); zeigWerte(); baue(); });
$('zurueck').addEventListener('click', () => { R = frisch(); merke(); zeigWerte(); baue(); });
$('kopie').addEventListener('click', async () => { const s = JSON.stringify(R); $('text').value = s; $('text').hidden = false; try { await navigator.clipboard.writeText(s); $('kopie').textContent = 'Copied'; } catch { $('text').select(); $('kopie').textContent = 'Select and copy below'; } setTimeout(() => $('kopie').textContent = 'Copy settings', 2500); });
$('sprache').addEventListener('click', () => { sprache = sprache === 'de' ? 'en' : 'de'; try { localStorage.setItem('blocking-lang', sprache); } catch {} schreibe(); $('sprache').textContent = sprache === 'de' ? 'Text: German' : 'Text: English'; wecke(); }); $('sprache').textContent = sprache === 'de' ? 'Text: German' : 'Text: English';
$('auf').addEventListener('click', () => { const z = $('pult').toggleAttribute('hidden'); $('auf').setAttribute('aria-expanded', !z); if (!z) karte(true); wecke(); });
addEventListener('keydown', e => { if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return; const d = { ArrowRight: .05, ArrowLeft: -.05 }[e.key]; if (d) { stopp(); geh(ziel + d); } });

/* ---------- loop ---------- */
let laeuft = 0, uhr = 0; const lies = () => { ziel = clamp(scrollY / strecke()) * ENDE; wecke(); }; function wecke() { if (!laeuft) { laeuft = 1; requestAnimationFrame(takt); } } const los = wecke;
function takt(ms) { if (spielt) { const dt = uhr ? Math.min(.05, (ms - uhr) / 1000) : 0; uhr = ms; ziel = t = Math.min(ENDE, t + dt * .24); geh(t); if (t >= ENDE) stopp(); } else { const d = ziel - t; t = Math.abs(d) < .0005 ? ziel : t + d * .14; } zeichne(); if (spielt || t !== ziel) requestAnimationFrame(takt); else laeuft = 0; }
addEventListener('scroll', () => { if (!spielt) lies(); }, { passive: true }); addEventListener('resize', () => { baue(); lies(); });
schreibe(); zeigWerte(); $('pult').hidden = true; $('auf').setAttribute('aria-expanded', false); baue(); ziel = t = clamp(scrollY / strecke()) * ENDE; zeichne(); document.body.classList.add('da'); self.block = { geh: x => { ziel = t = x; geh(x); zeichne(); }, stand: () => ({ t, ziel }) };
