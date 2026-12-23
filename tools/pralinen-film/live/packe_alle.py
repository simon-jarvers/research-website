"""python live/packe_alle.py: roh/ -> live/alle/ (one file of meshes per variety, textures, movement of the approved film as numbers). Missing parts are skipped, unchanged pictures are kept."""

import json, os, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, "film")
from lib import vn, fbm
from gruppe import PLATZ_MARZIPAN
from huelle import formen

KL = "klein" in sys.argv
MM = "k" if KL else "m"
D = "live/roh/"
Z = "live/alle/"
os.makedirs(Z + "m", exist_ok=True)
os.makedirs(Z + "k", exist_ok=True)  # "klein": the same with smaller pictures, for phones and tablets
Z2 = "live/bilder_k" if KL else "live/bilder"
os.makedirs(Z2, exist_ok=True)
buendel = []  # pictures are kept there and end up inside the .bin files
SORTEN = ["lebkuchen", "maracuja", "kaffee", "himbeer", "nougat", "mandel", "pistazie"]
SEED = [4, 2, 3, 1, 5, 6, 7]
AB = [0, 0, 0, 0, 0, -0.16, -0.18]
# ingredients: model, the place in the film's list it takes, size; the first entry of each variety is followed around the praline
T = {
    "lebkuchen": [("zimt1", None), ("zimt2", None), ("zeste1", None), ("zeste2", None), ("vanille1", None), ("vanille2", None)],
    "maracuja": [(m, None) for m in ("schnitt1", "schnitt2", "mango", "frucht", "zucker1", "zucker2", "zucker3")],
    "kaffee": [("bohne1", 3, 1), ("bohne2", 4, 1), ("bohne2", 5, 1), ("bohne1", 6, 1), ("bohne1", 7, 1), ("bohne2", 8, 1)],
    "himbeer": [
        ("beere1", 0, 1),
        ("beere2", 1, 1),
        ("beere2", 2, 1),
        ("beere1", 3, 1),
        ("stueck1", 4, 1.15),
        ("stueck2", 5, 1.1),
        ("stueck1", 7, 1),
    ],
    "nougat": [(m, None) for m in ("kern1", "kern2", "krokant")],
    "mandel": [("mandel1", 0, 1), ("mandel2", 1, 1), ("mandel2", 2, 1), ("mandel1", 3, 1), ("mandel1", 4, 1), ("mandel2", 5, 1)],
    "pistazie": [("pist1", 0, 1), ("pist3", 1, 1), ("pist2", 2, 1), ("pist1", 3, 1), ("pist2", 4, 1), ("pist2", 5, 1)],
}
PLATZ = [
    (2, (0.25, -0.80, 0.2), 0.76, 0.04, 0.56),
    (5, (0.1, -1.32, 0.3), 0.95, 0.2, 0),
    (4, (0.5, 0.5, 0), 0.95, 0.1, 0),
    (1, (1.2, -0.7, 0.5), 1, -0.1, 0),
    (0, (0, -0.55, 0.2), 0.9, -0.22, 0.1),
    (3, (0.4, 0.45, -0.1), 0.9, 0.34, 0),
]  # Spekulatius, mixed as approved
# Mango-Maracuja, placed by hand: model, right, up (as seen in the picture), depth behind the praline, size in the picture, turn; the sugar is as big as on the praline (.6)
FREI = {
    "maracuja": dict(
        quer=[
            ("schnitt1", -2.35, 1.25, 3.2, 0.84, (1.15, 0.25, 0)),
            ("schnitt2", 1.78, -1.78, 4.2, 0.84, (0.95, -0.35, 0.4)),
            ("mango", -1.75, -1.65, 1.8, 0.74, (0.25, -0.35, 0.25)),
            ("frucht", 1.75, 1.55, 1.6, 0.80, (0.9, 0.55, 1)),
            ("zucker1", 0.1, 1.85, 1.6, 0.66, (0.0, 0.0, 0.0)),
            ("zucker2", -0.35, -1.62, 0.8, 0.68, (0.9, 1.7, 2.3)),
            ("zucker3", -1.3, 1.78, 2.2, 0.6, (1.8, 3.4, 4.6)),
            ("zucker1", 0.42, -2.02, 1.4, 0.62, (2.7, 5.1, 0.9)),
            ("zucker2", -1.62, -0.38, 1.6, 0.62, (3.6, 0.8, 3.2)),
            ("zucker3", 0.62, 2.12, 2.4, 0.58, (4.5, 2.5, 5.5)),
            ("zucker1", 0.1, -1.95, 2.2, 0.6, (5.4, 4.2, 1.8)),
            ("zucker2", -0.62, 2.1, 2.6, 0.58, (0.3, 5.9, 4.1)),
            ("zucker3", -0.78, -1.22, 1.0, 0.66, (1.2, 1.6, 0.4)),
            ("zucker1", -1.98, 0.25, 2.4, 0.58, (2.1, 3.3, 2.7)),
        ],
        hoch=[
            ("schnitt1", -1.55, 1.70, 3.0, 0.72, (1.15, 0.25, 0)),
            ("schnitt2", 1.25, -1.95, 3.6, 0.72, (0.95, -0.35, 0.4)),
            ("mango", -1.25, -1.95, 1.8, 0.62, (0.25, -0.35, 0.25)),
            ("frucht", 1.45, 1.75, 2.2, 0.66, (0.9, 0.55, 1)),
            ("zucker1", 0.25, 2.12, 1.6, 0.66, (0.0, 0.0, 0.0)),
            ("zucker2", -0.1, -1.75, 0.8, 0.68, (0.9, 1.7, 2.3)),
            ("zucker3", -0.7, 2.38, 2.2, 0.6, (1.8, 3.4, 4.6)),
            ("zucker1", 0.42, -2.12, 1.4, 0.62, (2.7, 5.1, 0.9)),
            ("zucker2", -1.62, -0.95, 1.6, 0.62, (3.6, 0.8, 3.2)),
            ("zucker3", 0.72, 2.42, 2.4, 0.58, (4.5, 2.5, 5.5)),
            ("zucker1", -0.02, -2.35, 2.2, 0.6, (5.4, 4.2, 1.8)),
            ("zucker2", -0.15, 2.55, 2.6, 0.58, (0.3, 5.9, 4.1)),
            ("zucker3", 0.62, -1.62, 1.0, 0.66, (1.2, 1.6, 0.4)),
            ("zucker1", -0.85, -1.15, 2.4, 0.58, (2.1, 3.3, 2.7)),
        ],
    ),
    "nougat": dict(  # peeled nuts, two halves, three pieces of the topping; no shells
        quer=[
            ("kern1", -2.06, 1.51, -1.2, 1.2, (0.7, 0.6, 0)),
            ("kern1", -0.37, 1.95, 5.5, 0.73, (0.5, 0.7, 0)),
            ("kern2", 2.2, -1.5, 1.4, 1.0, (0.3, 0.3, 2.9)),
            ("kern2", 2.38, 1.25, 3.0, 0.86, (0.2, -0.7, 3.5)),
            ("kern1", -2.15, -1.5, 1.6, 0.86, (0.9, -0.5, 1.9)),
            ("krokant", -0.75, -2.1, 0.6, 1.15, (0.4, 0.5, -0.4)),
            ("krokant", 1.15, 2.0, 1.6, 0.95, (1.2, -0.6, 0.9)),
            ("krokant", 1.05, -1.95, 2.2, 0.85, (-0.5, 1.9, 2.0)),
        ],
        hoch=[
            ("kern1", -1.67, 1.69, 2.6, 0.78, (0.7, 0.6, 0)),
            ("kern1", -0.31, 2.44, 5.5, 0.64, (0.5, 0.7, 0)),
            ("kern2", 1.55, -1.87, 1.4, 0.82, (0.3, 0.3, 2.9)),
            ("kern2", 1.62, 1.65, 3.5, 0.72, (0.2, -0.7, 3.5)),
            ("kern1", -1.7, -1.88, 1.6, 0.71, (0.9, -0.5, 1.9)),
            ("krokant", -0.55, -2.3, 1.2, 0.95, (0.4, 0.5, -0.4)),
            ("krokant", 0.75, 2.3, 1.6, 0.8, (1.2, -0.6, 0.9)),
            ("krokant", 0.62, -2.05, 2.2, 0.72, (-0.5, 1.9, 2.0)),
        ],
    ),
}


