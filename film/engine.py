"""Drawing engine: hand-made line, painted fills, procedural materials, camera.
Everything on screen is generated from here - no image or font assets are loaded."""
import math, os, functools
import numpy as np
import skia, cv2

W, H, FPS = 1920, 1080, 24
CACHE = os.environ.get("FILM_CACHE", os.path.join(os.path.dirname(__file__), "_cache"))

# ------------------------------------------------------------------ palette
CINNABAR = (200, 52, 30); CINNABAR_D = (134, 28, 20); MADDER = (96, 20, 22)
OCHRE = (217, 152, 58);  GOLD = (236, 186, 82);  PALEGOLD = (250, 220, 150)
GESSO = (244, 235, 215); INK = (40, 22, 16);     UMBER = (72, 44, 28)
GREEN = (92, 118, 78);   MALACHITE = (52, 112, 98)
AZURITE = (34, 82, 118); AZ_D = (16, 38, 62);    NIGHT = (12, 22, 40)
BARK = (203, 152, 92);   BARK_L = (232, 194, 136); BARK_D = (138, 90, 46)
EARTH = (24, 16, 13);    EARTH_L = (62, 42, 30)
CREAM = (243, 232, 206); TEAL = (74, 134, 138);  BRICK = (184, 84, 58)
SKY56 = (146, 192, 200); MUSTARD = (214, 164, 62)
SKIN = (226, 170, 118);  SKIN_D = (170, 104, 66)

def rgb(c, a=1.0):
    return skia.Color(int(clamp(c[0], 0, 255)), int(clamp(c[1], 0, 255)), int(clamp(c[2], 0, 255)), int(clamp(a) * 255))
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def shade(c, k): return tuple(clamp(v * k, 0, 255) for v in c)

# ------------------------------------------------------------------ math
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def seg(t, a, b): return clamp((t - a) / (b - a)) if b != a else float(t >= a)
def ss(t): t = clamp(t); return t * t * (3 - 2 * t)
def sss(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)
def eo(t, p=3): return 1 - (1 - clamp(t)) ** p
def ei(t, p=3): return clamp(t) ** p
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def elastic(t):
    t = clamp(t)
    return 1.0 if t >= 1 else 0.0 if t <= 0 else 2 ** (-9 * t) * math.sin((t * 8 - .75) * 2 * math.pi / 3) + 1
def bump(t, a, b, c, d): return ss(seg(t, a, b)) * (1 - ss(seg(t, c, d)))

_rs = np.random.RandomState(1260)
_NT = _rs.uniform(-1, 1, 8192)
def vn(x, seed=0):
    """smooth 1-D value noise, vectorised, -1..1"""
    x = np.asarray(x, dtype=np.float64) + (seed * 137.31) % 7919
    i = np.floor(x).astype(np.int64); f = x - i; f = f * f * (3 - 2 * f)
    return _NT[i & 8191] * (1 - f) + _NT[(i + 1) & 8191] * f
def n1(x, seed=0): return float(vn(x, seed))
def rnd(seed, lo=0.0, hi=1.0):
    v = math.sin(seed * 127.1 + 311.7) * 43758.5453
    return lo + (hi - lo) * (v - math.floor(v))

class G:            # global animation state, set by the renderer each frame
    frame = 0; t = 0.0; boil = 0
def set_frame(f):
    G.frame = f; G.t = f / FPS; G.boil = (f // 3) % 5          # line boils on threes

# ------------------------------------------------------------------ geometry
def P(*a): return np.array(a, dtype=np.float64).reshape(-1, 2)

def resample(p, step=6.0):
    d = np.hypot(*(np.diff(p, axis=0).T)); s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] < 1e-6: return p[:1].repeat(2, 0), np.array([0, 1e-6])
    n = max(2, int(s[-1] / step) + 1); q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], 1), q

def spline(p, closed=False, sub=10):
    p = np.asarray(p, dtype=np.float64)
    if len(p) < 3: return p
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, sub, endpoint=False)[:, None]
    a, b, c, d = q[:-3], q[1:-2], q[2:-1], q[3:]
    out = [.5 * ((2 * b[i]) + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(len(a))]
    out = np.vstack(out + ([p[:1]] if closed else [p[-1:]]))
    return out

def xf(p, x=0, y=0, s=1.0, r=0.0, sy=None):
    p = np.asarray(p, dtype=np.float64); sy = s if sy is None else sy
    c, n = math.cos(r), math.sin(r); q = p * [s, sy]
    return np.stack([q[:, 0] * c - q[:, 1] * n + x, q[:, 0] * n + q[:, 1] * c + y], 1)

def ell(cx, cy, rx, ry, n=22, a0=0, a1=2 * math.pi, r=0):
    a = np.linspace(a0, a1, n, endpoint=abs(a1 - a0) < 2 * math.pi - 1e-6)
    return xf(np.stack([np.cos(a) * rx, np.sin(a) * ry], 1), cx, cy, 1, r)

def wob(p, amp, seed=0, freq=60., boil=True):
    """displace by smooth noise along arclength: hand tremor / boil"""
    if amp <= 0: return p
    s = np.concatenate([[0], np.cumsum(np.hypot(*(np.diff(p, axis=0).T)))]) / freq
    b = G.boil * 17.7 if boil else 0
    return p + np.stack([vn(s + b, seed), vn(s + b + 40, seed + 5)], 1) * amp

def path_of(p, close=True):
    pa = skia.PathBuilder() if hasattr(skia, "PathBuilder") else skia.Path()
    pts = [skia.Point(a, b) for a, b in p.tolist()]
    pa.addPolygon(pts, close) if hasattr(pa, "addPolygon") else pa.addPoly(pts, close)
    return pa.detach() if hasattr(pa, "detach") else pa

def blob(p, closed=True, sub=8): return spline(p, closed, sub)

# ------------------------------------------------------------------ materials
def _tex_file(n): return os.path.join(CACHE, n + ".npy")
@functools.lru_cache(None)
def tex(name):
    a = np.load(_tex_file(name))
    return skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType, copy=True)

SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone)
def tshader(name, scale=1.0, ox=0, oy=0, rot=0, sy=None):
    m = skia.Matrix(); m.setScale(scale, sy or scale); m.postRotate(rot); m.postTranslate(ox, oy)
    r = skia.TileMode.kRepeat
    return tex(name).makeShader(r, r, SAMP, m)
def tpaint(name, a=1.0, **k):
    return skia.Paint(AntiAlias=True, Shader=tshader(name, **k), Alphaf=clamp(a))
def fillp(c, a=1.0, blend=None, blur=0):
    p = skia.Paint(AntiAlias=True, Color=rgb(c, a))
    if blend: p.setBlendMode(blend)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def lingrad(p0, p1, cols, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [rgb(c[:3], c[3] if len(c) > 3 else 1) for c in cols], pos)
def radgrad(c, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(*c), max(r, 1e-3), [rgb(k[:3], k[3] if len(k) > 3 else 1) for k in cols], pos)

def paint(c, p, col, tx="brush", ta=.55, ts=1.0, trot=0, tox=0, toy=0, shade_=None, a=1.0, wobble=0, seed=0, close=True):
    """painted shape: flat colour + brush material + optional gradient modelling (icon-style)."""
    if isinstance(p, np.ndarray):
        if wobble: p = wob(p, wobble, seed)
        p = path_of(p, close)
    c.drawPath(p, fillp(col, a))
    if tx: c.drawPath(p, tpaint(tx, ta * a, scale=ts, rot=trot, ox=tox, oy=toy))
    if shade_: c.drawPath(p, skia.Paint(AntiAlias=True, Shader=shade_, Alphaf=a))
    return p

# ------------------------------------------------------------------ the line
STY = {
    # core colour/alpha, highlight colour/alpha, highlight offset
    "bark": dict(core=(54, 27, 12), a=.93, hl=(255, 236, 196), ha=.55, off=(1.6, 2.0), sh=(92, 52, 22), sa=.35),
    "gold": dict(core=(255, 214, 128), a=.97),
    "ember": dict(core=(214, 128, 58), a=.9),
    "ink":  dict(core=INK, a=.94),
    "white": dict(core=GESSO, a=.96),
    "red":  dict(core=CINNABAR, a=.95),
}
def ribbon(p, w, seed, taper=(.45, .3), rough=.16):
    s = np.concatenate([[0], np.cumsum(np.hypot(*(np.diff(p, axis=0).T)))]); L = s[-1]
    d = np.gradient(p, axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-6)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    tl = min(26.0, L * .35)
    prof = np.minimum(1, taper[0] + (1 - taper[0]) * s / max(tl, 1e-6)) * np.minimum(1, taper[1] + (1 - taper[1]) * (L - s) / max(tl * 1.6, 1e-6))
    ww = w * .5 * prof * (1 + .28 * vn(s / 38, seed) )
    r1 = 1 + rough * vn(s / 5.3, seed + 11); r2 = 1 + rough * vn(s / 4.7, seed + 23)
    return np.vstack([p + n * (ww * r1)[:, None], (p - n * (ww * r2)[:, None])[::-1]])

def line(c, p, w=5, sty="bark", seed=0, smooth=True, closed=False, prog=1.0, boil=1.3, a=1.0, taper=(.45, .3), rough=.16, col=None, step=6.0):
    """One hand-made stroke. Returns the tip position (for the stylus)."""
    p = np.asarray(p, dtype=np.float64)
    if prog <= 0: return p[0]
    if w < 0:                                          # negative width = a pressed dot
        m = p.mean(0); S = STY[sty]
        if "hl" in S: c.drawCircle(m[0] - w * .12, m[1] - w * .15, -w / 2 * prog, fillp(S["hl"], S["ha"] * a))
        c.drawCircle(m[0], m[1], -w / 2 * prog, fillp(col or S["core"], S["a"] * a)); return m
    q = spline(p, closed) if smooth else (np.vstack([p, p[:1]]) if closed else p)
    q, s = resample(q, step)
    if prog < 1:
        k = max(2, int(len(q) * prog)); q = q[:k]
    q = wob(q, boil, seed)
    r = ribbon(q, w, seed + G.boil, taper, rough); pa = path_of(r)
    S = STY[sty]; core = col or S["core"]
    if "hl" in S:
        c.save(); c.translate(S["off"][0] * w / 5, S["off"][1] * w / 5); c.drawPath(pa, fillp(S["hl"], S["ha"] * a)); c.restore()
        c.save(); c.translate(-S["off"][0] * .5 * w / 5, -S["off"][1] * .5 * w / 5); c.drawPath(pa, fillp(S["sh"], S["sa"] * a)); c.restore()
    c.drawPath(pa, fillp(core, S["a"] * a))
    return q[-1]

