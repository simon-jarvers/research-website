import bpy, bmesh, math, random, numpy as np
from mathutils import Vector, Matrix, noise as mn
from mathutils.bvhtree import BVHTree

R = np.random.default_rng(4)


# ---------- vectorised noise ----------
def _h(i, j, k, s):
    n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 2147483647 + s * 144269) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vn(p, s=0):
    p = np.asarray(p, float)
    i = np.floor(p)
    f = p - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    i = i.astype(int)
    o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                o = o + _h(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, s) * (f[..., 0] if a else 1 - f[..., 0]) * (
                    f[..., 1] if b else 1 - f[..., 1]
                ) * (f[..., 2] if c else 1 - f[..., 2])
    return o * 2 - 1


ROT = np.array([[0.36, 0.48, -0.8], [-0.8, 0.6, 0], [0.48, 0.64, 0.6]])


def fbm(p, o=4, s=0, g=0.5):
    a = 1
    t = 0
    p = np.asarray(p, float) @ ROT.T + s * 3.7
    for k in range(o):
        t = t + a * vn(p, s + k)
        p = p @ ROT.T * 2.03
        a *= g
    return t


def worley(p, s=0):  # distance to nearest jittered cell point
    p = np.asarray(p, float)
    i = np.floor(p).astype(int)
    best = np.full(p.shape[:-1], 9.0)
    ident = np.zeros(p.shape[:-1])
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                q = i + np.array([a, b, c])
                pt = q + np.stack([_h(q[..., 0], q[..., 1], q[..., 2], s + k) for k in range(3)], -1)
                d = np.linalg.norm(p - pt, axis=-1)
                m = d < best
                best = np.where(m, d, best)
                ident = np.where(m, _h(q[..., 0], q[..., 1], q[..., 2], s + 9), ident)
    return best, ident


sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


# ---------- scene ----------
def lin(h):
    c = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 10
    c.transparent_max_bounces = 40
    c.glossy_bounces = 6
    c.sample_clamp_indirect = 6
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    return s


def obj(name, v, f, mat=None, smooth=True, col=None):
    m = bpy.data.meshes.new(name)
    m.from_pydata(np.asarray(v).tolist() if len(v) and not isinstance(v, list) else v, [], f if isinstance(f, list) else f.tolist())
    if col is not None:
        a = m.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", (col if np.shape(col)[1] == 4 else np.c_[col, np.full(len(col), 0.5)]).astype(np.float32).ravel())
    if smooth:
        m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool))
    m.update()
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        m.materials.append(mat)
    return o


def mat(
    name,
    color=(0.8, 0.8, 0.8),
    rough=0.5,
    spec=0.5,
    sss=0,
    sssr=(1, 0.4, 0.2),
    sssc=0.1,
    coat=0,
    trans=0,
    ior=1.5,
    metal=0,
    vcol=False,
    bump=None,
    mottle=0,
    sheen=0,
    vol=None,
):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    l = m.node_tree.links
    b = n.get("Principled BSDF") or n.new("ShaderNodeBsdfPrincipled")
    I = b.inputs
    I["Base Color"].default_value = (*color, 1)
    I["Roughness"].default_value = rough
    I["Specular IOR Level"].default_value = spec
    I["Subsurface Weight"].default_value = sss
    I["Subsurface Radius"].default_value = sssr
    I["Subsurface Scale"].default_value = sssc
    I["Coat Weight"].default_value = coat
    I["Coat Roughness"].default_value = 0.15
    I["Transmission Weight"].default_value = trans
    I["IOR"].default_value = ior
    I["Metallic"].default_value = metal
    I["Sheen Weight"].default_value = sheen
    I["Sheen Roughness"].default_value = 0.35
    if vol:
        va = n.new("ShaderNodeVolumeAbsorption")
        va.inputs["Color"].default_value = (*vol[0], 1)
        va.inputs["Density"].default_value = vol[1]
        l.new(va.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs["Volume"])
    if vcol:
        a = n.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        l.new(a.outputs["Color"], I["Base Color"])
        l.new(a.outputs["Alpha"], I["Roughness"])
    tc = n.new("ShaderNodeTexCoord")
    if mottle:
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = 2.2
        t.inputs["Detail"].default_value = 6
        l.new(tc.outputs["Object"], t.inputs["Vector"])
        mr = n.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough - mottle
        mr.inputs["To Max"].default_value = rough + mottle
        l.new(t.outputs[0], mr.inputs["Value"])
        l.new(mr.outputs[0], I["Roughness"])
    if bump:
        prev = None
        for sc, st, det in bump:
            t = n.new("ShaderNodeTexNoise")
            t.inputs["Scale"].default_value = sc
            t.inputs["Detail"].default_value = det
            l.new(tc.outputs["Object"], t.inputs["Vector"])
            bp = n.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = 1
            bp.inputs["Distance"].default_value = st
            l.new(t.outputs[0], bp.inputs["Height"])
            if prev:
                l.new(prev.outputs[0], bp.inputs["Normal"])
            prev = bp
        l.new(prev.outputs[0], I["Normal"])
    return m


