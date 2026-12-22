"""Novgorod, c. 1260, painted the way Novgorod painted: egg-tempera flats, dark contour, white highlights, cinnabar skies."""
from engine import *
from glyphs import text
from beings import limb, limbpoly

RED = dict(sky=(196, 48, 28), sky2=(150, 30, 20), snow=(246, 238, 222), snowsh=(206, 178, 168), wall=(238, 226, 202), wallsh=(196, 160, 132), log=(98, 58, 34), logd=(58, 32, 20),
           lead=(96, 104, 110), gold=(236, 184, 78), win=(250, 206, 110), far=(158, 40, 26), ink=INK)
DUSK = dict(sky=(38, 80, 120), sky2=(14, 32, 60), snow=(196, 212, 226), snowsh=(110, 140, 172), wall=(150, 172, 192), wallsh=(84, 112, 144), log=(52, 48, 58), logd=(26, 26, 38),
            lead=(60, 78, 100), gold=(214, 176, 96), win=(255, 196, 96), far=(28, 62, 98), ink=(16, 18, 30))
def ink(c, p, w=4, seed=0, col=INK, **k): return line(c, p, w, "ink", seed, col=col, **k)

# ------------------------------------------------------------------ architecture (static; drawn once and cached)
def snowcap(c, p, th, pal, seed=0):
    """thick snow lying along a polyline"""
    q, s = resample(p, 9); n = len(q); k = np.sin(np.linspace(0, math.pi, n)) ** .35
    top = q - np.stack([np.zeros(n), th * k * (1 + .22 * vn(s / 46, seed))], 1); bot = q + np.stack([np.zeros(n), th * .32 * (1 + 1.1 * vn(s / 30, seed + 4)) * k], 1)
    poly = np.vstack([top, bot[::-1]]); paint(c, poly, pal["snow"], "brush", .35, trot=8)
    lo = np.vstack([bot - [0, th * .30], bot[::-1]]); paint(c, lo, pal["snowsh"], None, a=.75); ink(c, top, 3.2, seed, pal["ink"], smooth=False, boil=0, a=.7)

def dome(c, x, y, r, col, pal, seed=0):
    """Novgorod helmet dome on its drum; y = base of drum"""
    dw, dh = r * .74, r * 1.5
    d = P(x - dw, y, x - dw, y - dh, x + dw, y - dh, x + dw, y)
    paint(c, d, pal["wall"], "tempera", .6, shade_=lingrad((x - dw, 0), (x + dw, 0), [(255, 250, 235, .25), (0, 0, 0, 0), (60, 30, 30, .42)]))
    for i in (-1, 0, 1):
        q = P(x + i * dw * .55 - r * .08, y - dh * .22, x + i * dw * .55 - r * .08, y - dh * .72, x + i * dw * .55, y - dh * .82, x + i * dw * .55 + r * .08, y - dh * .72, x + i * dw * .55 + r * .08, y - dh * .22); paint(c, q, pal["ink"], None)
    ar = np.array([[x - dw + 2 * dw * i / 24, y - dh * .92 - abs(math.sin(i / 24 * 5 * math.pi)) * r * .10] for i in range(25)]); ink(c, ar, 3, seed, pal["ink"], boil=0, smooth=False)
    by = y - dh; h = P(x - r, by + 2, x - r * 1.01, by - r * .40, x - r * .74, by - r * .88, x - r * .27, by - r * 1.24, x, by - r * 1.58, x + r * .27, by - r * 1.24, x + r * .74, by - r * .88, x + r * 1.01, by - r * .40, x + r, by + 2)
    h = np.vstack([spline(h[:5]), spline(h[4:])])
    paint(c, h, col, "brush", .7, trot=80, shade_=lingrad((x - r, by), (x + r, by - r * .4), [(255, 246, 220, .38), (0, 0, 0, 0), (20, 8, 16, .52)], [0, .42, 1]))
    for k in (-.55, -.2, .2, .55): ink(c, spline(P(x + k * r, by, x + k * r * 1.02, by - r * .6, x + k * r * .18, by - r * 1.4)), 2.2, seed + 3, pal["ink"], boil=0, a=.4, smooth=False)
    line(c, spline(P(x - r * .72, by - r * .1, x - r * .74, by - r * .55, x - r * .4, by - r * 1.02)), 7, "white", seed, a=.55, boil=0, smooth=False)
    ink(c, h, 4.4, seed + 1, pal["ink"], smooth=False, boil=0); ink(c, d, 3.8, seed + 2, pal["ink"], smooth=False, boil=0)
    t = by - r * 1.58; g = pal["gold"]
    for q in (P(x, t + 4, x, t - r * .86), P(x - r * .26, t - r * .56, x + r * .26, t - r * .56), ): line(c, q, max(3.5, r * .075), "ink", seed, col=g, boil=0, smooth=False)

