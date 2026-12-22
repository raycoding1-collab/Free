"""Under the street: seven centuries of mud, what falls into it, what happens above it - and the summer of 1956."""
from engine import *
from glyphs import text
from beings import *
from world import *

MUDP = dict(sky=(20, 14, 12), sky2=(8, 6, 6), snow=(150, 130, 110), snowsh=(90, 74, 62), wall=(120, 98, 76), wallsh=(80, 60, 46), log=(74, 48, 32), logd=(34, 22, 17), lead=(70, 66, 64), gold=(190, 140, 64), win=(220, 150, 70), far=(40, 26, 20), ink=(12, 8, 7))

def mudfield(c, x0, y0, x1, y1, seed=0, top=(58, 38, 28), bot=(22, 15, 13), bits=60, bands=True):
    R = skia.Rect.MakeLTRB(x0, y0, x1, y1); c.drawRect(R, skia.Paint(Shader=lingrad((0, y0), (0, y1), [top, bot]))); c.save(); c.clipRect(R)
    if bands:
        n = max(2, int((y1 - y0) / 64))
        for i in range(n):
            yy = y0 + (i + .5) * (y1 - y0) / n; xs = np.linspace(x0 - 20, x1 + 20, 50); t = 14 + 20 * rnd(seed + i); a = yy + 15 * vn(xs / 260, seed + i * 3); q = np.vstack([np.stack([xs, a], 1), np.stack([xs, a + t + 9 * vn(xs / 140, seed + i)], 1)[::-1]])
            col = [(84, 56, 38), (14, 10, 9), (70, 44, 34), (98, 70, 46), (30, 20, 16)][int(rnd(seed + i * 5, 0, 4.99))]; paint(c, q, col, "mud", .6, a=.42)
    c.drawRect(R, tpaint("mud", .62, scale=1.2, ox=seed * 131)); c.drawRect(R, tpaint("brush", .30, scale=1.4, oy=seed * 77))
    for i in range(bits):
        x, y = rnd(seed + i * 3.3, x0, x1), rnd(seed + i * 5.1, y0 + 16, y1 - 16); k = int(rnd(seed + i * 7.7, 0, 6)); s = rnd(seed + i, .5, 1.25); r = rnd(seed + i * 2.2, -1.5, 1.5)
        with at(c, x, y, s, r):
            if k == 0: q = ell(0, 0, 13, 9, 14); paint(c, q, (108, 92, 78), "brush", .5); ink(c, q, 2.6, i, MUDP["ink"], smooth=False, closed=True, boil=0)
            elif k == 1:                                              # bone
                q = np.vstack([ell(-24, -4, 6, 6, 8, 1.2, 5), ell(24, -4, 6, 6, 8, 4.4, 7.4), ell(24, 5, 6, 6, 8, -1, 1.9), ell(-24, 5, 6, 6, 8, 1.3, 4.4)]); paint(c, q, (150, 130, 100), "brush", .5); ink(c, q, 2.6, i, MUDP["ink"], smooth=False, closed=True, boil=0)
            elif k == 2: line(c, P(-26, 0, 20, 4), 5, "ink", i, col=(104, 72, 46), boil=0)
            elif k == 3: q = spline(P(-12, 8, -10, -8, 2, -12, 12, -4, 10, 8), True); paint(c, q, (124, 78, 44), "brush", .5); ink(c, q, 2.4, i, MUDP["ink"], smooth=False, closed=True, boil=0); ink(c, P(-8, 4, 8, 4), 2, i, MUDP["ink"], boil=0)
            elif k == 4: q = P(-16, 8, -8, -10, 14, -6, 18, 9); paint(c, q, (132, 66, 42), "brush", .5); ink(c, q, 2.6, i, MUDP["ink"], smooth=False, closed=True, boil=0); ink(c, P(-10, -1, 15, 2), 2.4, i, (190, 130, 80), boil=0)
            else: line(c, spline(P(-10, 0, 0, -5, 12, 2)), 3, "ink", i, col=(134, 108, 70), boil=0)
    c.restore()