def film_mat():
    m = bpy.data.materials.new("film")
    m.use_nodes = True
    n = m.node_tree.nodes
    l = m.node_tree.links
    n.clear()
    o = n.new("ShaderNodeOutputMaterial")
    t = n.new("ShaderNodeBsdfTransparent")
    t.inputs[0].default_value = (0.985, 0.99, 0.99, 1)
    g = n.new("ShaderNodeBsdfGlossy")
    g.inputs["Roughness"].default_value = 0.035
    f = n.new("ShaderNodeLayerWeight")
    f.inputs["Blend"].default_value = 0.5
    pw = n.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 4.6
    l.new(f.outputs["Facing"], pw.inputs[0])
    k = n.new("ShaderNodeMath")
    k.operation = "MULTIPLY_ADD"
    k.inputs[1].default_value = 0.72
    k.inputs[2].default_value = 0.022
    k.use_clamp = True
    l.new(pw.outputs[0], k.inputs[0])
    x = n.new("ShaderNodeMixShader")
    l.new(k.outputs[0], x.inputs[0])
    l.new(t.outputs[0], x.inputs[1])
    l.new(g.outputs[0], x.inputs[2])
    l.new(x.outputs[0], o.inputs[0])
    return m


def area(loc, to, size, power, col=(1, 1, 1), sy=None):
    L = bpy.data.lights.new("a", "AREA")
    L.shape = "RECTANGLE"
    L.size = size
    L.size_y = sy or size
    L.energy = power
    L.color = col
    o = bpy.data.objects.new("a", L)
    o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def durchlicht(c, s=1.0):  # what clear things (coffee, pulp) show behind them: the page colour
    t = bpy.context.scene.world.node_tree
    n = t.nodes
    l = t.links
    b = n["Background"] if "Background" in n else next(x for x in n if x.type == "BACKGROUND")
    o = next(x for x in n if x.type == "OUTPUT_WORLD")
    e = n.new("ShaderNodeBackground")
    e.inputs[0].default_value = (*c, 1)
    e.inputs[1].default_value = s
    p = n.new("ShaderNodeLightPath")
    m = n.new("ShaderNodeMixShader")
    l.new(p.outputs["Is Transmission Ray"], m.inputs[0])
    l.new(b.outputs[0], m.inputs[1])
    l.new(e.outputs[0], m.inputs[2])
    l.new(m.outputs[0], o.inputs["Surface"])


def world(c, s):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    b = w.node_tree.nodes["Background"] if "Background" in w.node_tree.nodes else w.node_tree.nodes.new("ShaderNodeBackground")
    b.inputs[0].default_value = (*c, 1)
    b.inputs[1].default_value = s


def camera(loc, to, lens=85, fs=None, focus=None):
    c = bpy.data.cameras.new("c")
    c.lens = lens
    o = bpy.data.objects.new("c", c)
    o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s = bpy.context.scene
    s.collection.objects.link(o)
    s.camera = o
    if fs:
        c.dof.use_dof = True
        c.dof.aperture_fstop = fs
        c.dof.focus_distance = focus or (Vector(to) - Vector(loc)).length
    return o