def cathedral(c, x, y, s, pal):
    """St Sophia. x,y = middle of ground line"""
    with at(c, x, y, s):
        def wall(x0, x1, h, n, sd, sh=0):
            top = [];
            for i in range(n):
                a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + 1) / n; cx, r = (a + b) / 2, (b - a) / 2
                top += [[cx - math.cos(t) * r, -h - math.sin(t) * r * (1.0 if i % 2 == 0 else .72)] for t in np.linspace(0, math.pi, 14)]
            q = np.vstack([P(x0, 0), np.array(top), P(x1, 0)])
            paint(c, q, mix(pal["wall"], pal["wallsh"], sh), "tempera", .75, tox=sd * 99, shade_=lingrad((x0, 0), (x1, 0), [(255, 250, 238, .22), (0, 0, 0, 0), (70, 30, 34, .36)]))
            for i in range(1, n): xx = x0 + (x1 - x0) * i / n; c.drawPath(path_of(P(xx - 9, 0, xx - 9, -h, xx + 9, -h, xx + 9, 0)), fillp(pal["wall"])); ink(c, P(xx + 9, 0, xx + 9, -h), 3, sd + i, pal["ink"], boil=0, a=.6)
            for i in range(n):
                cx = x0 + (x1 - x0) * (i + .5) / n
                for yy in (-h * .34, -h * .76): paint(c, np.vstack([P(cx - 7, yy + 36, cx - 7, yy - 24), ell(cx, yy - 24, 7, 9, 8, math.pi, 2 * math.pi), P(cx + 7, yy + 36)]), pal["ink"], None)
            ink(c, q, 5, sd, pal["ink"], smooth=False, boil=0)
            for i in range(n):
                a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + 1) / n
                snowcap(c, np.array([[(a + b) / 2 - math.cos(t) * (b - a) / 2 * .8, -h - math.sin(t) * (b - a) / 2 * (1.0 if i % 2 == 0 else .72)] for t in np.linspace(.35, math.pi - .35, 12)]), 13, pal, sd + i)
        rf = P(-236, -320, -214, -404, 210, -404, 232, -320); paint(c, rf, pal["snow"], "brush", .4); ink(c, rf, 4, 1, pal["ink"], smooth=False, boil=0)
        dome(c, -158, -372, 46, pal["lead"], pal, 1); dome(c, 150, -372, 46, pal["lead"], pal, 2)
        dome(c, 0, -400, 74, pal["gold"], pal, 3)
        wall(-240, 236, 330, 4, 5)
        dome(c, -92, -352, 52, pal["lead"], pal, 6); dome(c, 96, -352, 52, pal["lead"], pal, 7)
        wall(-330, -238, 300, 1, 8, .25); dome(c, -284, -330, 42, pal["lead"], pal, 9)
        wall(236, 330, 210, 1, 10, .45)
        for sx in (0,):
            q = np.vstack([P(sx - 34, 0, sx - 34, -86), ell(sx, -86, 34, 34, 12, math.pi, 2 * math.pi), P(sx + 34, 0)]); paint(c, q, pal["logd"], "wood", .5, trot=90); ink(c, q, 5, 3, pal["gold"], smooth=False, boil=0)

def izba(c, x, y, w, h, pal, seed=0, lit=True, roof=1.0, side=1):
    """log house, gable toward us"""
    R = lambda k, a, b: rnd(seed * 7.7 + k, a, b)
    n = max(3, int(h / 26)); lh = h / n
    if side:   # side wall in icon (reverse) perspective
        d = w * .55 * side; x1 = x + side * w / 2; q = P(x1, y, x1 + d, y - 18, x1 + d, y - h - 10, x1, y - h); paint(c, q, pal["logd"], "wood", .5, tox=seed * 50)
        for i in range(1, n): ink(c, P(x1, y - i * lh, x1 + d, y - i * lh - 14), 3, seed + i, pal["ink"], boil=0, a=.7)
        rf = w * .62 * roof; q = P(x, y - h - rf, x + d, y - h - rf - 8, x1 + d + side * 22, y - h + 4, x1 + side * 20, y - h + 16); paint(c, q, pal["snow"], "brush", .4, trot=50 * side); paint(c, q, pal["snowsh"], None, a=.35); ink(c, q, 4, seed, pal["ink"], smooth=False, closed=True, boil=0)
    for i in range(n):
        yy = y - (i + 1) * lh; q = P(x - w / 2 - R(i, 4, 14), yy, x + w / 2 + R(i + 30, 4, 14), yy + R(i + 60, -2, 2), x + w / 2 + R(i + 30, 4, 14), yy + lh, x - w / 2 - R(i, 4, 14), yy + lh)
        paint(c, q, mix(pal["log"], pal["logd"], R(i + 90, 0, .55)), "wood", .75, tox=seed * 130 + i * 377, toy=i * 131, shade_=lingrad((0, yy), (0, yy + lh), [(255, 230, 190, .16), (0, 0, 0, 0), (0, 0, 0, .42)]))
        ink(c, P(x - w / 2 - 6, yy + lh, x + w / 2 + 6, yy + lh), 3, seed + i, pal["ink"], boil=0)
    rf = w * .62 * roof; g = P(x - w / 2 - 4, y - h, x, y - h - rf, x + w / 2 + 4, y - h); paint(c, g, pal["log"], "wood", .8, trot=90, tox=seed * 77); ink(c, g, 4, seed, pal["ink"], smooth=False, closed=True, boil=0)
    for k in (-.3, -.1, .1, .3): ink(c, P(x + k * w, y - h, x + k * w, y - h - rf * (1 - abs(k) * 2) + 8), 2.6, seed + 9, pal["ink"], boil=0, a=.6)
    ww, wh = w * .19, w * .19; wx, wy = x + R(200, -.12, .12) * w, y - h * .52
    if lit: glow(c, wx, wy, w * .75, pal["win"], .42)
    q = P(wx - ww / 2, wy - wh / 2, wx + ww / 2, wy - wh / 2 - 2, wx + ww / 2 + 1, wy + wh / 2, wx - ww / 2, wy + wh / 2 + 1); paint(c, q, pal["win"] if lit else pal["ink"], "brush", .3); ink(c, q, 5, seed + 2, pal["ink"], smooth=False, closed=True, boil=0)
    if lit: ink(c, P(wx, wy - wh / 2, wx, wy + wh / 2), 3.4, seed, pal["ink"], boil=0); ink(c, P(wx - ww / 2, wy, wx + ww / 2, wy), 3.4, seed, pal["ink"], boil=0)
    for sg in (-1, 1):
        e = P(x, y - h - rf - 4, x + sg * (w / 2 + 28), y - h + 22); ink(c, e, 12, seed, pal["logd"], smooth=False, boil=0); snowcap(c, e if sg > 0 else e[::-1], 24, pal, seed + sg)
    for sg in (-1, 1): ink(c, P(x - sg * 4, y - h - rf + 4, x + sg * 20, y - h - rf - 34), 7, seed + 5, pal["logd"], boil=0)   # crossed roof horns

