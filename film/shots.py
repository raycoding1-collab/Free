"""I AM A WILD BEAST - the film, shot by shot. 96 BPM: 1 beat = 15 frames, 1 bar = 60 frames = 2.5 s."""
from deep import *
from glyphs import strokes_of, layout, glyph, text
BAR, BEAT = 2.5, .625
REG = {"caps": set(), "strokes": {}}; CUR = [None]
def on2(t): return math.floor(t * 12 + 1e-6) / 12
def cap(c, txt, t, a, b, y=930, size=58, sty="bark", x=W / 2, align="c", seed=None, col=None, sp=.052, al=1.0, wonk=1.0, w=None):
    """narration, scratched by the beast itself"""
    sd = seed if seed is not None else sum(map(ord, txt)) % 97; dur = min(len(txt) * sp, (b - a) * .55); REG["caps"].add((CUR[0], txt, a, b, round(dur, 3)))
    if t < a or t > b: return
    text(c, txt, x, y, size, prog=(t - a) / dur, sty=sty, align=align, seed=sd, a=al * (1 - ss(seg(t, b - .35, b))), col=col, wonk=wonk, w=w)
def play(c, S, t, a, b, sty="bark", hand=True, key=0, sleeve=CINNABAR, hs=1.0, **k):
    """scratch a drawing on over [a,b] with the child's hand following the point"""
    REG["strokes"][(CUR[0], key)] = (a, b, [(L, pz) for *_, L, pz in S.s])
    tip, dn = S.draw(c, seg(t, a, b), sty, **k); return tip, dn

_HB = {}
def hand(c, key, tf, t, T, sc=1.9, rot=.05, lift=.6):
    """The arm glides, the fingers scribble: the hand follows a smoothed copy of the point's path tf(t) -> (xy, down), the stylus reaches the real one."""
    if key not in _HB:
        g = np.arange(-.6, T + .6, 1 / 48); q = [tf(clamp(x, 0, T)) for x in g]; p = np.array([a for a, _ in q]); up = np.array([0. if b else 1. for _, b in q])
        def sm(v, sig): k = np.exp(-.5 * (np.arange(-30, 31) / 48 / sig) ** 2); k /= k.sum(); return np.convolve(np.pad(v, 30, mode="edge"), k, "valid")
        _HB[key] = g, np.stack([sm(p[:, 0], .19), sm(p[:, 1], .19)], 1), sm(up, .05)
    g, b, up = _HB[key]; tip = np.asarray(tf(t)[0]); h = np.array([np.interp(t, g, b[:, 0]), np.interp(t, g, b[:, 1])]); o = tip - h; m = float(np.hypot(*o)) + 1e-6; h = tip - o * (112 * math.tanh(m / 112) / m); s = sc(t) if callable(sc) else sc
    stylus_hand(c, h[0], h[1], s, rot * math.sin(h[0] * .008) + rot * .7 * math.sin(h[1] * .011), lift=lift * float(np.interp(t, g, up)), pt=tip)

def snow(c, t, n=120, seed=0, col=(255, 252, 244), v=90, wind=-30, r=(1.5, 5), a=.9, w=W, h=H, x0=0, y0=0):
    p = fillp(col, a)
    for i in range(n):
        k = rnd(seed + i * 1.7, .5, 1.3); x = (rnd(seed + i * 3.1) * (w + 200) + wind * t * k + 26 * math.sin(t * 1.1 + i)) % (w + 200) - 100; y = (rnd(seed + i * 5.3) * (h + 60) + v * t * k) % (h + 60) - 30
        c.drawCircle(x0 + x, y0 + y, lerp(*r, rnd(seed + i * 7.9)) * k, p)
def motes(c, t, n=40, seed=0, col=PALEGOLD, a=.4, v=-8):
    for i in range(n): x = (rnd(seed + i * 3.1) * W + 24 * math.sin(t * .5 + i)) % W; y = (rnd(seed + i * 5.3) * H + v * t * rnd(i, .5, 1.5)) % H; c.drawCircle(x, y, rnd(seed + i, 1.0, 2.8), fillp(col, a * (.5 + .5 * math.sin(t * 1.3 + i * 2))))

def barkground(c, x=0, y=0, z=1.0, sc=1.15): 
    c.drawRect(SCR, tpaint("bark", 1, scale=sc * z, ox=W / 2 - x * z, oy=H / 2 - y * z))
def roomlight(c, t, k=1.0, pane=True, warm=(255, 226, 178)):
    """daylight through a small window, with the shadows of falling snow crossing the bark"""
    wash(c, (112, 66, 44), .34 * k, skia.BlendMode.kMultiply)
    if pane:
        with at(c, 700, 460, 1, -.16):
            for (x, y, w, h) in ((-560, -430, 520, 390), (0, -430, 520, 390), (-560, 0, 520, 390), (0, 0, 520, 390)):
                p = skia.Paint(AntiAlias=True, Shader=lingrad((x, y), (x + w, y + h), [(*warm, .40 * k), (*warm, .20 * k)]), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)); p.setBlendMode(skia.BlendMode.kSoftLight); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
                p.setAlphaf(.55); p.setBlendMode(skia.BlendMode.kScreen); p.setShader(lingrad((x, y), (x + w, y + h), [(*warm, .16 * k), (*warm, .05 * k)])); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
            pp = fillp((70, 34, 18), .17 * k, blur=5)
            for i in range(26): x = (rnd(i * 3.3) * 1100 - 30 * t) % 1100 - 570; y = (rnd(i * 5.9) * 860 + 78 * t * rnd(i, .7, 1.3)) % 860 - 440; c.drawCircle(x, y, rnd(i, 5, 11), pp)
    vign(c, .5 * k, (40, 14, 6))
def vign(c, a=.5, col=(20, 8, 6), r=1180, y=H / 2): c.drawRect(SCR, skia.Paint(Shader=radgrad((W / 2, y), r, [(*col, 0), (*col, 0), (*col, a)], [0, .5, 1])))

def brushwipe(c, k, col, seed=0, tx="tempera", ang=-.12):
    """paint floods the frame in broad strokes"""
    if k <= 0: return
    c.save(); c.translate(W / 2, H / 2); c.rotate(ang)
    n = 9
    for i in range(n):
        j = [4, 2, 6, 0, 8, 3, 5, 1, 7][i]; q = clamp(k * 2.2 - i * .14); q = eo(q, 2)
        if q <= 0: continue
        y = -760 + j * 170; d = 1 if j % 2 else -1; x0 = -1300 * d; x1 = x0 + 2700 * d * q; yy = np.linspace(-112, 112, 26); e = 60 * vn(np.arange(26) * 1.3, seed + j) + 40 * (np.arange(26) % 2) * (1 if q < 1 else 0)
        P_ = np.vstack([np.stack([np.full(26, x0), y + yy], 1), np.stack([x1 + d * e, y + yy], 1)[::-1]]); pa = path_of(P_); c.drawPath(pa, fillp(col)); c.drawPath(pa, tpaint(tx, .8, scale=1.3, ox=j * 211))
    c.restore()

# =========================================================================================== ACT I
ABC1 = strokes_of("АБВГДЕЖЅЗИ", 180, 330, 300, w=25, seed=21, track=.24, pause=150)
def droopy():
    S = Strokes()
    for q, w, sd, L, pz in ABC1.s:
        k = clamp((q[:, 0].mean() - 1500) / 1600); c0 = q.mean(0); q2 = xf(q - c0, c0[0], c0[1] + 90 * k * k, 1 - .22 * k, .16 * k * k); S.add(q2, w, smooth=False, seed=sd, pause=pz)
    return S
ABC1 = droopy()
def A1(c, t, T):
    k = seg(t, .9, 11.6); x = lerp(560, 2050, ss(k) * .5 + k * .5); z = lerp(1.32, .92, ss(seg(t, 4, 11.5))); y = lerp(500, 640, ss(seg(t, 5, 11)))
    barkground(c, x, y, z)
    with cam(c, x, y, z):
        play(c, ABC1, t, .7, 11.7, boil=.5)
        def tf(u): p, dn = ABC1.tip_at(seg(u, .7, 11.7)); return p + np.array([500, 600]) * (1 - eo(seg(u, 0, .7))), dn
        hand(c, "A1", tf, t, T)
    roomlight(c, t)
    cap(c, "IT WAS SUPPOSED", t, 6.4, 12.1, 790, 70, x=110, align="l"); cap(c, "TO BE THE ALPHABET.", t, 7.3, 12.1, 906, 70, x=110, align="l")
    fade(c, 1 - ss(seg(t, .5, 2.4)))

BX, BY, BS = 700, 910, 1.5
def _beast_strokes():
    """body, neck, head ... legs, tail - and the eye last of all, so that it wakes when it can see"""
    p = beast(wd=6.4); tf = lambda q: xf(q, BX, BY, BS); S = Strokes()
    for k in (3, 6, 10, 9, 8, 7, 1, 2, 4, 5, 0): [S.add(tf(q), w, smooth=False, closed=cl, pause=44) for q, w, cl in (p[k][1][:2] if k == 10 else p[k][1])]
    S.s[-1] = S.s[-1]; [S.add(tf(q), w, smooth=False, closed=cl, pause=260 if i == 0 else 120) for i, (q, w, cl) in enumerate(p[10][1][2:4])]
    return S, p
BST, BPARTS = _beast_strokes()
for i in range(len(BST.s)): BST.s[i] = (*BST.s[i][:1], BST.s[i][1] * BS, *BST.s[i][2:])
ABCROW = strokes_of("АБВГДЕЖЅЗИ", 120, -190, 200, w=17, seed=21, track=.24)
def A2(c, t, T):
    z = lerp(1.28, .96, sss(seg(t, 1.5, 10.5))); x = lerp(1150, 960, sss(seg(t, 1, 9))); y = lerp(560, 540, ss(seg(t, 0, 9)))
    barkground(c, x, y, z)
    with cam(c, x, y, z):
        ABCROW.draw(c, 1, boil=.5)
        def tf(u):       # bored: tap, tap ... then an idea
            if u >= 2.6: return BST.tip_at(seg(u, 2.6, 12.3))
            q = P(1230, 620)[0] + [math.sin(u * 1.4) * 14, 0]; tp = max(0, math.sin((u - .3) * 2 * math.pi / BEAT * .5)) if .3 < u < 2.0 else 0; return q + (BST.s[0][0][0] - q) * ss(seg(u, 2.0, 2.6)) - [0, 34 * tp], tp < .3 and u < 2.0
        if t < 2.6:
            for i in range(2):
                if t > .62 + i * 1.25: c.drawCircle(1230 + i * 24, 618 + i * 9, 5, fillp((54, 27, 12), .9))
        else: play(c, BST, t, 2.6, 12.3, boil=1.0)
        hand(c, "A2", tf, t, T)
    roomlight(c, t + 12.5)
    cap(c, "BUT THERE WAS", t, .5, 5.4, 150, 70, x=110, align="l"); cap(c, "ROOM LEFT OVER.", t, 1.3, 5.4, 266, 70, x=110, align="l")

ZV = strokes_of("Ѧ ЗВѢРЕ", 1130, 150, 112, w=13, seed=5, track=.22, pause=60)
def A3(c, t, T):
    z = lerp(.96, 1.06, sss(seg(t, 3.2, 7.4))); x = lerp(960, 930, sss(seg(t, 3, 7))); y = lerp(540, 560, ss(seg(t, 3, 7)))
    barkground(c, x, y, z); u = on2(t)
    bl = 1 if (3.75 < t < 3.9 or 4.15 < t < 4.3) else 0; lk = (0, 0) if t < 4.4 else (-1, .1) if t < 4.9 else (1, -.6) if t < 5.6 else (.2, .5)
    wake = ss(seg(u, 4.4, 5.2)); inh = ss(seg(u, 5.7, 6.5)); ro = eo(seg(u, 6.62, 6.95), 2)
    with cam(c, x, y, z):
        ABCROW.draw(c, 1, boil=.5)
        with at(c, BX, BY, BS): draw(c, beast(blink=bl, look=lk, tail=wake * math.sin(u * 7) * .5, head=-.16 * wake * (u < 5.6) + .16 * inh - .12 * ro, neck=-.16 * inh + .10 * ro, squash=inh * (1 - ro) * .8, ears=.8 * inh * (1 - ro), mouth=ro, breath=ro * 1.15, wd=6.4), "line", boil=1.0 + 1.5 * ro)
        play(c, ZV, t, .15, 3.0, boil=.6)
        def tf(u): p, dn = ZV.tip_at(seg(u, .15, 3.0)); return p + np.array([900, 700]) * ei(seg(u, 3.0, 3.6), 2), dn
        if t < 3.75: hand(c, "A3", tf, t, T)
    roomlight(c, t + 25, 1 - .3 * ro)

def TT(c, t, T):
    wash(c, CINNABAR); c.drawRect(SCR, tpaint("tempera", .9, scale=1.4)); u = on2(t); sh = (1 - seg(t, 0, .5)) ** 2 * 16
    c.save(); c.translate(sh * math.sin(t * 90), sh * math.cos(t * 77))
    for i in range(22):                        # the roar, as rays
        an = -1.0 + i * .095; k = eo(seg(t, 0, .7)); p0 = P(640, 560)[0]; d = np.array([math.cos(an), math.sin(an)]); r0, r1 = 200 + 1500 * k * rnd(i, .1, .5), 260 + 1700 * k * rnd(i + 5, .6, 1)
        line(c, np.array([p0 + d * r0, p0 + d * r1]), 12, "ink", i, False, col=CINNABAR_D, a=.55)
    with at(c, 370, 1000, 1.22): draw(c, beast(head=-.42 + .03 * math.sin(u * 40) * (t < 1.6), mouth=1 - .5 * ss(seg(t, 1.6, 2.4)), breath=1.2 * (1 - ss(seg(t, 1.6, 2.2))), tail=math.sin(u * 8) * .4, neck=.08), "cut", shadow=(16, 22, .4, 3))
    per = lambda i, k, n: (3 * math.sin(u * 31 + k) * (t < 1.4), 3 * math.cos(u * 27 + k * 2) * (t < 1.4), 0, 1)
    text(c, "I AM A", 1340, 340, 128, prog=seg(t, .04, .5), sty="white", seed=3, w=20, per=per); text(c, "WILD BEAST", 1340, 540, 140, prog=seg(t, .3, 1.15), sty="white", seed=8, w=22, per=per)
    c.restore(); vign(c, .45, (60, 0, 0)); fade(c, ss(seg(t, T - .35, T)))