def render(path, w, h, spp):
    s = bpy.context.scene
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.resolution_percentage = 100
    s.cycles.samples = spp
    s.render.filepath = path
    s.render.image_settings.file_format = "PNG"
    import time

    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDER", path, round(time.time() - t, 1), "s", flush=True)


def backdrop(col):
    m = mat("bg", col, 0.9, 0.1)
    v = []
    f = []
    prof = [(-30, 0)] + [(14 + 6 * math.sin(a), 6 - 6 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 16)] + [(20, 60)]
    for y, z in prof:
        v += [(-60, y, z), (60, y, z)]
    for i in range(len(prof) - 1):
        f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return obj("bg", v, f, m)


# ---------- pralines (z up) ----------
def ico(sub):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    v = np.array([x.co[:] for x in bm.verts])
    f = [[q.index for q in p.verts] for p in bm.faces]
    bm.free()
    return v, f


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def iso(fn, lo, hi, step, mt=None, name="iso", col=None, smooth=0):
    from skimage.measure import marching_cubes

    ax = [np.arange(l, h + step, step) for l, h in zip(lo, hi)]
    g = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    d = fn(g).astype(np.float32)
    d[[0, -1]] = 1
    d[:, [0, -1]] = 1
    d[:, :, [0, -1]] = 1
    v, f, _, _ = marching_cubes(d, 0, spacing=(step,) * 3)
    v = v + np.array([x[0] for x in ax])
    o = obj(name, v, f, mt, True, None if col is None else col(v))
    if smooth:
        m = o.modifiers.new("s", "SMOOTH")
        m.factor = 0.5
        m.iterations = smooth
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
    return o


smax = lambda a, b, k: -smin(-a, -b, k)
# lobes of the poured foot: angle (0 = right, -1.57 = front), reach, width; negative = notch
LAPPEN = {
    1: [(-0.45, 0.20, 0.16), (-1.9, 0.07, 0.5), (2.4, 0.12, 0.4)],
    2: [(-0.30, 0.27, 0.13), (-2.45, 0.20, 0.30), (1.5, 0.14, 0.5)],
    3: [(-1.25, 0.09, 0.6), (-2.9, 0.22, 0.2), (0.4, 0.10, 0.35)],
    4: [(-1.7, 0.10, 0.7), (0.3, 0.13, 0.5), (2.6, 0.10, 0.5)],
    5: [(-0.62, 0.30, 0.27), (-1.62, 0.20, 0.10), (-1.22, -0.17, 0.11), (-2.9, 0.17, 0.3)],
}
RA = (1.02, 0.80, 0.34)


def raute(p):  # sheared about 32 degrees, then warped the way a knife and a dipping fork leave it
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    q = np.stack([x, y, z * 0.6], -1)
    u = x + 0.63 * y
    return (
        u * (1 + 0.05 * y) + 0.050 * vn(q * 1.1 + 3) + 0.022 * vn(q * 2.7 + 8) + 0.05 * z,
        y * (1 - 0.045 * x) + 0.045 * vn(q * 1.2 + 15) + 0.020 * vn(q * 3 + 21) - 0.03 * z,
        z + 0.030 * vn(q * 1.0 + 30) + 0.025 * x * np.clip(z + 0.34, 0, 1) + 0.035 * (u * u + y * y) * np.clip(z + 0.34, 0, 1),
    )