# ------------------------------------------------------------------ things that fall through the street
def _obj(c, q, col, seed=0, tx="brush", rim=1.0, lw=5):
    x0, y0 = q.min(0); x1, y1 = q.max(0); paint(c, q, col, tx, .7, shade_=lingrad((x0, y0), (x1, y1), [(255, 220, 160, .30 * rim), (0, 0, 0, 0), (0, 0, 0, .62)])); ink(c, q, lw, seed, MUDP["ink"], smooth=False, closed=True)
def comb(c):
    _obj(c, P(-118, -26, 118, -30, 122, 24, -116, 28), (190, 160, 112), 1, "wood")
    for i in range(23):
        x = -108 + i * 9.8; q = P(x, 24, x + 5.4, 24, x + 4.4, 92 - 6 * rnd(i), x + 1, 92 - 6 * rnd(i))
        if i not in (6, 7, 15): _obj(c, q, (178, 148, 104), i, None, lw=2.6)
    for i in range(13):
        x = -110 + i * 17.6; q = P(x, -26, x + 10, -26, x + 8, -78, x + 2, -78)
        if i != 9: _obj(c, q, (178, 148, 104), i + 30, None, lw=2.8)
    for i in range(7): x = -84 + i * 28; line(c, ell(x, -1, 9, 9, 12), 3.2, "ink", i, smooth=False, closed=True, col=(92, 60, 36)); c.drawCircle(x, -1, 2.6, fillp((92, 60, 36)))
def boot(c):
    q = spline(P(-58, -128, -50, -40, -72, 20, -62, 52, 0, 56, 84, 54, 128, 44, 122, 16, 60, -6, 26, -36, 34, -126, 0, -136), True); _obj(c, q, (128, 80, 50), 2)
    ink(c, spline(P(-66, 40, 0, 44, 122, 36)), 4, 3, (46, 26, 18)); ink(c, spline(P(-52, -96, -8, -88, 32, -96)), 5, 4, (196, 140, 80))
    for i in range(5): ink(c, P(8 + i * 11, -42 + i * 10, 24 + i * 10, -54 + i * 11), 3.6, i, (196, 140, 80))
    q = spline(P(92, 22, 116, 16, 124, 30, 104, 36), True); paint(c, q, MUDP["ink"], None)
def chesspiece(c):
    q = spline(P(-46, 88, -50, 60, -26, 44, -22, -4, -40, -22, -36, -52, -14, -66, -8, -92, 8, -92, 14, -66, 36, -52, 40, -22, 22, -4, 26, 44, 50, 60, 46, 88), False); _obj(c, q, (164, 116, 70), 3, "wood")
    for y, w in ((62, 44), (46, 26), (-6, 24), (-54, 30)): ink(c, P(-w, y, w, y), 4, y, (70, 42, 26))
def key(c):
    _obj(c, np.vstack([P(-10, -20, 10, -20, 10, 58, 46, 58, 46, 76, 28, 76, 28, 88, 46, 88, 46, 112, -10, 112)]), (120, 116, 104), 4); line(c, ell(0, -56, 36, 34, 22), 17, "ink", 5, smooth=False, closed=True, col=MUDP["ink"]); line(c, ell(0, -56, 36, 34, 22), 10, "ink", 5, smooth=False, closed=True, col=(128, 124, 110))
def worm(c, t, L=300):
    n = 30; u = np.linspace(0, 1, n); q = np.stack([-u * L * (1 + .10 * math.sin(t * 4)), np.sin(u * 9 + t * 4) * 15 * (.3 + u)], 1); A, B, _ = limb(q, [18, 32, 30, 31, 28, 30, 24, 8], 3); p = np.vstack([A, B[::-1]]); _obj(c, p, (186, 112, 100), 3)
    for i in range(6, len(A) - 4, 5): ink(c, P(A[i, 0], A[i, 1] * .8 + B[i, 1] * .2, B[i, 0], B[i, 1] * .8 + A[i, 1] * .2), 2.8, i, (120, 60, 56), a=.7)
    c.drawCircle(-6, -3, 4.5, fillp(MUDP["ink"])); 

