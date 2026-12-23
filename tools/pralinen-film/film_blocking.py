"""The film as directed in the blocking scene: python film_blocking.py <pose.json> <out dir> <width> <samples> <k> <K> [frames]
Every camera, praline, half, splinter, bag and clip position comes from the page (pose.js); only the ingredients are the real ones, arranged by the same rule.
"""

from szenen import *
import tuete
from tuete import W, D, NK, bag, clip, fenster

tuete.HZ = 1.0
from mathutils import Quaternion, Euler
import sys, os, json

pose, out, W_, spp, k_, K_ = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
J = json.load(open(pose))
FR = J["f"]
RU = J["ruhe"]
os.makedirs(out, exist_ok=True)
HOCH = bool(os.environ.get("HOCH"))
FEIN = bool(os.environ.get("FEIN"))
ASP = 0.5 if HOCH else 16 / 9
H_ = W_ * 2 if HOCH else W_ * 9 // 16  # FEIN: final quality with motion blur; HOCH: portrait 1:2
LISTE = [int(x) for x in sys.argv[7].split(",")] if len(sys.argv) > 7 else list(range(k_, len(FR), K_))
NAMEN = ["lebkuchen", "maracuja", "kaffee", "himbeer", "nougat", "mandel", "pistazie"]
clip01 = lambda x: min(1, max(0, x))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clip01((x - a) / (b - a)))
pos = lambda a: Vector((a[0], -a[2], a[1]))
quat = lambda a: Quaternion((a[6], a[3], -a[5], a[4]))
lin3 = lambda h: lin(h)  # page: y up, z to the lens; here: z up, -y to the lens
s = reset()
s.render.threads_mode = "FIXED"
s.render.threads = 1
s.render.film_transparent = True
s.render.image_settings.color_mode = "RGBA"
world((0.56, 0.555, 0.55), 0.45)
durchlicht((0.5, 0.5, 0.5))


def ein(name, obs):  # one collection each, so that a whole praline can be switched off at once
    c = bpy.data.collections.new(name)
    s.collection.children.link(c)
    for o in obs:
        for u in list(o.users_collection):
            u.objects.unlink(o)
        c.objects.link(o)
    return c


NKH = float(tuete.hoch(NK))
ST = [k / 10 for k in range(1, 12)]


def sammeln(objs):
    return list(objs)


def baueTuete(info, pfad):  # needs the pralines only as shapes to lie against
    F0 = FR[0]
    trees = []
    for i, n in enumerate(NAMEN):
        me = body(KIND.get(n, "kugel"), SEED[n])
        m = Matrix.LocRotScale(pos(F0["p"][i]["root"]), quat(F0["p"][i]["root"]), None)
        trees.append((BVHTree.FromPolygons([m @ v.co for v in me.vertices], [q.vertices[:] for q in me.polygons]), pos(F0["p"][i]["root"])))
    flach = lambda A: np.c_[A[:, :2], np.where(A[:, 2] > NKH + 0.3, NKH + 0.3 + (A[:, 2] - NKH - 0.3) * 0.94, A[:, 2])]
    zu = bag(trees)
    of = bag(trees, auf=1.0)
    A_ = flach(np.array([v.co[:] for v in zu.data.vertices]))
    B_ = np.array([v.co[:] for v in of.data.vertices])
    B_[:, 2] = np.where(B_[:, 2] > 5, 5 + (B_[:, 2] - 5) * 0.55, B_[:, 2])
    bpy.data.objects.remove(of)
    np.savez(pfad + ".npz", A=A_, B=B_)
    info["zu"] = zu.name
    return zu