def birch(c, x, y, h, w, pal, seed=0, bare=True):
    q = limbpoly(P(x, y, x + rnd(seed, -14, 14), y - h * .5, x + rnd(seed + 1, -26, 26), y - h), [w, w * .82, w * .45]); paint(c, q, pal["snow"], "brush", .4, trot=90, shade_=lingrad((x - w / 2, 0), (x + w / 2, 0), [(255, 255, 255, .2), (0, 0, 0, 0), (50, 30, 50, .42)]))
    for i in range(int(h / 26)):
        yy = y - rnd(seed + i * 3, .02, .98) * h; xx = x + rnd(seed + i, -.45, .1) * w; ink(c, P(xx, yy, xx + w * rnd(seed + i * 7, .15, .5), yy + rnd(seed + i, -3, 3)), 4 + w * .04, seed + i, pal["ink"], boil=0)
    ink(c, q, 3.6, seed, pal["ink"], smooth=False, boil=0, closed=False)
    if bare:
        for i in range(9):
            yy = y - h * (.55 + .05 * i); sg = 1 if i % 2 else -1; L = h * .16 * (1.2 - i * .07); ink(c, spline(P(x, yy, x + sg * L * .6, yy - L * .5, x + sg * L * 1.1, yy - L * .3, x + sg * L * 1.35, yy + L * .3)), 5 - i * .3, seed + i, pal["ink"], boil=0, smooth=False)

def smoke(c, x, y, s, t, col, a=.8, seed=0):
    """chimney smoke that coils like the beast's tail"""
    th = np.linspace(0, 1, 60); r = 40 * (1 - th) + 8; w = np.sin(th * 7 - t * 1.4 + seed) * (8 + 30 * th)
    stem = np.stack([x + w * s, y - th * 170 * s], 1); a0 = -math.pi / 2; e = stem[-1]
    ph = np.linspace(0, 2 * math.pi * 1.8, 46); rr = np.linspace(46, 6, 46) * s; sg = 1 if seed % 2 else -1
    co = np.stack([e[0] + sg * (46 * s - np.cos(ph) * rr), e[1] - np.sin(ph) * rr], 1); q = np.vstack([stem, co[2:]])
    line(c, q, 13 * s, "white", seed, smooth=False, col=col, a=a, boil=2, taper=(.3, .2))

def hill(c, x0, x1, y, amp, pal, seed=0, bottom=1400, sh=0.0):
    xs = np.linspace(x0, x1, 60); top = np.stack([xs, y + amp * vn(xs / 330, seed) + amp * .35 * vn(xs / 120, seed + 3)], 1); q = np.vstack([top, P(x1, bottom, x0, bottom)])
    paint(c, q, mix(pal["snow"], pal["snowsh"], sh), "tempera", .55, tox=seed * 91, shade_=lingrad((0, y - amp), (0, y + 300), [(255, 255, 255, .15), (*pal["snowsh"], 0), (*pal["snowsh"], .85)]))
    ink(c, top, 4, seed, pal["ink"], smooth=False, boil=0, a=.75)
    for i in range(int((x1 - x0) / 120)):       # icon hatching on the snow
        xx = x0 + rnd(seed + i, 0, 1) * (x1 - x0); yy = float(np.interp(xx, xs, top[:, 1])) + rnd(seed + i * 5, 24, 130)
        for j in range(4): line(c, spline(P(xx + j * 14, yy + j * 5, xx + 40 + j * 14, yy + 8 + j * 5, xx + 86 + j * 10, yy + 2 + j * 6)), 3, "ink", seed + i + j, col=pal["snowsh"], boil=0, a=.8, smooth=False)
    return top

def logstreet(c, x0, x1, y, pal, seed=0, r=26, joist=True, rows=1):
    """cross-section of a log pavement: ends of split logs with their rings"""
    n = int((x1 - x0) / (r * 1.92)); pit = (x1 - x0) / n
    for i in range(n):
        x = x0 + (i + .5) * pit; rr = r * rnd(seed + i, .9, 1.06); yy = y + rnd(seed + i * 3, -2.5, 2.5); lognd(c, x, yy, rr, pal, seed + i * 11)
    if joist:
        q = P(x0, y + r * .92, x1, y + r * .92, x1, y + r * 1.75, x0, y + r * 1.75); paint(c, q, pal["logd"], "wood", .7, toy=seed * 77, shade_=lingrad((0, y + r * .9), (0, y + r * 1.75), [(255, 220, 170, .14), (0, 0, 0, 0), (0, 0, 0, .5)])); ink(c, P(x0, y + r * 1.75, x1, y + r * 1.75), 3.5, seed, pal["ink"], boil=0)