# ------------------------------------------------------------------ folk for the frieze of centuries
def folk(c, x, y, s, col, ph=0.0, hat=0, face=1, amp=1.0, arm=.4, skin=(224, 172, 124), carry=None, seed=0, hatcol=UMBER, lean=0.05, long=True):
    with at(c, x, y, s * face, lean, s):
        u = ph * 2 * math.pi; b = -abs(math.sin(u)) * 5 * amp
        for sg in (-1, 1): f = math.sin(u + (sg > 0) * math.pi) * 20 * amp; q = limbpoly(P(sg * 6, -44, f, -5), [20, 15]); paint(c, q, UMBER, None); paint(c, spline(P(f - 9, -10, f - 10, 1, f + 19, 1, f + 15, -7), True), INK, None)
        q = spline(P(-19, -138 + b, -31, -90, -39, -26, 0, -22, 38, -27, 29, -90, 17, -138 + b, 0, -146 + b), True); cloth(c, q, col, 84, seed, w=4); ink(c, P(-31, -84 + b, 29, -84 + b), 5.5, seed, UMBER)
        c.drawCircle(3, -165 + b, 20, fillp(skin)); line(c, ell(3, -165 + b, 20, 21, 16), 3.6, "ink", seed, smooth=False, closed=True); c.drawCircle(11, -168 + b, 2.7, fillp(INK)); ink(c, P(10, -155 + b, 17, -156 + b), 2.8, 1)
        if hat == 0: q = spline(P(-20, -170 + b, -14, -194 + b, 6, -200 + b, 22, -188 + b, 25, -172 + b)); paint(c, q, hatcol, "brush", .5); ink(c, q, 3.6, 2, smooth=False, closed=True)
        elif hat == 1: q = spline(P(-24, -140 + b, -22, -178 + b, 2, -192 + b, 22, -178 + b, 12, -168 + b, 6, -146 + b, 12, -138 + b)); paint(c, q, hatcol, "brush", .5); ink(c, q, 3.6, 2, smooth=False, closed=True)
        elif hat == 2: q = P(-27, -178 + b, 33, -176 + b, 20, -181 + b, 18, -214 + b, -14, -214 + b, -15, -181 + b); paint(c, q, hatcol, "brush", .5); ink(c, q, 3.6, 2, smooth=False, closed=True)
        elif hat == 3: q = spline(P(12, -148 + b, 18, -128 + b, 6, -106 + b, -8, -124 + b, -10, -148 + b)); paint(c, q, (190, 180, 168), "brush", .5); ink(c, q, 3.2, 2, smooth=False)
        e = P(3, -120 + b)[0]; h = e + [math.cos(arm) * 50, math.sin(arm) * 50]; olimb(c, np.array([e, (e + h) / 2 + [0, 6], h]), [21, 20, 14], shade(col, .92), seed + 3, trot=20, skip=.3, lw=3.6); c.drawCircle(h[0], h[1], 7.5, fillp(skin))
        if carry == "log": q = P(-66, -156 + b, 96, -162 + b, 96, -138 + b, -66, -132 + b); paint(c, q, (150, 100, 58), "wood", .7); ink(c, q, 4, 5, smooth=False, closed=True); lognd(c, 98, -150 + b, 13, RED, 3)
        return h

def flame(c, x, y, s, t, seed=0):
    for k, (col, z) in enumerate((((196, 48, 28), 1.0), ((236, 128, 40), .72), ((252, 214, 110), .42))):
        w = 46 * z; h = 190 * z * (1 + .14 * math.sin(t * 9 + seed)); sw = 18 * math.sin(t * 6 + seed); q = spline(P(-w, 0, -w * .9, -h * .34, -w * .3 + sw * .3, -h * .55, -w * .2 + sw, -h, w * .28 + sw * .4, -h * .62, w * .5, -h * .74, w * .95, -h * .3, w, 0)); q = xf(q, x, y, s); paint(c, q, col, "brush", .5, trot=80)
        if k == 0: ink(c, q, 4, seed, smooth=False, a=.7)