def bauen(pfad):  # everything once; the workers only open the file
    M = materials()
    Z = zmats()
    F0 = FR[0]
    trees = []
    info = {"M": {k: m.name for k, m in M.items()}, "Z": {k: (m.name if hasattr(m, "name") else None) for k, m in Z.items()}, "P": []}
    for i, n in enumerate(NAMEN):
        root, H, V = piece(n, M, True)
        sp = []
        for k in range(6):
            o = obj("splitter", *brocken(i * 9 + k + 60, (1, 0.8, 0.34), 9, 0.03, 0.03, 0.05, step=0.07), M["choc"])
            o.parent = root
            sp.append(o)
        for o in [root, H, V] + sp:
            o.rotation_mode = "QUATERNION"
        ein(n, [root] + list(root.children_recursive))
        vor = set(bpy.data.objects)
        A = zutaten(n, Z, M)
        ein(n + "_z", [o for o in bpy.data.objects if o not in vor])
        info["P"].append(
            dict(
                ganz=root["ganz"],
                halb=list(root["halb"]),
                root=root.name,
                H=H.name,
                V=V.name,
                sp=[o.name for o in sp],
                zu=[(o.name, x, z, y, k, list(ro)) for o, x, z, y, k, ro in A],
            )
        )
        print("gebaut", n, flush=True)
    zu = baueTuete(info, pfad)
    band, bt = clip(ST)
    g = backdrop(lin("#a9cdf2"))
    g.is_shadow_catcher = True
    g.visible_glossy = False
    g.visible_diffuse = False
    ein("tuete", [zu, g])
    ein("clip", [band] + bt)
    info.update(band=band.name, bt=[o.name for o in bt])
    json.dump(info, open(pfad + ".json", "w"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(pfad + ".blend"), compress=False)


if out == "bauen":
    bauen("bau")
    sys.exit()
if out == "tuete":
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath("bau.blend"))
    s = bpy.context.scene
    info = json.load(open("bau.json"))
    bpy.data.objects.remove(bpy.data.objects[info["zu"]])
    zu = baueTuete(info, "bau")
    for u in list(zu.users_collection):
        u.objects.unlink(zu)
    bpy.data.collections["tuete"].objects.link(zu)
    bpy.data.objects[info["band"]].location.z = NKH + 0.02
    json.dump(info, open("bau.json", "w"))
    bpy.ops.wm.save_mainfile()
    sys.exit()
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("bau.blend"))
s = bpy.context.scene
I = json.load(open("bau.json"))
q = np.load("bau.npz")
A_, B_ = q["A"], q["B"]
ob = bpy.data.objects
hg_ = None
wn = s.world.node_tree.nodes
hg, dl = sorted([x for x in wn if x.type == "BACKGROUND"], key=lambda x: abs(x.inputs[1].default_value - 0.45))[:2]
Z = {k: bpy.data.materials.get(v) if v else None for k, v in I["Z"].items()}
P = [
    dict(
        ganz=ob[p["ganz"]],
        halb=[ob[x] for x in p["halb"]],
        root=ob[p["root"]],
        H=ob[p["H"]],
        V=ob[p["V"]],
        sp=[ob[x] for x in p["sp"]],
        col=bpy.data.collections[n],
        zcol=bpy.data.collections[n + "_z"],
        A=[(ob[a], x, z, y, k, ro) for a, x, z, y, k, ro in p["zu"]],
    )
    for n, p in zip(NAMEN, I["P"])
]
tiefe = [-3.5, 2.6, -1.6, 1.4, -5.5, 3.4, -2.6, 0.8, -4.4, 1.9, -6, 0.4]
for i, p in enumerate(P):
    n = NAMEN[i]
    r = RU[i]
    T = []
    p["zcol"].hide_render = True
    for j, (o, x, z, y, k, ro) in enumerate(p["A"]):
        fest = n == "kaffee" and j < 3
        if fest:
            zz = -y
            X, Y = (x * 0.62, z * 1.1) if HOCH else (x, z)
        elif HOCH:
            X = x * r["s"] * 0.62
            Y = z * 1.25
            zz = -abs(tiefe[j % 12])
            k *= 0.8
        else:
            X = x * r["s"]
            Y = z
            zz = tiefe[j % 12]
            if x < 0.4:
                zz = -abs(zz)
                X *= {"kaffee": 0.74, "pistazie": 0.64}.get(n, 0.88)  # beside the words: background only
            else:
                X *= 0.74
                zz = min(zz, 1.2)
            if zz > 0:
                Y *= 1.12
                X *= 1.03
        q = 1 - zz / r["d"]
        T.append((o, Vector((X * q, -zz, Y * q)) * r["spread"], k * (0.90 + 0.10 * q), Vector(ro), fest, j))
        o.rotation_mode = "XYZ"
    p["zu"] = T
zu = ob[I["zu"]]
band = ob[I["band"]]
bt = [ob[x] for x in I["bt"]]
l0 = band.location.copy()
q0 = band.rotation_euler.to_quaternion()
band.rotation_mode = "QUATERNION"
TC = bpy.data.collections["tuete"]
CC = bpy.data.collections["clip"]
bagda = True
vorL = set(bpy.data.objects)
licht(1.35)
LS = [o for o in bpy.data.objects if o not in vorL]
vorL = set(bpy.data.objects)
fenster(p=1.7)
area((9, -6, 13), (0, 0, 3), 11, 1700, (0.95, 0.98, 1))
LB = [o for o in bpy.data.objects if o not in vorL]
EN = {o: o.data.energy for o in LS + LB}
rig = empty("rig")
for m in bpy.data.materials:  # wet fruit fillings: a cut face that turns past the lamp must not go white
    if m.name.startswith("nass") and m.node_tree:
        for x in m.node_tree.nodes:
            if x.type == "BSDF_PRINCIPLED":
                x.inputs["Specular IOR Level"].default_value = 0.16
                x.inputs["Coat Weight"].default_value = 0.03
