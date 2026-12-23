"""The bag's two states as the page shows them: closed with a properly cinched neck, open at nearly full height"""

import numpy as np

S = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
RZ = -0.60
TILT = 0.10
EX, EY = 0.25, 0.11  # how the clip sits: turned (its open side to the viewer, a little left), tilted; half widths of its inside


def formen(D="live/roh/"):
    q = dict(np.load(D + "tuete.npz"))
    z = q["b"][:, 2]
    x = np.clip((z - 1.2) / (z.max() - 1.2), 0, 1)
    q["b"][:, 2] = z + 1.75 * x**1.5  # open film keeps nearly its closed height (9.7 of 10.1)
    q["nb"] = q["nb"] / np.c_[np.ones((len(z), 2)), 1 + 1.75 * 1.5 * x**0.5 / (z.max() - 1.2)]
    q["nb"] /= np.linalg.norm(q["nb"], axis=1)[:, None] + 1e-9
    # the clip holds the film: gathered to fill its inside, and fanning out right at its edges
    a = q["a"] = q["a"].copy()
    c, s_ = np.cos(RZ), np.sin(RZ)
    u, v = a[:, 0] * c + a[:, 1] * s_, -a[:, 0] * s_ + a[:, 1] * c
    dz = a[:, 2] - 5.62 - TILT * u
    r = np.hypot(u / EX, v / EY)
    k = np.arange(-0.6, 0.601, 0.03)
    m = np.array([r[abs(dz - c_) < 0.04].max() for c_ in k])
    m = np.convolve(np.pad(m, 1, "edge"), np.ones(3) / 3, "valid")
    f = np.minimum(1, 1 / np.interp(dz, k, m))
    w = S(0.24, 0.44, abs(dz))
    f = f * (1 - w) + w
    u2, v2 = u * f, v * f + 0.012 * (1 - w)
    a[:, 0], a[:, 1] = u2 * c - v2 * s_, u2 * s_ + v2 * c
    for x, h, vorn in (
        (0.236, 2.027, 0.97),
        (0.171, 2.128, 0.97),
    ):  # the Spekulatius praline leans against the front: the film bulges around it, at the beginning and at the end
        for w in ("a", "b"):
            e = q[w] - np.array([x, -vorn, h])
            d = np.linalg.norm(e, axis=1)
            m = (d < 1.30) & (q[w][:, 1] < -0.9)
            q[w] = q[w] + 0
            q[w][m] = np.array([x, -vorn, h]) + e[m] * (np.interp(d[m], [0.90, 1.30], [1.06, 1.30]) / d[m])[:, None]
    for w in ("a", "b"):
        q[w][:, 2] -= 0.045 * S(0.25, 0, q[w][:, 2])  # the feet stand on the film, not in it
    return q
