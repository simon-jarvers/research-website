// Plays the rendered film by scrolling. Pictures come in a few animated WebP files, coarse ones first; only the ones around the
// current position are kept decoded, so phones do not run out of memory. Words are live text that follows the recorded camera.
const $ = i => document.getElementById(i),
  clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  lerp = (a, b, f) => a + (b - a) * f;
const JE = 40,
  LETZT = 426,
  ENDE = 10.65,
  T0 = 1.9,
  F = 8.9,
  start = i => T0 + i; // 40 pictures per unit of film
const grund = $('grund'),
  g = grund.getContext('2d'),
  bild = $('bild'),
  b = bild.getContext('2d'),
  worte = [...document.querySelectorAll('.wort')];
let t = 0,
  ziel = 0,
  art,
  VW,
  VH,
  W,
  H,
  Q,
  spur,
  lager,
  wahl = 0;

/* ---------- pictures ---------- */
function neuesLager(name) {
  const L = { packs: [], idx: null, offen: new Map(), laeuft: new Set(), weg: false, geladen: 0 };
  const hole = async (u, art) => {
    for (let v = 0; ; v++)
      try {
        const r = await fetch(u);
        if (!r.ok) throw Error(u + ' ' + r.status);
        return await r[art]();
      } catch (e) {
        if (v > 3 || L.weg) throw e;
        await new Promise(f => setTimeout(f, 600 * 2 ** v));
      }
  };
  L.fertig = (async () => {
    L.idx = await hole(`f/${name}.json`, 'json');
    let k = 0;
    const zug = async () => {
      while (k < L.idx.packs && !L.weg) {
        const n = k++;
        try {
          L.packs[n] = await hole(`f/${name}${String(n).padStart(2, '0')}.webp`, 'blob');
        } catch (e) {
          console.error(e);
        }
        if (L.weg) return;
        L.geladen++;
        if (L === lager) {
          stand();
          wecke();
        }
      }
    };
    await Promise.all([zug(), zug(), zug()]);
  })();
  L.da = n => {
    const f = L.idx?.f[n];
    return !!f && !!L.packs[f[0]];
  };
  return L;
}
const stand = () => {
  const p = lager.idx ? lager.geladen / lager.idx.packs : 0;
  $('stand').textContent = p < 1 ? `${Math.round(p * 100)} %` : '';
};
// one picture out of an animated WebP, as a still WebP of its own
function einzeln(L, [p, a, l]) {
  const k = new DataView(new ArrayBuffer(30)),
    wort = (o, s) => [...s].forEach((c, i) => k.setUint8(o + i, c.charCodeAt(0))),
    [w, h] = L.idx.gr;
  wort(0, 'RIFF');
  k.setUint32(4, 22 + l, true);
  wort(8, 'WEBPVP8X');
  k.setUint32(16, 10, true);
  k.setUint32(20, 16, true);
  k.setUint32(24, w - 1, true);
  k.setUint16(27, h - 1, true);
  return new Blob([k, L.packs[p].slice(a, a + l)], { type: 'image/webp' });
}
let richtung = 1;
function besorge(x) {
  // decode what is needed now, then what comes next in the direction of travel
  const L = lager,
    m = Math.floor(x),
    soll = [];
  if (!L.idx) return;
  const vor = art === 'hoch' ? 9 : 12;
  let nah = null;
  for (let d = 0; d <= LETZT && nah === null; d++) nah = L.da(m - d) ? m - d : L.da(m + d) ? m + d : null;
  if (nah !== null) soll.push(nah);
  for (let d = 0; d <= vor; d++)
    for (const n of d < 5 ? [m + richtung * d, m + (richtung > 0 ? 1 - d : d)] : [m + richtung * d])
      if (n >= 0 && n <= LETZT && L.da(n) && !soll.includes(n)) soll.push(n);
  for (const [n, B] of L.offen)
    if (Math.abs(n - m) > vor + 6 && n !== nah) {
      B.close();
      L.offen.delete(n);
    }
  for (const n of soll) {
    if (L.laeuft.size >= 4) break;
    if (L.offen.has(n) || L.laeuft.has(n)) continue;
    L.laeuft.add(n);
    createImageBitmap(einzeln(L, L.idx.f[n]))
      .then(
        B => {
          if (L.weg) B.close();
          else L.offen.set(n, B);
        },
        e => {
          console.error(n, e);
          L.idx.f[n] = null;
        },
      )
      .finally(() => {
        L.laeuft.delete(n);
        if (!L.weg) {
          neu = true;
          wecke();
        }
      });
  }
}
let neu = true,
  gemalt = '';
