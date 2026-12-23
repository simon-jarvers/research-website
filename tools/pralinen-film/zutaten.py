from stuecke import *
from lib import _h


def zmats():
    Z = {}
    Z["beere"] = mat(
        "beere",
        vcol=True,
        spec=0.42,
        sss=0.75,
        sssr=(1, 0.10, 0.09),
        sssc=0.11,
        coat=0.10,
        sheen=0.10,
        bump=[(12, 0.006, 3), (60, 0.0012, 3)],
    )
    Z["haar"] = mat("haar", (0.52, 0.26, 0.09), 0.5)
    Z["schale"] = mat("schale", vcol=True, spec=0.45, coat=0.12, bump=[(7, 0.030, 5), (45, 0.003, 3)])
    Z["pith"] = mat("pith", (0.80, 0.62, 0.52), 0.7, 0.3, sss=0.4, sssr=(1, 0.6, 0.4), sssc=0.05, bump=[(16, 0.010, 5)])
    Z["pulp"] = mat("pulp", (1, 0.96, 0.85), 0.09, 0.5, trans=1, ior=1.33, vol=((1, 0.70, 0.10), 4.2))
    Z["saft"] = mat("saft", (0.86, 0.42, 0.022), 0.12, 0.5, sss=0.5, sssr=(1, 0.5, 0.08), sssc=0.1)
    Z["kernchen"] = mat("kernchen", (0.040, 0.034, 0.012), 0.30, 0.5, coat=0.4)
    Z["bohne"] = mat("bohne", vcol=True, spec=0.42, coat=0.06, bump=[(14, 0.004, 6), (60, 0.0014, 3)])
    Z["kaffee"] = mat("kaffee", (1, 1, 1), 0.015, 0.5, trans=1, ior=1.33, vol=((0.60, 0.34, 0.16), 52.0))
    Z["zimt"] = mat("zimt", vcol=True, spec=0.2, sss=0.1, bump=[(24, 0.010, 8)])
    Z["orange"] = mat("orange", vcol=True, spec=0.45, coat=0.1, sss=0.25, sssr=(1, 0.5, 0.15), sssc=0.05)
    Z["vanille"] = mat("vanille", vcol=True, spec=0.5, coat=0.15, bump=[(20, 0.006, 6)])
    Z["hasel"] = mat("hasel", vcol=True, spec=0.35, sss=0.15, sssr=(1, 0.5, 0.2), sssc=0.04, bump=[(22, 0.004, 6)])
    Z["nussschale"] = mat("nussschale", vcol=True, spec=0.4, sss=0.08, bump=[(28, 0.004, 6)])
    Z["blond"] = mat("blond", (0.74, 0.54, 0.31), 0.55, 0.35, sss=0.45, sssr=(1, 0.65, 0.35), sssc=0.06, bump=[(14, 0.008, 6)])
    Z["pschale"] = mat("pschale", vcol=True, spec=0.35, sss=0.25, sssr=(1, 0.7, 0.45), sssc=0.05, bump=[(20, 0.005, 6)])
    Z["pkorn"] = mat("pkorn", vcol=True, spec=0.4, sss=0.3, sssr=(1, 0.8, 0.3), sssc=0.05, bump=[(14, 0.010, 6)])
    Z["mango"] = mat(
        "mango", vcol=True, spec=0.5, sss=0.45, sssr=(1, 0.38, 0.04), sssc=0.07, coat=0.14, bump=[(9, 0.012, 4), (34, 0.004, 4)]
    )
    Z["mhaut"] = mat("mhaut", vcol=True, spec=0.45, sss=0.12, sssr=(1, 0.4, 0.2), sssc=0.05, coat=0.10, bump=[(16, 0.004, 3)])
    return Z


def gr(*os):
    e = empty()
    for o in os:
        o.parent = e
    return e


ell = lambda p, a, b, c: (np.sqrt((p[..., 0] / a) ** 2 + (p[..., 1] / b) ** 2 + (p[..., 2] / c) ** 2) - 1) * min(a, b, c)