def koerper(kind, seed):
    """signed distance of the whole piece: body plus a thin, poured chocolate foot"""

    def ring(p):
        x = p[:, :, :1, 0]
        y = p[:, :, :1, 1]
        th = np.arctan2(y, x)
        return x, y, th, np.stack([np.cos(th), np.sin(th), th * 0], -1)

    def kugel(p):
        x, y, th, c = ring(p)
        z = p[..., 2]
        rho = np.hypot(x, y)
        R = 0.49 + 0.020 * vn(c * 1.7 + seed) + 0.012 * vn(c * 6 + seed)
        for a, l, w in LAPPEN.get(seed, LAPPEN[1]):
            d = np.abs((th - a + np.pi) % (2 * np.pi) - np.pi)
            R = R + 0.30 * l * np.exp(-((d / w) ** 2))  # the pieces float: only a hint of the poured foot
        h = (
            0.026
            + 0.010 * vn(c * 2.5 + seed + 4)
            + 0.30 * np.exp(-np.maximum(rho - 0.36, 0) / 0.085)
            + 0.018 * np.exp(-(((R - 0.055 - rho) / 0.045) ** 2))
        )
        sk = smax((z + 1 - h) * 0.8, (rho - R) * 0.85, 0.030)
        q = np.sqrt(x * x + y * y + z * z)
        return np.maximum(smin(q - 1 - 0.007 * vn(p * 1.6 + seed), sk, 0.07), -1 - z)

    def eckig(p):
        x, y, th, c = ring(p)
        z = p[..., 2]
        box = (
            lambda q, h, r: np.sqrt(sum(np.maximum(np.abs(a) - b + r, 0) ** 2 for a, b in zip(q, h)))
            + np.minimum(np.maximum.reduce([np.broadcast_to(np.abs(a) - b + r, z.shape) for a, b in zip(q, h)]), 0)
            - r
        )
        if kind == "raute":
            zb = -0.34
            X, Y, Z = raute(p)
            b = box((X, Y, Z), RA, 0.10)
            d2 = np.maximum(np.abs(X[:, :, :1]) - RA[0], np.abs(Y[:, :, :1]) - RA[1])
        else:
            zb = -0.55
            k = 1 + 0.12 * (z + 0.5)
            q = p * np.array([1, 1, 0.6])
            b = box(
                (
                    x * k * (1 + 0.05 * y) + 0.045 * vn(q * 1.1 + 4) + 0.018 * vn(q * 2.8 + 9) + 0.05 * z,
                    y * k * (1 - 0.05 * x) + 0.045 * vn(q * 1.2 + 14) + 0.018 * vn(q * 3 + 22),
                    z
                    - 0.05 * np.cos(x * 1.5) * np.cos(y * 1.5)
                    + (0.035 * vn(q * 1.2 + 31) + 0.030 * x - 0.02 * y) * np.clip(z + 0.55, 0, 1),
                ),
                (0.93, 0.88, 0.53),
                0.17,
            )
            d2 = np.maximum(np.abs(x) - 0.95, np.abs(y) - 0.92)
        R = -0.032 + 0.014 * vn(c * 2.2 + seed) + 0.018 * np.maximum(vn(c * 4 + seed + 2), 0)
        h = 0.022 + 0.17 * np.exp(-np.maximum(d2 + 0.05, 0) / 0.045)
        sk = smax((z - zb - h) * 0.8, (d2 - R) * 0.85, 0.025)
        return np.maximum(smin(b - 0.010 * vn(p * 2 + seed), sk, 0.05), zb - z)

    return kugel if kind == "kugel" else eckig


BOX = {
    "kugel": ((-1.32, -1.32, -1.05), (1.32, 1.32, 1.08)),
    "raute": ((-1.85, -1.12, -0.40), (1.85, 1.12, 0.46)),
    "quader": ((-1.2, -1.2, -0.61), (1.2, 1.2, 0.68)),
}