# =========================================================================================== THE CITY
def city_layers(pal, nm):
    def far(k):
        k.drawCircle(1500, 330, 190, fillp(pal["gold"], .95)); k.drawCircle(1500, 330, 190, tpaint("brush", .6, rot=20)); [line(k, ell(1500, 330, r, r, 80), 3, "ink", r, False, True, col=pal["sky2"], boil=0, a=.5) for r in (176, 160)]
        cathedral(k, 1180, 700, .95, pal)
        for i, (x, y) in enumerate(((560, 700), (690, 690), (420, 706), (1760, 700), (1880, 706), (220, 706), (90, 700))): izba(k, x, y, 104, 58, pal, 20 + i, side=1 if i % 2 else -1)
        hill(k, -100, W + 400, 692, 20, pal, 3, 1100)
    def mid(k):
        for a in ((330, 810, 270, 170, 1, 1), (740, 830, 210, 120, 2, -1), (1660, 850, 290, 170, 3, -1), (1320, 822, 190, 110, 6, 1)): izba(k, a[0], a[1], a[2], a[3], pal, a[4], side=a[5])
        birch(k, 80, 880, 720, 40, pal, 5); birch(k, 1850, 900, 780, 46, pal, 9); hill(k, -100, W + 400, 856, 22, pal, 8, 1300)
    return cached(nm + "far", W + 300, 1200, far, 1.5), cached(nm + "mid", W + 300, 1200, mid, 1.5)
def skyc(c, pal, k=.8, sc=1.3): wash(c, pal["sky"]); c.drawRect(SCR, tpaint("tempera", k, scale=sc)); c.drawRect(SCR, skia.Paint(Shader=lingrad((0, 0), (0, 760), [(*pal["sky2"], .85), (*pal["sky2"], 0)])))
def crows(c, t, n=7, x=900, y=240, col=INK, s=1.0):
    for i in range(n):
        xx = x + (rnd(i * 3) - .5) * 700 + 46 * t * rnd(i, .7, 1.4); yy = y + (rnd(i * 7) - .5) * 200 + 14 * math.sin(t * 2 + i); f = math.sin(on2(t) * 11 + i * 2) * 15; k = s * rnd(i + 9, .7, 1.2)
        line(c, spline(P(xx - 30 * k, yy - f * k, xx - 12 * k, yy - 8 * k, xx, yy + 3 * k, xx + 12 * k, yy - 8 * k, xx + 30 * k, yy - f * k)), 7 * k, "ink", i, False, col=col)
def B1(c, t, T):
    far, mid = city_layers(RED, "r"); k = t / T; push = sss(seg(t, 2.4, T)) ; z = 1.0 + .10 * k + 5.2 * ei(push, 3); px, py = 330 * 1.0, 722
    skyc(c, RED); fx, fy = lerp(W / 2, px, eo(push, 2)), lerp(H / 2, py, eo(push, 2))
    with cam(c, lerp(W / 2, fx, .5), lerp(H / 2, fy, .5), 1 + (z - 1) * .42): drawimg(c, far, 0, 0, 1 / 1.5); crows(c, t, 7, 640, 230)
    with cam(c, fx, fy, z):
        drawimg(c, mid, 0, 0, 1 / 1.5)
        for i, (x, s, col, ht, f) in enumerate(((980, .56, CINNABAR, 1, -1), (1100, .6, MALACHITE, 0, -1), (560, .6, OCHRE, 0, 1), (1480, .58, AZURITE, 3, 1))): folk(c, x + f * t * 26, 900 + 8 * (i % 3), s, col, on2(t) * 1.3 + i * .3, ht, f, seed=i)
        for i, (x, y) in enumerate(((326, 560), (744, 672), (1664, 600), (1322, 652))): smoke(c, x + 34, y - 22, .72, t + i, RED["snow"], .85, i)
        logstreet(c, -100, W + 200, 985, RED, 3)
    snow(c, t, 150, 1, v=120, a=.95)
    cap(c, "NOVGOROD,", t, .5, 5.2, 96, 78, "white", 130, "l"); cap(c, "ABOUT 1260.", t, 1.1, 5.2, 222, 78, "white", 130, "l"); vign(c, .42, (60, 0, 0)); fade(c, 1 - ss(seg(t, 0, .4))); fade(c, ss(seg(t, T - .45, T)), GOLD)

# =========================================================================================== THE DESK (as an icon)
def deskbg(k):
    k.drawRect(SCR, fillp((222, 160, 62))); k.drawRect(SCR, tpaint("tempera", .75, scale=1.2)); k.drawRect(SCR, skia.Paint(Shader=radgrad((W / 2, 430), 1100, [(255, 226, 150, .55), (0, 0, 0, 0), (120, 50, 20, .55)], [0, .5, 1])))
    for x0, x1 in ((150, 930), (990, 1770)):      # painted arches
        cx = (x0 + x1) / 2; r = (x1 - x0) / 2; a = np.vstack([P(x0, 860, x0, 470), np.stack([cx - np.cos(np.linspace(0, math.pi, 40)) * r, 470 - np.sin(np.linspace(0, math.pi, 40)) * r * .86], 1), P(x1, 470, x1, 860)])
        ink(k, a, 34, 3, smooth=False, col=GESSO, boil=0, taper=(1, 1)); ink(k, a, 5, 4, smooth=False, boil=0); ink(k, xf(a - [cx, 860], cx, 860, .93), 4, 5, smooth=False, col=CINNABAR, boil=0)
    tb = P(60, 1080, -40, 812, W + 40, 812, W - 60, 1080); paint(k, tb, (150, 92, 50), "wood", .8, shade_=lingrad((0, 812), (0, 1080), [(255, 220, 160, .3), (60, 20, 10, .5)])); ink(k, P(-40, 812, W + 40, 812), 9, 5, boil=0); [ink(k, P(-20 + 30 * j, 812 + 90 * j, W + 20 - 30 * j, 812 + 90 * j), 4, 9 + j, boil=0, a=.6) for j in (1, 2)]
def border(c, w=46, col=CINNABAR):
    for r in ((0, 0, W, w), (0, H - w, W, H), (0, 0, w, H), (W - w, 0, W, H)): R = skia.Rect.MakeLTRB(*r); c.drawRect(R, fillp(col)); c.drawRect(R, tpaint("brush", .7, scale=1.1))
    line(c, P(w, w, W - w, w, W - w, H - w, w, H - w), 6, "ink", 4, False, True, boil=0); line(c, P(w + 12, w + 12, W - w - 12, w + 12, W - w - 12, H - w - 12, w + 12, H - w - 12), 3, "white", 5, False, True, boil=0, a=.7)
def B2(c, t, T):
    bg = cached("desk", W, H, deskbg); z = lerp(1.0, 1.05, ss(t / T)); u = on2(t); second = ss(seg(t, 5.6, 6.8)); pan = lerp(-60, 44, sss(seg(t, 5.2, 7.2)))
    with cam(c, W / 2 + pan, H / 2, z * 1.0):
        drawimg(c, bg, 0, 0)
        gig = 1 if t > 9.6 else 0; tc = u - 9.6; laugh = abs(math.sin(tc * 13)) * gig
        wk = ss(seg(u, 7.6, 8.0)); nod = (.55 + .45 * math.sin(min(u, 7.6) * 1.9)) * (1 - wk); nod = clamp(nod)
        onfim_seated(c, 540, 822 - laugh * 6, 1.18, u, scribble=1 if t < 8.4 else .0, tilt=.05 * math.sin(u * 1.7) + .10 * ss(seg(u, 8.4, 9)), look=(.15 + .3 * math.sin(u * 7), .9) if t < 8.4 else (1, .1), blink=.10 if t < 8.4 else (.7 if laugh > .5 else 0), mouth="tongue" if t < 8.4 else "smile" if t < 9.6 else "grin", halo=GOLD, turn=.5 * ss(seg(u, 8.4, 9)))
        onfim_seated(c, 1380, 822 - laugh * 5, 1.18, u + 3, scribble=0, tilt=-.10 * ss(seg(u, 8.8, 9.3)), look=(0, .3) if t < 8.8 else (-1, .1), blink=1 if wk < .6 else .0 if laugh < .6 else .7, mouth="flat" if t < 7.7 else "oh" if t < 8.6 else "smile" if t < 9.6 else "grin", brow=1.2 * bump(t, 7.7, 7.9, 8.4, 8.8), who=1, halo=GOLD, nod=nod, turn=-.5 * ss(seg(u, 8.8, 9.3)))
        barkpiece(c, 540, 872, .22, -.03, .095, drawing=False); barkpiece(c, 1380, 874, .22, .04, .095, drawing=False)
        text(c, "ОН", 226, 330, 66, prog=seg(t, .4, 1.0), sty="red", align="l", seed=3, w=9); text(c, "ѲИМЕ", 716, 330, 60, prog=seg(t, .9, 1.7), sty="red", align="l", seed=4, w=9)
        if second < 1: c.save(); c.clipRect(skia.Rect.MakeLTRB(960, -200, 2400, 1300)); c.drawRect(skia.Rect.MakeLTRB(960, -200, 2400, 1300), fillp((58, 24, 12), .74 * (1 - second))); c.restore()
        text(c, "ДА", 1070, 330, 66, prog=seg(t, 6.2, 6.7), sty="red", align="l", seed=5, w=9); text(c, "НИЛО", 1552, 330, 60, prog=seg(t, 6.6, 7.3), sty="red", align="l", seed=6, w=9)
    border(c); 
    with at(c, 0, 0): c.drawRect(skia.Rect.MakeLTRB(46, 946, W - 46, H - 46), fillp((46, 20, 12), .0))
    cap(c, "THIS IS ONFIM. HE IS SIX, OR SEVEN.", t, .9, 5.5, 938, 62, "white"); cap(c, "DANILO SAT NEXT TO HIM, I THINK.", t, 6.2, 11.9, 938, 62, "white"); fade(c, 1 - ss(seg(t, 0, .5)), GOLD)

# =========================================================================================== THE RIDER IS DRAWN
RX, RY, RS = 1000, 900, 1.42
def _rider_strokes():
    p = rider(f1=0, f2=0, wd=6.4); n = len(p); idx = list(range(n)); S = strokes(p, idx, pause=26, tf=lambda q: xf(q, RX, RY, RS)); S.s = [(a, w * RS, sd, L, pz) for a, w, sd, L, pz in S.s]; return S
RST = _rider_strokes()
def B3(c, t, T):
    a = sss(seg(t, 6.2, 7.0)) * (1 - sss(seg(t, 8.4, 9.0))); b = sss(seg(t, 8.4, 9.0)) * (1 - sss(seg(t, 10.65, 11.4)))
    x = 960 + (700 - 960) * a + (1230 - 960) * b; y = 520 + (430 - 520) * a + (430 - 520) * b; z = 1 + 1.15 * a + 1.0 * b
    barkground(c, x + 2600, y + 900, z); u = on2(t)
    f1 = 3 * seg(t, 6.9, 7.45); f2 = 4 * seg(t, 8.95, 9.7); rear = back(seg(u, 13.6, 14.2)) * 1.0 if t > 13.6 else 0
    with cam(c, x, y, z):
        def tf(u):
            fa = lambda k: P(666 - 34 * (k % 1 if k < 3 else 1), 474 + 13 * (min(2, int(k)) - 1))[0]; fb = lambda k: P(1176 + 40 * (k % 1 if k < 4 else 1), 478 + 13 * (min(3, int(k)) - 1.5))[0]; e0 = RST.s[-1][0][-1]
            if u < 6.3: return RST.tip_at(seg(u, .1, 6.3))
            if u < 6.9: return e0 + (fa(0) - e0) * ss(seg(u, 6.3, 6.9)), False
            away = np.array([150, 250])      # he takes his hand off to look at them
            if u < 7.45: return fa(3 * seg(u, 6.9, 7.45)), True
            if u < 8.35: return fa(3) + away * ss(seg(u, 7.45, 7.75)), False
            if u < 8.95: return fa(3) + away + (fb(0) - fa(3) - away) * ss(seg(u, 8.35, 8.95)), False
            return fb(4 * seg(u, 8.95, 9.7)) + away * ss(seg(u, 9.7, 10.0)) + np.array([900, 700]) * ei(seg(u, 10.5, 11.1), 2), u < 9.7
        if t < 6.4: play(c, RST, t, .1, 6.3, boil=.9)
        else:
            sq = ss(seg(u, 13.1, 13.6)) * (1 - ss(seg(u, 13.6, 13.8)))
            with at(c, RX, RY, RS, sy=RS * (1 - .07 * sq)): draw(c, rider(f1=f1, f2=f2, wd=6.4, rear=rear, look=.4 if t < 12.3 else 1, smile=.7 if t < 12.4 else 1.2), "line", boil=1.0)
            ln = 1.42
            REG["strokes"][("B3", 1)] = (6.9, 7.45, [(30, 14)] * 3); REG["strokes"][("B3", 2)] = (8.95, 9.7, [(30, 14)] * 4)
        if t < 11.1: hand(c, "B3", tf, t, T, 1.9 if t < 6.3 else lerp(1.9, 1.1, max(a, b)))
    roomlight(c, t + 40)
    cap(c, "THIS IS ALSO ONFIM.", t, .5, 5.3, 130, 72, x=110, align="l"); cap(c, "THREE FINGERS.", t, 7.0, 8.5, 130, 76, x=110, align="l"); cap(c, "FOUR.", t, 9.1, 10.75, 130, 84, x=1560, align="c"); cap(c, "HE WAS NOT COUNTING.", t, 10.9, 12.85, 120, 76); cap(c, "HE WAS WINNING.", t, 12.95, 15.0, 120, 76)
    brushwipe(c, seg(t, 14.15, 15.0), CINNABAR, 3)