def bell(c, x, y, s, r=0.0):
    with at(c, x, y, s, r):
        q = spline(P(-150, 0, -128, -40, -96, -110, -86, -200, -46, -252, 0, -262, 46, -252, 86, -200, 96, -110, 128, -40, 150, 0, 0, 16), True); paint(c, q, (168, 124, 62), "brush", .8, trot=70, shade_=lingrad((-140, 0), (150, 0), [(255, 236, 180, .4), (0, 0, 0, 0), (30, 10, 10, .6)])); ink(c, q, 6.5, 1, smooth=False, closed=True)
        for yy, w in ((-34, 126), (-60, 113), (-196, 86)): ink(c, spline(P(-w, yy, 0, yy + 10, w, yy)), 5, yy, UMBER)
        text(c, "ВѢЧЕ", 0, -150, 50, sty="ink", seed=2, boil=0, col=(90, 54, 26)); line(c, ell(0, -274, 26, 22, 16), 13, "ink", 2, smooth=False, closed=True, col=(110, 76, 40))

# ------------------------------------------------------------------ 1956 & after: litho-crayon world
def sil(c, q, col, tx="crayon", ta=.32, sh=None): return paint(c, q, col, tx, ta, shade_=sh)
def bighand(c, x, y, s, r=0.0, spread=1.0, skin=(222, 160, 118), sleeve=(228, 216, 190), count=0, a=1.0, curl=0.0):
    """a grown hand with exactly five fingers, reaching down. returns fingertips (local)"""
    tips = []
    with at(c, x, y, s, r):
        G_ = lingrad((-150, -100), (170, 200), [(255, 236, 206, .42), (0, 0, 0, 0), (120, 40, 40, .5)])
        q = limbpoly(P(-6, -140, -10, -330, -30, -760), [168, 196, 330]); paint(c, q, skin, "crayon", .22, shade_=G_); ink(c, q, 7, 1, smooth=False)
        q = limbpoly(P(-10, -330, -16, -470, -34, -900), [236, 262, 380]); paint(c, q, sleeve, "crayon", .28, shade_=lingrad((-150, 0), (170, 0), [(255, 255, 255, .3), (0, 0, 0, 0), (60, 50, 90, .5)])); ink(c, q, 7, 2, smooth=False, closed=True); ink(c, P(-132, -352, 112, -358), 5, 3)
        ang = [(-1.0, 168, -104, -34, 64), (-.32, 214, -76, 84, 60), (-.07, 244, -20, 100, 62), (.18, 222, 37, 94, 59), (.46, 170, 86, 66, 51)]
        for i, (an, L, bx, by, w) in enumerate(ang):
            aa = an * spread; d = np.array([math.sin(aa), math.cos(aa)]); p0 = P(bx, by)[0]; m = p0 + d * L * .52; t = p0 + d * L * (1 - .2 * curl) + [-(18 if i else -10) * curl, 0]; root = p0 - d * 60
            olimb(c, np.array([root, p0 + d * 10, m, t]), [w * 1.1, w * 1.06, w, w * .74], skin, 10 + i, "crayon", .22, 0, .34 if i else .30, 6.4, G_)
            tp = xf(spline(P(-w * .37, -2, -w * .33, w * .24, 0, w * .44, w * .33, w * .24, w * .37, -2)), t[0], t[1], 1, -aa); paint(c, tp, skin, 'crayon', .22, shade_=G_); ink(c, tp, 6.4, i + 40, smooth=False); ink(c, xf(spline(P(-w * .16, w * .04, 0, w * .16, w * .16, w * .04)), t[0], t[1], 1, -aa), 3, i, smooth=False, a=.35)
            for kk in (-34, 40): kp = m + d * kk; ink(c, np.array([kp + [d[1] * w * .26, -d[0] * w * .26], kp - [d[1] * w * .26, -d[0] * w * .26]]), 3, i + kk, a=.5)
            tips.append(t + d * 46)
        pm = spline(P(-74, -170, -104, -86, -110, 40, -66, 112, 20, 122, 92, 96, 112, 10, 92, -90, 66, -170), True); paint(c, pm, skin, "crayon", .22, shade_=G_)
        ink(c, spline(P(-90, -196, -92, -150, -112, -104, -134, -82)), 6.4, 4, smooth=False); ink(c, spline(P(76, -196, 78, -150, 98, -80, 112, 0, 108, 44)), 6.4, 5, smooth=False)
        for q in (P(-50, 40, -10, 66, 70, 40), P(-70, -10, -8, 10, 84, -14), P(-84, -40, -40, -20, -22, 60)): ink(c, spline(q), 4, 6, smooth=False, a=.42)
        lit = [P(math.cos(r) * (p[0]) - math.sin(r) * p[1], math.sin(r) * p[0] + math.cos(r) * p[1])[0] * s + [x, y] for p in tips]
    return lit

