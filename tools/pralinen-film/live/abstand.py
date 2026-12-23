"""python live/abstand.py: do the pralines ever touch in flight? (packed paths, finer than the recorded steps)"""

import numpy as np

R = np.array([1.04] * 5 + [1.40, 1.18])
for a in ("quer", "hoch"):
    f = np.fromfile(f"live/alle/m/{a}.bin", np.float32).reshape(427, -1)
    P = np.array([f[:, 11 + i * 8 : 14 + i * 8] for i in range(7)]).transpose(1, 0, 2)
    x = np.arange(0, 426.01, 0.25)
    P = np.array([[np.interp(x, np.arange(427), P[:, i, c]) for c in range(3)] for i in range(7)]).transpose(2, 0, 1)
    for nm, m0, W in (("raus", x < 58, [0, 1, 2, 3, 4, 5]), ("rein", x > 366, [0, 1, 2, 3, 4, 6])):
        p = P[m0][:, W]
        m = 9
        for i in range(6):
            for k in range(i):
                d = np.linalg.norm(p[:, i] - p[:, k], axis=1)
                s = min(R[W[i]] + R[W[k]], d[0 if nm == "raus" else -1])
                m = min(m, (d - s).min())
        q = p[::4]
        print(
            a,
            nm,
            "smallest gap",
            round(m, 3),
            "max speed",
            round(np.linalg.norm(np.diff(q, axis=0), axis=2).max() * 40, 1),
            "max jump in speed",
            round(np.linalg.norm(np.diff(q, 2, axis=0), axis=2).max() * 40, 2),
        )

    # while the camera pulls back after the last scene and the group gathers again
    m0 = (x > 354) & (x <= 372)
    p = P[m0][:, [0, 1, 2, 3, 4, 6]]
    print(
        a,
        "gathering, smallest gap",
        round(
            min(
                (np.linalg.norm(p[:, i] - p[:, k], axis=1) - R[[0, 1, 2, 3, 4, 6][i]] - R[[0, 1, 2, 3, 4, 6][k]]).min()
                for i in range(6)
                for k in range(i)
            ),
            2,
        ),
    )
