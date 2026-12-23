"""python live/backen2.py <variety>_<zu|h|v> | <ingredient>: one Blender part of any variety becomes a light mesh plus textures. Successor of backen.py.
zu = whole praline with its toppings (closed state), h / v = the two halves. Cocoa dust only goes into the textures. Writes live/roh/<target>.*, z up as in Blender.
"""

import bpy, sys, json, time, numpy as np, xatlas
from mathutils import Matrix

ziel = sys.argv[1]
t0 = time.time()
D = "live/roh/"
bpy.ops.wm.open_mainfile(filepath="film/bau.blend")
ob = bpy.data.objects
I = {p["root"]: p for p in json.load(open("film/bau.json"))["P"]}
s = bpy.context.scene
ZU = dict(
    schnitt1=("maracuja", 0),
    schnitt2=("maracuja", 2),
    mango=("maracuja", 4),
    frucht=("maracuja", 5),
    scheibe=("maracuja", 1),
    zucker1=("maracuja", 8),
    zucker2=("maracuja", 9),
    zucker3=("maracuja", 10),
    bohne1=("kaffee", 3),
    bohne2=("kaffee", 4),
    beere1=("himbeer", 0),
    beere2=("himbeer", 2),
    stueck1=("himbeer", 5),
    stueck2=("himbeer", 6),
    nuss=("nougat", 0),
    kern1=("nougat", 1),
    kern2=("nougat", 3),
    nussschale=("nougat", 2),
    mandel1=("mandel", 0),
    mandel2=("mandel", 1),
    pist1=("pistazie", 0),
    pist2=("pistazie", 2),
    pist3=("pistazie", 1),
)
netze = lambda n: [o.name for o in ob[n].children_recursive if o.type == "MESH"]
if ziel == "krokant":
    name, art, gr = "nougat", "z", 512
    teile = [n for n in netze(I[name]["H"]) if n.startswith("top")]
    wurzel = teile[0]  # the topping of the nougat praline as a loose piece
elif ziel in ZU:
    name, j = ZU[ziel]
    wurzel = I[name]["zu"][j][0]
    teile = netze(wurzel)
    art = "z"
    gr = 1024 if ziel.startswith("schnitt") else 768
else:
    name, art = ziel.rsplit("_", 1)
    p = I[name]
    gr = 1024 if art == "zu" else 1536
    if art == "zu":
        wurzel = p["root"]
        teile = [p["ganz"]] + [n for k in ("H", "V") for n in netze(p[k]) if n not in p["halb"]]
    else:
        wurzel = p[art.upper()]
        teile = netze(wurzel)