for o in LS:
    o.parent = rig
    o.data.specular_factor = 0.75
for o in LB:
    o.data.specular_factor = 0.55
c = camera((0, -20, 0), (0, 0, 0), 50, 0.5, 20)
c.data.sensor_fit = "VERTICAL"
c.data.sensor_height = 24
c.data.lens = 12 / math.tan(math.radians(15))
c.rotation_mode = "QUATERNION"
c.data.clip_end = 300


def setze(o, a):
    o.location = pos(a)
    o.rotation_quaternion = quat(a)
    o.scale = (a[7],) * 3


s.render.use_motion_blur = FEIN
s.render.motion_blur_shutter = 1.0
s.render.motion_blur_position = "CENTER"
BEW = []


def key(o, fr):
    if o.rotation_mode == "QUATERNION":
        if fr and "q" in o:
            q = Quaternion(o["q"])
            o.rotation_quaternion = -o.rotation_quaternion if q.dot(o.rotation_quaternion) < 0 else o.rotation_quaternion
        o["q"] = list(o.rotation_quaternion)
        o.keyframe_insert("rotation_quaternion", frame=fr)
    else:
        o.keyframe_insert("rotation_euler", frame=fr)
    o.keyframe_insert("location", frame=fr)
    o.keyframe_insert("scale", frame=fr)
    BEW.append(o)


def bewegt(d, fr=None):  # everything that moves without changing its shape
    A = [c]
    c.location = pos(d["kam"])
    c.rotation_quaternion = quat(d["kam"]) @ Quaternion((1, 0, 0), math.pi / 2)
    if not CC.hide_render:
        fort = d["clip"][1]
        band.location = l0 + Vector((4.6 * fort, -3.2 * fort, 1.5 * fort - 7.4 * fort * fort))
        band.rotation_quaternion = Euler((5 * fort, -2.4 * fort, 1.5 * fort)).to_quaternion() @ q0
        A.append(band)
    for i, p in enumerate(P):
        if p["col"].hide_render:
            continue
        e = d["p"][i]
        setze(p["root"], e["root"])
        setze(p["H"], e["h"])
        setze(p["V"], e["v"])
        A += [p["root"], p["H"], p["V"]]
        if e["auf"] > 0.02:
            for o, a in zip(p["sp"], e["s"]):
                b = list(a)
                b[7] = max(1e-4, a[7] * 0.115)
                setze(o, b)
                A.append(o)
        if not p["zcol"].hide_render:
            ort = Vector((RU[i]["ort"][0], -RU[i]["ort"][2], RU[i]["ort"][1]))
            for o, z2, k, ro, fest, j in p["zu"]:
                if fest:
                    continue
                x2 = clip01((e["auf"] - 0.08 - j * 0.022) / 0.72)
                g_ = 1 - (1 - x2) ** 2.4
                na = e["nach"]
                o.location = ort + z2 * g_ * (1 + 0.05 * na)
                o.scale = (max(1e-4, k * S(0, 0.4, x2)),) * 3
                o.rotation_euler = ro + Vector((0.5, -0.2, 0.4)) * (1 - g_) * 3 + Vector((0.35, -0.08, 0.28)) * na * (1 if j % 2 else -1)
                A.append(o)
    if fr is not None:
        for o in A:
            key(o, fr)


