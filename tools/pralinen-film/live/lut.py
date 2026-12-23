"""Blender's own picture look as a 33^3 table: input log2 from -11 to +7 per channel, output as shown on screen. Writes live/roh/lut.bin (RGBA8, r fastest)."""

import bpy, numpy as np

s = bpy.context.scene
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0
N = 33
a = 2.0 ** np.linspace(-11, 7, N)
a[0] = 0
B, G, R = np.meshgrid(a, a, a, indexing="ij")
p = np.stack([R, G, B, R * 0 + 1], -1).reshape(N, N * N, 4).astype(np.float32)
im = bpy.data.images.new("l", N * N, N, float_buffer=True)
im.colorspace_settings.name = "Linear Rec.709"
im.pixels.foreach_set(p.ravel())
im.update()
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_depth = "16"
im.save_render("live/roh/lut.png", scene=s)
q = bpy.data.images.load("//live/roh/lut.png" if 0 else __import__("os").path.abspath("live/roh/lut.png"))
q.colorspace_settings.name = "Non-Color"
o = np.empty(N * N * N * 4, np.float32)
q.pixels.foreach_get(o)
o = o.reshape(-1, 4)
(np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8).tofile("live/roh/lut.bin")
k = lambda r, g, b: o[r + g * N + b * N * N, :3].round(3)
print(k(16, 16, 16), k(20, 20, 20), k(20, 10, 5), k(32, 32, 32), k(0, 0, 0))