def leicht(m, anteil):
    """phones: the same shape with fewer triangles (npm/vereinfache.mjs)"""
    q = np.load(f"{D}{m}.npz")
    if not KL or anteil == 1:
        return q
    z = f"{Z2}/{m}.netz"
    v, n, u, f = (np.asarray(q[k]) for k in ("v", "n", "uv", "f"))
    n = n / np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9)
    f = f.reshape(-1, 3)
    if not os.path.exists(z) or os.path.getmtime(z) < os.path.getmtime(f"{D}{m}.npz"):
        open(z + ".ein", "wb").write(
            np.array([len(v), len(f)], np.uint32).tobytes()
            + v.astype(np.float32).tobytes()
            + np.c_[n, u].astype(np.float32).tobytes()
            + f.astype(np.uint32).tobytes()
        )
        subprocess.run(["node", "live/npm/vereinfache.mjs", z + ".ein", z, str(anteil)], check=True)
        os.remove(z + ".ein")
    b = open(z, "rb").read()
    k, t = np.frombuffer(b, np.uint32, 2)
    a = np.frombuffer(b, np.float32, k * 8, 8)
    w = a[k * 3 :].reshape(-1, 5)
    assert set(map(bytes, a[: k * 3].reshape(-1, 3))) <= set(map(bytes, v.astype(np.float32))), (
        m + ": a corner that the full shape does not have"
    )
    return dict(v=a[: k * 3].reshape(-1, 3), n=w[:, :3], uv=w[:, 3:], f=np.frombuffer(b, np.uint32, t * 3, 8 + k * 32).reshape(-1, 3))


