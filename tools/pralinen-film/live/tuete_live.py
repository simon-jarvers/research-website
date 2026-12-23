"""python live/tuete_live.py: the cellophane bag, closed and open, on one light mesh -> live/roh/tuete.npz (positions and normals of both states)"""

import bpy, json, numpy as np
from mathutils.kdtree import KDTree

bpy.ops.wm.open_mainfile(filepath="film/bau.blend")
I = json.load(open("film/bau.json"))
q = np.load("film/bau.npz")
A, B = q["A"], q["B"]
o = bpy.data.objects[I["zu"]]
me = o.data
f = np.empty(len(me.polygons) * 4, int) if len(me.polygons[0].vertices) == 4 else None
me.calc_loop_triangles()
F = np.empty(len(me.loop_triangles) * 3, np.int32)
me.loop_triangles.foreach_get("vertices", F)
F = F.reshape(-1, 3)


def nor(V):
    n = np.zeros_like(V)
    a = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    [np.add.at(n, F[:, i], a) for i in range(3)]
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)


nA, nB = nor(A), nor(B)
me.vertices.foreach_set("co", (A).ravel())
me.update()
print("hoch", len(A), len(F))
for x in list(bpy.data.objects):
    if x != o:
        bpy.data.objects.remove(x)
m = o.modifiers.new("d", "DECIMATE")
m.ratio = 46000 / len(F)
m.use_collapse_triangulate = True
bpy.context.view_layer.update()
e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
e.calc_loop_triangles()
v = np.array([x.co[:] for x in e.vertices])
g = np.array([t.vertices[:] for t in e.loop_triangles])
k = KDTree(len(A))
[k.insert(p, i) for i, p in enumerate(A)]
k.balance()
ix = np.array([k.find(p)[1] for p in v])
np.savez("live/roh/tuete", a=A[ix], b=B[ix], na=nA[ix], nb=nB[ix], f=g)
print("leicht", len(ix), len(set(ix.tolist())), len(g), A.min(0), A.max(0), B.min(0), B.max(0))