function male(x) {
  const n = Math.floor(x),
    f = x - n,
    A = lager.offen.get(n),
    B = lager.offen.get(n + 1);
  let k = '';
  if (A && (B || f < 0.02))
    k = `${n}+${f.toFixed(2)}`; // two neighbours melt into each other, so slow scrolling stays smooth
  else {
    let e = 1e9,
      z = -1;
    for (const m of lager.offen.keys())
      if (Math.abs(m - x) < e) {
        e = Math.abs(m - x);
        z = m;
      }
    if (z < 0) return;
    k = `${z}`;
  }
  if (k === gemalt) return;
  gemalt = k;
  b.globalCompositeOperation = 'source-over';
  b.clearRect(0, 0, bild.width, bild.height);
  b.imageSmoothingQuality = 'high';
  if (!k.includes('+')) {
    b.globalAlpha = 1;
    b.drawImage(lager.offen.get(+k), 0, 0, bild.width, bild.height);
    return;
  }
  b.globalAlpha = f < 0.02 ? 1 : 1 - f;
  b.drawImage(A, 0, 0, bild.width, bild.height);
  if (f >= 0.02) {
    b.globalCompositeOperation = 'lighter';
    b.globalAlpha = f;
    b.drawImage(B, 0, 0, bild.width, bild.height);
  }
  b.globalAlpha = 1;
}

/* ---------- layout ---------- */
const spuren = {},
  lager_ = {};
async function baue() {
  VW = $('buehne').clientWidth;
  VH = $('mass').offsetHeight;
  const ganz = $('buehne').clientHeight,
    a = VW / VH < 0.9 ? 'hoch' : 'quer',
    A = a === 'hoch' ? 0.5 : 16 / 9;
  // the picture fills the screen as far as at most a small strip is cut off; where it ends inside the screen it fades out
  const passt = Math.min(VW, VH * A),
    fuellt = Math.max(VW, VH * A);
  W = a === 'hoch' ? Math.min(VH * A, VW * 1.09) : Math.min(fuellt, passt * (VW / VH > A ? 1.12 : 1.05));
  H = W / A; // upright nothing is cut off above and below: the titles sit there
  $('worte').className = a;
  const dx = (VW - W) / 2,
    dy = (VH - H) / 2;
  Q = Math.min(devicePixelRatio || 1, (a === 'hoch' ? 800 : 1600) / W);
  grund.width = Math.ceil(VW / 4);
  grund.height = Math.ceil(ganz / 4);
  bild.width = Math.round(W * Q);
  bild.height = Math.round(H * Q);
  gemalt = '';
  Object.assign(bild.style, { width: W + 'px', height: H + 'px', left: dx + 'px', top: dy + 'px' });
  const m = [];
  if (dx > 0.5) m.push('linear-gradient(90deg,#0000,#000 7%,#000 93%,#0000)');
  if (dy > 0.5) m.push('linear-gradient(#0000,#000 7%,#000 93%,#0000)');
  else if (ganz - VH > 1) m.push('linear-gradient(#000 93%,#0000)');
  bild.style.maskImage = m.join(',') || 'none';
  bild.style.maskComposite = 'intersect';
  const w = $('worte').style,
    k = H / 900;
  w.width = (a === 'hoch' ? 450 : 1600) + 'px';
  w.height = '900px';
  w.transform = `translate(${dx}px,${dy}px) scale(${k})`;
  if (a !== art) {
    art = a;
    if (lager) {
      lager.weg = true;
      lager.offen.forEach(B => B.close());
    }
    lager = neuesLager(a);
    stand();
    const s = (spuren[a] ??= await (await fetch(`${a}_spur.json`)).json());
    if (a !== art) return;
    spur = s;
    w.perspective = s.persp + 'px';
    worte.forEach((e, i) => (e.style.width = s.breite[i] + 'px'));
  }
  neu = true;
  wecke();
}

