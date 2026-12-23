"""Preview page = the approved blocking page, but with rendered frames instead of the stand-in models."""

import os, shutil

N = 16
os.makedirs("vorschau/f", exist_ok=True)
for f in ("modelle.js", "three.module.min.js", "texte.js", "hanken-grotesk.woff2"):
    shutil.copy("block/" + f, "vorschau/")
s = open("block/regie.js").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)


r("let R = frisch(); try {", "const R = frisch(); if (0) try {")
r("if (g?.scenes?.length === N) { R = g; ", "if (g?.scenes?.length === N) { ")
r("{ R = frisch(); merke(); zeigWerte(); baue(); }", "{}")
r(
    "W = d.clientWidth; H = d.clientHeight; quer = W / H > .9;",
    "VW = d.clientWidth; VH = d.clientHeight; W = Math.min(VW, VH * 16 / 9); H = W * 9 / 16; quer = true;",
)
r("let W, H, quer,", "let VW, VH, W, H, quer,")
r(
    "for (const c of [hinten, vorn]) { c.width = Math.round(W * Q); c.height = Math.round(H * Q); }",
    "hinten.width = Math.round(VW * Q); hinten.height = Math.round(VH * Q); vorn.width = vorn.height = 1; const w0 = $('worte').style; w0.width = W + 'px'; w0.height = H + 'px'; w0.left = (VW - W) / 2 + 'px'; w0.top = (VH - H) / 2 + 'px';",
)
r(
    "function zeichne() {\n",
    f"function zeichne() {{\n  const echt = t, bildNr = Math.min(BILDER - 1, Math.round(t * {N})); t = bildNr / {N};\n",
)
i = s.index("  // colour floods in from the praline")
j = s.index("  // words in space", i)
flut = s[i:j]
flut = (
    flut.replace("t > start(i)", "echt > start(i)")
    .replace("t > F -", "echt > F -")
    .replace("(t - seit)", "(echt - seit)")
    .replace(
        "const mx = W * Q / 2, my = H * Q / 2;", "const mx = hinten.width / 2, my = hinten.height / 2, bx = W * Q / 2, by = H * Q / 2;"
    )
    .replace("cx = (v1.x + 1) * mx; cy = (1 - v1.y) * my;", "cx = mx + v1.x * bx; cy = my - v1.y * by;")
    .replace("Math.hypot(mx, my) * 2", "Math.hypot(mx, my) * 2.4")
)
s = s[:i] + flut + s[j:]
r("Math.hypot(W, H) * Q * .62", "Math.hypot(hinten.width, hinten.height) * .62")
i = s.index("  const pass = (c, nahe")
j = s.index("  karte();", i)
s = (
    s[:i]
    + "  let shot = null; for (let k = 0; k < BILDER && !shot; k++) shot = bilder[bildNr - k]?.ok ? bilder[bildNr - k] : bilder[bildNr + k]?.ok ? bilder[bildNr + k] : null; if (shot) { ch.imageSmoothingQuality = 'high'; ch.drawImage(shot.b, shot.x, shot.y, 960, 540, (VW - W) / 2 * Q, (VH - H) / 2 * Q, W * Q, H * Q); }\n  t = echt;"
    + s[j:].replace("  karte();", "", 1)
)
r(
    "/* ---------- one frame ---------- */",
    f"""/* ---------- rendered frames ---------- */
const BILDER = Math.floor(ENDE * {N} + 1e-6) + 1, bilder = []; let fertig = 0;
{{ const boegen = Math.ceil(BILDER / 9), folge = [...Array(boegen).keys()].sort((a, b) => (a % 3 > 0) - (b % 3 > 0) || a - b); let k = 0; // sheets of 3 x 3 frames, every third first, so the whole film can be scrubbed early
  const naechstes = () => {{ if (k >= boegen) return; const n = folge[k++], b = new Image(), weiter = () => {{ fertig++; $('stand').textContent = fertig < boegen ? `Loading ${{Math.round(fertig / boegen * 100)}} %` : ''; wecke(); naechstes(); }};
    b.onload = () => {{ for (let q = 0; q < 9 && n * 9 + q < BILDER; q++) bilder[n * 9 + q] = {{ ok: true, b, x: q % 3 * 960, y: Math.floor(q / 3) * 540 }}; weiter(); }}; b.onerror = weiter; b.src = `f/s${{String(n).padStart(2, '0')}}.webp`; }}; setTimeout(() => {{ for (let i = 0; i < 4; i++) naechstes(); }}); }}

/* ---------- one frame ---------- */""",
)
s += """
/* the control bar steps aside while the page scrolls or the film plays; moving the mouse, a tap or a key brings it back */
{ let uhr2, sx = 0, sy = 0; const zeig = () => { document.body.classList.remove('still'); clearTimeout(uhr2); uhr2 = setTimeout(() => document.body.classList.add('still'), 3500); };
  addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && Math.hypot(e.screenX - sx, e.screenY - sy) > 3) zeig(); sx = e.screenX; sy = e.screenY; }); for (const n of ['click', 'keydown']) addEventListener(n, zeig);
  addEventListener('click', e => { if (e.target.closest?.('button') && e.detail) e.target.closest('button').blur(); }); $('zeit').addEventListener('pointerup', () => $('zeit').blur()); setTimeout(zeig, 300); }
"""
open("vorschau/regie.js", "w").write(s)
h = open("block/index.html").read()
h = h.replace("<title>Pralinen: Blocking</title>", "<title>Pralinen: Film Preview</title>")
i = h.index('<meta name="claude:search"')
j = h.index(">", i) + 1
h = (
    h[:i]
    + '<meta name="claude:search" content="Low frame rate preview of the praline scroll film with photorealistic Blender renders. Seven vegan Christmas pralines rise out of a gift bag, open one by one beside their German or English text and drop back in. Scroll or press play to review motion, light and framing before the final render.">'
    + h[j:]
)
h = h.replace(
    "</style>",
    "#pult,#auf{display:none!important}#worte{inset:auto}#stand{font-size:14px;font-weight:600}#stand:empty{display:none}#leiste{transition:opacity .25s,transform .25s}body.still #leiste:not(:focus-within){opacity:0;transform:translateY(12px);pointer-events:none}@media(prefers-reduced-motion:reduce){#leiste{transition:none}}\n</style>",
    1,
)
a = '<button type="button" id="sprache">'
assert a in h
h = h.replace(a, '<span id="stand" role="status"></span>' + a)
open("vorschau/index.html", "w").write(h)
