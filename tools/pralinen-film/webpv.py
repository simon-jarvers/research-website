"""python webpv.py <png dir> <out dir>: cleaned transparent WebP frames (grainy half-transparent film gets smoothed)"""

import sys, os, glob, importlib.util

sp = importlib.util.spec_from_file_location("packen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "seite/packen.py"))
A = sys.argv[:]
sys.argv = ["", A[1], A[2]]
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
from multiprocessing import Pool
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter

LUFT = range(13, 157)  # frames in which the bag's floor is out of sight: its soft shadow would only be a smudge


def bild(f):
    im = m.bild(f)
    n = os.path.basename(f)[:-4]
    if n.isdigit() and int(n) in LUFT:
        a = np.asarray(im, np.float32) / 255
        al = a[..., 3]
        st = lambda x, u, v: (lambda t: t * t * (3 - 2 * t))(np.clip((x - u) / (v - u), 0, 1))
        ga = gaussian_filter(al, 2.5)
        hell = np.max([gaussian_filter(a[..., c] * al, 2.5) for c in range(3)], 0) / np.maximum(ga, 1e-3)  # a shadow is black, film is not
        a = np.dstack([a[..., :3], al * np.maximum(st(hell, 0.10, 0.30), st(al, 0.40, 0.70))])
        im = Image.fromarray((a * 255 + 0.5).astype(np.uint8), "RGBA")
    return im


FS = sorted(glob.glob(A[1] + "/*.png"))


def eins(n):  # sheet n: 3 x 3 frames
    S = None
    for q, f in enumerate(FS[n * 9 : n * 9 + 9]):
        b = bild(f)
        S = S or Image.new("RGBA", (b.width * 3, b.height * 3))
        S.paste(b, (q % 3 * b.width, q // 3 * b.height))
    z = f"{A[2]}/s{n:02d}.webp"
    S.save(z, quality=80, alpha_quality=85, method=4)
    return os.path.getsize(z)


if __name__ == "__main__":
    os.makedirs(A[2], exist_ok=True)
    with Pool(4) as p:
        g = p.map(eins, range(-(-len(FS) // 9)), 1)
    print(len(FS), "frames", len(g), "sheets", sum(g) // 1024, "KB")