FOLKS = [  # the readers: skin, hair, style, top colour, ground, extra
    dict(sk=(232, 178, 136), hr=(120, 74, 44), st="scarf", top=(236, 226, 200), bg=SKY56, sc=(196, 70, 50)),
    dict(sk=(238, 192, 154), hr=(214, 210, 200), st="bald", top=(92, 98, 96), bg=(206, 186, 140), gl=1, bd=1),
    dict(sk=(238, 190, 150), hr=(178, 98, 44), st="braids", top=(70, 48, 40), bg=TEAL, kid=1, bow=1),
    dict(sk=(150, 96, 64), hr=(34, 24, 24), st="afro", top=(224, 160, 54), bg=(108, 60, 76)),
    dict(sk=(236, 196, 150), hr=(30, 26, 32), st="bob", top=(66, 92, 134), bg=(228, 200, 168), gl=1),
    dict(sk=(222, 168, 124), hr=(58, 38, 30), st="short", top=(116, 132, 92), bg=(208, 116, 74), bd=2),
    dict(sk=(196, 138, 96), hr=(28, 20, 22), st="hijab", top=(58, 110, 116), bg=(226, 206, 160), sc=(58, 110, 116)),
    dict(sk=(242, 200, 166), hr=(224, 186, 110), st="bowl", top=(178, 60, 44), bg=(92, 128, 140), kid=1),
    dict(sk=(120, 78, 54), hr=(214, 208, 204), st="bun", top=(142, 62, 80), bg=(196, 172, 108), gl=1),
    dict(sk=(230, 180, 138), hr=(84, 56, 44), st="long", top=(44, 50, 64), bg=(168, 92, 84)),
    dict(sk=(206, 150, 108), hr=(24, 20, 22), st="cap", top=(218, 212, 196), bg=(74, 100, 96), sc=(206, 82, 52), kid=1),
    dict(sk=(238, 188, 150), hr=(196, 192, 188), st="bob", top=(98, 74, 106), bg=(220, 176, 92), sc=None),
    dict(sk=(104, 66, 46), hr=(20, 16, 18), st="puffs", top=(238, 196, 88), bg=(66, 116, 128), kid=1),
    dict(sk=(236, 186, 144), hr=(168, 84, 40), st="short", top=(60, 76, 110), bg=(224, 210, 178), bd=1),
    dict(sk=(216, 162, 116), hr=(40, 28, 28), st="scarf", top=(120, 40, 48), bg=(150, 160, 116), sc=(226, 176, 72)),
]
def portrait(c, x, y, s, k, look=(0, .7), blink=0.0, mouth=0.0, smile=.5, halo=None, tilt=0.0, brow=0.0, tears=0.0, lit=None, bust=True):
    """front-facing reader. face ~200 high at s=1; origin = middle of face. mouth 0..1 = speaking"""
    d = FOLKS[k % len(FOLKS)]; sk, hr = d["sk"], d["hr"]; kid = d.get("kid", 0); hw = 74 if not kid else 80; hh = 104 if not kid else 92; hd_ = shade(hr, .62); st = d["st"]
    with at(c, x, y, s, 0):
        if halo: c.drawCircle(0, -12, 170, fillp(halo)); c.drawCircle(0, -12, 170, tpaint("brush", .5, rot=30)); line(c, ell(0, -12, 170, 170, 60), 6, "red", 3, smooth=False, closed=True); line(c, ell(0, -12, 155, 155, 60), 2.6, "ink", 4, smooth=False, closed=True, a=.4)
        if bust:
            q = spline(P(-50, 104, -132, 136, -176, 210, -190, 420, 190, 420, 176, 210, 132, 136, 50, 104), True); sil(c, q, d["top"], sh=lingrad((-170, 100), (180, 300), [(255, 246, 220, .24), (0, 0, 0, 0), (20, 10, 40, .42)])); ink(c, q, 6, 3, smooth=False, closed=True)
            nk = P(-34, 70, 34, 70, 42, 142, 0, 172, -42, 142); paint(c, nk, shade(sk, .84), "crayon", .2); ink(c, spline(P(-46, 126, -20, 160, 0, 172, 20, 160, 46, 126)), 5, 4, smooth=False)
        c.save(); c.rotate(math.degrees(tilt))
        if st in ("long",): q = spline(P(-80, -60, -108, 40, -112, 180, -60, 190, 60, 190, 112, 180, 108, 40, 80, -60, 0, -130), True); sil(c, q, hd_); ink(c, q, 5.4, 5, smooth=False, closed=True)
        if st == "afro": a = np.linspace(0, 2 * math.pi, 26, endpoint=False); q = spline(np.stack([np.cos(a) * (128 + 8 * np.sin(a * 13)), -34 + np.sin(a) * (120 + 8 * np.sin(a * 11))], 1), True); sil(c, q, hr, ta=.5); ink(c, q, 5.4, 5, smooth=False, closed=True)
        if st == "puffs":
            for sx in (-1, 1): q = spline(ell(sx * 92, -84, 52, 50, 14) + rnd(3), True); sil(c, q, hr, ta=.5); ink(c, q, 5, 5, smooth=False, closed=True)
        if st == "bun": q = ell(0, -138, 42, 36, 18); sil(c, q, hr); ink(c, q, 5, 5, smooth=False, closed=True)
        if st == "braids":
            for sx in (-1, 1):
                for j in range(5): q = ell(sx * (88 + 5 * math.sin(j)), 30 + j * 27, 17 - j, 17, 12); sil(c, q, hr); ink(c, q, 4, j, smooth=False, closed=True)
                for w in (-1, 1): q = P(sx * 90, 164, sx * 90 + w * 32, 146, sx * 90 + w * 34, 184); paint(c, q, (244, 238, 224), None); ink(c, q, 4, 3, smooth=False, closed=True)
        if st in ("bob", "bowl"): q = spline(P(-86, 50 if st == "bob" else 20, -104, -20, -84, -96, 0, -134, 84, -96, 104, -20, 86, 50 if st == "bob" else 20, 40, 60, -40, 60), True); sil(c, q, hd_); ink(c, q, 5.4, 5, smooth=False, closed=True)
        if st == "hijab": q = spline(P(-104, -20, -92, -100, 0, -140, 92, -100, 104, -20, 112, 90, 150, 190, 0, 240, -150, 190, -112, 90), True); sil(c, q, shade(d["sc"], 1.12), sh=lingrad((-100, -100), (120, 150), [(255, 255, 240, .25), (0, 0, 0, 0), (0, 0, 30, .45)])); ink(c, q, 5.6, 5, smooth=False, closed=True)
        if st == "scarf": q = spline(P(-92, 40, -106, -30, -84, -108, 0, -138, 84, -108, 106, -30, 92, 40, 40, 112, 0, 122, -40, 112), True); sil(c, q, shade(d["sc"], .8)); ink(c, q, 5.6, 5, smooth=False, closed=True)
        if st not in ("hijab", "scarf", "bob", "long", "bowl", "afro"):
            for sx in (-1, 1): e = ell(sx * (hw + 5), 2, 12, 21, 12); paint(c, e, shade(sk, .9), "crayon", .2); ink(c, e, 4.4, 6, smooth=False, closed=True)
        f = spline(P(-hw, -40, -hw - 2, 6, -hw * .82, hh * .52, -hw * .42, hh * .92, 0, hh, hw * .42, hh * .92, hw * .82, hh * .52, hw + 2, 6, hw, -40, hw * .62, -84, 0, -100, -hw * .62, -84), True)
        paint(c, f, sk, "crayon", .18, shade_=lingrad((-hw, -60), (hw, 80), [(255, 240, 214, .34), (0, 0, 0, 0), (120, 30, 50, .40)])); ink(c, f, 5.6, 7, smooth=False, closed=True)
        for sx in (-1, 1): c.drawPath(path_of(ell(sx * 44, 34, 24, 19, 16)), skia.Paint(AntiAlias=True, Shader=radgrad((sx * 44, 34), 24, [(216, 74, 54, .42), (216, 74, 54, 0)])))
        if lit: c.drawPath(path_of(f), skia.Paint(AntiAlias=True, Shader=lingrad((0, 110), (0, -60), [(*lit[:3], lit[3]), (*lit[:3], 0)])))
        ez = 1.12 if kid else .92
        for sx in (-1, 1):
            ex, ey = sx * 31, 0; w, h = 21 * ez, 12.6 * ez * (1 - .93 * blink)
            up = 1 - .5 * clamp(look[1]); al = spline(P(ex - w, ey + 1, ex - w * .4, ey - h * up, ex + w * .4, ey - h * up, ex + w, ey + 1, ex + w * .4, ey + h * .82, ex - w * .4, ey + h * .82), True)
            if blink < .85: c.save(); c.clipPath(path_of(al), True); c.drawPath(path_of(al), fillp((252, 246, 232))); ix, iy = ex + look[0] * 9, ey + look[1] * 7.5; c.drawCircle(ix, iy, 10.5 * ez, fillp(shade(hr, .7) if sum(hr) < 420 else (80, 104, 116))); c.drawCircle(ix, iy, 5.6 * ez, fillp((18, 12, 12))); c.drawCircle(ix - 3.6, iy - 4.2, 3.2 * ez, fillp((255, 252, 240))); c.restore()
            ink(c, spline(P(ex - w - 2, ey + 3, ex - w * .4, ey - h * up - 1, ex + w * .4, ey - h * up - 1, ex + w + 3, ey + 2)), 5.2, 8 + sx, smooth=False); by = ey - 27 - brow * 8
            ink(c, spline(P(ex - 21, by + 5 + sx * brow * -3, ex, by - 3, ex + 21, by + 5 + sx * brow * 3)), 5.6 if not d.get("bd") else 7, 10 + sx, hd_ if sum(hr) < 500 else (120, 112, 106), smooth=False)
        ink(c, spline(P(2, -2, 6, 20, 11, 31, 2, 37, -6, 34)), 4.2, 11, smooth=False)
        if d.get("bd"):
            q = spline(P(-hw * .92, 20, -hw * .74, 50, -34, 47, 0, 43, 34, 47, hw * .74, 50, hw * .92, 20, hw * .78, hh * .66, hw * .3, hh * 1.14, 0, hh * (1.3 if d["bd"] == 1 else 1.12), -hw * .3, hh * 1.14, -hw * .78, hh * .66), True); sil(c, q, hr, ta=.45); ink(c, q, 5, 12, smooth=False, closed=True)
            for i in range(7): ink(c, P(-36 + i * 12, 78, -30 + i * 10, 104), 2.8, i, hd_, a=.7)
        my = 62
        if mouth > .08: q = ell(0, my, 17 + 4 * smile, 4 + 11 * mouth, 16); paint(c, q, (98, 24, 26), None); ink(c, q, 4.4, 13, smooth=False, closed=True)
        else: ink(c, spline(P(-21, my - 5 * smile, -8, my + 4 * smile, 8, my + 4 * smile, 21, my - 5 * smile)), 5, 13, smooth=False)
        if st in ("short", "bald", "cap", "long", "bun", "puffs", "braids", "bob", "bowl"):
            if st == "bald": q = None; [ink(c, spline(P(sx * hw, -44, sx * (hw + 8), -20, sx * (hw + 2), 6)), 13, 14, hr, smooth=False) for sx in (-1, 1)]; line(c, spline(P(-40, -74, -10, -86, 16, -84)), 6, "white", 3, smooth=False, a=.5)
            elif st in ("bob", "bowl"): q = np.vstack([spline(P(-hw - 6, 0, -hw + 6, -40, -40, -44, 0, -42, 40, -46, hw - 6, -40, hw + 6, 0)), spline(P(hw + 18, -40, 70, -108, 0, -134, -70, -108, -hw - 18, -40))])
            elif st == "long": q = np.vstack([spline(P(-hw - 8, 30, -hw + 2, -30, -18, -76, 4, -84, 30, -70, hw - 2, -30, hw + 8, 30)), spline(P(hw + 24, -20, 74, -104, 0, -130, -74, -104, -hw - 24, -20))])
            else: q = np.vstack([spline(P(-hw - 4, -14, -hw + 8, -46, -30, -64, 10, -58, 44, -66, hw - 8, -44, hw + 4, -14)), spline(P(hw + 8, -56, 62, -112, 0, -128 if st == "short" else -122, -62, -112, -hw - 8, -56))])
            if q is not None:
                sil(c, q, hr, ta=.4, sh=lingrad((-80, -120), (80, -10), [(255, 240, 214, .28), (0, 0, 0, 0), (10, 0, 20, .4)])); ink(c, q, 5.4, 15, smooth=False, closed=True)
                for i in range(7): kx = -60 + i * 20; ink(c, spline(P(kx * .4, -122, kx * .9, -90, kx * 1.02, -58)), 2.6, 20 + i, hd_, smooth=False, a=.6)
        if st == "afro": q = np.vstack([spline(P(-hw - 6, 0, -hw + 8, -44, -30, -62, 10, -60, 44, -62, hw - 8, -44, hw + 6, 0)), spline(P(hw + 20, -50, 66, -106, 0, -120, -66, -106, -hw - 20, -50))]); sil(c, q, hr, ta=.5)
        if st == "cap": q = spline(P(-hw - 8, -42, -78, -96, -20, -130, 40, -126, 84, -88, hw + 8, -42, 0, -56)); sil(c, q, d["sc"], sh=lingrad((-80, -120), (80, -30), [(255, 240, 214, .3), (0, 0, 0, 0), (30, 0, 20, .4)])); ink(c, q, 5.4, 16, smooth=False, closed=True); q = spline(P(-40, -52, 20, -66, 96, -48, 116, -28, 40, -40, -30, -38), True); sil(c, q, shade(d["sc"], .74)); ink(c, q, 5, 17, smooth=False, closed=True)
        if st == "scarf":
            q = np.vstack([spline(P(-hw - 6, 30, -hw + 4, -36, -34, -66, 0, -72, 34, -66, hw - 4, -36, hw + 6, 30)), spline(P(hw + 24, -10, 88, -92, 0, -140, -88, -92, -hw - 24, -10))]); sil(c, q, d["sc"], sh=lingrad((-90, -120), (90, 0), [(255, 236, 210, .32), (0, 0, 0, 0), (40, 0, 20, .42)])); ink(c, q, 5.6, 15, smooth=False, closed=True)
            for i in range(9): c.drawCircle(-84 + i * 21, -98 - 16 * math.cos((i - 4) * .42) + (i % 2) * 16, 5.5, fillp((250, 238, 214)))
            for w in (-1, 1): q = spline(P(0, 106, w * 40, 116, w * 54, 152, w * 14, 132), True); sil(c, q, d["sc"]); ink(c, q, 5, 18, smooth=False, closed=True)
        if st == "hijab": q = np.vstack([spline(P(-hw + 2, 60, -hw - 2, 0, -60, -56, 0, -76, 60, -56, hw + 2, 0, hw - 2, 60)), spline(P(100, 40, 106, -30, 88, -98, 0, -136, -88, -98, -106, -30, -100, 40))]); sil(c, q, shade(d["sc"], 1.12), ta=.25); ink(c, q[:len(q) // 2 + 6], 5, 18, smooth=False)
        if d.get("bow"): pass
        if d.get("gl"):
            for sx in (-1, 1): line(c, ell(sx * 32, 2, 27, 24, 24), 5.4, "ink", 19, smooth=False, closed=True, col=(52, 34, 30)); c.drawPath(path_of(ell(sx * 32, 2, 25, 22, 20)), fillp((255, 255, 255), .12)); line(c, P(sx * 32 - 12, -8, sx * 32 - 2, -15), 4, "white", 2, a=.7)
            ink(c, spline(P(-6, -1, 0, -5, 6, -1)), 5, 20, (52, 34, 30), smooth=False)
        c.restore()