class Datei:
    def __init__(s, n):
        s.n = n
        s.b = bytearray()
        s.i = {}
        s.bi = {}
        s.namen = []

    def an(s, a):
        s.b += b"\0" * (-len(s.b) % 4)
        p = len(s.b)
        s.b += a.tobytes()
        return p

    def netz(s, name, q, **kw):
        v = q["v"]
        lo = v.min(0)
        w = float((v.max(0) - lo).max())
        f = q["f"].ravel()
        nn = q["n"] / np.maximum(np.linalg.norm(q["n"], axis=1)[:, None], 1e-9)
        k = 2 if len(v) < 65536 else 4
        s.i[name] = dict(
            n=len(v),
            i=len(f),
            k=k,
            lo=[round(float(x), 5) for x in lo],
            w=round(w, 5),
            v=s.an(np.c_[np.round((v - lo) / w * 65535), np.zeros(len(v))].astype(np.uint16)),
            nn=s.an(np.c_[np.round(nn * 127), np.zeros(len(v))].astype(np.int8)),
            uv=s.an(np.round(np.clip(q["uv"], 0, 1) * 65535).astype(np.uint16)),
            f=s.an(f.astype(np.uint16 if k == 2 else np.uint32)),
            **kw,
        )

    def dazu(s, name):
        for x in ("f.webp", "n.avif", "r.webp"):
            b = open(f"{Z2}/{name}_{x}", "rb").read()
            s.bi[f"{name}_{x}"] = [len(s.b), len(b)]
            s.b += b

    def ende(s):
        open(f"{Z}{MM}/{s.n}.bin", "wb").write(s.b)