FL = {}
for f in LISTE:
    pf = f"{out}/{f:03d}.png"
    if os.path.exists(pf) and len(sys.argv) <= 7:
        continue
    d = FR[f]
    t = d["t"]
    c.location = pos(d["kam"])
    c.rotation_quaternion = quat(d["kam"]) @ Quaternion((1, 0, 0), math.pi / 2)
    vw = c.rotation_quaternion @ Vector((0, 0, -1))
    D_ = c.location.y / -vw.y  # distance to the plane of the pralines
    look = c.location + vw * D_
    wb = 1 - S(1.45, 2.0, t) if t < 5 else S(8.9, 9.35, t)
    kk = max(1, D_ / 10.8)
    rig.location = look
    rig.scale = (kk,) * 3
    for o in LS:
        o.data.energy = EN[o] * kk * kk * (1 - 0.75 * wb)
    for o in LB:
        o.data.energy = EN[o] * wb
        o.hide_render = wb < 0.01
    hg.inputs[1].default_value = 0.45 - 0.12 * wb
    s.view_settings.exposure = 0.30 * wb
    c.data.dof.focus_distance = D_
    c.data.dof.aperture_fstop = 0.55 + 2.0 * S(13, 24, D_)
    n = d["n"]
    dl.inputs[0].default_value = (*lin(FARBE[NAMEN[n]] if 0 <= n < 7 else "#a9cdf2"), 1)
    if bagda:
        an = t < 2.02 or t > 8.95
        TC.hide_render = not an
        ob["bg"].hide_render = 0.83 < t < 9.79
        a, fort = d["clip"]
        CC.hide_render = not an or fort > 0.995
        zu.data.vertices.foreach_set("co", (A_ + (B_ - A_) * d["offen"]).ravel())
        zu.data.update()
        for o in bt:
            for q, x in enumerate(ST):
                o.data.shape_keys.key_blocks[q + 1].value = max(0, 1 - abs(a - x) * 10)
        band.location = l0 + Vector((4.6 * fort, -3.2 * fort, 1.5 * fort - 7.4 * fort * fort))
        band.rotation_quaternion = Euler((5 * fort, -2.4 * fort, 1.5 * fort)).to_quaternion() @ q0
    ci = c.matrix_world
    for i, p in enumerate(P):
        e = d["p"][i]
        setze(p["root"], e["root"])
        setze(p["H"], e["h"])
        setze(p["V"], e["v"])
        zuG = e["auf"] <= 0.004
        p["ganz"].hide_render = not zuG
        for o in p["halb"]:
            o.hide_render = zuG
        v = c.rotation_quaternion.inverted() @ (pos(e["root"]) - c.location)
        w = -v.z * math.tan(math.radians(15))
        drin = v.z < -0.5 and abs(v.y) < w + 3.2 and abs(v.x) < w * ASP + 3.2
        p["col"].hide_render = not (e["da"] and drin)
        for o, a in zip(p["sp"], e["s"]):
            b = list(a)
            b[7] = max(1e-4, a[7] * 0.115) if e["auf"] > 0.02 else 1e-4
            setze(o, b)
            o.hide_render = e["auf"] <= 0.02
        if e["auf"] > 0.03 and drin:
            p["zcol"].hide_render = False
            ort = Vector((RU[i]["ort"][0], -RU[i]["ort"][2], RU[i]["ort"][1]))
            for o, z2, k, ro, fest, j in p["zu"]:
                x2 = clip01((e["auf"] - 0.08 - j * 0.022) / 0.72)
                g_ = 1 - (1 - x2) ** 2.4
                na = e["nach"]
                if fest:
                    from mathutils import Euler as Eu

                    for ch in list(o.children):
                        me = ch.data
                        bpy.data.objects.remove(ch)
                        bpy.data.meshes.remove(me)
                    o.location = ort + z2
                    o.scale = (k,) * 3
                    o.rotation_euler = ro
                    if x2 > 0.02:
                        q = Eu(ro).to_matrix().inverted() @ ((Vector((0.1, 0.25, 0)) - z2) / k)
                        neu = spritzer(Z, (3, 1, 2)[j], (min(1.0, 0.02 + x2), min(0.55, na * 0.9), tuple(q)), 0.0145)
                        for ch in list(neu.children):
                            ch.parent = o
                            for u in list(ch.users_collection):
                                u.objects.unlink(ch)
                            p["zcol"].objects.link(ch)
                        bpy.data.objects.remove(neu)
                    continue
                o.location = ort + z2 * g_ * (1 + 0.05 * na)
                o.scale = (max(1e-4, k * S(0, 0.4, x2)),) * 3
                o.rotation_euler = ro + Vector((0.5, -0.2, 0.4)) * (1 - g_) * 3 + Vector((0.35, -0.08, 0.28)) * na * (1 if j % 2 else -1)
        elif "zcol" in p:
            p["zcol"].hide_render = True
    if FEIN:
        for o in set(BEW):
            o.animation_data_clear()
            o.pop("q", None)
        BEW.clear()
        for fr, x in ((0, d["v"]), (1, d), (2, d["w"])):
            bewegt(x, fr)
        s.frame_set(1)
    s.cycles.seed = f
    render(pf, W_, H_, spp * 2 if an else spp)
