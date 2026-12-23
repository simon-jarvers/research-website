"""python feinbild.py <png dir> <out dir> [fps]: final frames. The film's grain goes, its creases stay sharp (guided filter); shadow of the hidden floor removed as in webpv.py"""

import os, sys, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter as U, gaussian_filter as G


def lenk(I, p, r, eps):  # guided filter: smooths p except where the guide I has an edge
    n = 2 * r + 1
    mi = U(I, n)
    v = U(I * I, n) - mi * mi
    mp = U(p, n)
    a = (U(I * p, n) - mi * mp) / (v + eps)
    b = mp - a * mi
    return U(a, n) * I + U(b, n)


def bild(f, luft=False, eps=0.0022):
    a = np.asarray(Image.open(f).convert("RGBA"), np.float32) / 255
    al = a[..., 3]
    k = max(a.shape[:2]) / 1600
    pm = np.dstack([a[..., :3] * al[..., None], al])
    teil = U(((al > 0.02) & (al < 0.98)).astype(np.float32), max(3, int(11 * k)))
    m = np.clip((teil - 0.45) / 0.35, 0, 1)[..., None]
    if m.max() > 0:
        r = max(2, round(4 * k))
        I = G(al, 0.9 * k)
        L = G(pm[..., :3].mean(2), 0.9 * k)
        w = np.dstack([lenk(L if c < 3 else I, pm[..., c], r, eps) for c in range(4)])
        pm = pm * (1 - m) + w * m
    al = np.clip(pm[..., 3], 0, 1)
    al = np.where(al > 0.004, al, 0)
    rgb = np.clip(pm[..., :3] / np.maximum(al, 0.004)[..., None], 0, 1)
    if luft:
        st = lambda x, u, v: (lambda t: t * t * (3 - 2 * t))(np.clip((x - u) / (v - u), 0, 1))
        ga = G(al, 2.5 * k)
        hell = np.max([G(rgb[..., c] * al, 2.5 * k) for c in range(3)], 0) / np.maximum(ga, 1e-3)
        al = al * np.maximum(st(hell, 0.10, 0.30), st(al, 0.40, 0.70))
    return Image.fromarray((np.dstack([rgb, al]) * 255 + 0.5).astype(np.uint8), "RGBA")