bilder = []


def fuellung(q, gr):
    """white where a half shows its filling: the page makes it more matt than the chocolate"""
    m = Image.new("L", (gr, gr), 0)
    z = np.load(q + ".npz")
    if "teile" in z and str(z["teile"][0]).startswith("fuellung"):
        d = ImageDraw.Draw(m)
        n = int(z["stk"][0])
        t = np.load(q + ".npz")["f"][:n]
        u = z["uv"] * gr
        u[:, 1] = gr - u[:, 1]
        for a in u[t]:
            d.polygon([tuple(x) for x in a.tolist()], fill=255, outline=255)
        m = m.filter(ImageFilter.MaxFilter(3))
    return m


def bild(name, gr, quelle=None):
    if KL:
        gr = {1536: 768, 1024: 512, 768: 448}.get(gr, 320)
    q = D + (quelle or name)
    if not os.path.exists(q + "_ao.png"):
        return
    z = f"{Z2}/{name}"
    if os.path.exists(z + "_r.webp") and os.path.getmtime(z + "_r.webp") > os.path.getmtime(q + "_ao.png"):
        return

    def tu():
        F_ = np.asarray(Image.open(q + "_farbe.png").convert("RGB")).astype(int)
        leer = F_.sum(2) < 14
        wo = distance_transform_edt(
            leer, return_distances=False, return_indices=True
        )  # the gaps between the patches are black: fill them from the nearest patch, or they bleed in as dark scratches when seen small

        def voll(a, m):
            x = np.asarray(Image.open(f"{q}_{a}.png").convert(m))
            h = len(leer) // len(x)
            w = wo if h == 1 else distance_transform_edt(leer[::h, ::h], return_distances=False, return_indices=True)
            return Image.fromarray(x[tuple(w)])

        L = lambda a, m: voll(a, m).resize((gr, gr), Image.LANCZOS if a != "ao" else Image.BICUBIC)
        L("farbe", "RGB").save(z + "_f.webp", quality=82, method=5)
        L("normal", "RGB").save(z + "_n.avif", quality=72, subsampling="4:4:4", speed=6)
        a, r, fu = L("ao", "L"), L("rau", "L"), fuellung(q, gr)
        a = Image.composite(ImageChops.lighter(a, Image.new("L", a.size, 105)), a, fu)
        Image.merge("RGB", (a, r, fu)).save(z + "_r.webp", quality=74, method=5)

    bilder.append(tu)


