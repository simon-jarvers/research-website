from stuecke import *
import sys, os

os.makedirs("seq", exist_ok=True)
n, k, K, F = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), 79
s = reset()
s.render.threads_mode = "FIXED"
s.render.threads = 1
s.render.film_transparent = True
s.render.use_persistent_data = True
s.render.image_settings.color_mode = "RGBA"
M = materials()
world((0.55, 0.55, 0.55), 0.45)
licht(1.3)
r, H, V = piece(n, M, True)
camera((0, -17, 2.6), (0, 0, 0.12), 112)
S = lambda a, b, x: float(sm(a, b, x))
for f in range(k, F, K):
    u = f / (F - 1)
    sp = S(0.28, 0.45, u)
    d = S(0.36, 1, u)
    r.rotation_euler = (0.42 - 0.2 * S(0.1, 0.5, u), 0, -1.5 * (1 - S(0, 0.42, u)) + 0.10)
    H.location = (-0.72 * d, 0.1 * sp, 0.16 * d)
    H.rotation_euler = (0, 0, 0.10 * d)
    V.location = (0.35 * math.sin(d * math.pi) + 1.36 * d, -0.32 * sp - 0.8 * math.sin(d * math.pi), -0.50 * d)
    V.rotation_euler = (-0.10 * d, 0.28 * d, 2.85 * d)
    render(f"seq/{f:03d}.png", 900, 700, 28)