# =========================================================================================== ACT II: THE RIDE
def puff(c, x, y, k, s=1.0, col=GESSO, seed=0):
    if 0 < k < 1:
        for i in range(9): an = math.pi * (1.05 + .9 * i / 8); r = (40 + 120 * eo(k)) * s * rnd(seed + i, .6, 1.1); c.drawCircle(x + math.cos(an) * r * 1.4, y + math.sin(an) * r * .6 - 10, (24 * (1 - k) + 3) * s * rnd(seed + i * 3, .5, 1.2), fillp(col, .95 * (1 - k ** 3)))
HOUSES = [(330, 190, 1), (300, 150, -1), (360, 210, 1), (310, 170, -1), (340, 200, 1)]
def houseimg(i):
    w, h, sd = HOUSES[i % 5]; return cached(("hs", i % 5), 760, 900, lambda k: izba(k, 360, 560, w, h, RED, 40 + i % 5, side=sd), 1.4), w, h
def R1(c, t, T):
    skyc(c, RED, .8, 1.5); u = on2(t); V = 760.0; J = 2 * BEAT; sp = V * J
    c.drawCircle(1330, 420, 270, fillp(GOLD)); c.drawCircle(1330, 420, 270, tpaint("brush", .7, rot=20)); [line(c, ell(1330, 420, r, r, 80), 5, "ink", r, False, True, col=CINNABAR_D, a=.6) for r in (252, 232)]
    far = cached("rfar", 2600, 900, lambda k: (cathedral(k, 700, 640, .9, RED), cathedral(k, 2050, 640, .5, RED), [izba(k, 1150 + i * 120, 640 + 8 * (i % 2), 110, 60, RED, 60 + i, side=1 if i % 2 else -1) for i in range(6)], hill(k, 0, 2600, 634, 18, RED, 3, 900)), 1.2)
    ox = -(t * V * .16) - 60; drawimg(c, far, ox, 170, 1 / 1.2); drawimg(c, far, ox + 2560, 170, 1 / 1.2)
    crows(c, t * 2, 8, 500, 200)
    md = -(t * V * .42) % 520
    for i in range(-1, 5): k = i + int(t * V * .42 // 520); im, w, h = houseimg(k * 3 + 1); drawimg(c, im, md + (i - 1) * 520 + 520, 560, .62 / 1.4)
    c.drawRect(SCR, skia.Paint(Shader=lingrad((0, 620), (0, 900), [(200, 52, 30, 0), (200, 52, 30, .55)])))
    def ridge(i): _, w, h = houseimg(i); return 980 - (h + w * .62) * 1.12 + 150 + 26 * math.sin(i * 2.3)
    def ypos(tt):
        k = tt / J; i = math.floor(k); f = k - i; y0, y1 = ridge(i), ridge(i + 1); return lerp(y0, y1, f) - 4 * f * (1 - f) * 200, f, i
    cam_y = 0
    base = 980
    for i in range(int(t * V // sp) - 2, int(t * V // sp) + 4):          # the roofs they leap between
        im, w, h = houseimg(i); x = 1040 + i * sp - t * V; yr = ridge(i); drawimg(c, im, x - 360 * 1.12 + 0, yr - (560 - h - w * .62) * 1.12 + 6, 1.12 / 1.4)
        kt = (t - i * J) ; puff(c, x - kt * 0, yr, seg(kt, 0, .5), 1.0, seed=i * 9); puff(c, x, yr, seg(kt, .55 * J, .55 * J + .5), .8, seed=i * 7)
    ent = eo(seg(t, 0, .9))
    yb, f, i = ypos(u - .55 * J); 
    bx = 1040 - V * .55 * J - (1 - ent) * 700
    with at(c, bx, yb + 12, .82, (f - .5) * .5): draw(c, beast(walk=f, amp=1, gallop=1, mouth=.55, look=(.6, -.2), tail=math.sin(u * 9) * .6, ears=.6, neck=.18), "cut", shadow=(12, 18, .32))
    yb, f, i = ypos(u)
    with at(c, 1040 - (1 - ent) * 500, yb + 8, .95, (f - .5) * .46): draw(c, rider(gait=f * 1.0 + .1, amp=1, spear=-.12 + .2 * math.sin(u * 5), look=.8, smile=1.2, armL=3.6 + .3 * math.sin(u * 10)), "cut", shadow=(12, 18, .32))
    xs = np.linspace(-20, W + 20, 80); g = np.stack([xs, 1012 + 16 * vn((xs + t * V * 1.3) / 210, 5)], 1); q = np.vstack([g, P(W + 20, H + 20, -20, H + 20)]); paint(c, q, GESSO, 'tempera', .6, tox=-t * V * 1.3, shade_=lingrad((0, 1000), (0, H), [(255, 255, 255, .1), (*RED['snowsh'], .8)])); ink(c, g, 5, 2, smooth=False)
    snow(c, t, 170, 4, v=200, wind=-900, r=(2, 7)); vign(c, .4, (60, 0, 0))
    brushwipe(c, seg(t, T - .55, T), AZ_D, 5, ang=.1)

def trunk(i, w, h=1300):
    return cached(("tr", i % 7, w), w * 3, h, lambda k: birch(k, w * 1.5, h, h + 60, w, RED if False else dict(RED, snow=(232, 236, 232), ink=(18, 26, 34)), 70 + i % 7, bare=False))
def R2(c, t, T):
    wash(c, (22, 62, 84)); c.drawRect(SCR, tpaint("tempera", .9, scale=1.4)); c.drawRect(SCR, skia.Paint(Shader=lingrad((0, 0), (0, H), [(6, 20, 38, .75), (40, 110, 116, .25)]))); u = on2(t); V = 900.
    LET = "АБВГДЕЖЅЗИІКЛМНОП"
    def rowt(sp, w, v, a, y, dim, letters=False, z=0):
        n0 = int((t * v) // sp)
        for i in range(n0 - 1, n0 + int(W / sp) + 3):
            x = i * sp - t * v + rnd(i * 3 + z, -.2, .2) * sp; im = trunk(i + z, w); drawimg(c, im, x - w * 1.5, y - 1300)
            if dim: c.drawRect(skia.Rect.MakeLTRB(x - w * .56, -10, x + w * .56, y), fillp(dim[0], dim[1]))
            if letters and i >= 0:
                ch = LET[i % len(LET)]; tp = 3.4 + (i % 6) * .35; k = seg(t, tp, tp + 1.3); yy = 330 + 90 * math.sin(i * 2.1)
                if k < 1: ww, st = glyph(ch); s = w * .92 * (1 + .5 * k); ang = -.1 + 2.2 * k * k; ly = yy - 480 * math.sin(k * 2.0) * k + 0; lx = x + 1000 * k * k; jit = 6 * math.sin(u * 50 + i) * bump(t, tp - .5, tp - .1, tp, tp + .01)
                if k < 1: [line(c, xf(g - [ww / 2, .5], lx + jit, ly, s, ang), s * .13, "ink" if k <= 0 else "white", i * 5 + j, False, col=(16, 22, 30) if k <= 0 else GESSO) for j, g in enumerate(st)]
    rowt(150, 34, V * .18, 1, 800, ((22, 62, 84), .62)); rowt(260, 62, V * .42, 1, 850, ((22, 62, 84), .34), z=2)
    xs = np.linspace(-20, W + 20, 80); g = np.stack([xs, 872 + 12 * vn((xs + t * V) / 160, 3)], 1); q = np.vstack([g, P(W + 20, H + 20, -20, H + 20)]); paint(c, q, (222, 232, 232), "tempera", .6, tox=-t * V, shade_=lingrad((0, 860), (0, H), [(255, 255, 255, .1), (70, 120, 140, .75)])); ink(c, g, 5, 2, (18, 26, 34), smooth=False)
    f = (u / BEAT) % 1; hop = abs(math.sin(u / BEAT * math.pi)) * 60
    with at(c, 560, 930 - hop * .8, .86, .1 * math.sin(u / BEAT * 2 * math.pi)): draw(c, beast(walk=f, amp=1, gallop=1, mouth=.4, look=(.3, -.8 if t > 3.2 else 0), tail=math.sin(u * 9) * .6, ears=.6, neck=.15), "cut", shadow=(12, 18, .32))
    with at(c, 1140, 930 - hop, 1.0, .09 * math.sin(u / BEAT * 2 * math.pi + .5)): draw(c, rider(gait=f + .1, amp=1, spear=-.2, look=.8 if t < 3.2 else .2, smile=1.0 if t < 3.2 else -.3), "cut", shadow=(12, 18, .32))
    for i in range(6): kx = 1140 - 120 - i * 46; puff(c, kx, 935, (f + i * .17) % 1, .5, (236, 242, 242), i + int(u / BEAT))
    rowt(620, 150, V * 1.15, 1, 1120, None, True, 4)
    snow(c, t, 130, 7, v=160, wind=-1000, r=(2, 7), col=(230, 242, 246)); vign(c, .55, (4, 14, 26))
    brushwipe(c, seg(t, T - .5, T), CINNABAR, 8)

def gorki(k, x, y, s, col, seed=0):
    """icon mountains: stepped, tilted slabs"""
    with at(k, x, y, s):
        for i in range(6):
            w = 420 - i * 62; yy = -i * 92; sh = (i % 2) * 30 - 10 + 16 * i; q = P(-w * .6 + sh, yy + 30, -w * .5 + sh, yy - 74, -w * .1 + sh, yy - 104, w * .34 + sh, yy - 88, w * .52 + sh, yy - 60, w * .44 + sh, yy + 40); paint(k, q, mix(col, GESSO, .10 * i), "tempera", .8, tox=i * 99, shade_=lingrad((-w * .5, yy - 100), (w * .4, yy + 40), [(255, 246, 220, .4), (0, 0, 0, 0), (60, 20, 10, .55)])); ink(k, q, 6, seed + i, smooth=False, closed=True, boil=0)
            for j in range(5): line(k, P(-w * .42 + sh + j * w * .17, yy - 72 - 5 * j, -w * .36 + sh + j * w * .17, yy - 14), 4, "white", j, boil=0, a=.6)
def R3(c, t, T):
    skyc(c, RED, .85, 1.5); u = on2(t); HIT = 5.0; imp = seg(t, HIT, HIT + .5); sh = (1 - imp) ** 2 * 26 if t >= HIT else 3 * bump(t, .3, .6, 1.6, 2.4)
    c.save(); c.translate(sh * math.sin(t * 83), sh * math.cos(t * 71)); z = 1 + .10 * ss(seg(t, 2.5, 5)) - .12 * eo(seg(t, 5, 6.2)); 
    with cam(c, W / 2, H / 2 + lerp(0, -30, eo(seg(t, 5, 7))), z):
        bg = cached("gorki", W + 400, H + 200, lambda k: (gorki(k, 1950, 1040, 1.15, OCHRE, 2), gorki(k, 1650, 1080, .72, (190, 120, 60), 9), gorki(k, 120, 1060, .8, MALACHITE, 5), hill(k, 0, W + 400, 980, 16, RED, 4, 1300)), 1.2); drawimg(c, bg, -100, -50, 1 / 1.2)
        rise = eo(seg(t, 0, 1.4)); hx = lerp(1720, 1180, rise) + 30 * math.sin(u * 2.4) - 90 * bump(t, 2.6, 3.4, 4.2, 4.9); hy = lerp(900, 300, rise) + 34 * math.sin(u * 3.1) + 170 * bump(t, 3.0, 4.2, 5.0, 5.01)
        sp = [[hx, hy]] + [[hx + 120 + i * 128 + 40 * math.sin(i * .9), hy + (i * 26) + (120 + 12 * i) * math.sin(i * .95 + u * 3.4) * min(1, i / 2)] for i in range(1, 11)]; sp = np.array(sp); sp[:, 1] = np.minimum(sp[:, 1], 930)
        charge = ei(seg(u, 3.2, HIT), 3); f = (u / BEAT) % 1; amp = 1 if t < HIT + .3 else 0
        rx = lerp(-300, 560, eo(seg(t, .5, 2.2))) + 190 * charge; ry = 965 - (abs(math.sin(u / BEAT * math.pi)) * 34) * amp - 60 * ei(seg(u, 4.3, 5.0), 2) * (t < HIT + .05); rear = back(seg(u, 2.2, 2.8)) * (1 - ss(seg(u, 3.1, 3.5))) if t < HIT else 0
        with at(c, rx - 400 + 20 * charge, 992 - abs(math.sin(u / BEAT * math.pi + 1)) * 30 * amp, .80): draw(c, beast(walk=f, amp=amp * (1 if t < 2.2 or t > 3.2 else 0), gallop=.8 * amp, head=-.25 * bump(t, 2.2, 2.6, 3.0, 3.4) - .3 * ss(seg(t, 5.6, 6.4)), mouth=max(bump(t, 2.2, 2.6, 3.0, 3.4), .3), breath=bump(t, 2.3, 2.7, 3.0, 3.3), look=(.4, -.8), tail=math.sin(u * 8) * .5, ears=.3), "cut", shadow=(12, 18, .32))
        with at(c, rx, ry, 1.2): draw(c, rider(gait=f, amp=amp * (1 if t < 2.2 or t > 3.1 else .2), rear=rear, spear=lerp(-.5, -.78, charge) if t < HIT + .1 else lerp(-.78, -1.35, eo(seg(t, HIT, 5.8))), thrust=charge if t < HIT + .1 else 0, look=.9, smile=.2 if t < HIT else 1.3, armL=3.5 if t < HIT else 4.0), "cut", shadow=(12, 18, .32))
        if t < HIT: abc_dragon(c, sp, 158, letters="АБВГДЕЖЅЗИІКЛ", mode="white", boil=2.6, open_=.35 + .65 * max(bump(t, .3, .7, 1.7, 2.3), bump(t, 3.4, 4.2, 5, 5.1)))
        else:                                    # homework, defeated
            k = t - HIT; LET = "АБВГДЕЖЅЗИІКЛМНОПРСТѾѲѢ"
            if k < .3: c.drawRect(skia.Rect.MakeLTRB(-500, -500, 2600, 1700), fillp(GESSO, 1 - k / .3))
            for i, ch in enumerate(LET):
                a0 = rnd(i * 3.7, -2.9, -.2); v = rnd(i * 5.1, 380, 1050); d = 1 - math.exp(-2.6 * k); x = 1130 + math.cos(a0) * v * d + 30 * math.sin(t * 1.3 + i); y = 420 + math.sin(a0) * v * .85 * d + 26 * max(0, k - .7) ** 1.7 * rnd(i, 1.2, 2.6) ; ww, st = glyph(ch); s = rnd(i * 2.2, 70, 118)
                for j, g in enumerate(st): line(c, xf(g - [ww / 2, .5], x, y, s, rnd(i, -6, 6) * d + .5 * math.sin(t * 1.1 + i)), s * .115, "white", i * 5 + j, False, boil=1.6)
            for i in range(20): a0 = i * .314; r = 60 + 900 * eo(seg(k, 0, .5)); line(c, P(1130 + math.cos(a0) * r * .5, 420 + math.sin(a0) * r * .5, 1130 + math.cos(a0) * r, 420 + math.sin(a0) * r), 10 * (1 - seg(k, 0, .5)) + .1, "white", i, False) if k < .5 else None
    c.restore(); snow(c, t, 60, 9, v=70, wind=-40); cap(c, "THE ALPHABET LOST.", t, 6.7, 9.7, 990, 64, "ink", 1400, col=MADDER, w=8); vign(c, .42, (60, 0, 0)); fade(c, ss(seg(t, T - .5, T)), (150, 96, 50))

# =========================================================================================== ACT III: THE GREETING
GL = ("ПОКЛОНО", "ѾОНѲИМА", "КОДАНИЛѢ"); GX, GY, GW, GH = 1040, 150, 700, 560
def greet(c, t0fn, t, size=118, sty="bark", colfn=None, boil=.7):
    n = 0
    for r, s in enumerate(GL):
        tw0 = layout(s, size, seed=r + 3, track=.13)[1]; size_ = size * min(1, (GW - 60) / tw0); L, tw = layout(s, size_, seed=r + 3, track=.13)
        for i, sts in L:
            t0 = t0fn(n); k = seg(t, t0 - .95, t0); n += 1
            if k <= 0: continue
            e = ei(k, 1.6); dx = (1 - e) * rnd(n * 3, -160, 160) + 26 * math.sin(t * 3 + n) * (1 - k); dy = (1 - e) * -(480 + r * 170); ro = (1 - k) * rnd(n * 5, -2.4, 2.4); ctr = np.vstack(sts).mean(0); cc = colfn(n - 1) if colfn else None
            bo = 1 - .10 * math.sin(seg(t, t0, t0 + .22) * math.pi)
            for j, p in enumerate(sts): line(c, xf(p - ctr, ctr[0] + GX + GW / 2 - tw / 2 + dx, ctr[1] + GY + 46 + r * 170 + dy, 1 / bo, ro, bo), size * .115, sty if k >= 1 else "ink", n * 13 + j, False, boil=boil, col=cc if k >= 1 else mix(GESSO, (54, 27, 12), e), a=1 if cc is None or k < 1 else 1)
def glt(n): return 1.25 + n * BEAT / 4 if n < 7 else 3.125 + (n - 7) * BEAT / 4 if n < 14 else 5.0 + (n - 14) * BEAT / 4
def C1(c, t, T):
    x, y = 960, 540; z = lerp(1.06, 1.0, ss(seg(t, 0, 4))); barkground(c, x + 5200, y + 300, z); u = on2(t)
    with cam(c, x, y, z):
        job = ss(seg(u, 9.4, 10.2)); up = seg(t, 1, 6.5)
        with at(c, 520, 800, 1.36): draw(c, beast(look=(.9, -.6 + .9 * up * math.sin(u * 3) * .4) if t < 9.4 else (.3, .4), head=-.12 + .10 * math.sin(u * 2.2) * (t < 7) + .10 * job, blink=1 if (7.4 < t < 7.52 or 10.8 < t < 10.95) else 0, tail=.3 * math.sin(u * 5) * (.3 + job), neck=-.05 * job, ears=.0, wd=6.4), "line", boil=1.0)
        greet(c, glt, t)
        bx = Strokes().add(P(GX, GY, GX + GW, GY + 6), 9, False).add(P(GX + GW, GY + 6, GX + GW - 6, GY + GH), 9, False).add(P(GX + GW - 6, GY + GH, GX + 4, GY + GH - 8), 9, False).add(P(GX + 4, GY + GH - 8, GX, GY), 9, False); play(c, bx, t, 6.5, 7.6, boil=.7)
    roomlight(c, t + 70, .9)
    cap(c, "THEN HE USED IT TO SAY HELLO.", t, 1.3, 5.6, 912, 66)
    cap(c, "GREETINGS FROM ONFIM TO DANILO.", t, 6.0, 9.6, 912, 66); cap(c, "THAT WAS MY WHOLE JOB. CARRY THAT.", t, 9.75, 12.4, 912, 66)
    fade(c, 1 - ss(seg(t, 0, .5)), (150, 96, 50)); fade(c, ss(seg(t, T - .35, T)), (12, 22, 40))

def street_img():
    def f(k):
        x = 0
        for i in range(9): w = 250 + 40 * (i % 3); izba(k, 260 + i * 470, 560 + 10 * (i % 2), w, 150 + 24 * ((i * 2) % 3), DUSK, 80 + i, side=1 if i % 3 else -1); birch(k, 500 + i * 470, 590, 520, 26, DUSK, i) if i % 2 else None
        hill(k, 0, 4400, 566, 10, DUSK, 8, 900)
    return cached("street", 4400, 900, f, 1.0)
def C2(c, t, T):
    DR = 6.25; V = 560.; run = V * min(t, DR + .25); u = on2(t); pan = sss(seg(t, 7.7, 9.6)); gy = 760 - pan * 1500
    if gy > -200:
        skyc(c, DUSK); ypan = -pan * 1500
        c.save(); c.translate(0, ypan)
        for i in range(46): c.drawCircle(rnd(i * 3) * W, rnd(i * 7) * 430, rnd(i, 1.2, 3.2), fillp((255, 240, 206), .5 + .4 * math.sin(t * 2 + i)))
        c.drawCircle(1500, 210, 78, fillp((250, 236, 200))); c.drawCircle(1500, 210, 78, tpaint("brush", .5)); glow(c, 1500, 210, 420, (170, 200, 230), .35)
        far = cached("dfar", 2600, 900, lambda k: (cathedral(k, 1500, 640, .62, DUSK), [izba(k, 200 + i * 230, 646, 120, 64, DUSK, 50 + i, side=1 if i % 2 else -1) for i in range(5)], hill(k, 0, 2600, 640, 14, DUSK, 3, 900)), 1.0); drawimg(c, far, -run * .10, 10)
        im = street_img(); xx = -(run * .45) % 4230; drawimg(c, im, xx - 4230 + 60, 190); drawimg(c, im, xx + 60, 190)
        c.restore()
    c.save(); c.translate(0, -pan * 1500)
    r = 44; GAP = 1320.   # screen x of the gap where the bark falls
    mudim = cached("undermud", 2400, 1500, lambda k: mudfield(k, 0, 0, 2400, 1500, 5, (44, 34, 34), (12, 9, 9), 70), 1.0); drawimg(c, mudim, -((run * 1.0) % 480), 852)
    n0 = int(run // (r * 1.92)); 
    for i in range(n0 - 1, n0 + 26):
        xw = i * r * 1.92 - run; gapw = GAP + V * (DR + .25); gp = abs(i * r * 1.92 + r - gapw) < r * .96
        if gp: continue
        im = cached(("lg", i % 6), 110, 110, lambda k: lognd(k, 55, 55, r, DUSK, i % 6 * 11), 1.3); drawimg(c, im, xw - 11, 770, 1 / 1.3)
    q = P(-10, 852, W + 10, 852, W + 10, 888, -10, 888); hole = GAP if t >= DR + .25 else GAP + (V * (DR + .25)) - run
    hq = resample(P(hole - r * 1.0, 800, hole - r * .86, 884, hole - r * .5, 930, hole + r * .4, 926, hole + r * .9, 884, hole + r * 1.0, 800, hole - r * 1.0, 800), 12)[0]; paint(c, wob(hq, 5, 3, 30, False), (15, 12, 15), 'mud', .5)
    for a, b in ((-10, hole - r), (hole + r, W + 10)):
        if b > a: q = P(a, 852, b, 852, b, 888, a, 888); paint(c, q, DUSK["logd"], "wood", .7, tox=-run); 
    trip = ss(seg(u, DR, DR + .5)); px = 860 + 190 * eo(seg(t, DR, DR + .9)); f = (u / BEAT) % 1; joy = bump(t, 1.6, 2.2, 4.4, 5.0); sad = seg(t, 7.0, 7.4)
    if pan < .9: runner(c, px, 786, 1.12, f if t < DR + .4 else .12, 1 if t < DR + .3 else .35, lean=.12 + .42 * trip - .30 * ss(seg(u, DR + .6, DR + 1)), armup=joy, bark=1 if t < DR else 0, mouth="grin" if t < DR else "oh", look=(.6, 0) if t < DR else (1, .8), reach=None if t < DR else lerp(1.4, 1.1, trip))
    for i in range(6): puff(c, 860 - 90 - i * 40, 776, (f + i * .17) % 1, .42, DUSK["snow"], i + int(u / BEAT)) if t < DR + .5 else None
    if t >= DR:            # the fall: slow, then gone
        k = seg(t, DR, 7.75); bx = lerp(px + 150, GAP, k ** .7); by = 500 - 400 * math.sin(min(1, k * 1.25) * math.pi * .5) * (1 - ei(k, 4)) + 330 * ei(k, 4); ro = -.4 + 8.25 * k; sy = .17 * lerp(1, .22, ei(k, 3))
        if t > 7.75: d = t - 7.75; by = 812 + 760 * d + 0; by = min(by, 812 + 1500 + 40); ro = lerp(7.85, 6.22, ss(seg(t, 8.1, 9.7))) + .25 * math.sin(d * 4) * bump(t, 7.8, 8.2, 9.2, 9.7); bx = GAP + (W / 2 - GAP) * sss(seg(t, 7.8, 9.8)); sy = lerp(.17, .40, seg(t, 7.75, 9.9)) * lerp(.22, .275, seg(t, 9.0, 9.7)) + .16 * abs(math.sin(d * 3.4)) * bump(t, 7.8, 8.3, 9.0, 9.7)
        barkpiece(c, bx, by, lerp(.17, .40, seg(t, 7.75, 9.9)), ro, sy)
    c.restore()
    snow(c, t, 150, 11, v=110, wind=-260 if t < DR + 1 else -40, r=(2, 6), col=(230, 240, 250), a=.9 * (1 - pan)); 
    if pan > 0: c.drawRect(SCR, fillp((6, 4, 5), .62 * pan))
    vign(c, .55, (4, 8, 20)); cap(c, "THEN HE DROPPED ME.", t, 8.9, 12.1, 430, 84, "gold"); fade(c, 1 - ss(seg(t, 0, .4)), (12, 22, 40)); fade(c, ss(seg(t, T - .4, T)))

def shaft(c, x0, x1, y0, X0, X1, y1, col, a):
    q = path_of(P(x0, y0, x1, y0, X1, y1, X0, y1)); p = skia.Paint(AntiAlias=True, Shader=lingrad((0, y0), (0, y1), [(*col, a), (*col, 0)]), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24)); p.setBlendMode(skia.BlendMode.kScreen); c.drawPath(q, p)
def C3(c, t, T):
    bg = cached("under", W, H, lambda k: mudfield(k, 0, 0, W, H, 9, (40, 32, 34), (12, 9, 10), 40)); drawimg(c, bg, 0, 0); c.drawRect(SCR, fillp((5, 4, 6), .45)); u = on2(t); gone = ss(seg(t, 7.0, 8.6)); lt = (1 - .72 * gone)
    # sky seen through the gap
    c.save(); c.clipRect(skia.Rect.MakeLTRB(700, 0, 1220, 176)); c.drawRect(SCR, fillp((70, 118, 160))); c.drawRect(SCR, tpaint("tempera", .7)); snow(c, t, 26, 3, v=120, wind=10, r=(3, 7), w=560, h=300, x0=680)
    fc = eo(seg(u, .7, 1.4)) * (1 - ei(seg(u, 6.6, 7.2), 2)); away = bump(u, 4.2, 4.5, 5.2, 5.5)
    if fc > 0: head(c, 960 + 26 * away, -230 + 300 * fc, .98, math.pi + .05 * math.sin(u * 2) if False else .06 * math.sin(u * 1.6), look=(1 * away, .95 - .9 * away), mouth="oh" if t < 4.2 else "flat", brow=1.0, cap=MADDER, turn=.7 * away, blink=1 if 3.4 < t < 3.55 else .05)
    c.drawRect(skia.Rect.MakeLTRB(700, 90, 1220, 180), skia.Paint(Shader=lingrad((0, 90), (0, 172), [(12, 10, 14, 0), (12, 10, 14, .96)]))); c.restore()
    rl = 250
    for sx, sd in ((-1, 3), (1, 7)): im = cached(("big", sd), 620, 620, lambda k: lognd(k, 310, 310, rl, DUSK, sd), 1.2); drawimg(c, im, 960 + sx * (rl + 122) - 310, 128 - 310, 1 / 1.2); im2 = cached(("big", sd + 1), 620, 620, lambda k: lognd(k, 310, 310, rl, DUSK, sd + 9), 1.2); drawimg(c, im2, 960 + sx * (rl * 3 + 116) - 310, 112 - 310, 1 / 1.2); im3 = cached(("big", sd + 2), 620, 620, lambda k: lognd(k, 310, 310, rl, DUSK, sd + 19), 1.2); 
    mt = back(seg(u, 1.9, 2.5), 1.1) * (1 - ss(seg(u, 3.9, 4.3)))
    if mt > 0:             # a mitten: no fingers to count yet
        L = 150 + 290 * mt + 14 * math.sin(u * 9) * mt; olimb(c, P(985, -40, 975, L * .5, 962, L), [104, 96, 78], CINNABAR, 3, skip=.0); trim(c, P(918, L - 8, 1006, L - 4), 20, 3)
        m = xf(spline(P(-46, 0, -52, 60, -30, 118, 10, 128, 44, 104, 52, 50, 46, 0), True), 962, L); paint(c, m, (222, 206, 178), "brush", .7); ink(c, m, 6, 4, smooth=False, closed=True); th = xf(spline(P(-44, 22, -92, 44, -96, 82, -66, 84, -42, 66), True), 962, L); paint(c, th, (222, 206, 178), "brush", .7); ink(c, th, 6, 5, smooth=False, closed=True)
    shaft(c, 860, 1060, 112, 560, 1360, 1040, (120, 170, 215), .52 * lt * (1 - .35 * fc)); snow(c, t, 34, 5, v=60, wind=4, r=(2, 4), col=(200, 224, 245), a=.8 * lt, w=420, h=H - 200, x0=640, y0=180)
    # the bark, lying where it fell; the beast sits up out of it
    barkpiece(c, 960, 968, .62, .02, .16, drawing=False, a=.9); c.drawRect(skia.Rect.MakeLTRB(0, 880, W, H), skia.Paint(Shader=lingrad((0, 880), (0, H), [(8, 6, 8, 0), (8, 6, 8, .75)])))
    sit = ss(seg(u, 7.4, 8.6)); hop = abs(math.sin((u - 2.0) * 6)) * 26 * bump(t, 2.0, 2.2, 3.7, 4.0)
    with at(c, 900, 966 - hop, .92): draw(c, beast(look=(.5, -1), head=-.52 + .12 * sit, neck=-.10, sit=sit, tail=(.7 * math.sin(u * 10) if t < 4.2 else .15 * math.sin(u * 2)), ears=.7 * ss(seg(t, 4.4, 5)) , blink=1 if 9.2 < t < 9.4 or 11.0 < t < 11.15 else 0, mouth=.4 * bump(t, 1.9, 2.1, 3.6, 4)), "dark")
    text(c, "ОНѲИМЕ!", 1500, 120, 60, prog=seg(t, 4.05, 4.5), sty="white", seed=4, a=.8 * (1 - ss(seg(t, 5.4, 6))), per=lambda i, k, n: (0, -4 * abs(math.sin(u * 8 + k)), 0, 1)) if t > 4 else None
    vign(c, .7, (2, 2, 6)); cap(c, "SOMEONE CALLED HIM", t, 4.6, 8.0, 560, 47, "gold", 1205, "l"); cap(c, "IN TO SUPPER.", t, 5.4, 8.0, 638, 47, "gold", 1205, "l"); cap(c, "I'M SURE HE MEANT", t, 8.3, 12.1, 560, 47, "gold", 1205, "l"); cap(c, "TO COME BACK.", t, 9.1, 12.1, 638, 47, "gold", 1205, "l"); fade(c, 1 - ss(seg(t, 0, .5))); fade(c, ss(seg(t, T - .4, T)))

# =========================================================================================== ACT IV: THE DARK
LAY = [(.625, 0), (3.125, 1), (5.0, 2), (6.25, 3), (6.875, 4), (7.5, 5), (8.125, 6), (8.4375, 7), (8.75, 8), (9.0625, 9)]
def D1(c, t, T):
    z = lerp(1.0, .30, sss(seg(t, 2.6, 9.7))); lh = 250.; wash(c, (8, 6, 6)); u = on2(t); oy = 966 - 466 / z
    sky = mix((60, 104, 146), (12, 14, 22), ss(seg(t, 0, 8))); shk = sum((1 - seg(t, a, a + .3)) ** 2 * (10 if i < 3 else 6) for i, (a, _) in enumerate(LAY) if t >= a)
    with cam(c, 960, oy + shk * math.sin(t * 80), z):
        X0, X1 = 960 - 3400, 960 + 3400
        nl = sum(t >= a for a, _ in LAY); top = 360 - 0; c.drawRect(skia.Rect.MakeLTRB(X0, -6000, X1, 1000), fillp(sky)); c.drawRect(skia.Rect.MakeLTRB(X0, -6000, X1, 1000), tpaint("tempera", .5, scale=2))
        bm = cached("D1mud", 3400, 700, lambda k: mudfield(k, 0, 0, 3400, 700, 3, (30, 22, 20), (10, 8, 8), 60), .8); 
        for x in (X0, X0 + 3400): drawimg(c, bm, x, 470, 1 / .8)
        for i, (a, k) in enumerate(LAY):
            if t < a - .28: continue
            dr = ei(seg(t, a - .28, a), 2); y = 410 - k * lh - (1 - dr) * (700 / z) ; pal = dict(MUDP, log=mix((74, 48, 32), (92, 74, 62), .5 * math.sin(k)))
            im = cached(("lay", k % 3), 3400, 260, lambda q: (mudfield(q, 0, 40, 3400, 260, 20 + k % 3, (50, 34, 28), (30, 21, 18), 46, bands=True), logstreet(q, 0, 3400, 52, dict(MUDP), 33 + k % 3, 46)), .8)
            for x in (X0, X0 + 3400): drawimg(c, im, x, y - 60, 1 / .8)
            kk = seg(t, a, a + .6)
            if 0 < kk < 1:
                for j in range(26): sx = 960 + (rnd(j * 3 + i) - .5) * 2200 / z; c.drawCircle(sx, y + 210 + 130 * kk * rnd(j, .5, 1.6), rnd(j + 5, 4, 12) / z ** .5, fillp((120, 92, 70), .55 * (1 - kk)))
        gl = .55 + .08 * math.sin(t * 2); glow(c, 960, 860, 620, (180, 120, 60), gl * .55)
        barkpiece(c, 1000, 968, .62, .02, .16, drawing=False, a=.85)
        fl = sum((1 - seg(t, a, a + .35)) for a, _ in LAY[:4] if t >= a)
        with at(c, 940, 966, .92 * (1 + .9 * ss(seg(t, 5, 9.7)))): draw(c, beast(look=(.3, -1), sit=1, head=-.36 + .3 * min(1, fl), ears=min(1, fl * 1.2), tail=.1 * math.sin(u * 2), blink=1 if fl > .55 else 0, squash=.5 * min(1, fl)), "dark", wk=1 + .7 * ss(seg(t, 4, 9.7)))
    vign(c, .7, (2, 2, 4)); cap(c, "THEY LAID A NEW STREET ON TOP OF THE OLD ONE.", t, .5, 4.8, 80, 53, "gold"); cap(c, "THEN ANOTHER.", t, 5.0, 6.9, 80, 62, "gold", seed=4); cap(c, "THEN ANOTHER.", t, 7.0, 9.7, 80, 62, "gold", seed=9); fade(c, 1 - ss(seg(t, 0, .35))); fade(c, ss(seg(t, T - .4, T)))

STOPS = [(0.3, 4.3, comb, 1.35, .28), (4.6, 8.6, boot, 1.15, -.10), (8.9, 12.2, None, 1.4, 0), (12.5, 17.5, chesspiece, 1.35, .05)]
def D2(c, t, T):
    u = on2(t); SP = 1500.
    def camx(tt): return sum(SP * sss(seg(tt, STOPS[i][0] - 1.15, STOPS[i][0] + .55)) for i in range(1, 4))
    cx = camx(t); bg = cached("D2bg", 2600, H, lambda k: mudfield(k, 0, 0, 2600, H, 14, (34, 25, 22), (12, 9, 9), 90), .9)
    for i in range(4): drawimg(c, bg, -(cx * .8 % 2600) + 2600 * i - 0, 0, 1 / .9) if i < 2 else None
    c.drawRect(SCR, fillp((6, 4, 5), .50)); v = abs(camx(t + .04) - camx(t - .04)) / .08; walk = min(1, v / 500)
    bx = 620 - 60 * math.sin(clamp(walk) * math.pi / 2); glow(c, bx + 130, 640, 760, (214, 150, 74), .34 + .03 * math.sin(t * 3))
    for i, (a, b, fn, s, ro) in enumerate(STOPS):
        x = 1300 + i * SP - cx
        if -500 < x < W + 500:
            if fn: fall = eo(seg(t, a - .1 if i else .2, a + 1.5), 2.2); y = lerp(-240, 800 if fn is not boot else 830, fall); r = ro + (1 - fall) * 1.6 + .02 * math.sin(t); 
            if fn:
                with at(c, x + 30 * math.sin(fall * 5), y, s, r): fn(c)
                [c.drawCircle(x + rnd(j, -160, 160), 900 - rnd(j * 3, 0, 60) * seg(t, a + 1.3, a + 2.2), rnd(j, 3, 9), fillp((130, 100, 76), .5 * bump(t, a + 1.2, a + 1.35, a + 1.6, a + 2.3))) for j in range(16)]
            else: xx = x + 620 - 330 * (t - 8.9) * .92 + 40; c.save(); c.translate(xx, 800); c.scale(-1.5, 1.5); worm(c, t); c.restore()
    line(c, np.stack([np.linspace(-20, W + 20, 60), 930 + 9 * vn((np.linspace(0, W, 60) + cx) / 140, 2)], 1), 3, "ember", 3, False, a=.35)
    st = max([i for i, s in enumerate(STOPS) if t >= s[0]] or [0]); lt = t - STOPS[st][0]; ask = bump(lt, 1.5, 1.75, 2.3, 2.6); wait = st == 3
    lookx = (.9, -.5 if lt < 1.4 else .2); wx = 8.9
    if st == 2: lookx = (clamp((640 + 1300 - 330 * (t - 8.9) - bx) / 400, -1, 1), .5)
    flip = -1 if (st == 2 and t > 11.0 and t < 11.75) else 1
    with at(c, bx + (0 if flip > 0 else 60), 934, 1.08 * flip, 0, 1.08): draw(c, beast(walk=u * 1.7, amp=walk, look=lookx if flip > 0 else (.9, .4), head=-.18 * (lt < 1.4) + .10 * ask + (.12 * math.sin(lt * 1.5) if wait and lt > 2.6 else 0), neck=.16 * ask, mouth=.45 * ask * (1 + .6 * math.sin(u * 20)), tail=.5 * math.sin(u * 8) * (1 - ss(seg(lt, 2.4, 3.4))) , ears=.8 * ss(seg(lt, 2.6, 3.2)) * (walk < .3), sit=ss(seg(lt, 2.0, 2.8)) if wait else 0, droop=.55 * ss(seg(lt, 3.6, 4.6)) if wait else .25 * bump(lt, 2.6, 3.1, 3.7, 4.2), blink=1 if 2.7 < lt < 2.84 else 0), "dark")
    vign(c, .72, (2, 2, 4))
    for i, (a, b, *_ ) in enumerate(STOPS): cap(c, "ARE YOU DANILO?", t, a + 1.3, (b - .1) if i < 3 else 14.7, 250, 74, "gold", 780, seed=11 + i)
    cap(c, "NOBODY WAS DANILO.", t, 14.9, 17.2, 250, 74, "gold", 960); fade(c, 1 - ss(seg(t, 0, .5))); fade(c, ss(seg(t, T - .4, T)))

ERAS = ["1300", "1478", "1570", "1700", "1871", "1943"]
def era(c, k, t, u):
    """one storey of the frieze: 1920 x 560, ground at y=560"""
    R = skia.Rect.MakeWH(W, 562); col = [(216, 158, 72), (104, 30, 28), (40, 14, 16), (150, 164, 122), (196, 206, 196), (14, 22, 40)][k]
    c.save(); c.clipRect(R); c.drawRect(R, fillp(col)); c.drawRect(R, tpaint("tempera", .85, scale=1.3, ox=k * 333)); c.drawRect(R, skia.Paint(Shader=lingrad((0, 0), (0, 562), [(0, 0, 0, .35), (0, 0, 0, 0), (0, 0, 0, .12)])))
    G_ = lambda cc, a=8: (paint(c, np.vstack([np.stack([np.linspace(0, W, 40), 528 + a * vn(np.linspace(0, 9, 40), k)], 1), P(W, 570, 0, 570)]), cc, "tempera", .6))
    if k == 0:
        im = cached("era0", W, 562, lambda q: (cathedral(q, 1420, 520, .62, RED), izba(q, 330, 528, 230, 130, RED, 3), izba(q, 860, 530, 190, 110, RED, 5, side=-1))); drawimg(c, im, 0, 0); G_(GESSO)
        for i in range(4): folk(c, 560 + i * 150 + t * 34, 552, 1.0, (CINNABAR, GREEN, AZURITE, MADDER)[i], u * 1.4 + i * .3, (0, 0, 3, 0)[i], 1, carry="log" if i % 2 == 0 else None, seed=i)
        folk(c, 1690 - t * 26, 552, 1.0, MALACHITE, u * 1.3, 1, -1, seed=9)
    elif k == 1:
        im = cached("era1", W, 562, lambda q: (cathedral(q, 560, 524, .66, dict(RED, sky=(104, 30, 28))), izba(q, 1700, 530, 220, 120, RED, 8, lit=False))); drawimg(c, im, 0, 0); G_(GESSO); x = 1080 + t * 24
        with at(c, x + 470, 552, .66): draw(c, horse(u * .8, .35)[0], "cut", shadow=(8, 10, .3))
        line(c, P(x + 170, 500, x + 400, 440), 6, "ink", 2, False); q = P(x - 210, 520, x + 190, 520, x + 230, 490, x + 214, 536, x - 210, 540); paint(c, q, UMBER, "wood", .7); ink(c, q, 5, 2, smooth=False, closed=True); bell(c, x, 516, 1.06, .02 * math.sin(t * 5))
        for i in range(3): folk(c, 150 + i * 92, 552, .96, (UMBER, (70, 60, 90), MALACHITE)[i], .12, (1, 3, 1)[i], 1, arm=1.2, lean=.16, seed=i)
        for i in range(2): folk(c, 690 + i * 90, 552, .96, ((70, 60, 90), UMBER)[i], .12, (1, 0)[i], 1, arm=1.2, lean=.16, seed=i + 5)
    elif k == 2:
        c.drawRect(R, skia.Paint(Shader=radgrad((960, 560), 1100, [(226, 84, 30, .75), (160, 30, 20, .4), (0, 0, 0, 0)])));
        im = cached("era2", W, 562, lambda q: [izba(q, 220 + i * 360, 534, 230, 130, dict(RED, log=(44, 24, 20), logd=(24, 12, 12), snow=(90, 40, 34), snowsh=(60, 22, 22), win=(255, 190, 80)), 14 + i, side=1 if i % 2 else -1) for i in range(5)]); 
        for i in range(12): flame(c, 60 + i * 168, 470 - 60 * (i % 3), 1.25 + .3 * (i % 2), u + i, i)
        drawimg(c, im, 0, 0)
        for i in range(9): flame(c, 140 + i * 215, 545, .7 + .25 * (i % 2), u * 1.1 + i * 2, i + 20)
        G_((60, 20, 18))
        for i in range(3):
            x = (i * 700 + t * 330) % 2300 - 200; c.save(); c.translate(x, 556); c.scale(.74, .74); f = (u * 1.6 + i * .3) % 1
            for p, ls in horse(f, 1)[0]:
                if p is not None: c.drawPath(path_of(p), fillp((16, 8, 10)))
            q = spline(P(-44, -196, -50, -330, -20, -372, 14, -372, 40, -330, 60, -196)); paint(c, q, (16, 8, 10), None); c.drawCircle(0, -392, 30, fillp((16, 8, 10))); line(c, P(40, -300, 130, -330, 190, -470), 9, "ink", i, col=(16, 8, 10)); c.restore()
        for i in range(40): c.drawCircle((rnd(i * 3) * W + 40 * math.sin(t * 2 + i)) % W, 560 - (rnd(i * 5) * 560 + t * 150 * rnd(i, .5, 1.5)) % 560, rnd(i, 1.5, 4), fillp((255, 190, 90), .9))
    elif k == 3:
        im = cached("era3", W, 562, lambda q: (cathedral(q, 1560, 524, .5, dict(RED, snow=(200, 204, 180), snowsh=(150, 160, 130), wall=(226, 222, 200))), birch(q, 560, 540, 470, 34, dict(RED, snow=(232, 230, 214)), 3), birch(q, 690, 540, 400, 26, dict(RED, snow=(232, 230, 214)), 6))); drawimg(c, im, 0, 0); G_((104, 128, 78))
        for i in range(70): x = rnd(i * 3) * W; line(c, spline(P(x, 548, x + 5 * math.sin(t * 2 + x * .01), 530, x + 14 * math.sin(t * 2 + x * .01) + 6, 506 - 16 * rnd(i))), 5, "ink", i, False, col=(66, 92, 54))
        with at(c, 900, 552, .9):        # a goat, unbothered
            ch = math.sin(u * 7) * 3; q = spline(P(-96, -76, -80, -118, 40, -120, 84, -102, 88, -66, 30, -52, -70, -52), True); [paint(c, limbpoly(P(xx, -62, xx + 2, -4), [17, 11]), (232, 226, 208), None) or ink(c, P(xx - 6, -60, xx - 4, 0, xx + 6, 0, xx + 8, -60), 4, 3, smooth=False) for xx in (-76, -50, 46, 70)]; paint(c, q, (236, 230, 212), "brush", .6); ink(c, q, 5, 1, smooth=False, closed=True); hd = xf(spline(P(66, -96, 96, -150, 128, -158, 168, -128, 158, -112, 122, -116, 98, -84), True), 0, 0); paint(c, hd, (236, 230, 212), "brush", .5); ink(c, hd, 5, 2, smooth=False, closed=True); c.drawCircle(130, -138, 4, fillp(INK)); ink(c, spline(P(112, -156, 96, -196, 66, -200)), 9, 3, (120, 100, 76)); ink(c, P(148, -108 + ch, 144, -84 + ch), 7, 4, (200, 190, 170)); ink(c, P(158, -114 + ch, 186, -108 + ch * 2), 4, 5, (66, 92, 54)); ink(c, P(-94, -100, -116, -124), 8, 6, (220, 212, 196))
        folk(c, 1180, 552, 1.0, MADDER, .12, 1, -1, arm=.9, seed=3)
        for i in range(3): x = (i * 800 + t * 26) % 2300 - 200; q = spline(ell(x, 120 + 40 * i, 130, 26, 12) + np.stack([np.zeros(12), 9 * vn(np.arange(12) * 1.7, i)], 1), True); paint(c, q, (226, 226, 200), "brush", .5, a=.7)
    elif k == 4:
        im = cached("era4", W, 562, lambda q: cathedral(q, 300, 524, .5, dict(RED, snow=(190, 200, 190), snowsh=(150, 170, 160), wall=(232, 230, 214)))); drawimg(c, im, 0, 0); G_((120, 122, 104), 3)
        for i in range(6): x = i * 380 + 60; ink(c, P(x, 540, x, 190), 11, i, UMBER); ink(c, P(x - 44, 216, x + 44, 216), 8, i, UMBER); line(c, spline(P(x - 36, 210, x + 154, 250, x + 344, 210)), 3, "ink", i)
        ink(c, P(-10, 540, W + 10, 540), 7, 1); [ink(c, P(i * 60, 540, i * 60, 556), 8, i, UMBER) for i in range(33)]; x = -260 + t * 235
        with at(c, x, 538, 1.0):
            for j in range(3): X = -330 - j * 270; q = P(X, -40, X, -164, X + 246, -164, X + 246, -40); paint(c, q, (GREEN, OCHRE, BRICK)[j], "brush", .7); ink(c, q, 5, j, smooth=False, closed=True); [paint(c, P(X + 20 + m * 56, -138, X + 60 + m * 56, -138, X + 60 + m * 56, -96, X + 20 + m * 56, -96), (250, 226, 160), None) for m in range(4)]; [c.drawCircle(X + 50 + m * 146, -22, 22, fillp(INK)) for m in (0, 1)]
            q = P(-70, -40, -70, -200, 60, -200, 60, -130, 250, -130, 262, -40); paint(c, q, (52, 56, 60), "brush", .7); ink(c, q, 6, 9, smooth=False, closed=True); q = P(190, -130, 182, -206, 232, -206, 222, -130); paint(c, q, (52, 56, 60), "brush", .6); ink(c, q, 5, 4, smooth=False, closed=True); paint(c, P(-46, -178, 30, -178, 30, -134, -46, -134), (250, 226, 160), None)
            for m, r in ((-20, 34), (90, 34), (196, 26)): c.drawCircle(m, -34 + (34 - r), r, fillp((90, 34, 26))); line(c, ell(m, -34 + (34 - r), r, r, 18), 5, "ink", m, False, True); a = -t * 9; ink(c, P(m - math.cos(a) * r, -34 + (34 - r) - math.sin(a) * r, m + math.cos(a) * r, -34 + (34 - r) + math.sin(a) * r), 4, 3)
        for i in range(12): k_ = (t * 1.3 + i / 12 * 1) % 1; px = x + 206 - k_ * 420 - 0; c.drawCircle(px, 320 - 150 * k_ + 12 * math.sin(i), 16 + 46 * k_, fillp((244, 240, 226), .85 * (1 - k_)))
    else:
        c.drawRect(R, skia.Paint(Shader=lingrad((0, 562), (0, 160), [(170, 54, 26, .8), (0, 0, 0, 0)])))
        for i in range(4): an = -1.57 + .42 * math.sin(t * .8 + i * 1.7) + (i - 1.5) * .16; bx = 260 + i * 460; d = np.array([math.cos(an), math.sin(an)]) * 900; n = np.array([-d[1], d[0]]) * .075; p = skia.Paint(AntiAlias=True, Shader=lingrad((bx, 540), (bx + d[0], 540 + d[1]), [(214, 226, 236, .55), (214, 226, 236, .0)])); c.drawPath(path_of(np.array([[bx, 540], [bx + d[0] - n[0], 540 + d[1] - n[1]], [bx + d[0] + n[0], 540 + d[1] + n[1]]])), p)
        for i in range(5): x = 1900 - t * 120 - i * 210 + 60 * (i % 2); y = 90 + 40 * (i % 3); ink(c, P(x - 40, y, x + 44, y + 2), 11, i, (6, 8, 14)); ink(c, P(x - 4, y - 34, x + 8, y + 34), 9, i, (6, 8, 14)); ink(c, P(x + 36, y - 12, x + 42, y + 12), 6, i, (6, 8, 14))
        im = cached("era5", W, 562, lambda q: (cathedral(q, 1080, 540, .74, dict(RED, wall=(46, 44, 56), wallsh=(24, 24, 34), snow=(70, 66, 74), snowsh=(40, 38, 50), lead=(26, 28, 38), gold=(70, 56, 44), ink=(8, 8, 14)))))
        drawimg(c, im, 0, 0); q = P(1030, 60, 1180, 60, 1170, 150, 1130, 196, 1090, 170, 1056, 214, 1034, 160)
        for i in range(11): x = 60 + i * 182; h = 70 + 150 * rnd(i * 3); (paint(c, P(x - 50, 540, x - 46, 540 - h * .7, x - 20, 540 - h, x + 4, 540 - h * .62, x + 26, 540 - h * .84, x + 52, 540), (12, 10, 16), None), ink(c, P(x + 60, 540, x + 60, 540 - h * 1.5), 15, i, (10, 9, 14))) if abs(x - 1080) > 230 else None
        G_((30, 28, 38)); fl = max(0, math.sin(t * 5.1) * math.sin(t * 13.7)) ** 3; c.drawRect(R, fillp((255, 196, 130), .45 * fl)); snow(c, t, 70, 31, col=(170, 160, 160), v=60, wind=-30, r=(2, 5), h=562, a=.8)
        for i in range(5): flame(c, 200 + i * 400, 545, .5, u + i, i)
    c.restore()
def D3(c, t, T):
    H0 = 760.; n = 6; k = seg(t, 1.9, 16.2); k = ss(k) * .35 + k * .65; Y = -(k * (n * H0 - 120)); u = on2(t); wash(c, (10, 7, 7)); lastq = bump(t, 13.6, 14.2, 17, 17.5) * 7 * abs(math.sin(t * 7)) ** 3
    c.save(); c.translate(lastq * math.sin(t * 90), -Y - 0 + lastq * math.cos(t * 83))
    if Y > -900:       # start with him, at the bottom
        bm = cached("D3b", W, 900, lambda q: mudfield(q, 0, 0, W, 900, 41, (34, 24, 21), (10, 8, 8), 50)); drawimg(c, bm, 0, 240); c.drawRect(skia.Rect.MakeLTRB(0, 240, W, 1200), fillp((6, 4, 5), .5)); glow(c, 960, 800, 620, (214, 150, 74), .34)
        with at(c, 900, 940, .95): draw(c, beast(sit=1, look=(.3, -1), head=-.42, tail=.12 * math.sin(u * 2), ears=.2, blink=1 if 1.1 < t < 1.25 else 0), "dark")
    for i in range(n):
        yb = 240 - i * H0; yt = yb - H0
        if yt + Y * 0 > -Y * 0 + H - 0 - 0 and False: continue
        sy = yt - Y
        if sy > H + 60 or sy < -H0 - 80: continue
        im = cached(("d3m", i % 3), W, 260, lambda q: (mudfield(q, 0, 40, W, 230, 50 + i % 3, (50, 34, 28), (28, 20, 17), 34), logstreet(q, 0, W, 34, MUDP, 5 + i % 3, 30))); 
        with at(c, 0, yb - 200 - 562): era(c, i, t - (1.9 + i * 2.3) + 1.6, u)
        drawimg(c, im, 0, yb - 206); c.drawRect(skia.Rect.MakeLTRB(0, yb - 206 + 0, W, yb - 196), skia.Paint(Shader=lingrad((0, yb - 206), (0, yb - 196), [(0, 0, 0, .0), (0, 0, 0, .3)])))
        if i > 0 or True: c.drawRect(skia.Rect.MakeLTRB(0, yb - 762, W, yb - 720), skia.Paint(Shader=lingrad((0, yb - 762), (0, yb - 720), [(0, 0, 0, .65), (0, 0, 0, 0)])))
        ph = seg(t, 2.1 + i * 2.32, 2.7 + i * 2.32); text(c, ERAS[i], 90, yb - 690, 92, prog=ph, sty="white" if i in (1, 2, 5) else "ink", align="l", seed=i, w=12)
    c.restore(); vign(c, .55, (4, 2, 4)); cap(c, "ABOVE ME, THINGS KEPT HAPPENING.", t, .4, 4.1, 200 - Y, 60, "gold"); fade(c, 1 - ss(seg(t, 0, .4))); fade(c, ss(seg(t, 16.3, 17.2)))

REC = "GREETINGS FROM ONFIM TO DANILO"
KEEP = [set(range(99)), {0,1,2,3,4,5,7,8,10,11,12,13,15,16,17,19,21,22,24,25,26,28,29}, {0,2,3,6,8,11,13,15,18,21,22,24,26}, {0,8,21,22,24}]
def D4(c, t, T):
    u = on2(t); wash(c, (9, 6, 6)); im = cached("D4", W, H, lambda q: mudfield(q, 0, 0, W, H, 61, (26, 19, 17), (9, 7, 7), 30)); drawimg(c, im, 0, 0, a=.55); low = ss(seg(t, 11.5, 17)); glow(c, 960, 800, lerp(720, 330, low), (214, 140, 66), lerp(.30, .10, low))
    times = [(3.75, 6.1, 0), (6.25, 8.6, 1), (8.75, 11.0, 2), (11.25, 13.4, 3)]
    for a, b, k in times:
        if a <= t < b + 2.5:
            fall = max(0, t - (b - .5))
            def per(i, q, n):
                if i not in KEEP[k]: return None
                f = max(0, fall - rnd(i * 3 + k, 0, .8)); return (12 * math.sin(f * 3 + i), 60 * f * f + 30 * f, .6 * f * rnd(i, -1, 1), clamp(1 - f / 1.7), mix((255, 214, 128), (150, 84, 40), .28 * k + .3 * clamp(f)))
            text(c, REC, 960, 330, 80 - 4 * k, prog=seg(t, a, a + 1.5 + .2 * k), sty="gold", seed=17 + k, per=per, wonk=1 + .8 * k)
            REG["caps"].add(("D4", REC + "#" + str(k), a, b, 1.5 + .2 * k))
    dr = .25 + .75 * ss(seg(t, 6, 12)); mth = .35 * sum(bump(t, a, a + .1, a + 1.3, a + 1.6) for a, _, _ in times) * abs(math.sin(u * 11))
    with at(c, 905, 930, .84): draw(c, beast(droop=dr, sit=0, look=(.2, lerp(-.4, .6, dr)), head=lerp(-.2, .34, dr), curl=1, mouth=mth, ears=dr, tail=.06 * math.sin(u * 1.5), squash=.8 * ss(seg(t, 11, 13)), blink=(.35 * low if (t % 3.1) > .16 else 1) if t < 19.0 else 1), "dark", a=lerp(1, .42, low), col=mix((255, 214, 128), (190, 108, 52), low))
    motes(c, t, 26, 3, a=.22 * (1 - low)); vign(c, .8, (0, 0, 0))
    cap(c, "I SAID IT OVER AND OVER, SO I WOULDN'T LOSE IT.", t, .3, 3.9, 160, 54, "gold", col=(226, 170, 96)); cap(c, "DANILO HAD BEEN DEAD SIX HUNDRED YEARS.", t, 13.1, 16.4, 330, 60, "gold", col=(226, 170, 96)); cap(c, "I'M A DRAWING. NOBODY TOLD ME.", t, 16.6, 19.7, 330, 60, "gold", col=(226, 170, 96)); fade(c, 1 - ss(seg(t, 0, .5))); fade(c, ss(seg(t, 19.3, 20)), (0, 0, 0))

# =========================================================================================== ACT V: THE LIGHT
def skyday(c, a=1.0):
    wash(c, SKY56, a); c.drawRect(SCR, tpaint("crayon", .22 * a, scale=1.4)); c.drawRect(SCR, skia.Paint(Shader=radgrad((960, 260), 1100, [(255, 250, 226, .85 * a), (255, 244, 206, .25 * a), (0, 0, 0, 0)])))
def E1(c, t, T):
    u = on2(t); wash(c, (0, 0, 0)); SC = [1.25, 1.875, 2.5]; op = sum(eo(seg(t, a, a + .3)) * w for a, w in zip(SC, (.05, .10, .30))) + .9 * sss(seg(t, 2.8, 3.9)); hh = 14 + 0
    if op > 0:
        xs = np.linspace(-40, W + 40, 60); mid = 250 + 30 * vn(xs / 300, 3); w_ = op * 780 * (1 - ((xs - 960) / 1500) ** 2 * (1 - min(1, op) * .9)); w_ = np.maximum(0, w_); up = np.stack([xs, mid - w_ * .8 + 14 * vn(xs / 40, 5) * min(1, op * 4)], 1); dn = np.stack([xs, mid + w_ * .55 + 16 * vn(xs / 36, 9) * min(1, op * 4)], 1)
        pa = path_of(np.vstack([up, dn[::-1]])); mud = cached("E1m", W, H, lambda q: mudfield(q, 0, 0, W, H, 71, (52, 36, 29), (20, 14, 12), 70)); drawimg(c, mud, 0, 0, a=min(1, op * 1.6)); c.save(); c.clipPath(pa, True); skyday(c); 
        for i in range(3): x = (i * 760 + t * 22) % 2500 - 260; q = spline(ell(x, 90 + 60 * i, 200, 44, 14) + np.stack([np.zeros(14), 12 * vn(np.arange(14) * 1.7, i)], 1), True); paint(c, q, CREAM, "crayon", .25, a=.85)
        c.restore(); ink(c, up, 7, 3, smooth=False, a=.8); ink(c, dn, 7, 4, smooth=False, a=.8)
        for a in SC:
            kk = seg(t, a, a + .7)
            if 0 < kk < 1: [c.drawCircle(960 + rnd(j * 3 + a, -700, 700), 270 + 60 * rnd(j) + 700 * kk * kk * rnd(j, .6, 1.4), rnd(j, 4, 14), fillp((90, 62, 46), 1 - kk ** 3)) for j in range(26)]
    lit = ss(seg(t, 2.6, 3.8))
    if t > 1.9: glow(c, 960, 200, 1300, (255, 246, 214), .35 * lit)
    hd = back(seg(u, 3.7, 4.9), .9); lift = ss(seg(t, 10.9, 12.3)); hy = lerp(-760, 330, hd) - 40 * lift + 8 * math.sin(u * 2); tips = None
    if t > 3.6: tips = bighand(c, 1090, hy - 60 * lift, 1.0, .03 * math.sin(u * 1.3), spread=lerp(.35, 1.0, eo(seg(u, 4.4, 5.1))) - .4 * lift, curl=.6 * lift)
    wk = ss(seg(u, 1.4, 2.4)); awe = ss(seg(u, 4.6, 5.4)); gx, gy = 470, 1010 - 150 * lift
    cl = mix((190, 108, 52), INK, ss(seg(t, 2.8, 3.8)))
    if t < 3.8: 
        with at(c, gx, gy, .92): draw(c, beast(droop=1 - wk, look=(.4, -1 * wk), head=.3 - .6 * wk, blink=1 if t < .9 or 1.25 < t < 1.4 else 0, ears=1 - wk, tail=0, neck=-.06 * ss(seg(t, 2.6, 3.4))), "dark", col=cl, a=(.55 + .45 * wk))
    if t > 3.0:
        with layer(c, ss(seg(t, 3.0, 3.8))), at(c, gx, gy, .92): draw(c, beast(look=(.9, -.75), head=-.34 - .08 * awe, neck=-.06, mouth=.35 * awe, tail=.5 * math.sin(u * 9) * ss(seg(t, 7.6, 8.4)), ears=.0, blink=1 if 7.3 < t < 7.42 else 0), "cut", shadow=(10, 14, .3))
    if tips and t > 5.0:
        for i in range(5):
            ta = 5.0 + i * BEAT * .8; k = seg(t, ta, ta + .3)
            if k > 0 and lift < .5: d = P(-34, 14, -30, 34, 0, 44, 26, 38, 46, 20)[i]; text(c, str(i + 1), tips[i][0] + d[0], tips[i][1] + d[1] - 10, 66, prog=k, sty="red", seed=i, w=10, a=1 - ss(seg(t, 10.6, 11))); REG["caps"].add(("E1", "%d" % (i + 1), round(ta, 3), 11.0, .3))
    vign(c, .5 * (1 - .6 * lit), (10, 6, 4))
    yy = 96
    cap(c, "FIVE FINGERS.", t, 7.6, 9.4, 120, 80, "ink", 110, "l", w=9); cap(c, "I HAD NEVER SEEN", t, 9.5, 12.2, 120, 66, "ink", 110, "l", w=8); cap(c, "IT DONE RIGHT.", t, 10.3, 12.2, 226, 66, "ink", 110, "l", w=8); fade(c, ss(seg(t, 11.9, 12.5)), CREAM)

SW = [(1.25, (-200, 250), (2100, 180)), (1.875, (2100, 440), (-200, 520)), (2.5, (-200, 760), (2100, 700)), (3.125, (2100, 960), (-200, 1000))]
def tentbg(k):
    k.drawRect(SCR, fillp(SKY56)); k.drawRect(SCR, tpaint("crayon", .22, scale=1.4)); k.drawRect(SCR, skia.Paint(Shader=radgrad((960, 200), 1200, [(255, 250, 226, .8), (0, 0, 0, 0)])))
    for i in range(4): x = 200 + i * 560; q = spline(ell(x, 120 + 70 * (i % 2), 230, 50, 14) + np.stack([np.zeros(14), 13 * vn(np.arange(14) * 1.7, i + 4)], 1), True); paint(k, q, CREAM, "crayon", .25, a=.9)
def E2(c, t, T):
    u = on2(t)
    if t < 7.5:
        drawimg(c, cached("tent", W, H, tentbg), 0, 0); lean = ss(seg(t, 3.4, 5.6)); y = lerp(560, 600, lean)
        portrait(c, 1560, 520, 1.35, 1, look=(-.6, .9), tilt=-.10 + .02 * math.sin(u * 2), brow=.6 * lean, blink=1 if 5.0 < t < 5.12 else .1); portrait(c, 330, 560, 1.3, 7, look=(.6, .9), tilt=.10 + .02 * math.sin(u * 2.3), brow=.8 * lean, blink=1 if 4.3 < t < 4.42 else 0)
        portrait(c, 940, y, lerp(1.95, 2.2, lean), 0, look=(.1 + .3 * math.sin(u * 1.4), .9), tilt=.03 * math.sin(u * 1.5), brow=.7 * lean, smile=.5 + .6 * lean, blink=1 if (4.0 < t < 4.12 or 6.4 < t < 6.52) else .05, mouth=.35 * bump(t, 5.6, 5.9, 7, 7.2))
        # we are under seven hundred years of mud; a wet brush wipes it from our eyes
        with layer(c):
            mud = cached("E2m", W, H, lambda q: mudfield(q, 0, 0, W, H, 81, (58, 40, 31), (34, 24, 19), 40)); drawimg(c, mud, 0, 0)
            for i, (a, p, q) in enumerate(SW):
                k = eo(seg(t, a, a + .58), 1.6)
                if k > 0:
                    p, q = np.array(p, float), np.array(q, float); e = p + (q - p) * k; n = 26
                    for j in range(n): o = (j / (n - 1) - .5) * 330; ex = 46 * n1(j * 1.7, i); d = 1 if q[0] > p[0] else -1; pp = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * (1 if (j + i) % 5 else .72))), StrokeWidth=17, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, BlendMode=skia.BlendMode.kDstOut); yy = p[1] + o; c.drawPath(path_of(np.stack([np.linspace(p[0], e[0] + ex * d, 12), np.linspace(p[1] + o, e[1] + o, 12) + 9 * vn(np.linspace(0, 6, 12), j + i * 40)], 1), False), pp)
            k = ss(seg(t, 3.5, 4.4)); 
            if k > 0: c.drawRect(SCR, skia.Paint(Color=skia.Color(0, 0, 0, int(255 * k)), BlendMode=skia.BlendMode.kDstOut))
        for i, (a, p, q) in enumerate(SW):       # the brush itself
            k = eo(seg(t, a, a + .58), 1.6)
            if 0 < k < 1:
                e = np.array(p, float) + (np.array(q, float) - np.array(p, float)) * k; d = 1 if q[0] > p[0] else -1
                with at(c, e[0], e[1], 1, .0): paint(c, P(-60 * d, -150, 40 * d, -164, 74 * d, 168, -44 * d, 152), (214, 190, 140), "wood", .8, trot=0); [ink(c, P(-50 * d, -140 + j * 20, 56 * d, -150 + j * 21), 3, j, a=.6) for j in range(16)]; q_ = P(-60 * d, -160, -150 * d, -150, -150 * d, 150, -44 * d, 162); paint(c, q_, (120, 126, 128), "brush", .6); ink(c, q_, 6, 2, smooth=False, closed=True); q_ = P(-150 * d, -120, -900 * d, -60, -900 * d, 70, -150 * d, 130); paint(c, q_, BRICK, "wood", .7); ink(c, q_, 6, 3, smooth=False, closed=True)
                for j in range(14): c.drawCircle(e[0] + d * rnd(j + i * 9, 20, 260), e[1] + rnd(j * 3 + i, -240, 260), rnd(j, 4, 12), fillp((224, 240, 244), .8))
        for j in range(16): k = seg(t, 1.6 + j * .12, 6 + j * .1); x = rnd(j * 3) * W; y0 = rnd(j * 7) * 800; c.drawPath(path_of(spline(ell(x, y0 + 240 * k * k, rnd(j, 5, 11), rnd(j, 8, 17), 10), True)), fillp((240, 250, 252), .5 * bump(k, 0, .05, .8, 1)))
        cap(c, "JULY, 1956.", t, 3.9, 7.0, 84, 76, "ink", 120, "l"); vign(c, .35, (30, 20, 20)); fade(c, 1 - ss(seg(t, 0, .5)), CREAM)
        fade(c, ss(seg(t, 7.1, 7.5)), CREAM)
    else:
        k = t - 7.5; wash(c, CREAM); c.drawRect(SCR, tpaint("crayon", .16, scale=1.6)); W1 = [2.5, 3.75, 5.0]; z = lerp(1.0, 1.05, k / 7.5)
        with cam(c, W / 2, H / 2, z):
            o = xf(bark_outline(872, 420), 960, 480); f = path_of(o); c.save(); c.translate(14, 24); c.drawPath(f, fillp((90, 60, 40), .35, blur=18)); c.restore(); c.drawPath(f, tpaint("bark", 1, scale=1.1, ox=400)); line(c, o, 11, "ink", 1, smooth=False, closed=True, boil=0, col=(96, 54, 28)); [c.drawCircle(*((o[i] - [960, 480]) * .95 + [960, 480]), 6, fillp((60, 32, 18), .8)) for i in range(0, 90, 3)]
            said = sum(k >= a for a in W1); lk = ss(seg(u - 7.5, 1.6, 2.2)); wag = .8 * math.sin(u * 11) * ss(seg(k, 2.6, 3.4)); hop = abs(math.sin((u - 7.5) * 8)) * 18 * ss(seg(k, 5.0, 5.4)) * (1 - ss(seg(k, 6.6, 7.2)))
            with at(c, 520, 770 - hop, 1.12): draw(c, beast(look=(.9, -.5) if k > 1.6 else (.2, .3), head=-.10 * lk - .10 * (said > 2), ears=.8 * (1 - lk), tail=wag, mouth=.4 * (said > 2), blink=1 if 1.2 < k < 1.34 else 0, wd=6.4), "line", boil=.9)
            rows = [range(0, 7), range(7, 14), range(14, 22)]
            def cf(n):
                r = 0 if n < 7 else 1 if n < 14 else 2; a = W1[r] + (n - [0, 7, 14][r]) * .07; q = ss(seg(k, a, a + .3)); return mix((54, 27, 12), (206, 40, 20), q)
            for r in range(3): q = bump(k, W1[r], W1[r] + .3, W1[r] + .9, 7.6); glow(c, GX - 60 + 350, GY + 110 + r * 170, 460, (255, 190, 80), .34 * q, skia.BlendMode.kOverlay) if q > 0 else None
            c.save(); c.translate(-60, 40); c.save(); c.translate(GX + GW / 2, GY + GH / 2); c.scale(.92, .92); c.translate(-GX - GW / 2, -GY - GH / 2); greet(c, lambda n: -9, k, colfn=cf); line(c, P(GX, GY, GX + GW, GY + 6, GX + GW - 6, GY + GH, GX + 4, GY + GH - 8), 9, "bark", 5, False, True, boil=.7); c.restore(); c.restore()
            c.drawRect(SCR, skia.Paint(Shader=lingrad((300 + 260 * k, 0), (900 + 260 * k, 900), [(255, 255, 255, 0), (255, 255, 255, .20), (255, 255, 255, 0)], [.3, .5, .56])))
        cap(c, "SOMEONE READ IT OUT LOUD.", t, 7.9, 9.85, 958, 60, "ink"); 
        for i, s in enumerate(("GREETINGS", "FROM ONFIM", "TO DANILO.")): cap(c, s, t, 7.5 + W1[i], 14.8, 958, 66, "red", (430, 960, 1490)[i])
        fade(c, 1 - ss(seg(k, 0, .4)), CREAM); vign(c, .3, (90, 40, 20))

def niche(c, k, x, y, w, h, t, mouth=0, look=(0, .7), blink=0, dim=0.0, tilt=0):
    d = FOLKS[k % 15]; r = w / 2; a = np.vstack([P(x - r, y + h / 2, x - r, y - h / 2 + r * .8), np.stack([x - np.cos(np.linspace(0, math.pi, 26)) * r, y - h / 2 + r * .8 - np.sin(np.linspace(0, math.pi, 26)) * r * .8], 1), P(x + r, y - h / 2 + r * .8, x + r, y + h / 2)]); pa = path_of(a)
    c.drawPath(pa, fillp(d["bg"])); c.drawPath(pa, tpaint("tempera", .5, scale=.8, ox=k * 77)); c.save(); c.clipPath(pa, True); portrait(c, x, y + h * .07, w / 330, k, look=look, blink=blink, mouth=mouth, halo=GOLD, tilt=tilt, smile=.95); c.restore(); line(c, a, 13 * w / 330, "ink", k, smooth=False, col=GOLD, taper=(1, 1), boil=0); line(c, a, 4.5 * w / 330, "ink", k + 1, smooth=False, boil=0)
def E3(c, t, T):
    u = on2(t); BT = 2 * BEAT; Z1 = 5.0
    # a wall of readers, arranged like an iconostasis; begin close on one, then the next, then everyone
    order = [6, 8, 7, 3]; CW, CH = 400., 520.; pos = {}
    for i in range(15): pos[i] = (i % 5 * CW, i // 5 * CH)
    G5 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
    if t < Z1:
        i = min(3, int(t / BT)); f = (t - i * BT) / BT; px, py = pos[order[i]]; qx, qy = pos[order[max(0, i - 1)]]; m = back(seg(f, 0, .32), .8) if i else 1; X, Y = lerp(qx, px, m), lerp(qy, py, m); z = 2.15
    else: m = sss(seg(t, Z1, Z1 + 3.2)); px, py = pos[order[3]]; X, Y = lerp(px, 2 * CW, m), lerp(py, CH, m); z = lerp(2.15, .70, m)
    wash(c, MADDER); c.drawRect(SCR, tpaint("tempera", .8, scale=1.4))
    with cam(c, X, Y - 6 + 40 * (1 - seg(t, Z1, Z1 + 3.2)), z):
        for gx in range(-3, 9):
            for gy in range(-2, 5):
                k = (gx % 5) + 5 * (gy % 3); 
                sx, sy = (gx * CW - X) * z, (gy * CH - Y) * z
                if abs(sx) > W / 2 + CW * z or abs(sy) > H / 2 + CH * z: continue
                sd = k * 3 + gx + gy * 7; act = t < Z1 and (gx, gy) == (order[min(3, int(t / BT))] % 5, order[min(3, int(t / BT))] // 5); up = ss(seg(t, 8.4 + .08 * abs(gx - 2) + .1 * abs(gy - 1), 8.8 + .08 * abs(gx - 2) + .1 * abs(gy - 1)))
                rd = abs(math.sin(u * 9 + sd)) * (1 if act else .0) + (abs(math.sin(u * 8 + sd * 1.7)) * bump(t, 5.4, 6.2, 7.8, 8.4)); lx = .7 * math.sin(u * 2.4 + sd) * (1 - up)
                niche(c, k, gx * CW, gy * CH, 340, 450, t, mouth=.55 * rd, look=(lx, lerp(.9, .0, up)), blink=1 if (u * .9 + sd * .37) % 3.1 < .12 else 0, tilt=.05 * math.sin(u * 1.2 + sd))
    vign(c, .6, (30, 4, 8))
    c.drawRect(skia.Rect.MakeLTRB(0, 740, W, H), skia.Paint(Shader=lingrad((0, 740), (0, 1040), [(30, 6, 8, 0), (30, 6, 8, .88)])))
    # he runs along the bottom, asking each one
    bx = lerp(-300, 330, eo(seg(t, 0, .8))) + 60 * math.sin(t * .8); 
    with at(c, bx if t < Z1 else lerp(330 + 60 * math.sin(4), 250, ss(seg(t, 5, 6))), 1052, .56): draw(c, beast(walk=u * 1.8, amp=1 if t < 5.4 else 0, look=(.6, -1), head=-.45, mouth=.4 * abs(math.sin(u * 8)) * (t < 8.4), tail=.6 * math.sin(u * 9)), "cut", shadow=(8, 12, .4))
    for i in range(4): cap(c, "ARE YOU DANILO?", t, i * BT + .12, (i + 1) * BT - .02 if i < 3 else 5.6, 950, 64, "white", 1060, seed=20 + i, sp=.03)
    cap(c, "ARE YOU? ARE YOU? ARE YOU?", t, 6.2, 11.6, 950, 64, "white", 1060, sp=.09); fade(c, ss(seg(t, T - .5, T)), (160, 104, 56))

def E4(c, t, T):
    u = on2(t); near = sss(seg(t, 3.0, 5.0)); barkground(c, 8200 + 0, 1500, lerp(1, 1.12, near)); x = lerp(-420, 900, ss(seg(u, .2, 3.0))); sc = lerp(1.0, 2.15, near); wk = bump(u, .1, .3, 4.6, 5.0)
    turn = ss(seg(u, 2.4, 3.0)); tilt = .26 * back(seg(u, 8.7, 9.2)) * (1 - ss(seg(u, 10.6, 11.0))); done = ss(seg(u, 10.8, 11.3)); y = lerp(780, 1240, near); br = eo(seg(u, 12.0, 12.8), 2) * (1 - ss(seg(t, 14.4, 15)))
    lk = (.6, 0) if t < 2.2 else (-.9, 0) if t < 2.7 else (0, .1) if t < 9.4 else (0, .15)
    with at(c, x - 330 * near, y, sc): draw(c, beast(walk=u * 1.6, amp=wk, look=lk, head=-.05 + tilt - .16 * bump(t, 11.8, 12.2, 13.8, 14.4), neck=.02 + .10 * bump(t, 5.6, 6.0, 7.4, 8.0), blink=1 if (6.9 < t < 7.03 or 9.7 < t < 9.84 or 9.98 < t < 10.1 or 13.4 < t < 13.56) else 0, mouth=max(.4 * bump(t, 5.4, 5.6, 6.6, 6.9) * abs(math.sin(u * 9)), .55 * bump(t, 11.9, 12.1, 13.9, 14.4), .16 * done), tail=(.25 * math.sin(u * 4) + done * .7 * math.sin(u * 12)), ears=.5 * bump(t, 7.6, 7.9, 8.6, 8.9), breath=br * .9, wd=lerp(6.4, 4.8, near)), "line", boil=1.0)
    roomlight(c, t + 200, .75)
    tx = 1340
    cap(c, "ARE YOU DANILO?", t, 5.4, 10.2, 130, 84, "bark", 1370, seed=11, w=10); cap(c, "CLOSE ENOUGH.", t, 10.6, 14.9, 130, 84, "bark", 1370, w=10)
    text(c, "GREETINGS", 1530, 560, 76, prog=seg(t, 12.2, 12.9), seed=5, w=9, a=1 - ss(seg(t, 14.6, 15))); text(c, "FROM ONFIM.", 1530, 670, 76, prog=seg(t, 12.8, 13.6), seed=6, w=9, a=1 - ss(seg(t, 14.6, 15))); REG["caps"].add(("E4", "GREETINGS FROM ONFIM.", 12.2, 14.8, 1.4))
    fade(c, 1 - ss(seg(t, 0, .5)), (160, 104, 56))

def F(c, t, T):
    u = on2(t); barkground(c, 2000 + (104 * min(t, 17) + 104 * 3 * eo(seg(t, 17, 23), 2)), 700, 1.0); sp = 176; y = 900; dist = 104 * min(t, 17) + 104 * 3 * eo(seg(t, 17, 23), 2) ; ox = -dist + 1080; N = 14
    f = lambda i: abs(math.sin(u / BEAT * math.pi * .5 + i * .9)) * 13
    fing = [3, 4, 5, 3, 6, 4, 2, 5, 3, 7, 4, 3, 5, 4, 6, 3, 5, 4, 5, 3, 4]
    with at(c, ox - 330, y + 60, -.80, 0, .80): draw(c, beast(walk=u * .8, amp=.8, look=(.5, 0), tail=.5 * math.sin(u * 6), mouth=.2), "line", boil=1.0)
    for i in range(N):
        x = ox + i * sp; 
        if -200 < x < W + 200:
            h = [1.0, .92, .72, 1.05, .70, .96, 1.0, .74, 1.08, .9, .7, 1.0, .95, .74, 1.04, .72, .98, .9, 1][i]
            pr = figure(h, 0, 0, 0, 0, hair=[1, 0, 2, 3, 0, 1, 2, 0, 3, 2, 1, 0, 2, 1, 0, 2, 3, 0, 1][i], arms=False, wd=6.2, smile=.8, look=-.6); s = 1.0; sw = math.sin(u / BEAT * math.pi * .5 + i * .9) * 14
            lg = [(None, [(P(-16, 4, -16 + sw, 84), 6.6, False), (P(-16 + sw, 84, -2 + sw, 86), 6.6, False), (P(16, 4, 16 - sw, 84), 6.6, False), (P(16 - sw, 84, 30 - sw, 86), 6.6, False)])]
            with at(c, x, y - 26 - f(i)): draw(c, lg + pr, "line", boil=1.0, seed=i)
            hx = x + sp / 2; ya = y - 26 - f(i) - 88 * h; h2 = [1.0, .92, .72, 1.05, .70, .96, 1.0, .74, 1.08, .9, .7, 1.0, .95, .74, 1.04, .72, .98, .9, 1][(i + 1) % N]; yb = y - 26 - f(i + 1) - 88 * h2; hy = (ya + yb) / 2 + 30
            line(c, spline(P(x + 38, ya, (x + 38 + hx) / 2, (ya + hy) / 2 + 8, hx - 4, hy)), 6.4, "bark", i, False)
            for q, w, cl in rake(hx - 4, hy, .15 if i < N - 1 else -.25, fing[i % 21] if i < N - 1 else 5, 21 if i < N - 1 else 27, 7 if i < N - 1 else 8.5): line(c, q, w, "bark", i, False)
            if i < N - 1:
                line(c, spline(P(x + sp - 38, yb, (x + sp - 38 + hx) / 2, (yb + hy) / 2 + 8, hx + 6, hy)), 6.4, "bark", i + 50, False)
                for q, w, cl in rake(hx + 6, hy + 2, math.pi - .1, fing[(i * 5 + 2) % 21], 21, 7): line(c, q, w, "bark", i, False)
    line(c, np.stack([np.linspace(-20, W + 20, 70), y + 62 + 5 * vn((np.linspace(0, W, 70) + dist) / 90, 2)], 1), 5, "bark", 3, False)
    roomlight(c, t + 230, .8)
    for a, b, l1, l2 in ((.6, 5.4, "ONFIM WAS A REAL BOY.", "HE LIVED IN NOVGOROD, ABOUT 1260."), (5.8, 10.6, "HE DID HIS HOMEWORK ON BIRCH BARK, AND GOT BORED.", "THE WET GROUND KEPT IT FOR SEVEN HUNDRED YEARS."), (11.0, 15.4, "THE BEAST, THE RIDER, THE FINGERS", "AND THE GREETING ARE HIS."), (15.9, 21.9, "DRAWN, SCORED AND WRITTEN IN CODE BY CLAUDE,", "WHO IS ALSO MADE OF THINGS PEOPLE WROTE DOWN.")):
        cap(c, l1, t, a, b, 200, 50); cap(c, l2, t, a + .8, b, 300, 50)
    fade(c, 1 - ss(seg(t, 0, .5)), (160, 104, 56)); fade(c, ss(seg(t, T - 1.6, T - .3)))

SHOTS = [("A1", A1, 5), ("A2", A2, 5), ("A3", A3, 3), ("TT", TT, 2), ("B1", B1, 3), ("B2", B2, 5), ("B3", B3, 6), ("R1", R1, 4), ("R2", R2, 3), ("R3", R3, 4), ("C1", C1, 5), ("C2", C2, 5), ("C3", C3, 5),
         ("D1", D1, 4), ("D2", D2, 7), ("D3", D3, 7), ("D4", D4, 8), ("E1", E1, 5), ("E2", E2, 6), ("E3", E3, 5), ("E4", E4, 6), ("F", F, 9)]
START = {}; _b = 0
for n, f, b in SHOTS: START[n] = _b * BAR; _b += b
TOTAL = _b * BAR
DARK = {"C3", "D1", "D2", "D3", "D4", "C2"}
def render(c, frame):
    t = frame / FPS; set_frame(frame)
    for n, f, b in SHOTS:
        if START[n] <= t + 1e-9 < START[n] + b * BAR: CUR[0] = n; f(c, t - START[n], b * BAR); return n
