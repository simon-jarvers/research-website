import bpy, json, numpy as np

bpy.ops.wm.open_mainfile(filepath="film/bau.blend")
I = json.load(open("film/bau.json"))
V = []
N = []
F = []
teil = []
k = 0
for n in I["P"][0]["sp"]:
    o = bpy.data.objects[n]
    q = bpy.data.objects.new("x", o.data.copy())
    bpy.context.scene.collection.objects.link(q)
    m = q.modifiers.new("d", "DECIMATE")
    m.ratio = 360 / sum(len(p.vertices) - 2 for p in q.data.polygons)
    bpy.context.view_layer.update()
    me = q.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    v = np.array([x.co[:] for x in me.vertices])
    nn = np.array([x.normal[:] for x in me.vertices])
    f = np.array([t.vertices[:] for t in me.loop_triangles])
    teil.append([3 * sum(len(x) for x in F), len(f) * 3])
    F.append(f + k)
    V.append(v)
    N.append(nn)
    k += len(v)
np.savez("live/roh/splitter", v=np.concatenate(V), n=np.concatenate(N), f=np.concatenate(F), uv=np.zeros((k, 2)), teil=np.array(teil))
print("splitter", k, teil)