kerne = [n for n in teile if n.split(".")[0] == "k"] if ziel.startswith("schnitt") else []
if kerne:  # clear pulp is too dear for a browser: the seeds are painted into an opaque, wet surface instead, the deeper the paler
    pu = next(n for n in teile if ob[n].data.materials[0].name == "pulp")
    teile = [n for n in teile if n not in kerne and ob[n].data.materials[0].name != "saft"]
    m = ob[pu].data
    v = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    sys.path.insert(0, "film")
    from lib import fbm

    t = np.clip(0.5 + 0.6 * fbm(v * 6, 3, 4), 0, 1)[:, None]
    c = np.array([0.62, 0.17, 0.006]) * (1 - t) + np.array([0.86, 0.36, 0.018]) * t
    g = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
    for n in kerne:
        o = ob[n]
        q = v - np.array(o.location)
        a = o.rotation_euler.z
        x, y = q[:, 0] * np.cos(a) + q[:, 1] * np.sin(a), -q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a)
        e = np.hypot(x / 0.066, y / (0.040 * (1 - 0.35 * x / 0.066).clip(0.5, 1.5)))
        oben = v[:, 2] > -0.17
        ti = float(np.clip(-o.location.z / 0.11, 0, 1))
        k = ((1 - g(0.95, 1.25, e)) * (0.98 - 0.10 * ti) * oben)[:, None]
        h = (np.exp(-(((e - 1.75) / 0.45) ** 2)) * 0.40 * oben)[:, None]
        c = c * (1 - h) + np.array([0.95, 0.50, 0.045]) * h
        c = c * (1 - k) + np.array([0.022, 0.013, 0.006]) * k
    at = m.color_attributes.new("Pulp", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.c_[c, np.ones(len(c))].astype(np.float32).ravel())
    mt = bpy.data.materials.new("pulpfest")
    mt.use_nodes = True
    bs = next(x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    an_ = mt.node_tree.nodes.new("ShaderNodeVertexColor")
    an_.layer_name = "Pulp"
    mt.node_tree.links.new(an_.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.27
    m.materials.clear()
    m.materials.append(mt)


def ab(n):
    M = Matrix()
    o = ob[n]
    while o and o.name != wurzel:
        if o.name in (I[name]["H"], I[name]["V"]):
            break  # both halves rest at zero while the praline is whole
        M = o.matrix_parent_inverse @ o.matrix_basis @ M
        o = o.parent
    return M


staub = [n for n in teile if name == "kaffee" and n.split(".")[0] == "g"]
teile = [n for n in teile if n not in staub]
hoch = []
for n in teile:
    q = bpy.data.objects.new("hoch_" + n, ob[n].data.copy())
    q.matrix_world = ab(n)
    s.collection.objects.link(q)
    hoch.append(q)
nurhoch = []
if staub:
    V = []
    F = []
    k = 0
    for n in staub:
        o = ob[n]
        m = o.data
        v = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", v)
        M = np.array(ab(n))
        v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        f = np.empty(len(m.polygons) * 3, int)
        m.polygons.foreach_get("vertices", f)
        V.append(v)
        F.append(f.reshape(-1, 3) + k)
        k += len(v)
    if art == "zu":  # the film left the line of the break free of dust; on the closed praline that would give it away
        for v, f in list(zip(V, F)):
            c = v.mean(0)
            if 0.05 <= abs(c[1]) < 0.105:
                q = c.copy()
                q[1] -= np.sign(c[1]) * 0.052
                q *= np.linalg.norm(c) / np.linalg.norm(q)
                V.append(v - c + q)
                F.append(f - f.min() + k)
                k += len(v)
    m = bpy.data.meshes.new("staub")
    m.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(F).tolist())
    m.materials.append(bpy.data.materials["cocoa"])
    q = bpy.data.objects.new("staub", m)
    s.collection.objects.link(q)
    nurhoch = [q]
b_ = set(hoch + nurhoch)
bpy.data.batch_remove([o for o in ob if o not in b_])
for m in bpy.data.materials:
    if m.node_tree:
        for x in m.node_tree.nodes:
            if x.type == "BSDF_PRINCIPLED":
                x.inputs["Metallic"].default_value = 0
                x.inputs["Transmission Weight"].default_value = 0
for o in hoch:  # built inside out? Cycles does not mind, a browser does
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
    g = max(o.dimensions)
    if ziel.startswith("schnitt"):
        return 4000
    if art == "z":
        return (
            0
            if n.startswith("h") and name == "himbeer"
            else 7000 // max(1, sum(not x.startswith("h") for x in teile)) if name == "himbeer" else 7000 // len(teile)
        )
    if n.startswith("ganz"):
        return 9000
    if n.startswith("schale"):
        return 22000
    if n.startswith("fuellung"):
        return 11000
    return (2500 if art == "zu" else 5000) if n.startswith("top") else max(100, int((2200 if art == "zu" else 4500) * g))


V = []
F = []
k = 0
dg = bpy.context.evaluated_depsgraph_get
for n, o in zip(teile, hoch):
    tri = sum(len(q.vertices) - 2 for q in o.data.polygons)
    z = anzahl(n, o)
    if z:
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = min(1, z / tri)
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
po.padding = 3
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
    o.select_set(o in b_)
low.select_set(True)
bpy.context.view_layer.objects.active = low
for nm, ar, spp, kw in (
    ("normal", "NORMAL", 4, {}),
    ("farbe", "DIFFUSE", 4, dict(pass_filter={"COLOR"})),
    ("rau", "ROUGHNESS", 4, {}),
    ("ao", "AO", 48, {}),
):
    g2 = gr // 2 if nm == "ao" else gr
    im = bpy.data.images.new(nm, g2, g2, float_buffer=False)
    im.colorspace_settings.name = "sRGB" if nm == "farbe" else "Non-Color"
    kn.image = im
    c.samples = spp
    bpy.ops.object.bake(type=ar, **kw)
    im.filepath_raw = f"{D}{ziel}_{nm}.png"
    im.file_format = "PNG"
    im.save()
print(ziel, "fertig", round(time.time() - t0), "s", flush=True)