/* ---------- one moment ---------- */
const lauf = f => f * f * (3 - 2 * f);
function verlauf([a, c]) {
  const x = grund.width / 2,
    y = VH / 8,
    v = g.createRadialGradient(x, y, 0, x, y, Math.hypot(grund.width, grund.height) * 0.62);
  v.addColorStop(0, a);
  v.addColorStop(1, c);
  return v;
}
let grundAlt = '';
function zeichne() {
  const x = clamp(t * JE, 0, LETZT);
  if (!spur) return;
  let n = 0;
  for (let i = 0; i < 7; i++) if (t > start(i) - 0.06) n = i + 1;
  if (t > F - 0.02) n = 8;
  const f = n ? clamp((t - (n > 7 ? F - 0.02 : start(n - 1) - 0.06)) / 0.32) : 1,
    gk = `${n} ${f} ${grund.width} ${grund.height}`;
  if (gk !== grundAlt) {
    grundAlt = gk;
    g.fillStyle = verlauf(FARBEN[f < 1 ? n - 1 : n]);
    g.fillRect(0, 0, grund.width, grund.height);
    if (f < 1) {
      const m = spur.mitte[Math.round(x)] ?? spur.mitte[Math.round(x) + 1] ?? spur.mitte[Math.round(x) - 1] ?? [0.5, 0.5];
      g.save();
      g.beginPath();
      g.arc(((VW - W) / 2 + m[0] * W) / 4, ((VH - H) / 2 + m[1] * H) / 4, Math.hypot(grund.width, grund.height) * 1.2 * lauf(f), 0, 7);
      g.clip();
      g.fillStyle = verlauf(FARBEN[n]);
      g.fillRect(0, 0, grund.width, grund.height);
      g.restore();
    }
  }
  besorge(x);
  male(x);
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

/* ---------- scrolling and playing ---------- */
const strecke = () => $('film').offsetHeight - $('buehne').offsetHeight,
  geh = x => scrollTo(0, clamp(x / ENDE) * strecke());
const rast = x => Math.min(LETZT, Math.round(x * JE)) / JE; // it always comes to rest on a whole picture, never between two
let laeuft = false,
  uhr = 0,
  spielt = false;
const ruhig = matchMedia('(prefers-reduced-motion:reduce)');
function wecke() {
  if (!laeuft) {
    laeuft = true;
    uhr = 0;
    requestAnimationFrame(takt);
  }
}
function takt(ms) {
  const dt = uhr ? Math.min(0.05, (ms - uhr) / 1000) : 1 / 60;
  uhr = ms;
  const alt = t;
  if (spielt) {
    t = ziel = Math.min(ENDE, t + dt * 0.3);
    geh(t);
    if (t >= ENDE) stopp();
  } else {
    const d = ziel - t;
    t = Math.abs(d) < 0.0005 || ruhig.matches ? ziel : t + d * (1 - Math.exp(-dt * 9));
  }
  if (t !== alt) richtung = t > alt ? 1 : -1;
  neu = false;
  zeichne();
  if (spielt || t !== ziel || neu) requestAnimationFrame(takt);
  else laeuft = false;
}
const de = () => document.documentElement.lang === 'de',
  schilder = () => {
    $('spiel').textContent = spielt ? (de() ? 'Anhalten' : 'Pause') : de() ? 'Abspielen' : 'Play';
    $('sprache').textContent = de() ? 'English' : 'Deutsch';
    $('sprache').lang = de() ? 'en' : 'de';
  };
function stopp() {
  if (spielt) {
    spielt = false;
    ziel = rast(t);
    schilder();
    wecke();
  }
}
$('spiel').addEventListener('click', () => {
  if (spielt) return stopp();
  if (t > ENDE - 0.05) {
    t = ziel = 0;
    geh(0);
  }
  spielt = true;
  schilder();
  wecke();
});
$('sprache').addEventListener('click', () => {
  document.documentElement.lang = de() ? 'en' : 'de';
  schilder();
});
addEventListener(
  'scroll',
  () => {
    if (!spielt) {
      ziel = rast(clamp(scrollY / strecke()) * ENDE);
      wecke();
    }
  },
  { passive: true },
);
addEventListener('wheel', stopp, { passive: true });
addEventListener(
  'touchstart',
  e => {
    if (!e.target.closest('#leiste')) stopp();
  },
  { passive: true },
);
addEventListener('keydown', e => {
  if (/^(Arrow|Page|Home|End)/.test(e.key)) stopp();
});
let breit = 0;
addEventListener('resize', baue);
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
schilder();
t = ziel = rast(clamp(scrollY / strecke()) * ENDE);
baue().catch(e => {
  console.error(e);
  $('stand').textContent = 'Der Film konnte nicht geladen werden.';
});
self.film = {
  geh: x => {
    t = ziel = x;
    geh(x);
    wecke();
  },
  stand: () => ({ t, art, offen: lager?.offen.size, geladen: lager?.geladen, packs: lager?.idx?.packs, gemalt, neu, laeuft }),
};