B = Datei("basis")
S = dict(sorten=[])
fehlt = []
BAU = json.load(open("film/bau.json"))["P"]
q = np.load(D + "splitter.npz")
B.netz("splitter", q, teil=q["teil"].tolist())
q = formen(D)
lo = np.minimum(q["a"].min(0), q["b"].min(0))
w = float((np.maximum(q["a"].max(0), q["b"].max(0)) - lo).max())
P = lambda x: B.an(np.c_[np.round((x - lo) / w * 65535), np.zeros(len(x))].astype(np.uint16))
N = lambda x: B.an(np.c_[np.round(x * 127), np.zeros(len(x))].astype(np.int8))
B.i["tuete"] = dict(
    n=len(q["a"]),
    i=q["f"].size,
    lo=lo.round(5).tolist(),
    w=round(w, 5),
    a=P(q["a"]),
    b=P(q["b"]),
    na=N(q["na"]),
    nb=N(q["nb"]),
    f=B.an(q["f"].astype(np.uint16)),
)
B.i["lut"] = B.an(np.fromfile(D + "lut.bin", np.uint8))
RN = 160
RW = 2.0
gx, gz = np.meshgrid(np.linspace(-RW, RW, RN), np.linspace(-RW, RW, RN))
G = np.stack([gx, gz, gx * 0], -1)
S["rn"], S["rw"] = RN, RW
for i, n in enumerate(SORTEN):
    sd = SEED[i]
    F = AB[i] + 0.045 * vn(G * 1.4 + sd) + 0.040 * fbm(G * 2.6, 4, sd + 1, 0.55) + 0.010 * fbm(G * 13, 2, sd + 2)
    e = dict(name=n, ab=AB[i], bruch=B.an(np.round(F * 1e4).astype(np.int16)), da=True)
    S["sorten"].append(e)
    d = Datei(n)
    zu = f"{D}{n}_zu.npz"
    if os.path.exists(zu):
        q = np.load(zu)
        B.netz(n, q, ganz=int(q["stk"][0]) * 3)
        bild(n + "_zu", 768)
        B.namen.append(n + "_zu")
    else:
        fehlt.append(n + "_zu")
    for a in "hv":
        x = a if n == "lebkuchen" else f"{n}_{a}"
        if os.path.exists(f"{D}{x}_ao.png"):
            d.netz(a, leicht(x, 0.36))
            bild(f"{n}_{a}", 1536, x)
            d.namen.append(f"{n}_{a}")
        else:
            e["da"] = False
            fehlt.append(x)
    for m in dict.fromkeys(z[0] for z in T[n]):
        if os.path.exists(f"{D}{m}_ao.png"):
            d.netz(m, leicht(m, 1 if m[:3] == "zuc" else 0.65 if m[:3] in ("stu", "bee") else 0.42))
            bild(m, 768 if n in ("lebkuchen", "maracuja", "himbeer") else 512)
            d.namen.append(m)
        else:
            e["da"] = False
            fehlt.append(m)
    e["netze"] = d.i
    e["bilder"] = d.bi
    buendel.append(d)
S["netze"] = B.i
S["bilder"] = B.bi
buendel.append(B)
with ThreadPoolExecutor(3) as p:
    list(p.map(lambda t: t(), bilder))
for d in buendel:
    [d.dazu(x) for x in d.namen]
    d.ende()


def qm(a, b):
    (w, x, y, z), (W, X, Y, Q) = (a[..., 3], *(a[..., i] for i in range(3))), (b[..., 3], *(b[..., i] for i in range(3)))
    return np.stack(
        [w * X + x * W + y * Q - z * Y, w * Y - x * Q + y * W + z * X, w * Q + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Q], -1
    )


def achse(a, w):
    a = np.array(a) / np.linalg.norm(a)
    return np.c_[a[None] * np.sin(w / 2)[:, None], np.cos(w / 2)]


def misch(a, b, u):
    b = b * (1 if a @ b >= 0 else -1)
    q = a * (1 - u[:, None]) + b * u[:, None]
    return q / np.linalg.norm(q, axis=1)[:, None]


def marzipan(f, art, J):
    """above the bag both marzipans take one place; their own scenes stay where they are"""
    t = np.arange(len(f)) / 40
    g = lambda a, b: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(np.clip((t - a) / (b - a), 0, 1))
    for i, w in ((5, 1 - g(1.42, 1.95)), (6, g(8.84, 9.26))):
        f[:, 11 + i * 8 : 14 + i * 8] += w[:, None] * (np.array(PLATZ_MARZIPAN[art]) - np.array(J["ruhe"][i]["ort"]))