def himbeere(Z, s=1):  # tapering thimble of ~95 drupelets pressed together in loose rows, wide open base, deep gaps
    r = np.random.default_rng(s)
    H1 = r.uniform(0.50, 0.60)
    prof = lambda z: np.where(
        z > -0.24,
        0.475 * (1 - np.clip((z + 0.24) / (H1 + 0.26), 0, 1) ** 1.75) ** 0.70,
        0.475 - 0.075 * (np.clip(-0.24 - z, 0, 1) / 0.24) ** 2,
    )
    N = 96
    zz = np.linspace(-0.47, H1 - 0.005, 500)
    w = np.cumsum(prof(zz) + 0.03)
    w /= w[-1]
    z = np.interp((np.arange(N) + 0.5) / N, w, zz)
    a = np.arange(N) * 2.39996 + r.uniform(-0.2, 0.2, N)
    pos = lambda: np.c_[np.cos(a) * prof(z), np.sin(a) * prof(z), z]
    for _ in range(160):
        X = pos()
        D = X[:, None] - X[None]
        L = np.linalg.norm(D, axis=2) + np.eye(N)
        W = np.clip(0.200 - L, 0, 1) * (1 - np.eye(N))
        G = (D / L[..., None] * W[..., None]).sum(1) * 0.35
        z = np.clip(z + G[:, 2], -0.47, H1 - 0.005)
        a = a + (-np.sin(a) * G[:, 0] + np.cos(a) * G[:, 1]) / np.maximum(prof(z), 0.08)
    C = pos()
    nn = np.c_[
        np.cos(a) * prof(z) / 0.47, np.sin(a) * prof(z) / 0.47, np.where(z > 0, z / H1 * 0.9, -0.75 * np.clip((-0.30 - z) / 0.17, 0, 1))
    ]
    nn /= np.linalg.norm(nn, axis=1)[:, None]
    q = r.uniform(0.106, 0.132, N)
    C = C - nn * (q * 0.30 + r.uniform(-0.020, 0.020, N))[:, None]
    T = np.cross(nn, [0, 0, 1.0])
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    ph = r.uniform(-0.5, 0.5, N)
    T = T * np.cos(ph)[:, None] + np.cross(nn, T) * np.sin(ph)[:, None]
    st = r.uniform(0.03, 0.22, N)
    bx, by = r.uniform(0.90, 1.06), r.uniform(0.94, 1.10)
    krumm = lambda p: np.stack(
        [(p[..., 0] - 0.045 * np.sin(p[..., 2] * 2.6 + s)) * bx, p[..., 1] * by, p[..., 2] + 0.05 * p[..., 0] * math.sin(s * 2.0)], -1
    )

    def f(p):
        ax = [p[:, 0, 0, 0], p[0, :, 0, 1], p[0, 0, :, 2]]
        P = krumm(p) + 0.020 * np.stack([vn(p * 7 + s), vn(p * 7 + s + 5), vn(p * 7 + s + 9)], -1)
        d = np.full(p.shape[:-1], 0.09)
        for c, k, n, t, e in zip(C, q, nn, T, st):
            m = c - np.array([0, 0, 0.0])
            w0 = (m[0] / bx + 0.045 * math.sin(m[2] * 2.6 + s), m[1] / by, m[2])
            sl = tuple(slice(np.searchsorted(ax[i], w0[i] - 0.28), np.searchsorted(ax[i], w0[i] + 0.28)) for i in range(3))
            E = P[sl] - c
            g = E @ t
            h = E @ n
            d[sl] = smin(d[sl], np.sqrt(np.maximum((E * E).sum(-1) - e * g * g + 0.10 * np.maximum(h, 0) ** 2, 0)) - k, 0.009)
        z_ = P[..., 2]
        rho = np.hypot(P[..., 0], P[..., 1])
        core = np.maximum(rho - (prof(z_) - 0.045), np.maximum(z_ - H1 + 0.10, -0.44 - z_))
        hole = ell(P - np.array([0, 0, -0.62]), 0.285, 0.285, 0.80) - 0.012 * vn(p * 9)
        return smax(np.minimum(d, core), -hole, 0.03) - 0.0022 * fbm(p * 24, 2, s)

    from scipy.spatial import cKDTree

    tr = cKDTree(C + nn * 0.05)
    tint = r.uniform(0, 1, N)

    def col(v):
        p = krumm(v)
        L, i = tr.query(p, k=2)
        t = np.clip(tint[i[:, 0]] * 0.45 + 0.28 * (1 + vn(v * 2.5 + s)) + 0.10 * fbm(v * 14, 3, s), 0, 1)[:, None]
        ri = sm(0.034, 0.0, L[:, 1] - L[:, 0])[:, None]
        reif = np.clip(0.30 + 0.55 * fbm(v * 5 + s, 3, s), 0, 1)[:, None] * (1 - ri) * 0.10
        c = (np.array([0.300, 0.004, 0.014]) * (1 - t) + np.array([0.560, 0.020, 0.036]) * t) * (1 - 0.45 * ri)
        c = c * (1 - reif) + np.array([0.62, 0.22, 0.26]) * reif
        inn = sm(prof(np.array([-0.3]))[0] - 0.10, 0.24, np.hypot(p[:, 0], p[:, 1]))[:, None] * (p[:, 2] < 0.25)[:, None]
        return np.c_[c * (1 - inn) + np.array([0.56, 0.13, 0.14]) * inn, np.full(len(v), 0.40)]

    o = iso(f, (-0.62, -0.62, -0.62), (0.62, 0.62, 0.72), 0.0098, Z["beere"], col=col, smooth=1)
    v = []
    F = []
    for i in range(N):
        if r.random() < 0.45:
            continue
        n = nn[i]
        t = np.cross(n, r.normal(size=3))
        t /= np.linalg.norm(t)
        b = np.cross(n, t)
        L = r.uniform(0.07, 0.15)
        cu = r.uniform(0.4, 1.2)
        k0 = len(v)
        B = C[i] + n * q[i] * 0.90
        B = np.array([B[0] / bx + 0.045 * math.sin(B[2] * 2.6 + s), B[1] / by, B[2] - 0.05 * B[0] * math.sin(s * 2.0)])
        K = 8
        for k in range(K + 1):
            u = k / K
            c = B + n * L * (u - 0.5 * cu * u * u) + t * L * cu * 0.8 * u * u
            for m in range(5):
                w_ = m * math.tau / 5
                v.append(c + (t * math.cos(w_) + b * math.sin(w_)) * 0.0036 * (1 - 0.4 * u))
        F += [
            (k0 + k * 5 + m, k0 + k * 5 + (m + 1) % 5, k0 + k * 5 + 5 + (m + 1) % 5, k0 + k * 5 + 5 + m) for k in range(K) for m in range(5)
        ]
    return gr(o, obj("h", v, F, Z["haar"]))


def maracuja(Z, s=1):  # half fruit, opening towards +z
    r = np.random.default_rng(s)
    dent = lambda p: 0.020 * vn(p * 2.6 + s) + 0.016 * np.abs(fbm(p * 5, 3, s)) - 0.010 * fbm(p * 9, 2, s)
    q = lambda p: np.linalg.norm(p * np.array([1, 1.03, 0.95]), axis=-1) - 0.62 + dent(p)
    cut = lambda p: p[..., 2] - 0.012 * vn(p * 3)

    def sc(v):
        t = np.clip(0.5 + 0.6 * fbm(v * 4, 4, s), 0, 1)[:, None]
        w, i = worley(v * 22, s)
        k = ((w < 0.20) & (i > 0.55))[:, None] * 0.55
        c = np.array([0.060, 0.010, 0.026]) * (1 - t) + np.array([0.200, 0.034, 0.062]) * t
        return np.c_[c * (1 - k) + np.array([0.42, 0.20, 0.17]) * k, np.full(len(v), 0.42)]

    skin = iso(
        lambda p: np.maximum(np.maximum(q(p), -(q(p) + 0.030)), cut(p)),
        (-0.7, -0.7, -0.7),
        (0.7, 0.7, 0.06),
        0.0125,
        Z["schale"],
        col=sc,
        smooth=1,
    )
    pith = iso(
        lambda p: np.maximum(np.maximum(q(p) + 0.028, -(q(p) + 0.140 + 0.030 * vn(p * 5 + s) + 0.02 * fbm(p * 11, 2, s))), cut(p) - 0.004),
        (-0.66, -0.66, -0.66),
        (0.66, 0.66, 0.06),
        0.0125,
        Z["pith"],
        smooth=2,
    )
    P = []
    for _ in range(9000):
        a = r.uniform(0, 6.283)
        R = 0.40 * math.sqrt(r.uniform())
        c = np.array([math.cos(a) * R, math.sin(a) * R, -0.075 + 0.055 * (1 - (R / 0.42) ** 2) + r.uniform(-0.03, 0.04)])
        if len(P) < 27 and all(np.linalg.norm(c - x[0]) > 0.128 for x in P):
            P.append((c, a + r.normal(0, 0.7), r.uniform(-0.35, 0.35), r.uniform(0.85, 1.15)))

    def loc(p, c, a, k):
        d = p - c
        u = d[..., 0] * math.cos(a) + d[..., 1] * math.sin(a)
        z = d[..., 2]
        return np.stack(
            [u * math.cos(k) + z * math.sin(k), -d[..., 0] * math.sin(a) + d[..., 1] * math.cos(a), z * math.cos(k) - u * math.sin(k)], -1
        )

    def sack(p, c, a, k, g):
        e = loc(p, c, a, k)
        return ell(e * np.stack([e[..., 0] * 0 + 1, 1 + 1.8 * e[..., 0], 1 + 1.8 * e[..., 0]], -1), 0.150 * g, 0.074 * g, 0.070 * g)

    def pf(p):
        d = np.maximum(q(p) + 0.135, p[..., 2] + 0.095 + 0.03 * vn(p * 6))
        for c in P:
            d = smin(d, sack(p, *c), 0.020)
        return np.maximum(d, q(p) + 0.105) + 0.004 * vn(p * 13)

    pulp = iso(pf, (-0.56, -0.56, -0.32), (0.56, 0.56, 0.14), 0.0115, Z["pulp"], smooth=2)
    bett = iso(
        lambda p: np.maximum(q(p) + 0.138, p[..., 2] + 0.150 + 0.03 * vn(p * 5)),
        (-0.6, -0.6, -0.62),
        (0.6, 0.6, 0.0),
        0.02,
        Z["saft"],
        smooth=2,
    )
    os = [skin, pith, pulp, bett]
    v, f = ico(3)
    for n, (c, a, k, g) in enumerate(P):
        if n % 5 > 2:
            continue  # not every sac shows a pip
        w = v * np.array([0.066, 0.040, 0.026])
        w[:, 1] *= 1 - 0.35 * v[:, 0]
        o = obj("k", w, f, Z["kernchen"])
        o.location = c + np.array([math.cos(a) * -0.02, math.sin(a) * -0.02, -0.014])
        o.rotation_euler = (r.uniform(-0.3, 0.3), k, a)
        os.append(o)
    return gr(*os)