def lognd(c, x, y, r, pal, seed=0, boil=0):
    q = ell(x, y, r, r * .98, 26) + np.stack([vn(np.arange(26) * .6, seed), vn(np.arange(26) * .6, seed + 9)], 1) * r * .05
    base = mix(pal["log"], OCHRE if pal is not DUSK else (120, 124, 140), .42); paint(c, q, base, "brush", .5, tox=seed * 13, shade_=radgrad((x - r * .3, y - r * .35), r * 1.5, [(255, 236, 196, .25), (0, 0, 0, 0), (0, 0, 0, .55)]))
    for k in (.80, .62, .46, .31, .16): line(c, ell(x + r * .04 * n1(k * 9, seed), y, r * k * (1 + .06 * n1(k * 5, seed)), r * k * .96, 18), max(1.6, r * .055), "ink", seed + int(k * 9), smooth=False, closed=True, col=pal["logd"], boil=boil, a=.62)
    ink(c, P(x, y, x + r * .85 * math.cos(seed), y + r * .85 * math.sin(seed)), max(1.6, r * .06), seed, pal["ink"], boil=0, a=.7); ink(c, q, max(2.6, r * .11), seed, pal["ink"], smooth=False, closed=True, boil=boil)

# ------------------------------------------------------------------ people of the tempera world
def head(c, x, y, s=1.0, r=0.0, hair=(206, 148, 74), look=(0, 0), blink=0.0, mouth="tongue", brow=0.0, turn=0.0, cap=None, seed=0, halo=None, skin=(236, 184, 132), mtalk=0.0):
    """child's head, icon-painted. radius ~100 at s=1. turn shifts features sideways (-1..1)."""
    with at(c, x, y, s, r):
        o = turn * 26; hd = shade(hair, .62); hl = mix(hair, (255, 236, 190), .55)
        if halo:
            c.drawCircle(0, -6, 168, fillp(halo)); c.drawCircle(0, -6, 168, tpaint("brush", .5, rot=30)); line(c, ell(0, -6, 168, 168, 60), 5, "red", 3, smooth=False, closed=True); line(c, ell(0, -6, 152, 152, 60), 2.6, "ink", 4, smooth=False, closed=True, a=.5)
        bk = spline(P(-104, 34, -116, -30, -86, -98, -4, -124, 82, -100, 114, -32, 104, 34, 70, 60, -70, 60), True); paint(c, bk, hd, "brush", .6, trot=80); ink(c, bk, 5.5, seed, smooth=False, closed=True)
        for sx in (-1, 1):
            e = ell(sx * 95 - o * .4, 20, 15, 24, 14); paint(c, e, shade(skin, .92), "brush", .3); ink(c, e, 4, seed + sx, smooth=False, closed=True)
        fc = spline(P(-88, -40, -92, 14, -74, 64, -34, 98, 4, 106, 42, 97, 78, 62, 93, 12, 88, -40, 0, -74), True)
        paint(c, fc, skin, "brush", .38, trot=20, shade_=radgrad((-16 + o, -6), 128, [(255, 236, 200, .34), (255, 226, 180, 0), (150, 66, 34, .48)], [0, .5, 1]))
        for sx in (-1, 1): c.drawPath(path_of(ell(sx * 54 + o * .7, 42, 32, 26, 20)), skia.Paint(AntiAlias=True, Shader=radgrad((sx * 54 + o * .7, 42), 32, [(222, 74, 44, .62), (222, 74, 44, .32), (222, 74, 44, 0)], [0, .5, 1])))
        for sx in (-1, 1):                     # eyes
            ex, ey = sx * 36 + o, 6; w, hh = 27, 20 * (1 - blink * .92)
            up = 1 - .42 * clamp(look[1]); al = spline(P(ex - w, ey + 3, ex - w * .4, ey - hh * .92 * up, ex + w * .4, ey - hh * .92 * up, ex + w, ey + 2, ex + w * .35, ey + hh * .78, ex - w * .35, ey + hh * .78), True)
            if blink < .85:
                c.save(); c.clipPath(path_of(al), True); c.drawPath(path_of(al), fillp((252, 244, 226))); ix, iy = ex + look[0] * 12, ey + look[1] * 9
                c.drawCircle(ix, iy, 14.5, fillp((66, 38, 22))); c.drawCircle(ix, iy, 7.5, fillp((20, 10, 8))); c.drawCircle(ix - 5, iy - 6, 4.2, fillp((255, 250, 236))); c.restore()
            ink(c, spline(P(ex - w - 3, ey + 5, ex - w * .4, ey - hh * .95 * up, ex + w * .4, ey - hh * .95 * up, ex + w + 4, ey + 3)), 6.6, seed + 5 + sx, smooth=False)
            ink(c, spline(P(ex - w * .7, ey + hh * .6, ex, ey + hh * .86 + 1, ex + w * .7, ey + hh * .58)), 3, seed + 7 + sx, smooth=False, a=.65)
            by = ey - 36 - brow * 10; ink(c, spline(P(ex - 27, by + 9 + sx * brow * -5, ex, by - 3, ex + 27, by + 7 + sx * brow * 5)), 6.4, seed + 9 + sx, col=hd, smooth=False)
        ink(c, spline(P(3 + o * 1.2, 4, 7 + o * 1.35, 24, 13 + o * 1.4, 38, 4 + o * 1.3, 45, -6 + o * 1.2, 41)), 4.6, seed + 11, smooth=False)
        line(c, spline(P(-3 + o * 1.2, 6, 0 + o * 1.3, 24, 2 + o * 1.3, 34)), 5, "white", seed + 12, smooth=False, a=.62)
        mx, my = o * 1.1, 68
        if mouth == "tongue":
            tq = spline(P(mx + 6, my - 1, mx + 9, my + 17, mx + 20, my + 21, mx + 29, my + 13, mx + 26, my - 4)); paint(c, tq, (214, 74, 60), "brush", .3); ink(c, tq, 3.6, seed + 13, smooth=False); ink(c, P(mx + 17, my + 2, mx + 18, my + 12), 2.4, seed); ink(c, spline(P(mx - 20, my + 2, mx, my + 3, mx + 30, my - 5)), 5, seed + 14, smooth=False)
        elif mouth == "smile": ink(c, spline(P(mx - 27, my - 5, mx - 10, my + 7, mx + 12, my + 7, mx + 29, my - 6)), 5.4, seed + 14, smooth=False)
        elif mouth == "grin":
            q = spline(P(mx - 32, my - 8, mx, my - 3, mx + 33, my - 9, mx + 20, my + 16, mx - 2, my + 22, mx - 22, my + 14), True); paint(c, q, (96, 22, 18), None); paint(c, P(mx - 24, my - 5, mx + 24, my - 6, mx + 19, my + 4, mx - 19, my + 5), (252, 244, 226), None); ink(c, P(mx + 1, my - 5, mx + 1, my + 4), 2.6); ink(c, q, 4.6, seed + 14, smooth=False, closed=True)
        elif mouth == "oh": q = ell(mx, my + 2, 11, 13, 16); paint(c, q, (96, 22, 18), None); ink(c, q, 4.6, seed + 14, smooth=False, closed=True)
        else: ink(c, spline(P(mx - 18, my + 1, mx, my + 3, mx + 18, my)), 5, seed + 14, smooth=False)
        for i in range(4): line(c, P(-50 + o + i * 9, -34 - i, -46 + o + i * 9, -44), 3.2, "white", seed + i, a=.5); line(c, P(22 + o + i * 8, 84 - i * 3, 28 + o + i * 8, 78 - i * 3), 3, "white", seed + i, a=.4)
        fcurve = np.linspace(-1, 1, 15); fr = np.stack([fcurve * 100, -36 + 9 * vn(np.arange(15) * 1.7, seed + 60) + 26 * fcurve ** 2 + (np.arange(15) % 2) * 9], 1)
        hr = np.vstack([fr, spline(P(113, -10, 108, -60, 70, -106, 0, -126, -72, -106, -110, -58, -112, -10))]); paint(c, hr, hair, "brush", .7, trot=78, shade_=lingrad((-80, -120), (90, 0), [(255, 240, 200, .28), (0, 0, 0, 0), (60, 20, 10, .38)]))
        for i in range(11):
            k = -1 + 2 * (i + .5) / 11; ink(c, spline(P(k * 30, -122 + 6 * abs(k), k * 82, -86 + 10 * abs(k), k * 98, -34 + 24 * k * k)), 2.8, seed + 20 + i, col=hd, smooth=False, a=.72)
            if i % 2: line(c, spline(P(k * 42 + 6, -112, k * 76 + 5, -84, k * 88 + 5, -56)), 3.4, "white", seed + 40 + i, col=hl, smooth=False, a=.8)
        ink(c, hr, 5.4, seed + 15, smooth=False, closed=True)
        if cap:
            cp = spline(P(-104, -48, -98, -108, -50, -158, 10, -172, 66, -150, 102, -104, 106, -48), False); paint(c, cp, cap, "brush", .7, trot=60, shade_=lingrad((-90, -150), (100, -40), [(255, 230, 190, .28), (0, 0, 0, 0), (30, 0, 0, .45)])); ink(c, cp, 5.4, seed + 16, smooth=False)
            fx = np.linspace(-118, 118, 30); fur = np.vstack([np.stack([fx, -74 + 16 * (fx / 118) ** 2 + 5 * vn(fx / 9, 3)], 1), np.stack([fx[::-1], -36 + 16 * (fx[::-1] / 118) ** 2 + 6 * vn(fx / 8, 7)], 1)]); paint(c, fur, (120, 84, 58), "brush", .8, trot=90); ink(c, fur, 4.6, seed + 17, smooth=False, closed=True)
            for i in range(24): xx = -108 + i * 9.4; line(c, P(xx, -62 + 16 * (xx / 118) ** 2, xx + 3, -46 + 16 * (xx / 118) ** 2), 3, "white", i, col=(196, 158, 118), a=.8)

