# how deep do the two marzipans cut into their neighbours for a given stack and turn
from stuecke import *
import sys, json
from mathutils.bvhtree import BVHTree

X = json.load(open(sys.argv[1]))
reset()
B = body("kugel", 1)
for n, k, z in (("mandel", "raute", 0.40), ("pistazie", "quader", 0.60)):
    me = body(k, SEED[n])
    V = np.array([v.co[:] for v in me.vertices][::9])
    best = []
    for g in range(0, 360, 10):
        for dx in (-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3):
            for dy in (-0.2, 0, 0.2):
                a = math.radians(g)
                P = np.c_[V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a), V[:, 0] * math.sin(a) + V[:, 1] * math.cos(a), V[:, 2]] + np.array(
                    [X[5][0] + dx, X[5][1] + dy, z]
                )
                t = max(1.0 - np.linalg.norm(P - np.array(c), axis=1).min() for c in X[:5])
                w = max(0, abs(P[:, 0]).max() - 2.42, abs(P[:, 1]).max() - 1.85)
                best.append((round(max(t, w) + 0.01 * (abs(dx) + abs(dy)), 3), g, dx, dy, round(t, 3), round(w, 3)))
    print(n, sorted(best)[:4])
