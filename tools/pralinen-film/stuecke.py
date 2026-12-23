from lib import *


def materials():
    M = {}
    M["choc"] = mat(
        "choc",
        (0.028, 0.0100, 0.0052),
        0.38,
        0.46,
        coat=0.20,
        sss=0.10,
        sssr=(1, 0.32, 0.1),
        sssc=0.12,
        bump=[(3, 0.010, 2), (60, 0.0009, 4)],
        mottle=0.05,
    )
    M["cut"] = mat("cut", vcol=True, spec=0.4, sss=0.35, sssr=(1, 0.45, 0.2), sssc=0.05, bump=[(45, 0.0022, 5)])
    next(x for x in M["choc"].node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Coat Roughness"].default_value = 0.27
    M["marz"] = mat(
        "marz", vcol=True, spec=0.12, sss=0.40, sssr=(1, 0.75, 0.45), sssc=0.05, bump=[(16, 0.022, 8), (48, 0.009, 5), (130, 0.003, 3)]
    )
    M["bruch"] = mat("bruch", vcol=True, spec=0.3, sss=0.05, bump=[(18, 0.010, 6), (70, 0.002, 3)])
    M["nass"] = mat(
        "nass", vcol=True, spec=0.55, sss=0.55, sssr=(1, 0.35, 0.12), sssc=0.10, coat=0.15, bump=[(4.5, 0.060, 3), (13, 0.012, 4)]
    )
    M["zucker"] = mat("zucker", vcol=True, spec=0.5, sss=0.5, sssr=(1, 0.55, 0.22), sssc=0.06, coat=0.25, bump=[(26, 0.006, 6)])
    M["crumb"] = mat("crumb", (0.43, 0.215, 0.070), 0.85, 0.2, sss=0.15, sssr=(1, 0.5, 0.2), sssc=0.08, bump=[(14, 0.016, 8)])
    M["crumbd"] = mat("crumbd", (0.33, 0.15, 0.045), 0.85, 0.2, sss=0.12, sssr=(1, 0.5, 0.2), sssc=0.08, bump=[(14, 0.016, 8)])
    M["sugar"] = mat(
        "sugar",
        (0.74, 0.30, 0.022),
        0.20,
        0.8,
        sss=0.10,
        sssr=(1, 0.4, 0.05),
        sssc=0.05,
        metal=0.78,
        coat=0.8,
        bump=[(7, 0.050, 2), (34, 0.010, 3)],
    )  # amber with a gold film: dark flanks, single facets that flash
    M["rasp"] = mat("rasp", (0.32, 0.009, 0.024), 0.62, 0.3, sss=0.25, sssr=(1, 0.12, 0.1), sssc=0.05, sheen=0.15, bump=[(16, 0.010, 6)])
    M["krok"] = mat("krok", vcol=True, spec=0.5, sss=0.35, sssr=(1, 0.6, 0.3), sssc=0.05, coat=0.18, bump=[(30, 0.006, 5)])
    M["cocoa"] = mat("cocoa", (0.125, 0.038, 0.0145), 0.95, 0.08)
    M["almond"] = mat("almond", (0.34, 0.125, 0.04), 0.75, 0.25, sss=0.1, bump=[(20, 0.012, 8)])
    M["pist"] = mat("pist", vcol=True, rough=0.5, spec=0.35, sss=0.5, sssr=(1, 0.8, 0.2), sssc=0.06, bump=[(12, 0.012, 6)])
    M["krumk"] = mat("krumk", (0.27, 0.105, 0.031), 0.85, 0.2, sss=0.12, sssr=(1, 0.5, 0.2), sssc=0.06, bump=[(9, 0.05, 8)])
    M["krokk"] = mat("krokk", (0.42, 0.19, 0.05), 0.35, 0.5, sss=0.4, sssr=(1, 0.5, 0.2), sssc=0.06, bump=[(9, 0.03, 6)])
    M["kern"] = mat("kern", (0.62, 0.43, 0.22), 0.6, 0.3, sss=0.2, sssr=(1, 0.7, 0.4), sssc=0.06, bump=[(12, 0.022, 8)])
    M["pkern"] = mat("pkern", (0.50, 0.42, 0.09), 0.5, 0.35, sss=0.5, sssr=(1, 0.8, 0.2), sssc=0.06, bump=[(14, 0.010, 6)])
    return M


def ganache(c, d, po=0.55, rau=1.0):
    c = np.array(c)
    d = np.array(d)

    def fn(p, s):
        h = 0.016 * fbm(p * 3.2, 3, s) * rau + 0.008 * fbm(p * 14, 4, s + 1) * rau
        w, i = worley(p * 17 + fbm(p * 4, 2, s)[..., None] * 0.4, s)
        pit = np.clip(1 - w / (0.10 + 0.24 * i), 0, 1) * (i > po)
        h = h - 0.030 * pit
        w2, i2 = worley(p * 42, s + 3)
        h -= 0.008 * np.clip(1 - w2 / 0.35, 0, 1) * (i2 > 0.6)
        t = np.clip(0.5 + 0.45 * fbm(p * 4, 4, s + 2), 0, 1)[..., None]
        col = c * (1 - t * 0.45) + d * t * 0.45
        w3, i3 = worley(p * 24, s + 5)
        f = ((w3 < 0.24) & (i3 > 0.72))[..., None] * 0.6
        return h, (col * (1 - f) + d * f) * (1 - 0.45 * pit[..., None])

    return fn


def marzipan(c, d):  # fine almond paste, torn: soft lumps, a fine grain, small tears
    c = np.array(c)
    d = np.array(d)

    def fn(p, s):
        w, i = worley(p * 11 + fbm(p * 7, 2, s)[..., None] * 0.6, s)
        h = (
            0.050 * fbm(p * 3.0, 5, s, 0.62)
            + 0.024 * (1 - w) * (0.3 + i)
            + 0.014 * fbm(p * 20, 2, s + 1)
            - 0.07 * np.clip(fbm(p * 6, 3, s + 3) - 0.55, 0, 1)
        )
        t = np.clip(0.35 + 0.35 * fbm(p * 5, 4, s + 4) + 0.25 * (i - 0.5), 0, 1)[..., None]
        w2, i2 = worley(p * 34, s + 6)
        k = ((w2 < 0.30) & (i2 > 0.70))[..., None] * 0.55
        w3, i3 = worley(p * 26, s + 9)
        hl = (sm(0.42, 0.25, w3) * (i3 > 0.60))[..., None] * 0.45
        c_ = c * 1.18 + 0.05
        return h, ((c * (1 - t * 0.6) + d * t * 0.6) * (1 - hl) + c_ * hl) * (1 - k) + d * 0.8 * k

    return fn


def frucht(c, d, wel=1.0):  # puree / jam: smooth, wet, light sinking in
    c = np.array(c)
    d = np.array(d)

    def fn(p, s):
        h = 0.020 * fbm(p * 2.0, 2, s) * wel + 0.0045 * fbm(p * 7, 2, s + 1) * wel
        w, i = worley(p * 5.5, s)
        h = h - 0.016 * np.clip(1 - w / (0.13 + 0.10 * i), 0, 1) * (i > 0.72)
        t = np.clip(0.5 + 0.55 * fbm(p * 2.4, 4, s + 2), 0, 1)[..., None]
        return h, c * (1 - t) + d * t

    return fn


def mit(fn, extra):  # inclusions: (scale, chance, size, colour, height)
    def g(p, s):
        h, c = fn(p, s)
        for k, (sc, ch, sz, cl, up) in enumerate(extra):
            q = p * sc + fbm(p * 6, 2, s + k)[..., None] * 0.5
            q = q * np.array([1, 1.9 if k == 0 else 1, 1])
            w, i = worley(q, s + 31 + k)
            m = sm(sz, sz * 0.6, w) * (i < ch)
            h = h + up * m
            c = c * (1 - m[..., None]) + np.array(cl) * (0.8 + 0.5 * fbm(p * 30, 2, s)[..., None]) * m[..., None]
        return h, c

    return g


FILL = {
    "himbeer": dict(fn=frucht((0.245, 0.004, 0.017), (0.150, 0.002, 0.010), 1.0), rough=0.27, mat="nass"),
    "maracuja": dict(fn=frucht((0.46, 0.125, 0.005), (0.28, 0.055, 0.002)), rough=0.32, mat="nass"),
    "kaffee": dict(fn=ganache((0.092, 0.036, 0.016), (0.042, 0.015, 0.007), 0.62, 1.1), rough=0.42, mat="cut"),
    "lebkuchen": dict(
        fn=mit(
            ganache((0.128, 0.049, 0.017), (0.064, 0.022, 0.008), 0.5, 1.3),
            [(9, 0.16, 0.20, (0.80, 0.25, 0.015), 0.012), (34, 0.17, 0.24, (0.010, 0.006, 0.004), 0.002)],
        ),
        rough=0.5,
        mat="cut",
    ),
    "nougat": dict(
        fn=mit(ganache((0.265, 0.118, 0.046), (0.175, 0.073, 0.027), 0.93, 0.7), [(15, 0.10, 0.22, (0.46, 0.26, 0.11), 0.008)]),
        rough=0.36,
        mat="cut",
    ),
    "mandel": dict(fn=marzipan((0.72, 0.52, 0.27), (0.55, 0.35, 0.15)), rough=0.92, mat="marz"),
    "pistazie": dict(
        fn=mit(marzipan((0.45, 0.42, 0.115), (0.33, 0.31, 0.075)), [(16, 0.10, 0.22, (0.20, 0.22, 0.04), 0.006)]), rough=0.92, mat="marz"
    ),
}
KIND = {"mandel": "raute", "pistazie": "quader"}
SEED = dict(himbeer=1, maracuja=2, kaffee=3, lebkuchen=4, nougat=5, mandel=6, pistazie=7)


def crystal(s):  # irregular rock-sugar shard: hull of a few corners on a squashed, slanted prism
    r = np.random.default_rng(s * 13 + 1)
    L, W, H = r.uniform(0.62, 1.15), r.uniform(0.58, 0.92), r.uniform(0.42, 0.70)
    a = np.sort(r.uniform(0, 2 * np.pi, 6) + 0) * 0.35 + np.arange(6) * math.pi / 3 * 0.95
    P = np.c_[np.cos(a) * W, np.sin(a) * H]
    bm = bmesh.new()
    for x, y in P:
        bm.verts.new((x, y, L * (0.62 + 0.30 * r.random()) + r.uniform(-0.25, 0.25) * x))
        bm.verts.new((x, y, -L * (0.62 + 0.30 * r.random()) + r.uniform(-0.25, 0.25) * x))
    for e in (1, -1):
        for _ in range(2):
            bm.verts.new((r.uniform(-0.4, 0.4) * W, r.uniform(-0.4, 0.4) * H, e * L * r.uniform(0.9, 1.05)))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=0.16, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    m = bpy.data.meshes.new("kr")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new("kr", m)
    bpy.context.scene.collection.objects.link(o)
    b = o.modifiers.new("b", "BEVEL")
    b.width = 0.03
    b.segments = 2
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return me


def kroka(s):  # nut bits boiled in sugar: a dense, knobbly lump, crystallised skin
    r = np.random.default_rng(s)
    n = r.integers(6, 9)
    C = np.c_[np.linspace(-0.52, 0.52, n) + r.uniform(-0.14, 0.14, n), r.uniform(-0.30, 0.30, n), r.uniform(-0.18, 0.18, n)]
    Q = r.uniform(0.28, 0.46, n)

    def f(p):
        q = p + 0.07 * np.stack([vn(p * 3 + s), vn(p * 3 + s + 4), vn(p * 3 + s + 9)], -1)
        d = np.full(p.shape[:-1], 9.0)
        for c, k in zip(C, Q):
            d = smin(
                d,
                np.maximum(
                    np.linalg.norm(q - c, axis=-1) - k,
                    np.abs(q[..., 0] - c[0]) + np.abs(q[..., 1] - c[1]) * 0.8 + np.abs(q[..., 2] - c[2]) * 0.6 - k * 1.25,
                ),
                0.15,
            )
        w, i = worley(p * 9, s)
        return d - 0.034 * (1 - w) * (0.3 + i) - 0.040 * fbm(p * 4.5, 4, s)

    def col(v):
        w, i = worley(v * 9, s)
        t = np.clip(0.40 * i + 0.35 * (1 - w) + 0.45 * fbm(v * 2.6, 3, s + 3) + 0.10, 0, 1)[:, None]
        return np.c_[np.array([0.27, 0.105, 0.028]) * (1 - t) + np.array([0.62, 0.375, 0.165]) * t, 0.30 + 0.28 * i]

    o = iso(f, (-1.15, -0.8, -0.75), (1.15, 0.8, 0.75), 0.021, smooth=1)
    v = np.array([x.co[:] for x in o.data.vertices])
    t = [p.vertices[:] for p in o.data.polygons]
    bpy.data.objects.remove(o)
    return v, t, col(v)


def gebrannt(seed):  # almond in a smooth, mottled amber sugar shell
    v, f = ico(6)
    t = 1 - 0.20 * v[:, 0]
    w, i = worley(v * 4.5, seed)
    d = 1 + 0.055 * fbm(v * 1.8 + seed, 3) + 0.030 * (1 - w) * (0.3 + i) + 0.010 * fbm(v * 11, 3, seed)
    m = np.clip(0.45 + 0.55 * fbm(v * 5, 5, seed, 0.65) + 0.25 * fbm(v * 1.5, 2, seed + 3), 0, 1)[:, None]
    return (
        v * np.c_[np.full(len(v), 0.62), 0.41 * t, 0.33 * t] * d[:, None],
        f,
        np.c_[np.array([0.30, 0.085, 0.012]) * (1 - m) + np.array([0.68, 0.33, 0.085]) * m, 0.24 + 0.30 * m],
    )


himb = lambda s: brocken(s, (1, 0.82, 0.66), 15, 0.05, 0.05, 0.055, off=(0.5, 0.9), kerb=3, step=0.022 if s < 20 else 0.042)
speku = lambda s: brocken(s, (1, 0.85, 0.7), 12, 0.09, 0.09, 0.10, kerb=3, pw=7, step=0.022 if 9 < s < 30 else 0.042)
SCHNITT = {
    "mandel": -0.16,
    "pistazie": -0.18,
}  # the nut sits at 40 %, the cut runs at 60 % of the width, so the nut stays whole and still looks centred


def piece(name, M, cut=False):
    sd = SEED[name]
    kind = KIND.get(name, "kugel")
    me = body(kind, sd)
    bv = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons])
    root = empty(name)
    H = empty()
    V = empty()
    H.parent = V.parent = root
    random.seed(sd)
    r = np.random.default_rng(sd)
    if cut:
        spec = FILL[name]
        for s, P in ((-1, H), (1, V)):
            for o in bruch(kind, sd, spec, s, M["choc"], M["bruch"], M[spec["mat"]], SCHNITT.get(name, 0.0)):
                o.parent = P
        root["ganz"] = link(me, M["choc"], root, "ganz").name
        root["halb"] = [o.name for P in (H, V) for o in P.children]  # uncut body, shown until the praline opens
    else:
        link(me, M["choc"], H)

    def split(pts, meshes, size=None, sink=0.3, flach=False):
        for s, P in ((-1, H), (1, V)):
            sel = [q for q in pts if (not cut and s < 0) or (cut and (q[0][1] >= 0) == (s < 0))]
            if cut:
                sel = [q for q in sel if abs(q[0][1]) > q[1] * 0.5 + 0.05]
            scatter(P, sel, meshes, 1, sink, bv, flach)

    def dome(n, spread, f):
        o = []
        for _ in range(n):
            a = r.uniform(0, 2 * np.pi)
            t = spread * r.uniform() ** f
            o.append((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)))
        return o

    def single(v, f, mt, loc, rot=(0, 0, 0), col=None, kern=None):
        # the topping stays whole on the half it was stuck to
        y = 0
        if name in SCHNITT:
            y = -SCHNITT[name]
        elif cut:
            y = max(-(Matrix.Rotation(rot[2], 3, "Z") @ Vector(q)).y for q in v[::7]) * 0.62 + 0.03
        z0 = (bv.ray_cast(Vector((loc[0], 0.05, 4)), Vector((0, 0, -1)))[0] or Vector((0, 0, top))).z
        z1 = (bv.ray_cast(Vector((loc[0], y + 0.05, 4)), Vector((0, 0, -1)))[0] or Vector((0, 0, top))).z
        o = obj("top", v, f, mt, True, col)
        o.location = (loc[0], loc[1] + y, loc[2] + z1 - z0)
        o.rotation_euler = (rot[0] - y * 0.8 * (kind == "kugel"), rot[1], rot[2])
        o.parent = H

    top = (bv.ray_cast(Vector((0, 0.05, 4)), Vector((0, 0, -1)))[0] or Vector((0, 0, 1))).z
    if name == "lebkuchen":
        cr = [me_of(obj("c", *speku(i + 1), M["crumb"] if i % 3 else M["crumbd"])) for i in range(8)]
        v, f = speku(22)
        single(v * 0.27, f, M["crumb"], (0.02, 0, top + 0.11), (0.2, 0.2, 0.5))
        split([(d, r.uniform(0.07, 0.11)) for d in dome(6, 0.62, 0.45)], cr, sink=0.4)
        split([(d, 0.014 + 0.03 * r.uniform() ** 2) for d in dome(30, 0.95, 0.6)], cr, sink=0.4)
    if name == "maracuja":
        ks = [crystal(i) for i in range(11)]
        for k in ks:
            k.materials.append(M["sugar"])
        pts = []
        for _ in range(4000):
            d = dome(1, 0.46, 0.5)[0]
            d = (d[0] * 1.25, d[1] * 0.85 - 0.04, d[2])
            if len(pts) < 11 and all(math.dist(d, q[0]) > 0.170 for q in pts):
                pts.append((d, r.uniform(0.068, 0.112)))
        split(pts, ks, sink=0.42, flach=True)
    if name == "kaffee":  # dusted from above: falls straight down, thick on the crown, thinning to nothing, clumpy
        gr = [me_of(obj("c", *lump(i + 40, 2, 0.3), M["cocoa"])) for i in range(4)]
        N = 150000
        X = r.uniform(-1.15, 1.15, (N, 2))
        q = np.hypot(X[:, 0] - 0.06, X[:, 1] + 0.05)
        P3 = np.c_[X, X[:, 0] * 0]
        fl = fbm(P3 * 3.2, 3, 5)
        kl = fbm(P3 * 11, 2, 8)
        w = (np.exp(-((q / 0.56) ** 2.4)) * (0.62 + 0.55 * fl + 0.75 * np.clip(kl, -0.4, 1)) + 0.012) * 0.62
        ok = r.random(N) < w
        for (x, y), k in zip(X[ok], kl[ok]):
            if cut and abs(y) < 0.05:
                continue
            h = bv.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))
            if not h[0] or h[1].z < 0.12:
                continue
            sz = r.uniform(0.0030, 0.0076) * (1 + 0.9 * max(k, 0))
            o = bpy.data.objects.new("g", gr[r.integers(4)])
            o.location = h[0] + h[1] * sz * (0.35 + 1.3 * max(k, 0) * r.random())
            o.scale = (sz,) * 3
            o.rotation_euler = r.uniform(0, 6, 3)
            o.parent = H if (not cut or y > 0) else V
            bpy.context.scene.collection.objects.link(o)
    if name == "himbeer":
        v, f = himb(3)
        single(v * 0.27, f, M["rasp"], (0.02, 0, top + 0.10), (0.3, 0.1, 0.4))
        split(
            [(d, r.uniform(0.03, 0.06)) for d in dome(5, 0.40, 0.4) if math.hypot(d[0], d[1]) > 0.24],
            [me_of(obj("c", *himb(i + 30), M["rasp"])) for i in range(4)],
            sink=0.4,
        )
    if name == "nougat":
        v, f, c = kroka(12)
        single(v * 0.21, f, M["krok"], (0, 0, top + 0.075), (0, 0.10, 0.35), c)
    if name == "mandel":
        v, f, col = gebrannt(5)
        single(v, f, M["zucker"], (0, 0, top + 0.15), (0, 0, 0.12), col)
    if name == "pistazie":

        def pf(p):
            q = p * np.array([1, 1, 1])
            e = (
                (np.sqrt((p[..., 0] / 0.47) ** 2 + (p[..., 1] / 0.28) ** 2 + (p[..., 2] / 0.27) ** 2) - 1) * 0.27
                - 0.012 * vn(p * 4)
                - 0.006 * fbm(p * 9, 2)
            )
            rr = np.clip((p[..., 0] / 0.47) ** 2 + (p[..., 1] / 0.28) ** 2, 0, 1.2)
            top_ = (p[..., 2] - (-0.03 + 0.075 * rr**1.5 + 0.012 * vn(p * 7 + 3))) * 0.9
            return -smin(-e, -top_, 0.02)

        def pc(v):
            rr = (v[:, 0] / 0.47) ** 2 + (v[:, 1] / 0.28) ** 2
            inn = sm(-0.02, 0.01, v[:, 2] - (-0.055 + 0.075 * np.clip(rr, 0, 1.2) ** 1.5)) * sm(0.98, 0.86, rr)
            m = np.clip(0.5 + 0.8 * fbm(v * 7, 4), 0, 1)[:, None]
            inn = inn[:, None]
            return np.c_[
                np.array([0.52, 0.46, 0.075]) * (1 - 0.3 * m) * inn
                + (np.array([0.30, 0.27, 0.075]) * m + np.array([0.26, 0.11, 0.10]) * (1 - m)) * (1 - inn),
                np.full(len(v), 0.5),
            ]

        o = iso(pf, (-0.52, -0.33, -0.32), (0.52, 0.33, 0.14), 0.0085, col=pc, smooth=2)
        v = np.array([x.co[:] for x in o.data.vertices])
        f = [p.vertices[:] for p in o.data.polygons]
        bpy.data.objects.remove(o)
        single(v, f, M["pist"], (0, 0, top + 0.17), (0.34, -0.12, 0.9), pc(v), kern=M["pkern"])
    return root, H, V
