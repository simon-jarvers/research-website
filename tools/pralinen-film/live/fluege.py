"""python live/fluege.py <quer|hoch> <raus|rein>: flight of the six pralines out of the bag or back into it -> live/roh/flug_<…>.npz
Each one flies a single smooth curve (Bezier). Start times and curves are searched together so that all keep their distance, stay inside the bag's film and move calmly.
"""

import sys, json, numpy as np, time  # resting places X: from packung.py
from scipy.optimize import minimize
from gruppe import PLATZ_MARZIPAN

fmt, ri = sys.argv[1:3]
F = 8.9
T0 = time.time()
J = json.load(open("film/pose40.json" if fmt == "quer" else "film/pose40h.json"))
raus = ri == "raus"
W = [0, 1, 2, 3, 4, 5 if raus else 6]
n = 6
X = np.array(
    [[0.236, 2.027, 0.97], [-0.404, 1.0, -0.826], [1.403, 1.9, -0.743], [-1.392, 2.754, -0.658], [-1.5, 1.0, 0.871], [1.231, 0.52, 0.516]]
    if raus
    else [
        [0.171, 2.128, 0.97],
        [-0.403, 1.0, -0.826],
        [1.404, 1.9, -0.788],
        [-1.392, 2.754, -0.658],
        [-1.5, 1.0, 0.87],
        [1.269, 0.6, 0.758],
    ]
)
O = np.array([J["ruhe"][i]["ort"] for i in W], float)
O[5] = PLATZ_MARZIPAN[fmt]
R = np.array([1.04] * 5 + [1.40 if raus else 1.18])
RANG = np.array([1, 3, 2, 0, 4, 5])
st = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
if raus:
    t = np.linspace(0.44, 1.40, 90)
    offen = st(0.40, 0.62, t)
    ts0 = 0.50 + RANG * 0.055
    d0 = np.full(n, 0.52)
    LO, HI, DM = 0.47, 1.38, (0.42, 0.62)
else:
    t = np.linspace(F + 0.36, F + 1.31, 90)
    offen = 1 + 0 * t
    ts0 = F + 0.40 + (5 - RANG) * 0.06
    d0 = np.full(n, 0.52)
    LO, HI, DM = F + 0.37, F + 1.29, (0.40, 0.60)


def g(x):  # part of the way from bag to group
    x = np.clip(x, 0, 1)
    if raus:
        u = 1 - (1 - x) ** 1.3
        return u * u * (3 - 2 * u)
    return 1 - (0.82 * x * x * (3 - 2 * x) + 0.18 * x**1.7)


def weg(p, tt):
    q = p.reshape(n, 10)
    ts = q[:, 0] * 0.1 + ts0
    d = np.clip(q[:, 1] * 0.1 + d0, *DM)
    u = g((tt[:, None] - ts) / d)[..., None]
    v = 1 - u
    C1 = X + np.c_[q[:, 2], np.full(n, 4.6), q[:, 3]]
    C2 = np.c_[X[:, 0] * 0.35 + q[:, 4], 10.8 + q[:, 5] + 0 * O[:, 1], X[:, 2] * 0.35 + q[:, 6]]
    C3 = O + np.c_[q[:, 7], 1.1 + q[:, 8], q[:, 9]] + np.c_[-O[:, 0] * 0.35, np.zeros((n, 2))]
    return X * v**4 + 4 * C1 * v**3 * u + 6 * C2 * v * v * u * u + 4 * C3 * v * u**3 + O * u**4, ts, d


I, K = np.triu_indices(n, 1)
D0 = np.linalg.norm(X[I] - X[K], axis=1)
S = R[I] + R[K]


def hw(y, o, a):  # half width of the film at a height, closed to open
    zu = np.interp(y, [0, 3.3, 4.3, 5.1, 5.6, 6.4, 7.6, 10], [a, a, 0.6 * a, 0.66, 0.24, 0.6, 0.7 * a, a])
    return zu + (a * 1.02 - zu) * o


def kosten(p, teile=False):
    P, ts, d = weg(p, t)
    e = P[:, I] - P[:, K]
    l = np.linalg.norm(e, axis=2)
    hoch = st(4, 8, np.minimum(P[:, I, 1], P[:, K, 1]))
    soll = np.minimum(S, D0) * (1 - hoch) + (S + 0.22) * hoch
    k1 = (np.maximum(0, soll - l) ** 2).sum()
    y = P[..., 1]
    drin = st(10.9, 10.1, y)
    o = offen[:, None]
    wx = np.maximum(0, abs(P[..., 0]) - np.maximum(hw(y, o, 2.45) - R * 0.98, 0.02))
    wz = np.maximum(0, abs(P[..., 2]) - np.maximum(hw(y, o, 1.85) - 0.95, 0.02))
    k2 = ((wx**2 + wz**2) * drin)[:].sum()
    a = np.diff(P, 2, axis=0) * 90 * 90 / 90
    k3 = (a**2).sum() * 0.004
    sp = 0 if not raus else (np.maximum(0, ts - ts.min() - SPAET) ** 2).sum() * 4000
    tz = sp + (np.maximum(0, LO - ts) ** 2 + np.maximum(0, ts + d - HI) ** 2).sum() * 4000
    k4 = 0.012 * (p**2).sum() + 0.02 * np.maximum(0, P[..., 1] - O[:, 1].max() - 1.2).sum()
    return (
        (
            k1 * 60,
            k2 * 30,
            k3,
            tz,
            k4,
            (np.where(hoch > 0.5, l - S, np.minimum(l - np.minimum(S, D0), 9))).min(),
            max(wx[drin > 0.5].max(), wz[drin > 0.5].max()),
        )
        if teile
        else k1 * 60 + k2 * 30 + k3 + tz + k4
    )


SPAET = 0.11  # nobody leaves the bag long after the first
best = None
r = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0)
while time.time() - T0 < 55:
    q = minimize(kosten, r.normal(size=60) * 0.45, method="L-BFGS-B", options=dict(maxiter=110, maxfun=9000))
    if best is None or q.fun < best.fun:
        best = q
        print(round(time.time() - T0), round(q.fun, 3), np.round(kosten(q.x, True), 3), flush=True)
P, ts, d = weg(best.x, np.arange(427) / 40)
u = g((np.arange(427)[:, None] / 40 - ts) / d)
np.savez(f"live/roh/flug_{fmt}_{ri}" + ("_" + sys.argv[3] if len(sys.argv) > 3 else ""), P=P, u=u, ts=ts, d=d, W=W, O=O)
print(fmt, ri, np.round(ts, 3), np.round(d, 2))