def olimb(c, pts, ws, col, seed=0, tx="brush", ta=.6, trot=80, skip=.16, lw=5.2, shade2=None, cap=True, a=1.0, inner=None):
    """limb whose root melts into the body: contour only along the sides and the far end"""
    A, B, Q = limb(pts, ws); poly = np.vstack([A, B[::-1]]); r = ws[0] / 2; x0, y0 = poly.min(0); x1, y1 = poly.max(0)
    sh = shade2 or lingrad((x0, y0), (x1, y1), [(255, 236, 200, .24), (0, 0, 0, 0), (40, 6, 14, .42)])
    paint(c, poly, col, tx, ta, trot=trot, tox=seed * 61, shade_=sh, a=a); k = int(len(A) * skip)
    # drop the self-crossing knots on the inside of a sharp bend
    def clean(E):
        d = np.einsum("ij,ij->i", np.gradient(E, axis=0), np.gradient(Q[-len(E):], axis=0)); return E[d > 0]
    ln = np.vstack([clean(A[k:]), clean(B[k:])[::-1]]) if cap else None
    if inner is not None:                              # a folded arm: the crook of the elbow stays unlined
        E, F_ = (A, B) if inner == 0 else (B, A); j = int(len(E) * .72); ink(c, np.vstack([F_[k:], E[j:][::-1]]), lw, seed, smooth=False, a=a)
    elif cap: ink(c, ln, lw, seed, smooth=False, a=a)
    else: ink(c, clean(A[k:]), lw, seed, smooth=False, a=a); ink(c, clean(B[k:]), lw, seed + 1, smooth=False, a=a)
    return A, B, Q
