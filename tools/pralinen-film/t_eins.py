from stuecke import *
import sys

n = sys.argv[1]
s = reset()
s.render.threads_mode = "FIXED"
s.render.threads = 1
M = materials()
backdrop(lin("#f1dcc6"))
world((0.55, 0.55, 0.55), 0.35)
s.render.resolution_percentage = 100
area((-9, -6, 8), (0, 0, 0.8), 8, 2600, (1, 0.975, 0.94), 8)
area((9, -5, 7), (0, 0, 0.5), 5, 500, (0.9, 0.95, 1))
area((0, -14, 6), (0, 0, 0.8), 8, 500)
z = {"mandel": 0.40, "pistazie": 0.6}.get(n, 0.985)
if sys.argv[2] == "ganz":
    a, _, _ = piece(n, M)
    a.location = (0, 0, z)
    a.rotation_euler = (0.05, 0, 0.35 if n in ("mandel", "pistazie") else 0.2)
else:
    r, H, V = piece(n, M, True)
    r.location = (0, 0, z)
    H.rotation_euler = (-0.06, 0, 0.10)
    for o in list(V.children):
        bpy.data.objects.remove(o)
camera((0, -17, 9 if sys.argv[2] == "ganz" else 5), (0, 0, 0.85 if z > 0.9 else 0.5), 175, 8, 17.6)
render(f"e_{n}_{sys.argv[2]}.png", 400, 400, 40)
