"""Procedural materials. Each modulation texture is black/white with alpha = deviation, so it can be laid over any colour."""
import numpy as np, os, cv2
from scipy.ndimage import gaussian_filter, map_coordinates
from engine import CACHE
os.makedirs(CACHE, exist_ok=True)
R = np.random.RandomState(1956); N = 2048
def g(sig, n=N, seed=None):
    r = R if seed is None else np.random.RandomState(seed)
    a = gaussian_filter(r.randn(n, n).astype(np.float32), sig, mode="wrap"); return a / a.std()
def modtex(d, gain=1.0):
    d = np.clip(d * gain, -1, 1); o = np.zeros(d.shape + (4,), np.uint8)
    o[..., :3] = ((d > 0) * 255)[..., None]; o[..., 3] = np.abs(d) * 255; return o
def premul(o):
    o = o.astype(np.float32); o[..., :3] *= o[..., 3:] / 255; return o.astype(np.uint8)
def save(n, o): np.save(os.path.join(CACHE, n + ".npy"), o); print(n, o.shape)
def warp(a, amp, sig):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); return map_coordinates(a, [y + g(sig) * amp, x + g(sig) * amp], order=1, mode="wrap")

# brush: directional tempera strokes, layered at slightly different angles
def brush():
    b = warp(g((1.2, 34)), 9, 60) * .5 + warp(g((2.6, 60)), 16, 90) * .5 + g((.7, 14)) * .28 + g(70) * .35 + g(.6) * .12
    dry = np.clip(warp(g((.9, 46)), 8, 50) - 1.15, 0, 1.6) * .8
    return b * .20 + dry * .42
def tempera():
    pts = R.rand(1500, 2) * N; from scipy.spatial import cKDTree
    al = np.vstack([pts + [i * N, j * N] for i in (-1, 0, 1) for j in (-1, 0, 1)]); t = cKDTree(al)
    y, x = np.mgrid[0:N, 0:N]; q = np.stack([y + g(9) * 7, x + g(9) * 7], -1).reshape(-1, 2)
    d, _ = t.query(q, k=2, workers=-1); e = (d[:, 1] - d[:, 0]).reshape(N, N)
    crack = np.clip(1 - e / 1.5, 0, 1) * np.clip(g(60) * .6 + .45, 0, 1)
    return brush() * .75 + g(30) * .10 + g(1.1) * .05 - crack * .42
def grain(): return g(.8) * .16 + g(2.2) * .10 + g(16) * .08
def crayon():
    a = g(1.0) * .7 + g(2.4) * .6 + g((1, 7)) * .3; return np.where(a > .55, np.clip((a - .55) * .9, 0, .75), np.where(a < -1.0, np.clip((a + 1.0) * .5, -.4, 0), 0))
def mud():
    a = warp(g((5, 40)), 20, 50) * .16 + g(24) * .16 + g(3) * .07 + g(1) * .08
    sp = np.clip(g(2.1) - 2.4, 0, 1) * .9 - np.clip(-g(2.8) - 2.4, 0, 1) * 1.0; a = a + sp; return np.where(a > 0, a * .42, a)
def wood():
    a = warp(g((1.1, 120)), 10, 90) * .24 + warp(g((3.5, 200)), 20, 120) * .24 + g((.6, 24)) * .09
    cr = np.clip(warp(g((.8, 130)), 9, 80) - 1.9, 0, 1) * 1.2; return a - cr

def bark(n=N * 2, h=N):
    """inner birch bark: honey field, fibre, lenticels, stains"""
    R2 = np.random.RandomState(199)
    def gg(sig):
        a = gaussian_filter(R2.randn(h, n).astype(np.float32), sig, mode="wrap"); return a / a.std()
    v = gg((1.0, 40)) * .15 + gg((3, 90)) * .15 + gg((.6, 12)) * .12 + gg(120) * .55 + gg((24, 160)) * .34 + gg(7) * .10
    base = np.array([206, 160, 108], np.float32); hi = np.array([238, 206, 158], np.float32); lo = np.array([150, 100, 60], np.float32)
    u = np.clip(v * .36, -1, 1)[..., None]
    im = base + np.where(u > 0, (hi - base) * u, (base - lo) * u)
    red = np.clip(gg((60, 180)) * .4, -1, 1)[..., None]; im += red * np.array([12, -4, -10])
    for s in (1.0,):                                   # lenticels
        layer = np.zeros((h, n), np.float32); lite = np.zeros((h, n), np.float32)
        for i in range(1500):
            x, y = R2.randint(0, n), R2.randint(0, h); L = int(min(300, 9 + R2.exponential(34))); t = max(1.2, R2.uniform(.9, 3.4) * (L / 60) ** .45)
            for ox in (-n, 0, n):
                xs = np.linspace(-1, 1, 24); top = -t * (1 - xs ** 2) * R2.uniform(.7, 1.3, 24); bot = t * (1 - xs ** 2) * R2.uniform(.7, 1.3, 24)
                pg = np.vstack([np.stack([x + ox + xs * L / 2, y + top], 1), np.stack([x + ox + xs[::-1] * L / 2, y + bot[::-1]], 1)])
                cv2.fillPoly(layer, [np.round(pg * 16).astype(np.int32)], R2.uniform(.22, .8), cv2.LINE_AA, 4)
                cv2.fillPoly(lite, [np.round((pg + [0, 2.4]) * 16).astype(np.int32)], .5, cv2.LINE_AA, 4)
        im += (gaussian_filter(lite, .8) * 34)[..., None]
        k = gaussian_filter(layer, .7)[..., None]; im = im * (1 - k) + np.array([92, 50, 24]) * k
    st = np.clip(gg(46) - 1.35, 0, 1)[..., None]; im = im * (1 - .28 * st) + np.array([110, 66, 34]) * .28 * st
    im += (gg(.7) * 4.2)[..., None]
    o = np.full((h, n, 4), 255, np.uint8); o[..., :3] = np.clip(im, 0, 255); return o

if __name__ == "__main__":
    import sys
    for k in (sys.argv[1:] or ("brush", "tempera", "grain", "crayon", "mud", "wood")):
        if k != "bark": save(k, premul(modtex(globals()[k]())))
    if sys.argv[1:] and "bark" not in sys.argv: sys.exit()
    b = bark(); save("bark", b)
    d = b.astype(np.float32); l = d[..., :3].mean(-1, keepdims=True) / 160
    dk = np.clip(np.array([54, 34, 24]) * l ** 1.7, 0, 255); d[..., :3] = dk; save("barkdark", d.astype(np.uint8))
