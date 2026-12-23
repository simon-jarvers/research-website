"""Rendered PNG frames -> transparent WebP sheets of 3x2 frames. python packen.py <frames dir> <out dir> [lage/name ...]"""

import sys, os, glob, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter, gaussian_filter
from multiprocessing import Pool

src, out = sys.argv[1:3]


def bild(p):
    a = np.asarray(Image.open(p).convert("RGBA"), np.float32) / 255
    al = a[..., 3]
    k = a.shape[1] / 1280 if a.shape[1] > a.shape[0] else a.shape[0] / 1280
    pm = np.dstack([a[..., :3] * al[..., None], al])
    teil = uniform_filter(((al > 0.02) & (al < 0.98)).astype(np.float32), max(3, int(9 * k)))
    m = np.clip((teil - 0.45) / 0.35, 0, 1)[..., None]  # wide half-transparent zones are blur: there the alpha is grainy
    if m.max() > 0:
        sg = (1.3 if "tuete" in p else 2.4) * k
        w = np.dstack([gaussian_filter(pm[..., c], sg) for c in range(4)])
        pm = pm * (1 - m) + w * m
    al = pm[..., 3:]
    rgb = np.where(al > 0.004, pm[..., :3] / np.maximum(al, 0.004), 0)
    return Image.fromarray((np.clip(np.dstack([rgb, np.where(al > 0.004, al, 0)]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def bogen(j):
    d, i = j
    fs = sorted(glob.glob(f"{src}/{d}/*.png"))[i * 6 : i * 6 + 6]
    ims = [bild(f) for f in fs]
    w, h = ims[0].size
    S = Image.new("RGBA", (3 * w, 2 * h))
    for k, im in enumerate(ims):
        S.paste(im, (k % 3 * w, k // 3 * h))
    l, n = d.split("/")
    S.save(f"{out}/{l[0]}_{n}_{i}.webp", quality=78, alpha_quality=80, method=4)


if __name__ == "__main__":
    os.makedirs(out, exist_ok=True)
    ds = sys.argv[3:] or [os.path.relpath(p, src) for p in glob.glob(f"{src}/*/*")]
    J = [(d, i) for d in ds for i in range(-(-len(glob.glob(f"{src}/{d}/*.png")) // 6))]
    with Pool(4) as p:
        p.map(bogen, J, 1)
    print(len(J), "sheets", sum(os.path.getsize(f) for f in glob.glob(out + "/*.webp")) // 1024, "KB")
