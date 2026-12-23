from szenen import *
import sys

n, W_, spp, th = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
s = reset()
s.render.threads_mode = "FIXED"
s.render.threads = th
s.render.film_transparent = True
s.render.image_settings.color_mode = "RGBA"
M = materials()
Z = zmats()
world((0.55, 0.55, 0.55), 0.42)
durchlicht(lin(FARBE[n]))
licht(1.3)
if len(sys.argv) > 5:  # whole piece on the table with its shadow
    g = backdrop((0.8, 0.8, 0.8))
    g.is_shadow_catcher = True
    z = {"mandel": 0.34, "pistazie": 0.55}.get(n, 1.0)
    a, _, _ = piece(n, M)
    a.location = (0, 0, z)
    a.rotation_euler = (0, 0, 0.35 if z < 0.9 else 0.2)
    camera((0, -17, 7.5), (0, 0, 0.98 if z > 0.9 else 0.5), 165, 9, 18)
    render(f"g_{n}.png", W_, W_, spp)
    sys.exit()
r, H, V = piece(n, M, True)
r.rotation_euler = (0.2, 0, 0.06)
H.location = (-1.0, 0.05, 0.22)
H.rotation_euler = (0, -0.04, 0.08)
V.location = (1.18, -0.35, -0.30)
V.rotation_euler = (-0.06, 0.12, 2.92)
if n in ("mandel", "pistazie"):
    H.location = (-1.02, 0.05, 0.42)
    V.location = (0.98, -0.35, -0.52)
A = zutaten(n, Z, M)
for o, x, z, y, k, ro in A:
    o.location = (x, y, z)
    o.scale = (k,) * 3
    o.rotation_euler = ro
camera((0, -17, 0.9), (0.03, 0, 0), 79, 2.6, 16.9)
render(f"s_{n}.png", W_, W_ * 2 // 3, spp)
