"""Scroll film, the bag: python film_tuete.py <quer|hoch> <width> <samples> <k> <K>. Clip springs off, the film opens, the pralines leave past the lens. Played backwards it is the ending."""

from tuete import *
import sys, os

lage, W_, spp, k_, K_ = sys.argv[1], *map(int, sys.argv[2:6])
N = 42
HOCH = lage == "hoch"
H_ = W_ * 16 // 9 if HOCH else W_ * 9 // 16
out = f"f/{lage}/tuete"
os.makedirs(out, exist_ok=True)
s = reset()
s.render.threads_mode = "FIXED"
s.render.threads = 1
s.render.film_transparent = True
s.render.image_settings.color_mode = "RGBA"
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.45
M = materials()
g = backdrop(lin("#a9cdf2"))
g.is_shadow_catcher = True
g.visible_glossy = False
g.visible_diffuse = False
world((0.62, 0.60, 0.58), 0.33)
X = pack()
trees = []
rot = [(0.85, 0.3, 0.3), (0.8, -0.2, 0.1), (0.5, 0.3, 0), (0.8, 0.35, -0.1), (0.95, -0.1, 0.1), (0, 0, 0.35)]
P = []
for i, n in enumerate(NAMES):
    p, H, _ = piece(n, M)
    p.location = X[i]
    p.rotation_euler = rot[i]
    bpy.context.view_layer.update()
    me = H.children[0]
    trees.append(
        (BVHTree.FromPolygons([me.matrix_world @ v.co for v in me.data.vertices], [q.vertices[:] for q in me.data.polygons]), Vector(X[i]))
    )
    P.append(p)
zu = bag(trees)
offen = bag(trees, auf=1.0)
A = np.array([v.co[:] for v in zu.data.vertices])
B = np.array([v.co[:] for v in offen.data.vertices])
bpy.data.objects.remove(offen)
clip01 = lambda x: min(1, max(0, x))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clip01((x - a) / (b - a)))
# the opening runs from the neck outwards: three blend shapes with a little overshoot
zu.shape_key_add(name="zu")
h = A[:, 2]
keys = []
for m, (lo, hi) in enumerate([(4.4, 7.0), (7.0, 99.0), (-1, 4.4)]):
    w = [sm(3.4, 4.6, h) * sm(7.6, 6.4, h), sm(6.4, 7.6, h), sm(4.6, 3.4, h)][m]
    k = zu.shape_key_add(name=f"a{m}")
    k.slider_max = 1.3
    C = A + (B - A) * w[:, None]
    k.data.foreach_set("co", C.ravel())
    keys.append(k)
ST = [k / 10 for k in range(1, 12)]
band, bt = clip(ST)
q0 = band.rotation_euler.copy()
l0 = band.location.copy()
fenster(p=1.7)
area((9, -6, 13), (0, 0, 3), 11, 1700, (0.95, 0.98, 1))
s.view_settings.exposure = 0.35
c = camera((1.2, -26, 10.5), (0.1, 0, 4.9), 66 if HOCH else 39, 2.6, 27)
c.data.shift_x = 0 if HOCH else -0.17
c.data.shift_y = 0.06 if HOCH else 0.02
c0 = c.location.copy()
folge = [4, 2, 3, 1, 0, 5]
ziel = [(-3.0, -27, 13.2), (4.2, -27, 12.0), (1.4, -28, 14.0), (-1.6, -28, 9.4), (4.8, -27, 8.6), (-0.2, -29, 11.6)]


def pose(u):
    # clip: tips unfold, shoulders follow, it turns on the neck until the mouth looks away from the lens, slips off, tumbles past
    a = S(0.06, 0.27, u) * 1.0 + 0.09 * math.exp(-(((u - 0.28) / 0.018) ** 2))
    for o in bt:
        for q, x in enumerate(ST):
            o.data.shape_keys.key_blocks[q + 1].value = max(0, 1 - abs(a - x) * 10)
    dreh = S(0.19, 0.28, u) * 0.55
    ab = max(0, u - 0.25)
    t = ab / 0.22
    r0 = q0.z - dreh
    weg = Vector((-math.sin(r0), math.cos(r0), 0))
    band.location = (
        l0 + weg * (1.5 * min(t, 0.25) + 0) + Vector((3.6 * max(0, t - 0.12), -27 * max(0, t - 0.12) ** 1.25, 7.6 * t - 2.3 * t * t))
    )
    band.rotation_euler = (q0.x + 7.5 * max(0, t - 0.10), q0.y + 2.2 * max(0, t - 0.10), r0 + 1.2 * t)
    fed = lambda a, d: (lambda t: 1 - math.exp(-5.2 * t) * math.cos(7.0 * t))(max(0, (u - a) / d)) if u > a else 0.0
    keys[0].value = 0.07 * S(0.08, 0.25, u) + 0.93 * fed(0.28, 0.30)
    keys[1].value = 0.05 * S(0.09, 0.26, u) + 0.95 * fed(0.295, 0.32)
    keys[2].value = fed(0.305, 0.36)
    zu.location = (0, 0, -15 * S(0.80, 1.0, u) ** 1.5)
    for m, i in enumerate(folge):
        t = clip01((u - 0.425 - 0.053 * m) / 0.29)
        a = Vector(X[i])
        b = Vector((a.x * 0.45, a.y * 0.3, 9.2))
        d = Vector((ziel[m][0] * 0.45, -9, 14.2))
        e = Vector(ziel[m])
        v = 1 - t
        t2 = t**1.12
        v = 1 - t2
        P[i].location = a * v**3 + b * 3 * v * v * t2 + d * 3 * v * t2 * t2 + e * t2**3
        ro = rot[i]
        P[i].rotation_euler = (ro[0] + 5.5 * t2, ro[1] + 2.5 * t2 * (1 if m % 2 else -1), ro[2] + 3 * t2)
        P[i].hide_render = t >= 0.995
    nah = S(0.0, 0.17, u) * (1 - S(0.27, 0.50, u))
    c.location = c0.lerp(Vector((-0.2, -13.5, 7.6)), nah) + Vector((0.5 * u, 1.4 * S(0.3, 0.6, u), 0.5 * u))
    ziel_ = Vector((0.1, 0, 4.9)).lerp(Vector((0, 0, NK + (-0.5 if HOCH else 0.1))), nah)
    c.rotation_euler = (ziel_ - c.location).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.focus_distance = (ziel_ - c.location).length


for f in range(-1, N + 1):
    pose(f / (N - 1))
    c.data.dof.keyframe_insert("focus_distance", frame=f)
    for o in [band, zu, c] + P:
        for p in ("location", "rotation_euler", "scale"):
            o.keyframe_insert(p, frame=f)
    for p in P:
        p.keyframe_insert("hide_render", frame=f)
    for o in bt:
        for k in o.data.shape_keys.key_blocks[1:]:
            k.keyframe_insert("value", frame=f)
    for k in keys:
        k.keyframe_insert("value", frame=f)
for p in P:  # children follow the root's visibility
    for ch in p.children_recursive:
        if ch.type == "MESH":
            d = ch.driver_add("hide_render").driver
            d.type = "SCRIPTED"
            vv = d.variables.new()
            vv.name = "a"
            vv.targets[0].id = p
            vv.targets[0].data_path = "hide_render"
            d.expression = "a"
for f in ([int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else range(k_, N, K_)):
    p = f"{out}/{f:03d}.png"
    if os.path.exists(p) and len(sys.argv) <= 6:
        continue
    s.frame_set(f)
    s.cycles.seed = f
    render(p, W_, H_, spp)