def bohne(Z, s=1):  # flat side with the S-shaped centre cut, chaff left in it, wrinkled round back
    linie = lambda x: 0.026 * np.sin(x * 7.5 + s) + 0.008 * np.sin(x * 15 + 2 * s)

    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        y2 = y * (1 + 0.12 * x)
        c = np.where(z > 0, 0.120, 0.235)
        d = (np.sqrt((x / 0.42) ** 2 + (y2 / 0.305) ** 2 + (z / c) ** 2) - 1) * 0.17
        g = np.abs(y - linie(x))
        e = np.clip(1 - (np.abs(x) / 0.40) ** 4, 0, 1)
        d = (
            d
            - 0.020 * np.exp(-(((g - 0.070) / 0.045) ** 2)) * e * sm(-0.02, 0.03, z)
            + (0.085 * np.exp(-((g / 0.020) ** 2)) + 0.022 * np.exp(-((g / 0.045) ** 2))) * e * sm(-0.03, 0.03, z)
        )
        for k in range(4):
            x0 = (-0.33, 0.31, -0.05, 0.17)[k] + 0.03 * math.sin(s * 3 + k)
            sd = 1 if (k + s) % 2 else -1
            ln = 0.10 + 0.06 * ((k * 7 + s * 3) % 5) / 4
            d = d + 0.016 * np.exp(
                -(((x - x0 - 0.35 * (y * sd - 0.03) * (1 if k % 2 else -1) - 0.012 * np.sin(y * 40 + k)) / 0.0065) ** 2)
            ) * sm(ln, 0.02, np.abs(y * sd - 0.03)) * (y * sd > 0) * sm(-0.02, 0.03, z)
        return d + 0.0030 * fbm(np.stack([x * 5, y * 12, z * 12], -1) + s, 3, s) + 0.006 * vn(p * 3.5 + s)

    def col(v):
        g = np.abs(v[:, 1] - linie(v[:, 0]) - 0.012)
        ch = (sm(0.030, 0.010, g) * (v[:, 2] > -0.02) * np.clip(0.45 + 0.9 * fbm(v * np.array([9, 25, 9]), 3, s), 0, 1))[:, None]
        t = np.clip(0.5 + 0.7 * fbm(v * np.array([5, 12, 12]) + s, 4, s), 0, 1)[:, None]
        return np.c_[
            (np.array([0.062, 0.0235, 0.0125]) * (1 - t) + np.array([0.125, 0.052, 0.028]) * t) * (1 - ch)
            + np.array([0.56, 0.31, 0.10]) * ch,
            0.52 + 0.12 * t,
        ]

    return gr(iso(f, (-0.47, -0.36, -0.29), (0.47, 0.36, 0.20), 0.0088, Z["bohne"], col=col, smooth=2))