def fluege(f, art):
    """flights out of and into the bag from fluege.py: one smooth curve each, nobody in anybody's way; the pralines sway instead of spinning"""
    t = np.arange(len(f)) / 40
    for ri, k0 in (("raus", 56), ("rein", 371)):
        d = np.load(f"live/roh/flug_{art}_{ri}.npz")
        w = t < 1.4 if ri == "raus" else t > 371 / 40
        for n, i in enumerate(d["W"]):
            j = 11 + i * 8
            u = d["u"][:, n]
            x = np.clip((t - d["ts"][n]) / d["d"][n], 0, 1)
            e = x**3 * (x * (6 * x - 15) + 10)
            a = f[k0, j : j + 7].astype(float)
            rest = f[0 if ri == "raus" else -1, j + 3 : j + 7].astype(float)
            q = misch(rest, a[3:], e) if ri == "raus" else misch(a[3:], rest, e)
            s = np.sin(np.pi * x) ** 2
            q = qm(achse([1, 0.3 * (-1) ** n, 0.5 * (-1) ** (n // 2)], s * (0.75 if n % 2 else -0.65)), q)
            f[w, j : j + 3] = (d["P"][:, n] + (a[:3] - d["O"][n]) * u[:, None])[w]
            f[w, j + 3 : j + 7] = q[w]


tiefe = [-3.5, 2.6, -1.6, 1.4, -5.5, 3.4, -2.6, 0.8, -4.4, 1.9, -6, 0.4]
for art, pf in (("quer", "film/pose40.json"), ("hoch", "film/pose40h.json")):
    J = json.load(open(pf))
    H = art == "hoch"
    A = []
    for i, n in enumerate(SORTEN):
        r = J["ruhe"][i]
        L = []
        for j, (o, x, z, y, k, ro) in enumerate(BAU[i]["zu"]):  # same placing rule as film_blocking.py
            if H:
                X = x * r["s"] * 0.62
                Y = z * 1.25
                zz = -abs(tiefe[j % 12])
                k *= 0.8
            else:
                X = x * r["s"]
                Y = z
                zz = tiefe[j % 12]
                if x < 0.4:
                    zz = -abs(zz)
                    X *= {"kaffee": 0.74, "pistazie": 0.64}.get(n, 0.88)
                else:
                    X *= 0.74
                    zz = min(zz, 1.2)
                if zz > 0:
                    Y *= 1.12
                    X *= 1.03
            f = 1 - zz / r["d"]
            L.append([[X * f, -zz, Y * f], k * (0.90 + 0.10 * f), ro])
        if n == "lebkuchen":
            U = []
            [
                U.append([T[n][j][0], [L[p][0][0] + dx * (1.6 if H else 1), L[p][0][1], L[p][0][2] + dz], L[j][1] * g, ro])
                for j, (p, ro, g, dx, dz) in enumerate(PLATZ)
            ]
        elif n in FREI:
            U = [[m, [x * (1 + y / r["d"]), y, z * (1 + y / r["d"])], k * (1 + y / r["d"]), ro] for m, x, z, y, k, ro in FREI[n][art]]
        else:
            U = [
                [m, L[p][0], L[p][1] * g, L[(*d, p)[0]][2]] for m, p, g, *d in T[n]
            ]  # a fourth number: turned like the thing in that place
        A.append(
            dict(
                s=r["s"],
                d=r["d"],
                ort=r["ort"],
                zu=[[m, [round(float(c), 4) for c in p], round(float(k), 4), [round(float(c), 4) for c in ro]] for m, p, k, ro in U],
            )
        )
    f = np.array(
        [x["kam"][:7] + [x["offen"]] + x["clip"] + [c for p in x["p"] for c in [float(p["da"])] + p["root"][:7]] for x in J["f"]],
        np.float32,
    )
    assert abs(np.array([p["root"][7] for x in J["f"] for p in x["p"]]) - 1).max() < 1e-6
    marzipan(f, art, J)
    fluege(f, art)
    f.tofile(f"{Z}m/{art}.bin")
    S[art] = dict(ruhe=A, spur=json.load(open(f"final/{art}_spur.json")), breit=f.shape[1])
json.dump(S, open(Z + ("szene_k.json" if KL else "szene.json"), "w"), separators=(",", ":"))
print("fehlt", fehlt)
print(
    sum(os.path.getsize(Z + MM + "/" + x) for x in os.listdir(Z + MM)) >> 10,
    "KB",
    {n: sum(os.path.getsize(Z + MM + "/" + x) for x in os.listdir(Z + MM) if x.startswith(n)) >> 10 for n in SORTEN + ["basis"]},
)
