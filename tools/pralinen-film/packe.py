"""python packe.py <png dir> <out dir> <name> [quality]: cleaned WebP frames in a few animated WebP files, coarse ones first, plus <name>.json with [pack, start, length] per frame"""

import sys, os, json, glob, struct
import feinbild as F
from multiprocessing import Pool

d, out, name = sys.argv[1:4]
Q = int(sys.argv[4]) if len(sys.argv) > 4 else 74
N = 427


def eins(n):  # finished WebPs are kept in <png dir>_w, so this can be stopped and started again
    f = f"{d}/{n:03d}.png"
    z = f"{d}_w/{n:03d}.webp"
    if not os.path.exists(f):
        return n, b""
    if not os.path.exists(z):
        F.bild(f, 34 <= n <= 391).save(z + ".x", "WEBP", quality=Q, alpha_quality=80, method=4)
        os.rename(z + ".x", z)
    return n, open(z, "rb").read()


def bilddaten(b):  # the picture chunks of a still WebP (alpha and colour), and its size
    i = 12
    o = b""
    w = h = 0
    while i < len(b):
        k, l = b[i : i + 4], struct.unpack("<I", b[i + 4 : i + 8])[0]
        e = i + 8 + l + (l & 1)
        if k == b"VP8X":
            w = 1 + int.from_bytes(b[i + 12 : i + 15], "little")
            h = 1 + int.from_bytes(b[i + 15 : i + 18], "little")
        elif k in (b"ALPH", b"VP8 ", b"VP8L"):
            o += b[i:e]
        i = e
    assert w and o
    return o, w, h


def stueck(k, x):
    return k + struct.pack("<I", len(x)) + x + (b"\0" if len(x) & 1 else b"")


u3 = lambda x: x.to_bytes(3, "little")
if __name__ == "__main__":
    os.makedirs(d + "_w", exist_ok=True)
    with Pool(3) as p:
        B = dict(p.imap_unordered(eins, range(N), 4))
    R = [n for r in ([0], [4], [2, 6], [1, 3, 5, 7]) for n in range(N) if n % 8 in r]
    idx = [None] * N
    P = []
    W = H = 0
    kopf = lambda: b"WEBP" + stueck(b"VP8X", bytes([18, 0, 0, 0]) + u3(W - 1) + u3(H - 1)) + stueck(b"ANIM", bytes(6))
    buf = b""
    for f in glob.glob(f"{out}/{name}*.webp"):
        os.remove(f)
    for i, n in enumerate(R):
        if B[n]:
            o, W, H = bilddaten(B[n])
            buf = buf or kopf()
            idx[n] = [len(P), 8 + len(buf) + 24, len(o)]
            buf += stueck(b"ANMF", bytes(6) + u3(W - 1) + u3(H - 1) + u3(40) + b"\2" + o)
        if len(buf) > 900_000 or i == N - 1:
            open(f"{out}/{name}{len(P):02d}.webp", "wb").write(b"RIFF" + struct.pack("<I", len(buf)) + buf)
            P.append(len(buf))
            buf = b""
    json.dump({"packs": len(P), "gr": [W, H], "f": idx}, open(f"{out}/{name}.json", "w"), separators=(",", ":"))
    print(name, sum(1 for x in idx if x), "frames", len(P), "packs", sum(P) >> 10, "KB")