def spritzer(Z, s=1, lauf=None, step=0.0118):
    """A flung ribbon of coffee: thin twisting sheet, thicker rims, torn ends, loose drops. s picks the path.
    lauf=(t,alt,quelle) makes it liquid: t 0..1 is the jet leaving quelle, its tip first; alt 0..1 is what follows: it ripples, necks, tears and falls.
    """
    from scipy.spatial import cKDTree
    from scipy.interpolate import CubicSpline

    r = np.random.default_rng(s * 11 + 2)
    K = {
        1: [
            (-1.45, 0.30),
            (-1.12, -0.02),
            (-0.72, 0.02),
            (-0.38, 0.20),
            (-0.02, -0.16),
            (0.34, -0.26),
            (0.72, 0.10),
            (1.10, 0.02),
            (1.45, 0.20),
        ],
        2: [(-1.30, -0.42), (-1.12, 0.02), (-0.72, 0.14), (-0.30, -0.10), (0.10, -0.40), (0.62, -0.44), (1.02, -0.12), (1.22, 0.42)],
        3: [(-1.18, -1.75), (-0.80, -1.25), (-0.52, -0.70), (-0.10, -0.32), (0.02, 0.22), (0.34, 0.68), (0.78, 1.05), (1.10, 1.62)],
    }[s]
    W = {
        1: [0.05, 0.20, 0.13, 0.10, 0.17, 0.12, 0.09, 0.13, 0.04],
        2: [0.05, 0.12, 0.16, 0.13, 0.19, 0.21, 0.15, 0.05],
        3: [0.10, 0.24, 0.17, 0.25, 0.15, 0.27, 0.20, 0.10],
    }[s]
    tk = np.linspace(0, 1, len(K))
    xz = CubicSpline(tk, np.array(K))
    wf = CubicSpline(tk, np.array(W))
    n = 700
    t = np.linspace(0, 1, n)
    q = xz(t)
    PE = np.c_[q[:, 0], 0.16 * np.sin(t * 7 + s), q[:, 1]]
    zeit, alt, O = lauf or (1.0, 0.0, (0, 0, 0))
    fern = np.abs(t - {1: 1.0, 2: 0.0, 3: 0.52}[s])
    fern /= fern.max()

    def lage(zeit, alt):
        a = 1 - (1 - np.clip((zeit - 0.30 * (1 - fern)) / 0.70, 0, 1)) ** 2.6
        P = np.array(O) * (1 - a)[:, None] + PE * a[:, None]
        TE = np.gradient(PE, axis=0)
        TE /= np.linalg.norm(TE, axis=1)[:, None]
        NE = np.cross(TE, [0, 1.0, 0])
        P = (
            P
            + NE * ((0.10 * np.sin(t * 11 - 7 * alt + s) - 0.10 * np.sin(t * 11 + s)) * np.sqrt(alt))[:, None]
            + TE * (0.22 * alt * (t - 0.5) * 2)[:, None]
        )
        P[:, 2] -= 0.34 * alt**2 * (1 + 0.5 * np.sin(t * 9 + s))
        return P, a

    P, a = lage(zeit, alt)
    P2, _ = lage(min(1.2, zeit + 0.0716), alt + 0.055)
    T = np.gradient(P, axis=0) + 2e-2 * np.gradient(PE, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    N0 = np.cross(T, [0, 1.0, 0])
    N0 /= np.linalg.norm(N0, axis=1)[:, None] + 1e-9
    B0 = np.cross(T, N0)
    ph = 0.75 * np.sin(t * (8.5 + s) + s * 1.7 - 1.6 * alt) + 0.35 * np.sin(t * 19 + s - 3 * alt)
    Wd = N0 * np.cos(ph)[:, None] + B0 * np.sin(ph)[:, None]
    Nn = np.cross(T, Wd)
    dehn = np.linalg.norm(np.gradient(P, axis=0), axis=1) / np.linalg.norm(np.gradient(PE, axis=0), axis=1)
    hals = 1 - 1.15 * alt**1.4 * (0.5 + 0.5 * np.sin(t * 23 + s * 2))
    w = np.maximum(wf(t), 0.03) * (1 + 0.16 * np.sin(t * 31 + s - 6 * alt) + 0.10 * np.sin(t * 53 - 9 * alt))
    w *= (
        np.clip(np.minimum(t / 0.05, (1 - t) / 0.05), 0.12, 1) ** 0.6
        * np.clip(1 / np.maximum(dehn, 0.3), 0.35, 1.0) ** 0.6
        * (0.35 + 0.65 * a)
        * np.clip(hals, 0.08, 1)
    )
    mb = np.clip(hals / 0.22, 0, 1)  # mb: where the neck gives way the sheet is gone
    tr = cKDTree(P)
    G = []

    def faden(i, p0, d, L0, e0, bend, tropf=True):
        L = L0 * (0.25 + 0.75 * a[i]) * (1 + 0.5 * alt)
        p = np.array(p0, float)
        d = d / np.linalg.norm(d)
        m = int(max(6, L0 / 0.022))
        ab = alt > 0.35  # later the thread lets its drop go
        for k in range(m):
            u = k / (m - 1)
            e = (
                e0 * (1 - u) ** 0.8 * (1 - 0.7 * alt) + 0.008 * (1 - alt) + 0.010 * math.exp(-(((u - 1) / 0.10) ** 2)) * r.uniform(0.8, 2.0)
            ) * (0.4 + 0.6 * a[i])
            if not (ab and 0.55 < u < 0.93):
                G.append((p.copy(), e))
            d = d + bend / m + np.array([0, 0, -(0.25 + 0.9 * alt) / m])
            d /= np.linalg.norm(d)
            p = p + d * L / m
        for g in range(3):
            h, f_, z1, z2 = r.uniform(0.05, 0.12), r.normal(0, 0.012, 3), r.uniform(0.009, 0.026), r.random()
            p = p + d * h * (1 + 1.4 * alt) * a[i] + f_
            if tropf and (g == 0 or z2 < 0.5):
                G.append((p - np.array([0, 0, 0.30 * alt**2]), z1 * (0.4 + 0.6 * a[i])))

    for e, sg in ((0, -1), (n - 1, 1)):
        for k in range(5):
            an = (k - 2) * 0.30 + r.uniform(-0.12, 0.12)
            faden(
                e,
                P[e] + Wd[e] * (k - 2) * 0.022 - T[e] * sg * 0.05,
                T[e] * sg + Wd[e] * an + B0[e] * r.uniform(-0.2, 0.2),
                r.uniform(0.10, 0.36),
                0.030,
                r.normal(0, 0.35, 3),
            )
    for k in range(17):
        i = int(r.uniform(0.06, 0.94) * n)
        sd = r.choice([-1, 1])
        faden(
            i,
            P[i] + Wd[i] * sd * w[i] * 0.92,
            Wd[i] * sd + T[i] * r.uniform(-0.2, 1.2),
            r.uniform(0.03, 0.17),
            0.026,
            r.normal(0, 0.4, 3),
            r.random() < 0.5,
        )
    for k in range(46):
        i = r.integers(n)
        sd = r.choice([-1, 1])
        ab = abs(r.normal(0.06, 0.13))
        ne = r.normal(0, 0.05, 3)
        gr_ = 0.007 + 0.026 * r.random() ** 2.6
        G.append(
            (
                P[i] + Wd[i] * sd * (w[i] + ab * a[i] * (1 + 1.5 * alt)) + ne * a[i] * (1 + 2 * alt) - np.array([0, 0, 0.35 * alt**2]),
                gr_ * (0.4 + 0.6 * a[i]),
            )
        )
    for i in range(12, n - 12, 9):  # the torn sheet gathers into beads
        z1, z2 = r.uniform(0.5, 1.2), r.normal(0, 0.05, 3)
        if mb[i] < 1:
            G.append((P[i] + z2 * alt, 0.030 * z1 * (1 - mb[i])))
    al = np.array([g for g, _ in G])
    lo = np.minimum(P.min(0) - 0.32, al.min(0) - 0.05)
    hi = np.maximum(P.max(0) + 0.32, al.max(0) + 0.05)

    def f(p):
        sh = p.shape[:-1]
        F = p.reshape(-1, 3)
        D, i = tr.query(F, distance_upper_bound=0.36, workers=1)
        d = np.full(len(F), 0.3)
        ok = np.isfinite(D)
        i = i[ok]
        E = F[ok] - P[i]
        b = (E * Wd[i]).sum(1)
        la = (E * T[i]).sum(1)
        c = (E * Nn[i]).sum(1)
        wi = w[i]
        v = b / wi
        c = c + (0.030 * np.sin(v * 2.6 + t[i] * 26 + s - 5 * alt) + 0.012 * np.sin(v * 6 - t[i] * 47 + 8 * alt)) * np.minimum(1, wi / 0.10)
        th = (
            0.017
            + 0.030 * np.exp(-(((np.abs(b) - wi + 0.020) / 0.030) ** 2))
            + 0.0075 * np.sin(v * 8.5 + 3 * np.sin(t[i] * 17 + s))
            + 0.010 * np.exp(-(((v - 0.55 * np.sin(t[i] * 11)) / 0.16) ** 2))
        )
        th = np.maximum(th, 0.010) * (1 - 0.25 * alt)
        e = np.maximum(np.abs(b) - wi + 0.02, 0)
        d[ok] = np.sqrt(e * e + c * c + np.maximum(np.abs(la) - 0.01, 0) ** 2) - th * mb[i] + 0.05 * (1 - mb[i])
        d = d.reshape(sh)
        ax = [p[:, 0, 0, 0], p[0, :, 0, 1], p[0, 0, :, 2]]
        for g, k in G:
            sl = tuple(slice(np.searchsorted(ax[j], g[j] - k - 0.07), np.searchsorted(ax[j], g[j] + k + 0.07)) for j in range(3))
            L = p[sl]
            if L.size:
                d[sl] = smin(d[sl], np.linalg.norm(L - g, axis=-1) - k, 0.020)
        return d

    o = iso(f, tuple(lo), tuple(hi), step, Z["kaffee"], smooth=3)
    if lauf:  # the shape changes every frame, so the blur needs the speed of each point
        v = np.array([x.co[:] for x in o.data.vertices])
        _, i = tr.query(v)
        at = o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT")
        at.data.foreach_set("vector", ((P2 - P)[i] * 24).astype(np.float32).ravel())
    return gr(o)


def passionsfrucht(Z, s=1):  # whole fruit: leathery, slightly dented, pale speckles, stem scar on top
    stiel = lambda p: np.hypot(p[..., 0] - 0.02, p[..., 1])
    f = (
        lambda p: np.linalg.norm(p * np.array([1, 1.04, 0.94]), axis=-1)
        - 0.60
        + 0.026 * vn(p * 2.2 + s)
        + 0.010 * np.abs(fbm(p * 4.5, 3, s))
        - 0.004 * fbm(p * 11, 2, s)
        + (p[..., 2] > 0) * (0.045 * np.exp(-((stiel(p) / 0.085) ** 2)) - 0.060 * np.exp(-((stiel(p) / 0.026) ** 2)))
    )

    def col(v):
        t = np.clip(0.45 + 0.65 * fbm(v * 2.2, 4, s), 0, 1)[:, None]
        w, i = worley(v * 20, s)
        k = ((w < 0.22) & (i > 0.45))[:, None] * 0.45
        w2, i2 = worley(v * 46, s + 3)
        k = np.maximum(k, ((w2 < 0.22) & (i2 > 0.6))[:, None] * 0.35)
        n = (sm(0.050, 0.022, np.hypot(v[:, 0] - 0.02, v[:, 1])) * (v[:, 2] > 0))[:, None]
        c = np.array([0.060, 0.012, 0.030]) * (1 - t) + np.array([0.215, 0.036, 0.064]) * t
        c = c * (1 - k) + np.array([0.46, 0.24, 0.19]) * k
        return np.c_[c * (1 - n) + np.array([0.20, 0.13, 0.06]) * n, np.full(len(v), 0.40)]

    return gr(iso(f, (-0.72, -0.72, -0.76), (0.72, 0.72, 0.76), 0.0125, Z["schale"], col=col, smooth=1))


def _mhaut(v, s):  # olive green with a red blush on the sunny side, fine pale lenticels
    b = sm(-0.45, 0.50, v[:, 2] * 1.1 + v[:, 0] * 0.35 + 0.40 * fbm(v * 1.3, 4, s))[:, None]
    f = np.clip(0.5 + 0.6 * fbm(v * 5, 4, s + 2), 0, 1)[:, None]
    w, i = worley(v * 19, s)
    k = (sm(0.20, 0.10, w) * (i > 0.25))[:, None] * 0.42
    c = (np.array([0.205, 0.180, 0.028]) * (1 - f) + np.array([0.33, 0.265, 0.045]) * f) * (1 - b) + (
        np.array([0.36, 0.022, 0.018]) * (1 - f) + np.array([0.52, 0.075, 0.030]) * f
    ) * b
    return np.c_[c * (1 - k) + np.array([0.66, 0.42, 0.16]) * k, np.full(len(v), 0.40)]


def _mfleisch(v, s):  # ripe flesh: fibres run lengthwise, paler streaks
    t = np.clip(0.5 + 0.55 * fbm(v * np.array([2.0, 13, 13]) + s, 4, s) + 0.25 * fbm(v * 2.2, 2, s + 4), 0, 1)[:, None]
    return np.c_[np.array([0.74, 0.185, 0.001]) * (1 - t) + np.array([0.88, 0.335, 0.006]) * t, np.full(len(v), 0.34)]


def mango(Z, s=1):  # whole fruit: lopsided egg, a flat beak near one end, short woody stalk at the other
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        q = np.stack([x, y * (1 + 0.10 * x), (z + 0.12 * x * x - 0.05) * (1 + 0.16 * x)], -1)
        return (
            ell(q, 0.98, 0.63, 0.70)
            - 0.020 * vn(p * 1.7 + s)
            - 0.004 * fbm(p * 7, 2, s)
            - 0.05 * np.exp(-(((x - 0.72) / 0.16) ** 2 + ((z + 0.34) / 0.14) ** 2 + (y / 0.2) ** 2))
            + 0.05 * np.exp(-(((x + 0.93) / 0.10) ** 2 + (y / 0.12) ** 2 + ((z + 0.05) / 0.12) ** 2))
        )

    k = iso(f, (-1.1, -0.75, -0.85), (1.12, 0.75, 0.86), 0.0165, Z["mhaut"], col=lambda v: _mhaut(v, s), smooth=1)
    st = iso(
        lambda p: np.hypot(p[..., 1] - 0.03 * np.sin(p[..., 0] * 14), p[..., 2] + 0.05)
        - 0.030
        - 0.012 * vn(p * 18)
        + np.maximum(np.abs(p[..., 0] + 1.0) - 0.10, 0),
        (-1.14, -0.08, -0.14),
        (-0.86, 0.08, 0.05),
        0.008,
        Z["zimt"],
        col=lambda v: np.c_[np.tile([0.11, 0.060, 0.025], (len(v), 1)), np.full(len(v), 0.8)],
    )
    return gr(k, st)


def mangoigel(Z, s=1):  # one cheek, scored and turned inside out: cubes splay on the leathery skin
    G = 0.315
    cs, sn = math.cos(0.42), math.sin(0.42)

    def basis(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        zz = z + 0.30 * x * x + 0.26 * y * y
        sp = 1 + 0.62 * np.clip(zz, -0.05, 0.6)
        u, w = x / sp, y / sp
        return u, w, zz, np.hypot(u / 0.96, w / 0.62)

    def fl(p):
        u, w, zz, r = basis(p)
        a, b = (u * cs + w * sn) / G, (-u * sn + w * cs) / G
        a = a + 0.07 * vn(p * 1.6 + s)
        b = b + 0.07 * vn(p * 1.6 + s + 9)
        i, j = np.round(a), np.round(b)
        h0 = _h(i.astype(int), j.astype(int), i.astype(int) * 0, s)
        h1 = _h(i.astype(int), j.astype(int), i.astype(int) * 0, s + 5)
        da, db = np.abs(a - i), np.abs(b - j)
        c = (smax(da, db, 0.10) - 0.5) * G + 0.006 + 0.085 * np.clip(zz, 0, 0.5)
        top = 0.42 * (1 - 0.35 * r**2) + 0.09 * (h0 - 0.5) + (a - i) * 0.05 * (h1 - 0.5) + (b - j) * 0.05 * (h0 - 0.5)
        rand = (r - 1) * 0.60
        return np.maximum(smax(smin(smax(c, zz - top, 0.030), zz - 0.015, 0.02), rand + 0.012, 0.035), -zz - 0.055) - 0.004 * fbm(
            p * np.array([5, 16, 16]), 3, s
        )

    def ha(p):
        u, w, zz, r = basis(p)
        return np.maximum(np.maximum((r - 1) * 0.60, zz - 0.035 - 0.02 * vn(p * 4)), -(zz + 0.105 - 0.06 * np.clip(r, 0, 1.2) ** 4))

    lo, hi = (-1.35, -1.0, -0.62), (1.35, 1.0, 0.52)
    return gr(
        iso(fl, lo, hi, 0.0135, Z["mango"], col=lambda v: _mfleisch(v, s), smooth=1),
        iso(ha, lo, hi, 0.0135, Z["mhaut"], col=lambda v: _mhaut(v * np.array([1, 1, -1]), s), smooth=1),
    )


def mangowuerfel(Z, s=1):  # hand-cut cube
    r = np.random.default_rng(s)
    h = r.uniform(0.17, 0.23, 3)

    def f(p):
        q = np.abs(p + 0.05 * np.stack([vn(p * 2.4 + s), vn(p * 2.4 + s + 5), vn(p * 2.4 + s + 11)], -1)) - h + 0.035
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 0.035 - 0.006 * fbm(p * np.array([5, 18, 18]), 3, s)

    return gr(iso(f, (-0.33,) * 3, (0.33,) * 3, 0.010, Z["mango"], col=lambda v: _mfleisch(v, s), smooth=1))


def zimt(Z, s=1):
    v = []
    f = []
    col = []
    NU, NV = 220, 90
    L = 3.0
    for lay in (0, 1):
        for i in range(NU + 1):
            a = i / NU * 2 - 1
            ang = abs(a) * 8.6
            R = 0.215 - 0.0165 * ang
            sg = 1 if a > 0 else -1
            for j in range(NV + 1):
                v.append((sg * (0.196 - R * math.cos(ang)), R * math.sin(ang) * 1.0 + 0.02 * 0, (j / NV - 0.5) * L))
    v = np.array(v)
    c = np.tile(np.repeat(np.linspace(-1, 1, NU + 1), NV + 1), 2)
    out = np.repeat([0, 1], (NU + 1) * (NV + 1))
    n = np.zeros_like(v)
    ang = np.abs(c) * 8.6
    sg = np.sign(c + 1e-9)
    n[:, 0] = -sg * np.cos(ang)
    n[:, 1] = np.sin(ang)
    st = fbm(np.c_[c * 14, v[:, 2] * 1.6, out * 3.0], 4, s)
    v = v + n * ((out - 0.5) * 0.020 + 0.007 * st + 0.010 * vn(np.c_[c * 3, v[:, 2] * 1.2, out * 0.0] + s))[:, None]
    v[:, 0] += 0.025 * np.sin(v[:, 2] * 1.3 + s)
    v[:, 2] += 0.03 * vn(np.c_[c * 9, out * 0.0, np.sign(v[:, 2]) * 3 + s]) * (np.abs(v[:, 2]) > L * 0.49)
    M_ = NV + 1
    T = (NU + 1) * M_
    for i in range(NU):
        for j in range(NV):
            q = i * M_ + j
            f += [(q, q + 1, q + M_ + 1, q + M_), (T + q, T + q + M_, T + q + M_ + 1, T + q + 1)]
        for j in (0, NV):
            q = i * M_ + j
            f.append((q, q + M_, T + q + M_, T + q))
    for i in (0, NU):
        for j in range(NV):
            q = i * M_ + j
            f.append((q, q + 1, T + q + 1, T + q))
    t = np.clip(0.5 + 0.6 * st, 0, 1)[:, None]
    return gr(
        obj(
            "z",
            v,
            f,
            Z["zimt"],
            True,
            np.c_[np.array([0.21, 0.066, 0.020]) * (1 - t) + np.array([0.46, 0.185, 0.066]) * t, np.full(len(v), 0.78)],
        )
    )


def zeste(Z, s=1):  # orange peel curl, pored outside, pith inside
    NU, NV = 260, 34
    v = []
    col = []
    f = []
    r = np.random.default_rng(s)
    for lay in (0, 1):
        u = np.linspace(0, 1, NU + 1)
        w = np.linspace(-1, 1, NV + 1)
        U, W = np.meshgrid(u, w, indexing="ij")
        a = U * 2 * np.pi * 1.45
        R = 0.36 + 0.07 * np.sin(U * 4 + s)
        hw = (
            0.21
            * np.sin(np.pi * np.clip(U * 0.94 + 0.03, 0, 1)) ** 0.35
            * (1 + 0.12 * vn(np.stack([U * 9, W * 0 + np.sign(W), W * 0 + s], -1)))
        )
        n = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        P = np.stack([np.cos(a) * R, np.sin(a) * R, (U - 0.5) * 1.15 + W * hw], -1)
        pore, _ = worley(np.stack([U * 58, W * 6.5, U * 0], -1), s)
        th = 0.055 * (1 - np.abs(W) ** 4)
        P = (
            P
            + n
            * ((lay - 0.5) * th + (0.020 * np.clip(pore, 0, 0.55) + 0.008 * fbm(P * 5, 3, s) if lay else 0.008 * fbm(P * 14, 3, s)))[
                ..., None
            ]
        )
        v.append(P.reshape(-1, 3))
        c = (
            np.array([0.82, 0.185, 0.004]) * (1 - 0.40 * (1 - np.clip(pore * 1.6, 0, 1)))[..., None]
            if lay
            else np.array([0.84, 0.55, 0.17]) * (1 + 0.12 * fbm(P * 9, 3, s))[..., None]
        )
        col.append(np.c_[c.reshape(-1, 3), np.full(c.size // 3, 0.33 if lay else 0.75)])
    M_ = NV + 1
    T = (NU + 1) * M_
    for i in range(NU):
        for j in range(NV):
            q = i * M_ + j
            f += [(q, q + 1, q + M_ + 1, q + M_), (T + q, T + q + M_, T + q + M_ + 1, T + q + 1)]
        for j in (0, NV):
            q = i * M_ + j
            f.append((q, q + M_, T + q + M_, T + q))
    return gr(obj("o", np.concatenate(v), f, Z["orange"], True, np.concatenate(col)))


def vanille(Z, s=1):  # shrivelled pod: long wrinkles, a flattened body, a hooked stem end
    NU, NV = 300, 64
    u = np.linspace(0, 1, NU + 1)
    a = np.linspace(0, 2 * np.pi, NV, endpoint=False)
    U, A = np.meshgrid(u, a, indexing="ij")
    hk = np.clip((U - 0.90) / 0.10, 0, 1)
    x = (U - 0.5) * 2.9 - 0.10 * hk**2
    cy = 0.20 * np.sin(U * 3.0 + s) + 0.05 * np.sin(U * 8 + s) + 0.17 * hk**1.6
    cz = 0.05 * np.sin(U * 5 + s)
    R = 0.074 * np.clip(np.minimum(U / 0.05, 1) ** 0.6 * (1 - 0.55 * sm(0.72, 0.96, U)), 0.05, 1) * (1 + 0.10 * np.sin(U * 9 + s))
    d = A + 0.5 * np.sin(U * 3 + s)
    W = 0.17 * np.sin(d * 9 + 2.2 * vn(np.stack([U * 7, np.cos(A), np.sin(A)], -1) + s)) + 0.16 * fbm(
        np.stack([U * 9, np.cos(A) * 3.2, np.sin(A) * 3.2], -1) + s, 4, s
    )
    R = R * (1 + W)
    R[0] *= 0.02
    R[-1] *= 0.35
    P = np.stack([x, cz + R * 1.30 * np.cos(A), cy + R * 0.82 * np.sin(A)], -1)
    f = [(i * NV + j, (i + 1) * NV + j, (i + 1) * NV + (j + 1) % NV, i * NV + (j + 1) % NV) for i in range(NU) for j in range(NV)] + [
        tuple(range(NV)),
        tuple(range(NU * NV, NU * NV + NV))[::-1],
    ]
    t = np.clip(0.45 + 1.6 * W, 0, 1).reshape(-1, 1)
    return gr(
        obj(
            "v",
            P.reshape(-1, 3),
            f,
            Z["vanille"],
            True,
            np.c_[np.array([0.010, 0.0050, 0.0038]) * (1 - t) + np.array([0.060, 0.024, 0.012]) * t, 0.46 - 0.14 * t],
        )
    )


def _hasel(p, k=1.0, s=1):  # no two alike: stretched, lopsided, with flat sides and a blunt tip
    h = np.random.default_rng(int(s) * 17 + 5)
    a, b, c = h.uniform(0.84, 1.0), h.uniform(0.76, 0.96), h.uniform(0.98, 1.16)
    sx, sy, f1, f2 = h.uniform(-0.16, 0.16), h.uniform(-0.16, 0.16), *h.uniform(0, 6.28, 2)
    z = p[..., 2] / c
    x = (p[..., 0] - sx * z) / a
    y = (p[..., 1] - sy * z) / b
    rr = np.sqrt(x * x + y * y + z * z)
    th = np.arctan2(y, x)
    up = np.clip(z / np.maximum(rr, 1e-6), 0, 1)
    eq = 1 - np.clip(np.abs(z) / np.maximum(rr, 1e-6), 0, 1) ** 3
    return (
        rr
        - 0.40
        * k
        * (
            1
            + 0.17 * up**5
            + eq * (0.045 * np.cos(3 * th + f1) + 0.045 * np.cos(2 * th + f2))
            + 0.035 * vn(p * 2.4 / k + s * 5)
            - 0.05 * np.clip(-z / np.maximum(rr, 1e-6) - 0.80, 0, 1) / 0.2
        )
    ) * 0.88


def haselkern(Z, s=1, hell=False):
    f = (
        lambda p: _hasel(p, 1.0, s)
        - 0.012 * fbm(p * 3 + s, 3, s)
        - 0.007 * np.abs(fbm(np.stack([p[..., 0] * 9, p[..., 1] * 9, p[..., 2] * 3], -1) + s, 3, s))
    )

    def col(v):
        a = np.arctan2(v[:, 1], v[:, 0])
        n = fbm(np.c_[np.cos(a) * 6, np.sin(a) * 6, v[:, 2] * 2.2] + s + 0.35 * fbm(v * 3, 3, s)[:, None], 5, s, 0.62)
        t = (sm(0.62, 0.95, 0.55 * n + 0.75 * fbm(v * 2.6, 3, s + 4)) * 0.8)[:, None]
        t = t * 0 + (0.93 + 0.07 * np.sign(n))[:, None] if hell else t
        g = np.clip(0.5 + 0.6 * n, 0, 1)[:, None]
        return np.c_[
            (np.array([0.085, 0.026, 0.011]) * (1 - g) + np.array([0.215, 0.075, 0.029]) * g) * (1 - t) + np.array([0.70, 0.48, 0.26]) * t,
            np.full(len(v), 0.55),
        ]

    return gr(iso(f, (-0.56, -0.56, -0.54), (0.56, 0.56, 0.66), 0.0115, Z["hasel"], col=col, smooth=2))


def haselschale(Z, s=1, offen=True):  # cracked shell; the nut still sits inside
    def cs(v):
        a = np.arctan2(v[:, 1], v[:, 0])
        st = 0.8 * fbm(np.c_[np.cos(a) * 8, np.sin(a) * 8, v[:, 2] * 0.7] + s + 0.2 * fbm(v * 2, 2, s)[:, None], 5, s, 0.65) + 0.3 * fbm(
            v * 2.2, 3, s + 1
        )
        base = sm(-0.24, -0.33, v[:, 2])[:, None]
        t = np.clip(0.5 + 0.7 * st, 0, 1)[:, None]
        inn = (np.linalg.norm(v, axis=1) < 0.485)[:, None]
        c = (np.array([0.105, 0.033, 0.011]) * (1 - t) + np.array([0.270, 0.098, 0.033]) * t) * (1 - base) + np.array(
            [0.50, 0.33, 0.19]
        ) * base
        return np.c_[np.where(inn & offen, np.array([0.36, 0.19, 0.095]), c), np.full(len(v), 0.36) + 0.35 * base[:, 0]]

    q = lambda p: _hasel(p, 1.32, s) - 0.006 * fbm(p * 3 + s, 2, s)
    cut = lambda p: 0.82 * p[..., 1] + 0.35 * p[..., 2] - 0.05 - 0.05 * fbm(p * 3.4 + s, 3, s) - 0.012 * fbm(p * 14, 2, s)
    f = (lambda p: np.maximum(np.maximum(q(p), -(q(p) + 0.048)), -cut(p))) if offen else q
    o = iso(f, (-0.74, -0.74, -0.70), (0.74, 0.74, 0.84), 0.0145, Z["nussschale"], col=cs, smooth=1)
    if not offen:
        return gr(o)
    k = haselkern(Z, s)
    k.scale = (0.95,) * 3
    k.location = (0, -0.03, -0.06)
    k.rotation_euler = (0.4, 0.2, s)
    return gr(o, k)


def halbnuss(Z, s=1):
    f = lambda p: np.maximum(
        _hasel(p, 1.0, s) - 0.008 * fbm(p * 4 + s, 3, s),
        np.maximum(p[..., 1] - 0.006 * fbm(p * 9, 3, s), -ell(p - np.array([0, 0.0, 0.02]), 0.10, 0.05, 0.20)),
    )

    def col(v):
        i = (v[:, 1] > -0.02)[:, None]
        t = np.clip(0.5 + 0.7 * fbm(v * np.array([6, 6, 2]) + s, 4, s), 0, 1)[:, None]
        return np.c_[
            np.where(i, np.array([0.78, 0.58, 0.34]), np.array([0.13, 0.042, 0.014]) * (1 - t) + np.array([0.24, 0.085, 0.028]) * t),
            np.full(len(v), 0.55),
        ]

    return gr(iso(f, (-0.56, -0.56, -0.54), (0.56, 0.06, 0.66), 0.0115, Z["hasel"], col=col, smooth=1))


def pistkern(Z, s=1):  # shrivelled kernel, papery purple-tan skin rubbed off the green
    def f(p):
        th = np.arctan2(p[..., 2], p[..., 1])
        e = ell(p * np.stack([p[..., 0] * 0 + 1, 1 + 0.22 * p[..., 0], 1 + 0.15 * p[..., 0]], -1), 0.42, 0.225, 0.205)
        return (
            e
            - 0.022 * fbm(p * 2.4 + s, 3, s)
            - 0.016 * np.abs(vn(np.stack([p[..., 0] * 2.4, np.cos(th) * 3.2, np.sin(th) * 3.2], -1) + s))
            - 0.007 * fbm(np.stack([p[..., 0] * 5, p[..., 1] * 22, p[..., 2] * 22], -1), 2, s)
        )

    def col(v):
        n = fbm(v * np.array([2.2, 4.5, 4.5]) + s, 4, s)
        t = sm(0.02, 0.12, n)[:, None]
        g = np.clip(0.5 + 0.7 * fbm(v * np.array([3, 12, 12]), 4, s + 3), 0, 1)[:, None]
        k = np.clip(0.5 + 0.9 * fbm(v * np.array([2, 5, 5]) + s, 3, s + 7), 0, 1)[:, None]
        return np.c_[
            (np.array([0.24, 0.27, 0.030]) * (1 - g) + np.array([0.50, 0.48, 0.085]) * g) * (1 - t)
            + ((np.array([0.20, 0.075, 0.095]) * k + np.array([0.44, 0.30, 0.16]) * (1 - k)) * (0.75 + 0.4 * g)) * t,
            0.42 + 0.18 * t,
        ]

    return gr(iso(f, (-0.52, -0.33, -0.31), (0.52, 0.33, 0.31), 0.0092, Z["pkorn"], col=col, smooth=1))


def pistschale(Z, s=1):
    os = []
    for sg in (-1, 1):
        q = lambda p: ell(p, 0.56, 0.34, 0.33) - 0.005 * fbm(p * 4 + s, 2, s)
        f = lambda p: np.maximum(np.maximum(q(p), -(q(p) + 0.036)), -p[..., 2] * sg + 0.004)

        def col(v):
            t = np.clip(0.5 + 0.5 * fbm(v * np.array([2, 8, 8]) + s, 3, s), 0, 1)[:, None]
            tip = sm(-0.36, -0.55, v[:, 0])[:, None]
            return np.c_[
                (np.array([0.60, 0.44, 0.27]) * (1 - t) + np.array([0.76, 0.62, 0.43]) * t) * (1 - tip)
                + np.array([0.40, 0.24, 0.12]) * tip,
                np.full(len(v), 0.42),
            ]

        o = iso(f, (-0.62, -0.4, -0.38), (0.62, 0.4, 0.38), 0.0115, Z["pschale"], col=col, smooth=1)
        e = gr(o)
        o.location = (0.56, 0, 0)
        e.location = (-0.56, 0, 0)
        e.rotation_euler = (0, -0.25 * sg, 0)
        os.append(e)
    k = pistkern(Z, s + 2)
    k.location = (-0.01, 0, 0)
    return gr(*os, k)


def mandeln(Z, M, s=1):
    v, f, c = gebrannt(s * 7 + 2)
    return gr(obj("m", v, f, M["zucker"], True, c))


def frieren(Z, M, s=1):
    v, f = himb(s + 4)
    return gr(obj("f", v * 0.24, f, M["rasp"]))


def krokant(Z, M, s=1):
    v, f, c = kroka(s + 15)
    return gr(obj("k", v * 0.25, f, M["krok"], True, c))


def kristalle(Z, M, s=1):
    me = crystal(s + 20)
    o = link(me, M["sugar"], None)
    o.scale = (0.15,) * 3
    return gr(o)


def broesel(Z, M, s=1):
    v, f = speku(s + 40)
    return gr(obj("b", v * 0.24, f, M["crumb"]))
