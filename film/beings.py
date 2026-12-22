"""Onfim's drawings, as living puppets. Every being is a list of parts: (fill polygon | None, [(line, width, closed)])."""
from engine import *
from glyphs import glyph, text

def limb(pts, ws, sub=9):
    """tapered limb polygon around a spline centre-line"""
    q = spline(np.asarray(pts, float), False, sub); k = np.linspace(0, len(ws) - 1, len(q)); w = np.interp(k, range(len(ws)), ws)
    d = np.gradient(q, axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-6); n = np.stack([-d[:, 1], d[:, 0]], 1)
    return q + n * w[:, None] / 2, q - n * w[:, None] / 2, q
def limbpoly(pts, ws): a, b, _ = limb(pts, ws); return np.vstack([a, b[::-1]])

def rake(x, y, ang, n, ln=26, sp=9, wd=4.6):
    """Onfim's hands: garden rakes, with however many fingers came out. n may be fractional while being drawn."""
    out = []; m = max(1, math.ceil(n)); w = (m - 1) * sp
    ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
    out.append((P(x - vx * w / 2, y - vy * w / 2, x + vx * w / 2, y + vy * w / 2), wd, False))
    for i in range(m):
        k = clamp(n - i); o = -w / 2 + i * sp; l = ln * (1 + .16 * math.sin(i * 2.1 + n)) * k; f = (i - (m - 1) / 2) * .10
        ax, ay = math.cos(ang + f), math.sin(ang + f)
        out.append((P(x + vx * o, y + vy * o, x + vx * o + ax * l, y + vy * o + ay * l), wd, False))
    return out

MODES = {
    "line":  dict(fill=None, sty="bark"),
    "cut":   dict(fill="bark", sty="bark", edge=(252, 234, 200)),       # a figure cut free of the bark
    "dark":  dict(fill="barkdark", sty="gold", fa=.92),
    "ghost": dict(fill=None, sty="gold"),
    "white": dict(fill=None, sty="white"),
}
def draw(c, parts, mode="line", a=1.0, boil=1.4, wk=1.0, seed=0, shadow=None, col=None):
    M = MODES[mode]; fills = [path_of(p) for p, _ in parts if p is not None]
    if shadow and M["fill"]:
        c.save(); c.translate(shadow[0], shadow[1])
        for f in fills: c.drawPath(f, fillp((20, 8, 6), shadow[2] * a, blur=shadow[3] if len(shadow) > 3 else 0))
        c.restore()
    if M.get("edge"):
        e = fillp(M["edge"], a); e.setStyle(skia.Paint.kStroke_Style); e.setStrokeWidth(13); e.setStrokeJoin(skia.Paint.kRound_Join)
        for f in fills: c.drawPath(f, e)
    k = 0
    for p, ls in parts:
        if p is not None and M["fill"]:
            f = path_of(p); c.drawPath(f, tpaint(M["fill"], a * M.get("fa", 1), scale=.8, ox=seed * 311, oy=seed * 97))
        for q, w, cl in ls: line(c, q, w * wk, M["sty"], seed * 17 + k * 7, smooth=False, closed=cl, boil=boil, a=a, col=col); k += 1

def strokes(parts, order=None, wk=1.0, pause=34, tf=None):
    S = Strokes()
    for i in (order or range(len(parts))):
        for q, w, cl in parts[i][1]: S.add(tf(q) if tf else q, w * wk, smooth=False, closed=cl, pause=pause)
    return S

