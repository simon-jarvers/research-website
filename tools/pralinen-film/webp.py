from PIL import Image
import glob, os

t = 0
for f in sorted(glob.glob("seq/*.png")):
    o = "../test/f/" + os.path.basename(f)[:-3] + "webp"
    Image.open(f).save(o, quality=80, alpha_quality=80, method=6)
    t += os.path.getsize(o)
print("KB total", t // 1024)