class Strokes:
    """An ordered drawing that can be scratched on from 0..1 with one stylus."""
    def __init__(self): self.s = []
    def add(self, p, w=5, smooth=True, closed=False, seed=None, pause=30):
        p = np.asarray(p, dtype=np.float64)
        q = spline(p, closed) if smooth else (np.vstack([p, p[:1]]) if closed else p)
        L = float(np.sum(np.hypot(*(np.diff(q, axis=0).T))))
        if self.s: pause = max(pause, .42 * float(np.hypot(*(q[0] - self.s[-1][0][-1]))))      # a long lift takes longer than a short one
        self.s.append((q, w, len(self.s) * 7 + 3 if seed is None else seed, L, pause)); return self
    def total(self): return sum(L + pz for *_, L, pz in self.s)
    def tip_at(self, prog):
        """where the point is, without drawing: (xy, is_down)"""
        T = self.total() * clamp(prog); prev = self.s[0][0][0]
        for q, w, seed, L, pz in self.s:
            if T < pz: return prev + (q[0] - prev) * ss(T / pz), False
            T -= pz
            if T < L:
                d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); return np.array([np.interp(T, d, q[:, 0]), np.interp(T, d, q[:, 1])]), True
            T -= L; prev = q[-1]
        return prev, False
    def draw(self, c, prog=1.0, sty="bark", a=1.0, boil=1.3, col=None, wk=1.0):
        """returns (tip, is_down)"""
        T = self.total() * clamp(prog); tip = self.s[0][0][0]; down = False; prev = tip
        for q, w, seed, L, pz in self.s:
            if T <= 0: break
            if T < pz:       # travelling to the next stroke
                tip = prev + (q[0] - prev) * ss(T / pz); down = False; T = 0; break
            T -= pz; k = clamp(T / max(L, 1e-6))
            tip = line(c, q, w * wk, sty, seed, smooth=False, prog=k, boil=boil, a=a, col=col); down = k < 1; prev = tip; T -= L
        return tip, down

# ------------------------------------------------------------------ camera, frame-level fx
class cam:
    def __init__(self, c, x=W / 2, y=H / 2, z=1.0, r=0.0): self.a = (c, x, y, z, r)
    def __enter__(self):
        c, x, y, z, r = self.a; c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.rotate(r); c.translate(-x, -y)
    def __exit__(self, *e): self.a[0].restore()
class at:
    def __init__(self, c, x=0, y=0, s=1.0, r=0.0, sy=None): self.a = (c, x, y, s, r, sy)
    def __enter__(self):
        c, x, y, s, r, sy = self.a; c.save(); c.translate(x, y); c.rotate(r); c.scale(s, sy if sy is not None else s)
    def __exit__(self, *e): self.a[0].restore()
class layer:
    def __init__(self, c, a=1.0, blend=None, blur=0):
        self.c = c; self.p = skia.Paint(Alphaf=clamp(a))
        if blend: self.p.setBlendMode(blend)
        if blur: self.p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    def __enter__(self): self.c.saveLayer(None, self.p)
    def __exit__(self, *e): self.c.restore()

FULL = skia.Rect.MakeLTRB(-6000, -6000, 9000, 9000)
SCR = skia.Rect.MakeWH(W, H)
def wash(c, col, a=1.0, blend=None): c.drawRect(SCR, fillp(col, a, blend))
def fade(c, a, col=(8, 5, 4)):
    if a > 0: c.drawRect(SCR, fillp(col, a))
def glow(c, x, y, r, col, a=1.0, blend=skia.BlendMode.kScreen):
    p = skia.Paint(AntiAlias=True, Shader=radgrad((x, y), r, [(*col, a), (*col, a * .38), (*col, 0)], [0, .4, 1])); p.setBlendMode(blend)
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), p)

@functools.lru_cache(64)
def _pic(key): return None
_store = {}
def cached(key, w, h, fn, scale=1.0):
    """render an expensive static layer once per process"""
    if key not in _store:
        s = skia.Surface.MakeRasterN32Premul(int(w * scale), int(h * scale)); k = s.getCanvas(); k.clear(0); k.scale(scale, scale)
        fn(k); _store[key] = s.makeImageSnapshot()
    return _store[key]
def drawimg(c, im, x, y, s=1.0, a=1.0, blend=None):
    p = skia.Paint(AntiAlias=True, Alphaf=clamp(a))
    if blend: p.setBlendMode(blend)
    c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, im.width() * s, im.height() * s), SAMP, p)