def cloth(c, q, col, trot=80, seed=0, hx=None, w=5.2):
    x0, y0 = q.min(0); x1, y1 = q.max(0)
    paint(c, q, col, "brush", .66, trot=trot, tox=seed * 61, shade_=lingrad((x0, y0), (x1, y1), [(255, 236, 200, .26), (0, 0, 0, 0), (40, 6, 14, .46)])); ink(c, q, w, seed, smooth=False, closed=True)
def trim(c, p, w=16, seed=0):
    ink(c, p, w, seed, col=(222, 168, 70), taper=(1, 1)); q, s = resample(spline(np.asarray(p, float)), 13)
    for i in range(1, len(q) - 1): c.drawCircle(q[i, 0], q[i, 1], w * .16, fillp(MADDER))

def fist(c, x, y, r=1.0, s=1.0, flip=1, skin=(236, 184, 132)):
    with at(c, x, y, s * flip, r, s):
        q = spline(P(-30, -14, -16, -32, 14, -34, 34, -14, 32, 16, 8, 30, -20, 26), True); paint(c, q, skin, "brush", .35, shade_=radgrad((-8, -12), 52, [(255, 240, 210, .3), (0, 0, 0, 0), (150, 70, 40, .5)])); ink(c, q, 4.6, 2, smooth=False, closed=True)
        for i in range(3): ink(c, spline(P(-22 + i * 5, -8 + i * 12, -8 + i * 4, -12 + i * 12, 4 + i * 3, -7 + i * 12)), 3.4, i, smooth=False)

def onfim_seated(c, x, y, s, t, scribble=1.0, tilt=0.0, look=(.2, .8), blink=0, mouth="tongue", brow=0.0, who=0, halo=None, turn=0.0, nod=0.0):
    """behind the desk; origin at desk-edge centre. who 0 = Onfim (red), 1 = Danilo (green)"""
    col = CINNABAR if who == 0 else MALACHITE; hr = (214, 156, 78) if who == 0 else (74, 46, 32)
    with at(c, x, y, s):
        b = math.sin(t * 2.2 + who) * 2.4
        hx, hy = math.sin(t * 7) * 2.5 * scribble + nod * 16, -272 + b + nod * 60
        if halo: c.drawCircle(hx, hy - 6, 176, fillp(halo)); c.drawCircle(hx, hy - 6, 176, tpaint("brush", .55, rot=30)); line(c, ell(hx, hy - 6, 176, 176, 70), 6, "red", 3, smooth=False, closed=True); line(c, ell(hx, hy - 6, 160, 160, 70), 2.6, "ink", 4, smooth=False, closed=True, a=.5)
        bd = spline(P(-58, -176 + b, -128, -146 + b, -152, -60, -158, 12, 158, 12, 150, -60, 126, -146 + b, 58, -176 + b), True); cloth(c, bd, col, seed=who + 1)
        for k in (-.6, -.25, .2, .55): line(c, spline(P(k * 120, -120 + b, k * 134, -60, k * 128, -4)), 4.4, "white", int(k * 10) + 9, smooth=False, a=.38, col=mix(col, (255, 240, 220), .75))
        nk = P(-30, -196 + b, 30, -196 + b, 36, -160 + b, -36, -160 + b); paint(c, nk, (206, 146, 98), "brush", .3)
        trim(c, spline(P(-52, -176 + b, -28, -150 + b, 0, -143 + b, 28, -150 + b, 52, -176 + b)), 18, 3); trim(c, P(0, -142 + b, 2, -66), 14, 4)
        head(c, hx, hy, 1.0, tilt + nod * .30, hr, look, blink, mouth, brow, turn, seed=who * 50)
        for sx in (-1, 1):                    # arms on the desk
            sc = (math.sin(t * 13) * 7 + math.sin(t * 8.1) * 6) * scribble if sx > 0 else 0
            h = P(sx * (52 + (8 if sx < 0 else 0)) + sc, -6 + abs(sc) * .3); e = P(sx * 176 + sc * .3, -26); olimb(c, np.vstack([P(sx * 104, -128 + b), P(sx * 152, -74 + b * .5), e + [-sx * 4, 0], h + [sx * 78, -4], h + [sx * 26, 0]]), [58, 66, 66, 56, 48], shade(col, .97), who + 5 + sx, trot=20 * sx, skip=.2, inner=0 if sx > 0 else 1)
            for k in (.35, .6): line(c, spline(np.vstack([P(sx * 120, -110 + b) + [0, k * 24], e + [-sx * 10, -8 + k * 22], h + [sx * 44, -10 + k * 14]])), 4, "white", 3, smooth=False, a=.38, col=mix(col, (255, 240, 220), .75))
            cf = h[0] + [sx * 27, -1]; trim(c, P(cf[0], cf[1] - 25, cf[0] + 2, cf[1] + 25), 15, 5)
            if sx > 0 and who == 0: line(c, P(h[0, 0] - 30, h[0, 1] + 22, h[0, 0] + 24, h[0, 1] - 76), 9, "ink", 2, col=(222, 206, 170), taper=(.3, 1)); ink(c, P(h[0, 0] - 26, h[0, 1] + 20, h[0, 0] + 29, h[0, 1] - 78), 2.6, 2)
            fist(c, h[0, 0] - sx * 4, h[0, 1], 0, .96, -sx)

