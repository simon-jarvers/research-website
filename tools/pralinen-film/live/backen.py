"""python live/backen.py <target> [texture size]: one Blender part becomes a light mesh plus textures (colour, relief in object space, roughness, soft shadow).
Reads film/bau.blend, writes live/roh/<target>.npz and live/roh/<target>_{farbe,normal,rau,ao}.png. Coordinates stay as in Blender (z up).
"""

import bpy, sys, json, time, numpy as np, xatlas
from mathutils import Matrix

ziel = sys.argv[1]
t0 = time.time()
D = "live/roh/"
bpy.ops.wm.open_mainfile(filepath="film/bau.blend")
ob = bpy.data.objects
I = json.load(open("film/bau.json"))
p = I["P"][0]
s = bpy.context.scene
Hk = [o.name for o in ob[p["H"]].children_recursive if o.type == "MESH"]
Vk = [o.name for o in ob[p["V"]].children_recursive if o.type == "MESH"]
Z = [z[0] for z in p["zu"]]
# target: (parts, triangles for each kind, texture size, extra objects that only throw shade)
T = {
    "ganz": ([p["ganz"]], lambda n: 14000, 1024, [x for x in Hk + Vk if x not in p["halb"]]),
    "h": (Hk, None, 2048, []),
    "v": (Vk, None, 2048, []),
}
T.update(
    {
        k: ([o.name for o in ob[z].children_recursive if o.type == "MESH"], lambda n: 7000, 1024, [])
        for k, z in zip(("zimt1", "zimt2", "zeste1", "zeste2", "vanille1", "vanille2"), Z)
    }
)
teile, _, gr, nurschatten = T[ziel]
gr = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "nur" else gr
wurzel = {"ganz": p["root"], "h": p["H"], "v": p["V"]}.get(ziel) or dict(
    zip(("zimt1", "zimt2", "zeste1", "zeste2", "vanille1", "vanille2"), Z)
)[ziel]
bleibt = set(teile + nurschatten)


def ab(n):  # position relative to the part that moves
    M = Matrix()
    o = ob[n]
    while o and o.name != wurzel:
        M = o.matrix_parent_inverse @ o.matrix_basis @ M
        o = o.parent
    return M


W = {n: ab(n) for n in bleibt}
if ziel == "ganz":  # the toppings hang on the two halves, which rest at zero while the praline is whole
    for n in nurschatten:
        W[n] = ob[n].matrix_parent_inverse @ ob[n].matrix_basis
hoch = []
for n in teile + nurschatten:
    o = ob[n]
    q = bpy.data.objects.new("hoch_" + n, o.data.copy())
    q.matrix_world = W[n]
    s.collection.objects.link(q)
    hoch.append(q)
behalten = set(hoch)
for o in list(ob):
    if o not in behalten:
        bpy.data.objects.remove(o)
for o in hoch:  # some ingredients were built inside out; Cycles does not mind, a browser does
    m = o.data
    m.calc_loop_triangles()
    a = np.array([v.co[:] for v in m.vertices])
    f = np.empty(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get("vertices", f)
    f = f.reshape(-1, 3)
    if np.einsum("ij,ij->", a[f[:, 0]], np.cross(a[f[:, 1]], a[f[:, 2]])) < 0:
        m.flip_normals()
        print("umgedreht", o.name)


def anzahl(n, o):
    if ziel in ("h", "v"):
        return (
            26000
            if n.startswith("schale")
            else 12000 if n.startswith("fuellung") else 5000 if n == "top" else max(150, int(4500 * max(o.dimensions)))
        )
    return T[ziel][1](n)


V = []
F = []
k = 0
dg = bpy.context.evaluated_depsgraph_get
for n, o in zip(teile, hoch):
    m = o.modifiers.new("d", "DECIMATE")
    tri = sum(len(q.vertices) - 2 for q in o.data.polygons)
    m.ratio = min(1, anzahl(n, o) / tri)
    m.use_collapse_triangulate = True
    bpy.context.view_layer.update()
    e = o.evaluated_get(dg())
    me = e.to_mesh()
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    f = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", f)
    M = np.array(o.matrix_world)
    v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    V.append(v)
    F.append(f.reshape(-1, 3) + k)
    k += len(v)
    e.to_mesh_clear()
    o.modifiers.clear()
stk = [len(x) for x in F]
V = np.concatenate(V).astype(np.float32)
F = np.concatenate(F).astype(np.uint32)
A = xatlas.Atlas()
A.add_mesh(V, F)
co = xatlas.ChartOptions()
co.max_cost = 4.0
po = xatlas.PackOptions()
po.resolution = gr
po.padding = 4
po.bilinear = True
A.generate(co, po)
vm, f, uv = A[0]
v = V[vm]
if uv.max() > 1.001:
    uv = uv / uv.max()
print(
    ziel,
    "tris",
    len(f),
    "verts",
    len(v),
    "charts",
    A.chart_count,
    "util",
    round(float(A.utilization), 2),
    round(time.time() - t0),
    "s",
    flush=True,
)
me = bpy.data.meshes.new("niedrig")
me.from_pydata(v.tolist(), [], f.tolist())
me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
u = me.uv_layers.new(name="UV")
u.data.foreach_set("uv", uv[f.ravel()].astype(np.float32).ravel())
me.update()
# normals across the seams of the texture come from the unsplit mesh
nr = np.zeros_like(V)
a = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
[np.add.at(nr, F[:, i], a) for i in range(3)]
nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-12
n = nr[vm]
me.normals_split_custom_set_from_vertices(n.tolist())
low = bpy.data.objects.new("niedrig", me)
s.collection.objects.link(low)
np.savez(D + ziel, v=v, n=n, uv=uv, f=f, stk=stk, teile=teile)
if "nur" in sys.argv:
    sys.exit()
m = bpy.data.materials.new("ziel")
m.use_nodes = True
me.materials.append(m)
kn = m.node_tree.nodes.new("ShaderNodeTexImage")
m.node_tree.nodes.active = kn
s.render.engine = "CYCLES"
c = s.cycles
c.device = "CPU"
s.render.threads_mode = "FIXED"
s.render.threads = 1
c.use_denoising = False
c.use_adaptive_sampling = False
s.world.light_settings.distance = 1.6
b = s.render.bake
b.use_selected_to_active = True
b.cage_extrusion = 0.035
b.max_ray_distance = 0.08
b.margin = 6
b.normal_space = "OBJECT"
for o in s.collection.objects:
    o.select_set(o in hoch[: len(teile)])
low.select_set(True)
bpy.context.view_layer.objects.active = low
for name, art, spp, kw in (
    ("normal", "NORMAL", 4, {}),
    ("farbe", "DIFFUSE", 4, dict(pass_filter={"COLOR"})),
    ("rau", "ROUGHNESS", 4, {}),
    ("ao", "AO", 64, {}),
):
    t1 = time.time()
    g2 = gr // 2 if name == "ao" else gr
    im = bpy.data.images.new(name, g2, g2, float_buffer=False)
    im.colorspace_settings.name = "sRGB" if name == "farbe" else "Non-Color"
    kn.image = im
    c.samples = spp
    bpy.ops.object.bake(type=art, **kw)
    im.filepath_raw = f"{D}{ziel}_{name}.png"
    im.file_format = "PNG"
    im.save()
    print(ziel, name, round(time.time() - t1), "s", flush=True)
