"""python live/packung.py <5|6> [height]: with the almond (5, beginning) or the pistachio one (6, end), how the pralines lie in the bag. Lets the Spekulatius praline sink as far as it can, so that it covers the corner of the marzipan one behind it; the others only give way a little and nothing touches."""

import sys, numpy as np
from scipy.optimize import minimize

B = 66
f = np.fromfile("live/alle/m/quer.bin", np.float32).reshape(-1, B)
N = ["lebkuchen", "maracuja", "kaffee", "himbeer", "nougat", "mandel", "pistazie"]
X = np.array(
    [
        [0.08, 2.43, 0.79],
        [-0.4, 1.0, -0.8],
        [1.39, 1.9, -0.74],
        [-1.39, 2.7, -0.66],
        [-1.39, 1.0, 0.86],
        [1.23, 0.52, 0.5],
        [1.23, 0.6, 0.73],
    ]
)


def R(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def form(i, row):
    v = np.load(f"live/roh/{N[i]}_zu.npz")["v"]
    return (np.c_[v[:, 0], v[:, 2], -v[:, 1]] @ R(row[14 + i * 8 : 18 + i * 8]).T)[::4]


M = {5: form(5, f[0]), 6: form(6, f[-1])}
T = np.load("live/roh/tuete.npz")["a"]
T = np.c_[T[:, 0], T[:, 2], -T[:, 1]]
for h in (0.5, 1, 1.9, 2.4, 3):
    s = T[abs(T[:, 1] - h) < 0.15]
    print("film at height", h, "x", s[:, 0].min().round(2), s[:, 0].max().round(2), "z", s[:, 2].min().round(2), s[:, 2].max().round(2))
ART = int(sys.argv[1])
H = float(sys.argv[2]) if len(sys.argv) > 2 else 0
G = np.array(
    [[1, 1, 1], [0.25, 0, 0.15], [0.12, 0.0, 0.22], [0.1, 0.45, 0.25], [0.14, 0, 0.12], [0.16, 0, 0.4], [0.16, 0, 0.35]]
)  # how far each may move
pen = lambda x: np.maximum(0, x) ** 2


def kosten(p, zeig=False):
    Y = X + p.reshape(7, 3) * G
    k = 0
    o = []
    for i in range(5):
        for j in range(i):
            d = np.linalg.norm(Y[i] - Y[j])
            k += pen(2.02 - d)
            o.append((N[i][:4] + "-" + N[j][:4], round(d - 2, 2)))
        for m in (ART,):
            d = np.linalg.norm(M[m] + Y[m] - Y[i], axis=1).min()
            k += pen(1.02 - d)
            o.append((N[i][:4] + "-" + N[m][:4], round(d - 1, 2)))
        k += pen(abs(Y[i, 0]) - 1.50) + pen(abs(Y[i, 2]) - 0.97)
    k *= 400
    k += pen(abs(p) - 1).sum() * 200 + (30 * (Y[0, 1] - H) ** 2 if H else Y[0, 1]) + 0.05 * (p**2).sum() + 0.6 * abs(Y[0, 0] - 0.12)
    return (Y, o) if zeig else k


best = min(
    (
        minimize(kosten, np.random.default_rng(s).normal(size=21) * 0.3, method="L-BFGS-B", options=dict(maxiter=300, maxfun=20000))
        for s in range(8)
    ),
    key=lambda r: r.fun,
)
Y, o = kosten(best.x, True)
print(round(best.fun, 3))
print(Y.round(3).tolist())
print([x for x in o if x[1] < 0.12])