def runner(c, x, y, s, ph, amp=1.0, col=CINNABAR, hair=(214, 156, 78), cap=MADDER, bark=1.0, face=1, look=(.5, 0), mouth="grin", armup=0.0, blink=0, lean=.12, dust=True, reach=None, ink_=INK):
    """whole boy in winter clothes, running right. origin at ground. ~430 tall"""
    with at(c, x, y, s * face, 0, s):
        u = ph * 2 * math.pi; by = -abs(math.sin(u)) * 22 * amp
        for sg, pp in ((-1, math.pi), (1, 0)):
            a = math.sin(u + pp) * .95 * amp; kb = max(0, math.sin(u + pp + 2.2)) * 1.25 * amp + .08; hip = P(sg * 10, -128 + by)[0]
            kn = hip + [math.sin(a) * 60, math.cos(a) * 60]; an = kn + [math.sin(a - kb) * 60, math.cos(a - kb) * 60]
            q = limbpoly(np.array([hip, kn, an]), [46, 38, 32]); cloth(c, q, (92, 74, 62) if sg > 0 else (66, 52, 46), 80, sg + 4)
            f = xf(spline(P(-20, -26, 16, -26, 22, -6, 50, 2, 52, 16, -20, 16), True), an[0], an[1], 1.0, -(a - kb) * .8); cloth(c, f, (110, 66, 40), 0, sg + 6)
        T = lambda p: xf(p, 0, by - 126, 1, lean)
        def arm(sg, aa, fore, hand=True):
            sh = T(P(sg * 14, -136))[0]; el = sh + [math.sin(aa) * 62, math.cos(aa) * 62]; hd = el + [math.sin(aa + fore) * 58, math.cos(aa + fore) * 58]; olimb(c, np.array([sh, el, hd]), [50, 46, 38], shade(col, .96 if sg > 0 else .72), sg + 8, trot=60, skip=.24)
            m = spline(P(-19, -16, 12, -20, 27, 0, 12, 20, -19, 16), True); m = xf(m, hd[0], hd[1], 1, math.pi / 2 - aa - fore); cloth(c, m, (222, 206, 178), 0, 3); return hd
        arm(-1, -math.sin(u) * .9 * amp, 1.3)
        ct = spline(P(-44, -150, -62, -90, -84 - 12 * amp, 22, -60, 34, 66, 32, 74, 12, 58, -80, 42, -152, 0, -164), True); cloth(c, T(ct), col, 84, 2)
        for k in (-.5, -.1, .35): line(c, T(spline(P(k * 60, -124, k * 88, -50, k * 104 - 8 * amp, 18))), 4.2, "white", 4, smooth=False, a=.42, col=mix(col, (255, 240, 220), .75))
        trim(c, T(spline(P(-82 - 12 * amp, 22, 0, 36, 72, 18))), 17, 5); ink(c, T(spline(P(-62, -48, 0, -40, 60, -50))), 11, 6, col=(70, 40, 26))
        hp = T(P(12, -226))[0]; head(c, hp[0], hp[1], .74, lean * .6 + math.sin(u * 2) * .03 * amp, hair, look, blink, mouth, .4, turn=.75, cap=cap)
        A = lerp(math.sin(u) * .9 * amp, 2.55, armup) if reach is None else reach
        hd = arm(1, A, lerp(1.2, .25, armup)); 
        if bark > 0: barkpiece(c, hd[0] + 14 + 46 * armup, hd[1] - 26 - 62 * armup, .17 * bark, -.4 + .15 * math.sin(u * 2))

def bark_outline(rx=560, ry=400, seed=0):
    a = np.linspace(0, 2 * math.pi, 90, endpoint=False); k = 1 + .018 * vn(a * 9, seed) + .022 * vn(a * 3, seed + 2)
    return np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .86 * rx * k, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .86 * ry * k], 1)
def barkpiece(c, x, y, s, r=0.0, sy=None, drawing=True, a=1.0, mode="bark", prog=1.0, lines="bark"):
    """the letter itself: oval bottom of a birch basket, beast + greeting"""
    from beings import beast, draw
    with at(c, x, y, s, r, sy):
        o = bark_outline(); f = path_of(o); c.save(); c.translate(10, 16); c.drawPath(f, fillp((20, 8, 4), .4 * a)); c.restore()
        c.drawPath(f, tpaint(mode, a, scale=.9)); line(c, o, 11, "ink", 1, smooth=False, closed=True, boil=0, col=(96, 54, 28), a=a); 
        for i in range(0, 90, 4): p = o[i] * .94; c.drawCircle(p[0], p[1], 5, fillp((60, 32, 18), .8 * a))
        if drawing:
            with at(c, -190, 220, .90): draw(c, beast(breath=.55, mouth=.5, wd=9), "line" if lines == "bark" else "ghost", boil=0, a=a)
            greetbox(c, 190, -170, 275, 230, a, lines)