def body(kind, seed):
    o = iso(koerper(kind, seed), *BOX[kind], 0.0155, smooth=2)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def bruch(kind, seed, fill, s, mc, mb, mf, ab=0.0):
    """one broken half. s=-1 keeps y>0 and shows its inside towards -y. Shell and filling are separate volumes"""
    B = koerper(kind, seed)
    lo, hi = map(list, BOX[kind])
    hi[1] = hi[1] if s < 0 else 0.34 + ab
    lo[1] = -0.34 + ab if s < 0 else lo[1]
    lo[2] -= 0.34
    rund = kind == "kugel"
    q2 = lambda p: np.stack([p[..., 0], p[..., 2], p[..., 0] * 0], -1)
    F = lambda q: ab + 0.045 * vn(q * 1.4 + seed) + 0.040 * fbm(q * 2.6, 4, seed + 1, 0.55) + 0.010 * fbm(q * 13, 2, seed + 2)
    Fs = lambda q: ab + 0.045 * vn(q * 1.4 + seed) + 0.022 * fbm(q * 2.2, 2, seed + 1)

    def C(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        if rund:
            n = np.sqrt(x * x + y * y + z * z)
            return smax(n - (1 - 0.145 * (1 + 0.30 * vn(p * 1.9 + seed + 7))), -0.80 + 0.03 * vn(p * 2 + seed) - z, 0.10)
        return np.maximum(
            B0(p) + 0.115 * (1 + 0.25 * vn(p * 2.2 + seed + 7)), B(p) + 0.085 + 0.02 * vn(p * 2.2 + seed + 7)
        )  # the shell is warped: never let the filling reach its outside

    kk = dict(raute=(RA, 0.10), quader=((0.93, 0.90, 0.55), 0.20)).get(kind)

    def B0(p):
        h, r = kk
        a = np.abs(np.stack(raute(p), -1) if kind == "raute" else p) - np.array(h) + r
        return np.linalg.norm(np.maximum(a, 0), axis=-1) + np.minimum(a.max(-1), 0) - r

    def shell(p):
        q = q2(p[:, :1, :])
        chip = np.clip(fbm(q * 4, 3, seed + 8) - 0.45, 0, 1) * 0.12
        return np.maximum(np.maximum(B(p), -C(p)), s * p[..., 1] - s * F(q) + chip)

    def sag(q):
        return fill.get("fluss", 0) * (-0.045 + 0.15 * np.exp(-(((q[..., 1] + 0.50) / 0.26) ** 2)) * np.exp(-((q[..., 0] / 0.62) ** 2)))

    def fuell(p):
        q = q2(p[:, :1, :])
        hf = fill["fn"](q, seed + (s > 0) * 20)[0]
        d = np.maximum(C(p) - 0.004, s * p[..., 1] - (s * Fs(q) + hf + sag(q)))
        if fill.get("fluss"):  # the soft centre creeps over the broken lip and hangs down
            P = p * np.array([1, s, 1])
            r = np.random.default_rng(seed * 5 + s + 2)
            for x0, L, w in ((r.uniform(-0.22, 0.12), 0.40, 1.0), (r.uniform(0.22, 0.40) * (1 if r.random() < 0.5 else -1), 0.06, 0.8)):
                N = 17
                for i in range(N):  # wide where it leaves the shell, thin on the way, a heavy drop at the end
                    u = i / (N - 1)
                    c = np.array(
                        [x0 + 0.04 * math.sin(u * 2.4), -0.03 + 0.115 * min(1, u * 2.6) ** 0.8, -0.60 - (0.17 + L * fill["fluss"]) * u]
                    )
                    rx = w * (0.27 * (1 - u) ** 2.4 + 0.050 + 0.030 * math.exp(-(((u - 0.93) / 0.13) ** 2)))
                    ry = w * (0.075 * (1 - u) + 0.042 + 0.026 * math.exp(-(((u - 0.93) / 0.13) ** 2)))
                    e = (P - c) / np.array([rx, ry, rx])
                    d = smin(d, (np.linalg.norm(e, axis=-1) - 1) * ry, 0.07)
        return d

    st = 0.0135
    o = iso(shell, lo, hi, st, mc, "schale", smooth=1)
    o.data.materials.append(mb)
    me = o.data
    n = len(me.vertices)
    v = np.empty(n * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    q = q2(v)
    f = (s * v[:, 1] > s * F(q) - 0.155) & (
        B(v.reshape(-1, 1, 1, 3)).ravel() < -0.012 if rund else B(v.reshape(-1, 1, 1, 3)).ravel() < -0.012
    )
    pf = np.empty(len(me.polygons) * 3, int)
    me.polygons.foreach_get("vertices", pf)
    me.polygons.foreach_set("material_index", f[pf].reshape(-1, 3).any(1).astype(int))
    g = fbm(v * 9, 3, seed + 5)[:, None]
    col = np.c_[np.array([0.046, 0.0160, 0.0072]) * (1 + 0.35 * g), np.full(n, 0.55)].astype(np.float32)
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", col.ravel())

    def fc(v):
        c = np.clip(fill["fn"](q2(v), seed + (s > 0) * 20)[1], 0, 1)
        return np.c_[c, np.full(len(v), fill["rough"])]

    return o, iso(fuell, lo, hi, st, mf, "fuellung", col=fc, smooth=2 if fill["mat"] == "nass" else 1)


def brocken(seed, el=(1, 0.75, 0.6), n=11, k=0.05, pit=0.05, grain=0.03, off=(0.55, 0.85), kerb=2, pw=6.0, step=0.022):
    """broken chunk: random fracture planes, softened, with pores"""
    r = np.random.default_rng(seed)
    D = r.normal(size=(n, 3))
    D /= np.linalg.norm(D, axis=1)[:, None]
    O = r.uniform(*off, n)
    K = [(lambda d: d / np.linalg.norm(d))(r.normal(size=3)) * r.uniform(0.85, 1.0) for _ in range(kerb)]

    def f(p):
        d = np.linalg.norm(p, axis=-1) - 1.0
        for a, b in zip(D, O):
            d = smax(d, p @ a - b, k)
        for c in K:
            d = smax(d, 0.36 - np.linalg.norm(p - c, axis=-1), k)
        w, i = worley(p * pw, seed)
        return d + grain * fbm(p * 4.5, 4, seed, 0.6) + pit * np.clip(1 - w / (0.25 + 0.25 * i), 0, 1) * (i > 0.35)

    o = iso(f, (-1.1,) * 3, (1.1,) * 3, step, smooth=2)
    v = np.array([x.co[:] for x in o.data.vertices]) * np.array(el)
    t = [p.vertices[:] for p in o.data.polygons]
    bpy.data.objects.remove(o)
    return v, t


def link(me, mt, par, name="o"):
    if mt and not me.materials:
        me.materials.append(mt)
    o = bpy.data.objects.new(name, me)
    o.parent = par
    bpy.context.scene.collection.objects.link(o)
    return o


def empty(n="e"):
    o = bpy.data.objects.new(n, None)
    bpy.context.scene.collection.objects.link(o)
    return o


def lump(seed, sub=5, amp=0.35, cell=0):
    v, f = ico(sub)
    d = 1 + amp * fbm(v * 1.5 + seed, 2, seed) + amp * 0.55 * fbm(v * 5 + seed, 4, seed + 1, 0.6)
    if cell:
        w, _ = worley(v * cell + seed, seed)
        d += 0.16 * (1 - w) - 0.08
    return v * d[:, None], f


def licht(p=1.0):  # broad daylight from the top right, one soft spot from the middle left
    area((9, -5, 12), (0, 0, 0), 11, 1500 * p, (0.97, 0.985, 1))
    area((-10, -8, 2.2), (0, 0, 0), 2.6, 1150 * p, (1, 0.965, 0.91), 3.4)


def scatter(par, pts, meshes, size, sink=0.3, surf=None, flach=False):
    for n, s in pts:
        o = bpy.data.objects.new("g", random.choice(meshes))
        d = Vector(n).normalized()
        h = surf.ray_cast(d * 4, -d)
        base = h[0] if h[0] else d
        o.location = base + d * s * sink
        o.rotation_euler = [random.random() * 6.3 for _ in range(3)]
        o.scale = [s * random.uniform(0.75, 1.2) for _ in range(3)]
        if flach:
            o.rotation_euler = (
                d.to_track_quat("Z", "Y").to_matrix()
                @ Matrix.Rotation(random.random() * 6.3, 3, "Z")
                @ Matrix.Rotation(1.57 + random.uniform(-0.3, 0.3), 3, "X")
            ).to_euler()
        o.parent = par
        bpy.context.scene.collection.objects.link(o)


def me_of(o):
    m = o.data
    bpy.data.objects.remove(o)
    return m