# ================================================================== THE BEAST (after letter no. 199)
def beast(walk=0.0, amp=0.0, head=0.0, neck=0.0, blink=0.0, look=(0, 0), mouth=0.0, breath=0.0, tail=0.0, curl=1.0, sit=0.0, squash=0.0, ears=0.0, droop=0.0, wd=6.0, gallop=0.0):
    """origin: ground under the belly. faces right. ~480 wide, 400 tall."""
    pr = []; L = lambda p, w=1.0, cl=False: (p, wd * w, cl)
    bob = abs(math.sin(walk * 2 * math.pi)) * 7 * amp - squash * 26
    by = -128 + sit * 26 - bob + droop * 26; br = -sit * .30 + math.sin(walk * 2 * math.pi) * .10 * gallop
    T = lambda p: xf(p, 0, by, 1, br)
    # tail: a rising stalk that coils
    cv = curl; a0 = 2.7 + tail * .28; cx, cy = -232 - tail * 14, -104 + droop * 70 + tail * 10
    n = 34; th = np.linspace(0, 2 * math.pi * (1.1 + .85 * cv), n); r = np.linspace(66, 11, n)
    sp = np.stack([cx + np.cos(th + a0 - math.pi * .62) * r, cy + np.sin(th + a0 - math.pi * .62) * r * .96], 1)
    tl = np.vstack([P(-128, -8, -176, 2, -222, -8, -262 - tail * 10, -44), sp[2:]]) if False else np.vstack([P(-130, -10, -170, 14, -214, 22), sp[np.argmin(np.hypot(sp[:, 0] + 268, sp[:, 1] + 50)[:10]) if True else 0:]])
    A, B, Q = limb(tl, [26, 22, 19, 17, 15, 13, 11, 8], 4); pr.append((T(np.vstack([A, B[::-1]])), [L(T(A)), L(T(B))]))
    # far legs, near legs
    hips = [(-88, 24), (98, 22), (-122, 26), (62, 26)]; ph = [.5, 0, 0, .5]
    if gallop: ph = [.08, .55, 0, .47]
    legs = []
    for i, (hx, hy) in enumerate(hips):
        h = T(P(hx, hy))[0]; u = (walk + ph[i]) % 1.0; sw = math.sin(u * 2 * math.pi) * (44 + 62 * gallop) * amp; lift = max(0, math.cos(u * 2 * math.pi)) * (34 + 40 * gallop) * amp
        back_ = hx < 0
        fx, fy = h[0] + sw + (52 * sit if back_ else 4), -lift - squash * 6
        kx, ky = (h[0] + fx) / 2 + (-20 if back_ else 14) * (1 + sit * 1.7), (h[1] + fy) / 2 + 6
        A, B, Q = limb(P(h[0], h[1] - 14, kx, ky, fx, fy - 10), [40, 27, 20], 8)
        ft = P(fx - 11, fy - 13, fx - 13, fy - 1, fx + 26, fy + 1, fx + 30, fy - 8, fx + 10, fy - 15)
        toes = [L(P(fx + 8 + 8 * j, fy - 9, fx + 13 + 9 * j, fy + 4), .7) for j in range(3 if i % 2 else 2)]
        legs.append((np.vstack([A, ft, B[::-1]]), [L(A), L(np.vstack([A[-1:], ft, B[-1:]])), L(B)] + toes))
    pr += legs[:2]
    body = spline(P(-152, -6, -136, -52, -70, -72, 10, -64, 78, -76, 138, -62, 158, -14, 128, 32, 40, 46, -60, 44, -130, 34), True)
    # neck + head
    na = neck + br * .3; base = T(P(112, -38))[0]
    top = base + xf(P(62 - droop * -34, -172 + droop * 120), 0, 0, 1, na)[0]
    mid = (base + top) / 2 + xf(P(-24 + droop * 30, -6), 0, 0, 1, na)[0]
    NA, NB, NQ = limb(np.array([base + [-10, 26], mid, top]), [98, 58, 46], 9)
    mane = [L(np.array([NB[i], NB[i] + xf(P(-20 - 6 * rnd(i), -9 + 5 * rnd(i + 3)), 0, 0, 1, na)[0]]), .72) for i in range(3, len(NB) - 2, 2)]
    if NB[len(NB) // 2, 0] > NA[len(NA) // 2, 0]: NA, NB = NB, NA; mane = [L(np.array([NB[i], NB[i] + xf(P(-20 - 6 * rnd(i), -9 + 5 * rnd(i + 3)), 0, 0, 1, na)[0]]), .72) for i in range(3, len(NB) - 2, 2)]
    pr.append((T(body), [L(T(body), 1.05, True)]))
    pr += legs[2:]
    fur = [L(T(P(x, y, x - 13, y + 17)), .62) for x, y in [(-104, -34), (-74, -48), (-44, -34), (-14, -46), (18, -30), (-88, -6), (-54, -10), (-22, -6), (12, 0), (44, -8), (-36, 18), (0, 22), (-70, 16)]]
    pr.append((np.vstack([NA, NB[::-1]]), [L(NA), L(NB)] + mane + fur))
    h = lambda p: xf(p, top[0], top[1], 1.06, head)
    er = ears
    e1 = P(-34, -30, -48 - 12 * er, -88 + 30 * er, -8, -50); e2 = P(-4, -46, 6 - 26 * er, -100 + 36 * er, 24, -44)
    pr.append((h(e2), [L(h(e2))])); pr.append((h(e1), [L(h(e1))]))
    jaw = mouth * .42; jw = xf(spline(P(-14, 14, 10, 20, 56, 20, 84, 14, 82, 28, 48, 40, 4, 38)), 0, 0, 1, jaw)
    pr.append((h(jw), [L(h(jw))]))
    hd = spline(P(-44, 8, -46, -26, -22, -50, 16, -50, 52, -36, 92, -22, 104, -4, 92, 12, 50, 14, 8, 20, -26, 28), True)
    ex, ey = 6 + look[0] * 5, -20 + look[1] * 5
    face = [L(h(hd), 1.0, True), L(h(P(88, -14, 92, -8)), .9)]
    if blink > .5: face.append(L(h(spline(P(-12, -20, 6, -14, 24, -20))), .9))
    else:
        face.append(L(h(ell(6, -20, 17, 17 * (1 - blink), 16)), .85, True)); face.append(L(h(ell(ex, ey, 3.0, 3.4, 14)), -2.7, True))
    if mouth > .12:
        zz = np.stack([np.linspace(26, 90, 8), 13 + np.array([0, 11, 0, 11, 0, 11, 0, 8]) * min(1, mouth * 1.6)], 1); face.append(L(h(zz), .7))
    pr.append((h(hd), face))
    if breath > 0:                                     # the feathered roar
        m = P(112, 16)[0]; bl = []; k = breath
        pr.append((None, [L(h(spline(P(108, 14, 108 + 60 * k, 20, 108 + 150 * k, 4))), .95)] + [q for i in range(5) if k > i * .16 for q in
            (L(h(P(122 + i * 26 * k, 16 - i, 122 + i * 26 * k + 26 * k, 16 - i - 26 * k)), .8), L(h(P(122 + i * 26 * k, 17 - i, 122 + i * 26 * k + 28 * k, 17 - i + 24 * k)), .8))]))
    return pr

# ================================================================== THE RIDER (after letter no. 200)
def horse(gait=0.0, amp=0.0, rear=0.0, head=0.0, wd=6.0):
    pr = []; L = lambda p, w=1.0, cl=False: (p, wd * w, cl)
    bob = math.sin(gait * 2 * math.pi) * 12 * amp; by = -170 - bob - rear * 40; br = -rear * .62 + math.sin(gait * 2 * math.pi + .8) * .09 * amp
    T = lambda p: xf(p, 0, by, 1, br)
    for i in range(5):
        k = math.sin(gait * 2 * math.pi + i * .4) * 14 * amp
        pr.append((None, [L(T(spline(P(-148, -14 + i * 3, -186 - i * 6, -8 + i * 8 + k * .4, -214 - i * 7 - 20 * amp, 38 + i * 15 + k - 30 * amp))), .8)]))
    body = spline(P(-154, 0, -132, -42, -60, -46, 20, -38, 90, -48, 140, -34, 150, 6, 116, 38, 20, 36, -70, 40, -134, 34), True)
    hips = [(-104, 20), (100, 20), (-128, 22), (122, 16)]; ph = [.10, .52, 0, .42]; lg = []
    for i, (hx, hy) in enumerate(hips):
        h = T(P(hx, hy))[0]; u = (gait + ph[i]) * 2 * math.pi; sw = math.sin(u) * 92 * amp; lift = max(0, math.cos(u)) * 74 * amp; bk = hx < 0
        fx, fy = h[0] + sw + (6 if bk else -4), -lift
        if rear and not bk: fx, fy = h[0] + 70 + 18 * math.sin(G.t * 9 + i), h[1] + 66 + 14 * math.cos(G.t * 9 + i)
        kx, ky = (h[0] + fx) / 2 + (-20 if bk else 20) * (.5 + amp), (h[1] + fy) / 2
        A, B, _ = limb(P(h[0], h[1] - 8, kx, ky, fx, fy - 8), [32, 19, 14], 8); hf = P(fx - 9, fy - 12, fx - 13, fy, fx + 15, fy, fx + 9, fy - 13)
        lg.append((np.vstack([A, hf, B[::-1]]), [L(A), L(np.vstack([A[-1:], hf, B[-1:]])), L(B), L(P(fx - 9, fy - 11, fx + 9, fy - 12), .7)]))
    pr += lg[:2]; pr.append((T(body), [L(T(body), 1.05, True)])); pr += lg[2:]
    base = T(P(116, -22))[0]; top = base + xf(P(58, -132), 0, 0, 1, br * .4)[0]; mid = (base + top) / 2 + [-8, -8]
    NA, NB, _ = limb(np.array([base + [-6, 20], mid, top]), [84, 54, 40], 8)
    if NB[8, 0] > NA[8, 0]: NA, NB = NB, NA
    mane = [L(np.array([NB[i], NB[i] + [-24 - 8 * amp, -4 + 12 * math.sin(i + gait * 12) * amp]]), .75) for i in range(2, len(NB) - 1, 2)]
    pr.append((np.vstack([NA, NB[::-1]]), [L(NA), L(NB)] + mane))
    h = lambda p: xf(p, top[0], top[1], 1.0, head + br * .4 + .25)
    pr.append((h(P(-26, -20, -24, -60, -4, -30)), [L(h(P(-26, -20, -24, -60, -4, -30)))])); pr.append((h(P(-6, -28, 6, -62, 14, -26)), [L(h(P(-6, -28, 6, -62, 14, -26)))]))
    hd = spline(P(-34, 4, -32, -24, -4, -34, 32, -24, 80, -6, 88, 12, 70, 22, 30, 18, -6, 26), True)
    pr.append((h(hd), [L(h(hd), 1, True), L(h(ell(8, -10, 8, 8, 10)), .8, True), L(h(P(76, 4, 80, 8)), .9), L(h(P(58, 16, 80, 12)), .7)]))
    return pr, T, (top, h)

def figure(h=1.0, f1=3, f2=4, armL=2.9, armR=.25, face=1, hair=0, wd=6.0, arms=True, look=0.0, smile=.6, lean=0.0, alen=74, hands=True, eyes=1.0):
    """a person, as Onfim draws people. origin at hips."""
    pr = []; L = lambda p, w=1.0, cl=False: (p, wd * w, cl); R = lambda p: xf(p, 0, 0, 1, lean)
    sh = -104 * h; bd = P(-36, 6, -30, -40, -40, sh, 40, sh - 2, 30, -40, 38, 6)
    pr.append((R(bd), [L(R(bd), 1, True), L(R(P(-31, -34, 31, -36)), .75)] + [L(R(P(x, sh + 14, x - 3, -46)), .55) for x in (-14, 0, 14)]))
    if arms:
        for sx, a, n in ((-38, armL, f1), (38, armR, f2)):
            s = P(sx, sh + 16)[0]; e = s + [math.cos(a) * alen, math.sin(a) * alen]; m = (s + e) / 2 + [0, 7]
            pr.append((None, [L(R(spline(np.array([s, m, e]))), 1.05)] + ([(R(q), w * wd / 6, cl) for q, w, cl in rake(e[0], e[1], a, n)] if hands and n > 0 else [])))
    cy = sh - 40; hd = ell(0, cy, 35, 38, 20)
    fl = [L(R(hd), 1, True)]
    if face:
        o = look * 6
        for x in (-12, 12): fl.append(L(R(P(x + o, cy - 9, x + o + 1, cy - 9 + 7 * eyes)), 1.15))
        fl += [L(R(P(o, cy - 4, o - 3, cy + 8, o + 4, cy + 8)), .7), L(R(spline(P(o - 13, cy + 17 , o, cy + 17 + 8 * smile, o + 13, cy + 17))), .8)]
    if hair == 0: fl += [L(R(P(x, cy - 37 + abs(x) * .22, x * 1.25, cy - 52 + abs(x) * .3)), .7) for x in (-24, -14, -4, 6, 16, 26)]
    elif hair == 1: fl += [L(R(P(-34, cy - 14, 34, cy - 16)), .9), L(R(P(-26, cy - 26, 0, cy - 66, 27, cy - 26)), .9)]
    elif hair == 2: fl += [L(R(spline(P(sx * 33, cy - 8, sx * 48, cy + 24, sx * 38, cy + 58))), .8) for sx in (-1, 1)]
    elif hair == 3: fl += [L(R(P(-40, cy - 18, 40, cy - 20)), 1), L(R(P(-26, cy - 20, -24, cy - 48, 24, cy - 49, 26, cy - 21)), .9)]
    pr.append((R(hd), fl)); return pr

def rider(gait=0.0, amp=0.0, rear=0.0, spear=-.35, f1=3, f2=4, wd=6.0, thrust=0.0, look=.4, smile=.7, spearon=True, armL=3.35):
    hp, T, (top, h) = horse(gait, amp, rear, wd=wd)
    o = T(P(-14, -40))[0]; ln = -rear * .25 + .04 * math.sin(gait * 2 * math.pi) * amp
    L = lambda p, w=1.0, cl=False: (p, wd * w, cl)
    armR = .05 + spear * .3; fg = figure(1.0, f1, f2, armL, armR, wd=wd, look=look, smile=smile, hair=1, lean=ln)
    fg = [(None if p is None else p + o, [(q + o, w, cl) for q, w, cl in ls]) for p, ls in fg]
    leg = T(P(-6, -36, 14, 14, 8, 64, 34, 66)); pr = hp + [(None, [L(leg, 1.15)])]
    hand = o + xf(P(38 + math.cos(armR) * 80, -88 + math.sin(armR) * 80), 0, 0, 1, ln)[0]
    pr.append((None, [L(spline(np.array([h(P(70, 10))[0], (h(P(70, 10))[0] + o) / 2 + [0, 26], o + [26, -36]])), .7)]))
    if spearon:
        d = np.array([math.cos(spear), math.sin(spear)]); nn = np.array([-d[1], d[0]]); a, b = hand - d * 180 + d * thrust * 90, hand + d * 270 + d * thrust * 90
        pr.append((None, [L(np.array([a, b]), 1.15), L(np.array([b, b - d * 26 + nn * 13, b + d * 44, b - d * 26 - nn * 13]), .9, True)]))
    pr += fg; pr.append((None, []))
    return pr

# ================================================================== THE ALPHABET, as a dragon
def abc_dragon(c, spine, size, letters="АБВГДЕЖЅЗИІКЛМНОП", mode="white", a=1.0, boil=1.6, scatter=0.0, seed=0, col=None, open_=.5, headon=True):
    """each vertebra is a letter. spine: Nx2 curve, head first. scatter blows it apart."""
    q, s = resample(spline(spine), 8); n = len(letters); sty = MODES[mode]["sty"]
    for i in range(n - 1, -1, -1):
        u = (i + 1.55) / (n + 1.2); k = u * (len(q) - 1); p = q[int(k)]; d = q[min(len(q) - 1, int(k) + 2)] - q[max(0, int(k) - 2)]
        ang = math.atan2(d[1], d[0]); sz = size * (1.12 - .62 * u) * (1 + .1 * math.sin(i * 1.7)); r = ang + math.pi if math.cos(ang) < 0 else ang
        w, st = glyph(letters[i]); sc = scatter
        dx, dy = (rnd(i * 3.1 + seed) - .5) * 1500 * sc, (rnd(i * 5.7 + seed) - .75) * 900 * sc + 900 * sc * sc * 0; r += (rnd(i * 9.1) - .5) * 9 * sc
        if not scatter:
            for sg in (-1, 1): line(c, np.array([p + [math.sin(ang) * sg * sz * .5, -math.cos(ang) * sg * sz * .5], p + [math.sin(ang) * sg * sz * .78 + math.cos(ang) * 14, -math.cos(ang) * sg * sz * .78 + math.sin(ang) * 14]]), size * .05, sty, i * 3 + sg, False, boil=boil, a=a * .9, col=col)
        gs = [xf(g - [w / 2, .5], p[0] + dx, p[1] + dy, sz, r) for g in st]
        if mode == 'white': [line(c, g + [sz * .05, sz * .07], sz * .30, 'ink', i * 11 + j, False, boil=boil, a=.8 * a, col=(112, 22, 18)) for j, g in enumerate(gs)]
        for j, g in enumerate(gs): line(c, g, sz * .13, sty, i * 11 + j, False, boil=boil, a=a, col=col)
    if headon and scatter < .02:
        p = q[0]; d = q[6] - q[0]; an = math.atan2(-d[1], -d[0]); f = 1 if math.cos(an) > 0 else -1
        def H(g): r = xf(g * [1, f], p[0], p[1], size / 62, an); return r
        jw = open_ * .5
        up = xf(spline(P(-40, -6, -30, -42, 6, -52, 50, -40, 104, -22, 112, -8, 60, -6, 10, 0)), 0, 0, 1, -jw * .5); lo = xf(spline(P(-40, 6, -6, 30, 48, 30, 96, 20, 92, 8, 40, 8, 4, 4)), 0, 0, 1, jw)
        if mode == 'white': [paint(c, H(g), (112, 22, 18), 'brush', .5) for g in (up, lo)]
        for k, g in enumerate((up, lo)): line(c, H(g), size * .11, sty, 70 + k, False, True, boil=boil, a=a, col=col)
        line(c, H(ell(6, -26, 9, 9, 10)), size * .09, sty, 75, False, True, boil=boil, a=a, col=col)
        for i in range(5): line(c, H(xf(P(34 + i * 15, -8, 41 + i * 15, 8, 48 + i * 15, -8), 0, 0, 1, -jw * .5)), size * .06, sty, 80 + i, False, boil=boil, a=a, col=col)
        for i in range(3): line(c, H(spline(P(-34 - 4 * i, -14 - 10 * i, -70 - 10 * i, -40 - 22 * i, -112, -44 - 34 * i))), size * .07, sty, 90 + i, True, boil=boil, a=a, col=col)
        line(c, H(spline(P(80, 2, 130, 2, 160, 14 + 10 * math.sin(G.t * 11), 190, -4))), size * .06, "red" if mode != "gold" else sty, 95, False, boil=boil, a=a)

def heart_rate(t): return .5 + .5 * math.sin(t * 2 * math.pi)