def greetbox(c, x, y, w, h, a=1.0, sty="bark", prog=1.0, wd=6):
    line(c, P(x, y, x + w, y + 4, x + w - 3, y + h, x + 2, y + h - 3), wd, sty, 5, False, True, boil=0, a=a)
    for i, s in enumerate(("ПОКЛОНО", "ѾОНѲИМА", "КОДАНИЛѢ")): text(c, s, x + w / 2, y + 20 + i * h * .30, h * .19, sty=sty, seed=i + 3, a=a, boil=0, track=.12, w=wd * .75)

# ------------------------------------------------------------------ the child's hand, from above
def stylus_hand(c, x, y, s=1.0, r=0.0, lift=0.0, a=1.0, sleeve=CINNABAR, skin=(236, 184, 132), pt=None):
    """hand whose resting stylus tip is x,y; the stylus pivots in the fingers so that its point really is at pt"""
    d = np.zeros(2) if pt is None else xf(P(pt[0] - x, pt[1] - y), 0, 0, 1 / s, 0) @ np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]); d = d.reshape(2)
    grip = np.array([40., -66.]); u_ = (grip - d) / (np.hypot(*(grip - d)) + 1e-6); top = grip + u_ * 164; tilt = math.atan2(u_[1], u_[0]) - math.atan2(-66, 40)
    ARM = (P(170, 36, 300, 190, 460, 420), [124, 160, 230]); PALM = spline(P(82, -44, 120, -92, 190, -92, 246, -34, 252, 44, 206, 98, 140, 92, 90, 44), True); ROD = limbpoly(np.array([d, grip, top]), [2, 15, 19])
    F = dict(ring=(P(204, 84, 140, 98, 100, 52), [56, 48, 36]), mid=(P(196, 56, 118, 66, 76, 16), [58, 50, 36]), idx=(P(196, -54, 116, -84, 50, -48), [62, 50, 32]), th=(P(204, 40, 136, 22, 62, -20), [70, 50, 34]))
    def body(k, sh=False):
        if sh:
            for q in [ROD, PALM, limbpoly(*ARM)] + [limbpoly(*v) for v in F.values()]: k.drawPath(path_of(q), fillp((30, 10, 4), .5 * a, blur=9))
            return
        G_ = lingrad((60, -90), (260, 120), [(255, 240, 210, .28), (0, 0, 0, 0), (150, 66, 36, .5)])
        def fl(nm, sd, skip, tip):
            olimb(k, *F[nm], skin, sd, ta=.36, trot=30, skip=skip, lw=5.4, shade2=G_, a=a)
            if tip: q = spline(xf(P(-9, 3, -7, -6, 2, -8, 10, -5, 9, 4), *tip, 1, -.5)); paint(k, q, (252, 220, 190), None, a=.85 * a); line(k, q, 2.8, "ink", sd, smooth=False, a=.6 * a, col=(160, 84, 54))
        paint(k, PALM, skin, "brush", .36, trot=30, shade_=G_, a=a); ink(k, PALM, 5.4, 2, smooth=False, closed=True, a=a)
        fl("ring", 1, .34, None); fl("mid", 3, .34, (86, 26))
        paint(k, ROD, (228, 212, 176), "wood", .5, trot=-60, a=a); ink(k, ROD, 4.4, 4, smooth=False, closed=True, a=a)
        sp = xf(P(-10, 4, 12, 14, 28, -30, 12, -54, -10, -38), *top, 1, tilt); paint(k, sp, (228, 212, 176), "wood", .5, a=a); ink(k, sp, 4.4, 5, smooth=False, closed=True, a=a)
        fl("idx", 6, .40, (64, -52)); fl("th", 7, .44, (77, -14))
        for i in range(4): line(k, P(132 + i * 9, -84 + i * 2, 142 + i * 10, -70 + i * 3), 3.4, "white", i, a=.5 * a)
        q = limbpoly(*ARM); paint(k, q, sleeve, "brush", .7, trot=50, shade_=lingrad((250, 20), (150, 180), [(255, 230, 190, .25), (0, 0, 0, 0), (40, 0, 10, .5)]), a=a); ink(k, q, 6, 8, smooth=False, closed=True, a=a)
        ink(k, P(232, -20, 126, 112), 25, 9, col=(222, 168, 70), taper=(1, 1), a=a); [k.drawCircle(225 - i * 14.6, -10 + i * 18.4, 4, fillp(MADDER, a)) for i in range(7)]; ink(k, P(243, -8, 137, 124), 4, 10, a=a)
        for i in range(3): line(k, spline(P(262 + i * 24, 60 + i * 10, 330 + i * 20, 150 + i * 14, 400 + i * 24, 262)), 5, "white", 11 + i, smooth=False, a=.4 * a, col=(255, 170, 140))
    with at(c, x + 26 * lift + 14, y + 34 * lift + 18, s, r): body(c, True)
    with at(c, x, y - 20 * lift, s, r): body(c)
