"""Score and sound for I AM A WILD BEAST. Everything is synthesised: gusli, chant, sopel, bells, bayan, spoons, frame drum, bark, mud, weather."""
import numpy as np, json, os, sys, math
from scipy.signal import lfilter, oaconvolve, butter, sosfilt
from scipy.io import wavfile
SR = 48000; CACHE = os.environ.get("FILM_CACHE", "_cache"); Q = json.load(open(os.path.join(CACHE, "cues.json"))); ST = Q["start"]; TOT = Q["total"] + 2.0; NN = int(TOT * SR)
BEAT, BAR = .625, 2.5; R = np.random.RandomState(1240)
dry = np.zeros((NN, 2)); hall = np.zeros((NN, 2)); earth = np.zeros((NN, 2)); room = np.zeros((NN, 2))
N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "Bb", "B"])}
def hz(n): return 440 * 2 ** ((N[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
def T(shot, t=0.0): return ST[shot] + t
def put(x, t, g=1.0, pan=0.0, h=.25, e=0.0, r=0.0, d=1.0):
    i = int(t * SR); 
    if i >= NN or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:NN - i]; x = x * g; s = np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * 1.2 if x.ndim == 1 else x
    for b, k in ((dry, d), (hall, h), (earth, e), (room, r)):
        if k: b[i:i + len(x)] += s * k
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR / 2.1)], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
def env(n, a, r): e = np.ones(n); a = min(n, max(1, int(a * SR))); r = min(n, max(1, int(r * SR))); e[:a] *= np.linspace(0, 1, a) ** 1.5; e[-r:] *= np.linspace(1, 0, r) ** 1.5; return e
def slow(n, f, seed=None): r = np.random.RandomState(seed) if seed is not None else R; k = max(4, int(n / SR * f) + 4); return np.interp(np.linspace(0, k - 1, n), np.arange(k), r.uniform(-1, 1, k))

# ---------------------------------------------------------------- instruments
_pc = {}
def gusli(f, d=2.6, v=.8, br=.5, dull=0.0):
    key = (round(f, 2), d, round(v, 1), br, dull)
    if key in _pc: return _pc[key]
    out = 0
    for det, g in ((1.0, 1.0), (1.0017, .7), (.5, .10)):
        F = f * det; lo = .5 + .40 * (br - .3 * dull); P = SR / F - (1 - lo); M = int(P); fr = P - M; n = int(d * SR); x = np.zeros(n); L = M + 2; ex = R.uniform(-1, 1, L); k = .25 + .6 * br * (.5 + .5 * v); ex = lfilter([k], [1, -(1 - k)], ex); pk = max(1, int(L * .17)); ex = ex - .85 * np.roll(ex, pk); x[:L] = ex
        lo = .5 + .40 * (br - .3 * dull); g_ = .9965 - .002 * (F / 800) - .010 * dull; a = np.zeros(M + 4); a[0] = 1; w = np.convolve([lo, 1 - lo], [1 - fr, fr]) * g_; a[M:M + 3] -= w; out = out + g * lfilter([1.0], a, x)
    n = len(out); t = tt(d)[:n]; body = bp(out, 180, 420) * .5 + bp(out, 900, 1500) * .25; click = bp(R.randn(n) * np.exp(-t * 260), 1200, 5200) * .25 * v
    y = (out + body + click) * env(n, .0008, min(.6, d * .4)); y = y / (np.abs(y).max() + 1e-9) * v; _pc[key] = y; return y
VOW = dict(a=((700, 1.0, 110), (1150, .55, 120), (2600, .22, 170), (3300, .12, 220)), o=((430, 1.0, 90), (800, .5, 100), (2500, .10, 160), (3200, .06, 200)), u=((320, 1.0, 80), (700, .28, 90), (2400, .05, 160)), e=((480, 1.0, 90), (1750, .45, 130), (2500, .25, 170)), i=((300, 1.0, 70), (2150, .4, 130), (2900, .28, 180)), m=((250, 1.0, 90), (1100, .08, 200)))
def voice(f, d, vow="o", nv=4, a=.5, r=.9, vib=.0045, to=None, glide=None):
    t = tt(d); n = len(t); y = np.zeros(n)
    for j in range(nv):
        det = 1 + R.uniform(-.0045, .0045); vr = R.uniform(4.6, 5.6); vv = vib * np.clip(t / 1.2, 0, 1) * np.sin(2 * np.pi * vr * t + R.uniform(0, 6)); dr = .0022 * slow(n, 1.6); ff = f * det * (1 + vv + dr)
        if glide is not None: ff = ff * glide(t)
        ph = 2 * np.pi * np.cumsum(ff) / SR + R.uniform(0, 6)
        for k in range(1, int(min(30, 5200 / f)) + 1):
            F = f * k; g = sum(A / (1 + ((F - c) / b) ** 2) for c, A, b in VOW[vow])
            if to: g2 = sum(A / (1 + ((F - c) / b) ** 2) for c, A, b in VOW[to]); g = g + (g2 - g) * np.clip(t / d * 1.3, 0, 1)
            y += np.sin(k * ph) * g / k ** .55
    y += bp(R.randn(n), 1500, 5000) * .015 * nv; return y * env(n, a, r) / nv * .34
def chant(notes, d, vow="o", g=.5, t0=0.0, h=.6, a=.6, r=1.2, nv=4, **k):
    for i, nn in enumerate(notes): put(voice(hz(nn), d, vow, nv, a, r, **k), t0, g, -.55 + 1.1 * i / max(1, len(notes) - 1), h=h, d=.6)
def bellx(f, d=6.0, v=.6, dark=0.0):
    t = tt(d); y = 0
    for r_, a, dc in ((.5, .55, .35), (1, .8, .55), (1.19, .55, .7), (1.5, .35, .9), (2.0, .7, 1.0), (2.51, .32, 1.5), (3.01, .28, 1.9), (4.1, .2, 2.6), (5.3, .13, 3.6), (6.8, .08, 5.0)):
        for s in (-.0009, .0011): y = y + .5 * a * np.sin(2 * np.pi * f * r_ * (1 + s * R.uniform(.5, 1.5)) * t + R.uniform(0, 6)) * np.exp(-t * dc * (1.1 + dark * r_ * .5) * (f / 400) ** .3)
    return (y + bp(R.randn(len(t)) * np.exp(-t * 90), 900, 6000) * .4) * v * env(len(t), .001, 1.0) * .4
def sopel(f, d, v=.6, grace=None, a=.03):
    t = tt(d); n = len(t); vib = .005 * np.clip((t - .15) / .4, 0, 1) * np.sin(2 * np.pi * 5.3 * t); g = np.ones(n)
    if grace: k = int(.055 * SR); g[:k] = grace / f; g[k:k + 400] = np.linspace(grace / f, 1, len(g[k:k + 400]))
    ph = 2 * np.pi * np.cumsum(f * (1 + vib) * g) / SR; e = env(n, a, .07) * (1 + .12 * slow(n, 7)); nz = bp(R.randn(n), f * .9, f * 2.6) * .16 + hp(R.randn(n), 5000) * .012
    return (np.sin(ph) + .22 * np.sin(2 * ph + .4) + .10 * np.sin(3 * ph) + nz) * e * v * .34
def drum(v=.8, f=74, d=.9): t = tt(d); y = np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 26)) / 26 * 1.8)) * np.exp(-t * 6.2) + .28 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 14) + lp(R.randn(len(t)), 1800) * np.exp(-t * 48) * .55; return y * v
def spoon(v=.5, f=1150): t = tt(.12); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + .6 * np.sin(2 * np.pi * f * 2.31 * t) * np.exp(-t * 130) + bp(R.randn(len(t)), 1500, 6000) * np.exp(-t * 260) * .5) * v * .5
def fiddle(f, d, v=.4, a=.18, r=.3, br=2400):
    t = tt(d); n = len(t); ph = np.cumsum(f * (1 + .0035 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t / .6, 0, 1) + .0012 * slow(n, 5))) / SR; s = 2 * (ph % 1) - 1; s2 = 2 * ((ph * 1.003) % 1) - 1; return (lp(s + .6 * s2, br) * .5 + bp(R.randn(n), 1200, 4200) * .03) * env(n, a, r) * v * (1 + .1 * slow(n, 3))
def bayan(f, d, v=.4, a=.09, r=.25):
    t = tt(d); y = 0
    for det in (.9982, 1.0, 1.0021):
        ph = 2 * np.pi * f * det * t + R.uniform(0, 6)
        for k, g in ((1, 1), (2, .62), (3, .55), (4, .34), (5, .30), (6, .16), (7, .15), (8, .09), (9, .08)): 
            if f * k < 9000: y = y + np.sin(k * ph) * g
    return y * env(len(t), a, r) * v * .10

# ---------------------------------------------------------------- sound of things
def scratch(d, v=.5, lo=1500, hi=6200, dark=0): 
    n = max(64, int(d * SR)); x = R.randn(n); fr = np.abs(slow(n, 95)) ** 1.5 * .8 + .25; y = bp(x, lo, hi) * fr + bp(x, 420, 1100) * .55 * np.abs(slow(n, 40)) + bp(R.randn(n) * (R.rand(n) < .004), 800, 7000) * 5; return y * env(n, .012, min(.05, d * .4)) * v * .55
def wind(d, v=.3, lo=180, hi=900, sp=.35, seed=1): n = int(d * SR); x = R.randn(n); a = .5 + .5 * slow(n, sp, seed); return (bp(x, lo, hi, 1) * a + bp(x, hi, hi * 2.4, 1) * .3 * a ** 2) * v * env(n, 1.2, 1.2)
def thud(v=.8, f=52, d=.8, cut=500): t = tt(d); return (np.sin(2 * np.pi * (f * t + 1.2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 7) + lp(R.randn(len(t)), cut) * np.exp(-t * 22) * 1.4) * v
def wood(v=.6, f=210, d=.35): t = tt(d); return (sum(np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * dc) * a for r, a, dc in ((1, 1, 18), (2.42, .6, 30), (4.1, .35, 48))) + bp(R.randn(len(t)), 500, 3500) * np.exp(-t * 90) * .9) * v * .55
def whoosh(d, v=.5, f0=300, f1=2600): n = int(d * SR); x = R.randn(n); k = np.linspace(0, 1, n); m = np.sin(np.pi * k) ** 1.6; return (bp(x, f0, f0 * 3) * (1 - k) + bp(x, f1 * .4, f1) * k) * m * v
def step(v=.3): t = tt(.11); return bp(R.randn(len(t)) * (.4 + .6 * np.abs(slow(len(t), 220))), 700, 5200) * np.exp(-t * 36) * v
def hoof(v=.5): t = tt(.16); return (np.sin(2 * np.pi * 118 * t * (1 + .5 * np.exp(-t * 60))) * np.exp(-t * 34) + bp(R.randn(len(t)), 300, 2400) * np.exp(-t * 60) * .6) * v
def roar(d=1.1, f=150, v=.7, small=1.0):
    t = tt(d); k = t / d; g = 1 + .55 * np.sin(np.pi * np.clip(k * 1.25, 0, 1)) - .35 * k; ph = 2 * np.pi * np.cumsum(f * small * g * (1 + .02 * slow(len(t), 30))) / SR; y = 0; f1 = 420 + 520 * np.sin(np.pi * k) ** .7
    for h_ in range(1, 26): F = f * small * h_; y = y + np.sin(h_ * ph) * (1 / (1 + ((F - f1) / 190) ** 2) + .5 / (1 + ((F - 1350 * small ** .3) / 260) ** 2) + .16 / (1 + ((F - 2700) / 420) ** 2))
    y = y * (1 + .7 * np.sin(2 * np.pi * 34 * t + 2 * slow(len(t), 20))) + bp(R.randn(len(t)), 500, 3800) * 1.0 * np.sin(np.pi * k); return np.tanh(y * .8) * env(len(t), .03, .35) * v * .6
def bird(v=.1, f=4200): t = tt(.5); y = 0; m = np.abs(np.sin(2 * np.pi * 7.5 * t)) ** 4; return np.sin(2 * np.pi * np.cumsum(f + 900 * np.sin(2 * np.pi * 7.5 * t)) / SR) * m * env(len(t), .02, .2) * v
def drip(v=.3, f=900): t = tt(.3); return np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.clip(t / .05, 0, 1))) / SR) * np.exp(-t * 26) * v
def fire(d, v=.3): n = int(d * SR); return (lp(R.randn(n), 420) * .8 * (1 + .4 * slow(n, 6)) + bp(R.randn(n) * (R.rand(n) < .0016), 900, 7000) * 9) * v * env(n, .5, .8)

# ================================================================ pen on bark: cut exactly to picture
for shot, a, b, segs in Q["strokes"]:
    tot = sum(L + p for L, p in segs); t = a; k = (b - a) / tot; m = {"A1": .62, "A2": .50, "A3": .55, "B3": .46, "C1": .5}.get(shot, .4)
    for L, p in segs: t += p * k; put(scratch(max(.03, L * k), m * R.uniform(.8, 1.1) * (1.0 if L * k > .06 else .7)), T(shot, t), 1, -.1 + .3 * (t - a) / (b - a), h=.05, r=.35); t += L * k
for shot, txt, a, b, dur in Q["caps"]:           # the beast's own handwriting: smaller, closer
    if txt.isdigit(): continue
    txt = txt.split("#")[0]; n = len(txt.replace(" ", "")); dark = shot in ("C2", "C3", "D1", "D2", "D3", "D4"); q = 0
    for ch in txt:
        if ch != " ": put(scratch(max(.028, dur / n * .8), .13 if not dark else .10, 2400, 7800), T(shot, a + dur * q / n), 1, -.4 + .8 * q / n, h=.04, r=.3, e=.10 if dark else 0); q += 1

# ================================================================ themes
MOT = [("A4", 0, 1), ("G4", 1, .5), ("A4", 1.5, .5), ("D5", 2, 1), ("C5", 3, .5), ("A4", 3.5, .5), ("G4", 4, .5), ("F4", 4.5, .5), ("E4", 5, 3)]    # Greet-ings from | On-fim to | Da-ni-lo
def tr(n, k): i = N[n[:-1]] + k; return [q for q in N if N[q] == i % 12][0] + str(int(n[-1]) + i // 12)
def motif(t, g=.6, oc=0, end=None, keep=None, inst="g", h=.35, e=0, pan=0, dull=0, br=.5, slow_=1.0):
    for i, (nn, b, d) in enumerate(MOT):
        if keep is not None and i not in keep: continue
        nn = end if (end and i == 8) else nn; f = hz(nn) * 2 ** oc; tt_ = t + b * BEAT * slow_
        if inst == "g": put(gusli(f, 3.0, .8, br, dull), tt_, g, pan, h=h, e=e)
        elif inst == "s": put(sopel(f, d * BEAT * slow_ * .96, .7, f * 1.122 if d >= 1 else None), tt_, g, pan, h=h, e=e)
        elif inst == "v": put(voice(f, d * BEAT * slow_ + .35, "a" if i % 3 else "o", 5, .10, .35), tt_, g, pan, h=h, e=e)
def ask(t, g=.5, dull=0, h=.2, e=.3, oc=0, sp=.17):        # Are-you-Da-ni-lo?
    for i, nn in enumerate(("D4", "F4", "G4", "A4", "C5")): put(gusli(hz(nn) * 2 ** oc, 2.2, .7, .45, dull), t + i * sp + (.04 if i > 1 else 0), g, -.15 + .08 * i, h=h, e=e)
def strum(t, notes, g=.5, sp=.018, d=3.4, h=.35, br=.6, e=0): [put(gusli(hz(n), d, .85, br), t + i * sp, g, -.5 + i / max(1, len(notes) - 1), h=h, e=e) for i, n in enumerate(notes)]
Dm = ["D3", "A3", "D4", "F4", "A4", "D5"]; C_ = ["C3", "G3", "C4", "E4", "G4", "C5"]; F_ = ["F3", "A3", "C4", "F4", "A4", "C5"]; Gm = ["G2", "D3", "G3", "Bb3", "D4", "G4"]; Am = ["A2", "E3", "A3", "C4", "E4", "A4"]; A_ = ["A2", "E3", "A3", "C#4", "E4", "A4"]; DM = ["D3", "A3", "D4", "F#4", "A4", "D5"]; Bb = ["Bb2", "F3", "Bb3", "D4", "F4", "Bb4"]
def seq(t, s, unit=BEAT / 2, g=.4, inst="g", h=.3, pan=0, **k):
    for i, nn in enumerate(s.split()):
        if nn in ("-", "."): continue
        L = 1
        for q in s.split()[i + 1:]:
            if q != "-": break
            L += 1
        f = hz(nn); put(gusli(f, 2.2, .8, k.get("br", .55), k.get("dull", 0)) if inst == "g" else sopel(f, L * unit * .94, .75, f * 1.12 if L > 1 else None) if inst == "s" else fiddle(f, L * unit * .98, .5, .05, .08) if inst == "f" else bayan(f, L * unit * .97, .7), t + i * unit, g, pan, h=h, e=k.get("e", 0))

# ================================================================ ACT I
put(np.tile(wind(30, .05, 120, 500, .3, 3), 1), 0, 1, 0, h=.2); put(fire(38, .035), 0, 1, -.6, r=.3); put(fire(16, .035), T("B2"), 1, -.6, r=.3); put(fire(14, .03), T("B3"), 1, -.6, r=.3)
for b, nn in ((8, "D4"), (10, "A4"), (12, "F4"), (14, "E4"), (16, "D4"), (17, "A3"), (18, "C5"), (18.5, "A4")): put(gusli(hz(nn), 3.2, .5, .4), b * BEAT, .34, .2, h=.5)
for i, x in enumerate((.62, 1.87)): put(wood(.4, 330), T("A2", x), 1, .15, h=.05, r=.5)
seq(T("A2", 2.5), "D4 . F4 . G4 . A4 . C5 . A4 G4 F4 . . . D4 . F4 . G4 A4 G4 F4 E4 . C4 . D4 . . .", g=.30, pan=.2)
seq(T("A2", 5.0), "D3 . . . A3 . . . C3 . . . G3 . . . D3 . . . A3 . . . A2 . . . D3 . . .", g=.34, pan=-.2, br=.35)
for i, nn in enumerate(("A4", "D5")): put(gusli(hz(nn), 3, .7, .7), T("A2", 11.6 + i * .5), .4, .1, h=.5)
put(whoosh(.8, .12, 300, 1200), T("A3", 5.75), 1, .1, r=.3); put(roar(1.5, 150, .62, 1.55), T("A3", 6.6), 1, .1, h=.3, r=.3)
# title
t = T("TT"); strum(t, ["D2"] + Dm, .75, .012, 4.6, .5, .8); put(drum(1.0, 58, 1.4), t, .95, 0, h=.4); put(drum(.8, 70), t + BEAT * 2, .6, 0, h=.4); put(drum(.8, 70), t + BEAT * 3, .5, 0, h=.4); chant(["D2", "A2", "D3", "A3", "D4"], 4.9, "o", .42, t, to="a", a=.05, r=1.4); put(bellx(hz("D4"), 6, .5), t, .6, .2, h=.6); strum(t + BEAT * 4, C_, .55, .014, 3, .45, .7); strum(t + BEAT * 6, Dm, .6, .014, 3, .5, .7); put(roar(1.7, 120, .5, 1.5), t, .8, -.3, h=.4)
# city
t = T("B1"); put(wind(8.5, .12, 220, 1100, .5, 4), t, 1, .2, h=.3)
for i in range(12): put(bellx(hz(("A4", "D5", "F5", "D5")[i % 4]) * 1.003, 3.5, .28), t + i * BEAT, .30 if i % 2 else .38, .45 - .2 * (i % 3), h=.7)
for i in range(3): put(bellx(hz("D3"), 7, .6), t + i * BAR, .50, .1, h=.7)
chant(["D2", "A2", "D3", "F3", "A3"], 2.9, "o", .36, t, a=.4); chant(["F2", "C3", "F3", "A3", "C4"], 2.9, "o", .36, t + BAR, a=.4); chant(["C2", "G2", "C3", "E3", "G3"], 2.8, "a", .36, t + 2 * BAR, a=.4)
seq(t, "D4 A4 F4 A4 D5 A4 F4 A4 F4 C5 A4 C5 F5 C5 A4 C5 E4 G4 C5 G4 E5 C5 G4 E4", g=.26, pan=-.3)
for i in range(4): put(bp(R.randn(int(.18 * SR)) * np.exp(-tt(.18) * 14), 900, 2100) * (.10), t + 1.1 + i * .33 + (i > 1) * .6, 1, .6, h=.5)      # crows
# desk
t = T("B2"); seq(t, "D4 . A4 . F4 . A4 . D4 . A4 G4 F4 . . . C4 . G4 . E4 . G4 . C4 E4 G4 E4 D4 . . . D4 . A4 . F4 . A4 . Bb4 . A4 G4 F4 . . .", g=.33, pan=-.1)
seq(t + BAR, "D5 . . C5 A4 . . . G4 . . A4 G4 . E4 . F4 . . . A4 . . .", g=.26, inst="s", pan=.35); seq(t, "D3 . . . . . . . D3 . . . . . . . C3 . . . . . . . C3 . . . . . . . D3 . . . . . . . Bb2 . . . F3 . . .", g=.36, br=.3)
for x in (2.9, 4.6, 6.3): put(voice(105, .8, "o", 1, .3, .4) * .7, t + x, .22, .45, r=.5)        # Danilo snores, slightly
put(wood(.45, 420), t + 7.62, 1, .45, r=.5); put(gusli(hz("A5"), 2, .8, .8), t + 7.7, .32, .4, h=.4); seq(t + 8.75, "F4 A4 C5 F5 . . . .", g=.32, pan=.1)
for j in range(2):                                    # two small laughs
    for i in range(6): put(voice(430 + 60 * j - i * 14, .095, "a", 1, .012, .05) * .8, t + 9.75 + i * .15 + j * .07 + (i // 3) * .12, .30, -.4 + .8 * j, r=.6, h=.1)
strum(t + 11.25, F_, .4, .03)
# rider
t = T("B3"); seq(t, "D3 . D3 A3 D3 . D3 A3 C3 . C3 G3 C3 . C3 G3 D3 . D3 A3 D3 . D3 A3 D3 . D3 A3 D3 . . .", g=.28, unit=BEAT / 2 * .625 / .625, br=.35); seq(t + BAR, ". . D4 F4 . . G4 F4 . . E4 G4 . . A4 .", g=.28, pan=.2)
for i in range(3): put(gusli(hz(("D5", "E5", "F5")[i]), 2.6, .8, .75), t + 7.05 + i * .37, .42, .1, h=.3)
for i in range(4): put(gusli(hz(("D5", "E5", "F5", "G5")[i]), 2.6, .8, .75), t + 9.1 + i * .32, .42, .3, h=.3)
for i in range(16): put(drum(.12 + .05 * i, 66, .5), t + 12.5 + i * BEAT / 4, .22 + .035 * i, 0, h=.3)
put(whoosh(1.2, .5, 250, 3000), t + 14.0, .8, 0, h=.3); put(roar(.9, 260, .35, 1.7), t + 13.6, .5, .1, h=.3)

# ================================================================ ACT II: the ride
t = T("R1")
A1_ = "D5 . A4 D5 E5 F5 E5 C5 D5 A4 C5 G4 A4 - - ."; B1_ = "F5 E5 F5 G5 A5 G5 F5 E5 D5 C5 D5 E5 D5 - - ."
def groove(t, bars, ch, g=1.0, hv=True):
    for b in range(bars):
        for q in range(4): put(drum(.9 if q % 2 == 0 else .6, 64 if q % 2 == 0 else 84), t + b * BAR + q * BEAT, .62 * g, 0, h=.15); put(spoon(.5), t + b * BAR + (q + .5) * BEAT, .35 * g, .4, h=.12); put(spoon(.35, 1420), t + b * BAR + (q + .75) * BEAT, .28 * g, .5, h=.12)
        if hv: [put(hoof(.5), t + b * BAR + q * BEAT + o, .5 * g * k, -.1, h=.08) for q in range(4) for o, k in ((0, 1), (.13, .7), (.25, .85))]
        c = ch[b % len(ch)]
        for q in range(8): strum(t + b * BAR + q * BEAT / 2, c[1:] if q % 2 else c[::-1][:4], (.30 if q % 2 == 0 else .20) * g, .008, .9, .15, .7)
        put(gusli(hz(c[0]), 2.4, .9, .35), t + b * BAR, .6 * g, 0, h=.15); put(gusli(hz(c[1]), 2.0, .8, .35), t + b * BAR + 2 * BEAT, .45 * g, 0, h=.15); put(fiddle(hz(c[1]), BAR, .4, .08, .1, 1500), t + b * BAR, .20 * g, -.5, h=.25)
groove(t, 4, [Dm, C_, F_, Dm]); seq(t, A1_ + " " + B1_, g=.56, inst="s", pan=.15, h=.35); seq(t, A1_ + " " + B1_, g=.34, pan=-.25, br=.8)
chant(["D3", "A3", "D4"], BAR * 1.05, "a", .34, t + 2 * BAR, a=.06); chant(["F3", "A3", "D4", "A4"], BAR * 1.05, "a", .36, t + 3 * BAR, a=.06); put(whoosh(.8, .5), t + 9.4, .6, 0)
put(wind(13, .10, 400, 1800, .8, 8), t, 1, 0, h=.2)
t = T("R2"); groove(t, 3, [Gm, Dm, A_], .82); chant(["G2", "D3", "G3", "Bb3"], 2.7, "u", .5, t, a=.15); chant(["D2", "D3", "A3", "F4"], 2.7, "u", .5, t + BAR, a=.15, to="o"); chant(["A1", "A2", "E3", "C#4", "E4"], 2.7, "o", .55, t + 2 * BAR, a=.15, to="a")
seq(t, "G4 . Bb4 . D5 - C5 Bb4 A4 . F4 . D4 - - . E4 . A4 . C#5 - E5 -", g=.5, inst="s", pan=.2, h=.5); [put(wood(.3, 500 + 60 * i), t + 3.4 + i * .3 + R.uniform(0, .1), .8, -.6 + .13 * i, h=.4) for i in range(12)]; put(whoosh(.8, .5), t + 6.9, .6, 0)
t = T("R3"); put(roar(1.7, 62, 1.0, 1.0), t + .35, .95, .4, h=.5); put(roar(1.2, 74, .9, 1.0), t + 3.5, .8, .3, h=.5); put(roar(.8, 200, .35, 1.6), t + 2.35, .6, -.4, h=.3)
for i in range(8): strum(t + i * BEAT, ["D2", "D3", "A3"] if i < 4 else ["Bb1", "Bb2", "F3"] if i < 6 else ["A1", "A2", "E3"], .55, .006, 1.0, .2, .5)
for i in range(32): put(drum(.4 + .018 * i, 60 + (i % 4 == 0) * -6, .6), t + i * BEAT / 4, (.16 + .014 * i) * (1.4 if i % 4 == 0 else 1), 0, h=.2)
chant(["D3", "F3", "A3"], 2.6, "o", .4, t, a=.3); chant(["E3", "G3", "Bb3", "D4"], 2.55, "o", .5, t + BAR, a=.2, r=.08, to="a"); [put(hoof(.5), t + 3.1 + i * BEAT / 4, .5, -.2) for i in range(12)]
H = t + 5.0; put(drum(1.0, 48, 2.0), H, 1.2, 0, h=.5); put(thud(1.0, 40, 1.4, 900), H, .8, 0, h=.5); put(hp(R.randn(int(3 * SR)), 2600) * np.exp(-tt(3) * 2.2) * .16, H, 1, 0, h=.6); strum(H, ["D2"] + DM + ["A5"], .8, .010, 5, .6, .85); chant(["D3", "A3", "D4", "F#4", "A4"], 3.4, "a", .5, H, a=.02, r=2.4); [put(bellx(hz(n_), 5, .4), H, .5, p, h=.7) for n_, p in (("D4", -.3), ("A4", .3))]
for i in range(34): put(gusli(hz(("D5", "E5", "F#5", "A5", "B5", "D6", "A4")[R.randint(7)]), 1.8, .6, .7), H + .12 + 4.4 * (i / 34) ** 1.5 + R.uniform(0, .06), .24 * (1 - i / 50), R.uniform(-.9, .9), h=.6)

# ================================================================ ACT III
t = T("C1"); scale = ["D4", "F4", "G4", "A4", "C5", "D5", "F5", "E5", "D5", "C5", "A4", "G4", "F4", "E4", "D4", "F4", "A4", "C5", "D5", "C5", "A4", "D5"]
for i, x in enumerate(Q["glt"]): put(wood(.22, 480 + 12 * i, .2), t + x, .8, .2 + .02 * (i % 7) * 5, r=.4); put(gusli(hz(scale[i]), 2.6, .7, .6), t + x, .36, -.2 + .1 * (i % 7), h=.45)
[strum(t + b * BAR, c, .26, .05, 4, .5, .35) for b, c in ((0, ["D3", "A3", "D4"]), (1, ["C3", "G3", "C4"]), (2, ["Bb2", "F3", "Bb3"]))]; motif(t + 6.25, .62, h=.5); motif(t + 6.25, .30, 0, inst="v", h=.7); chant(["D2", "A2", "D3"], 2.6, "o", .28, t + 6.25, a=.4); chant(["C2", "G2", "C3"], 1.4, "o", .26, t + 8.75, a=.3); chant(["A1", "E2", "A2", "C#3"], 2.4, "o", .28, t + 9.4, a=.3, r=1.4)
t = T("C2"); put(wind(12.5, .13, 260, 1300, .5, 14), t, 1, .2, h=.3)
for i in range(20): put(step(.6), t + i * BEAT / 2, .75, -.1 + .2 * (i % 2), h=.05); 
for b, c in ((0, DM), (1, ["A2", "E3", "A3", "C#4", "E4", "A4"])): [strum(t + b * BAR + q * BEAT / 2, c[1:4] if q % 2 else c[:3], .24, .01, 1.0, .25, .6) for q in range(8)]
[strum(t + 2 * BAR + q * BEAT / 2, DM[1:4] if q % 2 else DM[:3], .24, .01, 1.0, .25, .6) for q in range(4)]
seq(t, "A4 . G4 A4 D5 . C#5 A4 B4 . A4 G4 E4 . A4 . A4 . G4 A4", g=.5, inst="s", pan=.2, h=.5); [put(voice(410 + 30 * (i % 2), .10, "a", 1, .012, .05), t + 2.0 + i * .16, .26, 0, h=.3) for i in range(6)]
F0 = t + 6.25; put(voice(470, .35, "o", 1, .02, .2), F0 + .05, .36, 0, h=.3); put(whoosh(1.5, .28, 300, 1600), F0, .8, .3, h=.3); [put(wood(.4, 300 - 20 * i), F0 + 1.45 + d_, .7 - .1 * i, .3, h=.2, e=.3) for i, d_ in enumerate((0, .12, .31))]
put(whoosh(1.9, .30, 700, 260), F0 + 1.5, .8, 0, h=.2, e=.6); put(thud(.8, 58, .9, 380), t + 9.72, .8, 0, h=.1, e=.8)
t = T("C3"); put(wind(12.5, .10, 200, 800, .4, 15), t, .8, 0, h=.4, e=.2); put(gusli(hz("D3"), 5, .6, .25), t + .4, .5, 0, h=.4, e=.5)
seq(t + 1.25, "A4 . . . G4 . A4 . D5 . . . . . . .", g=.26, h=.6, e=.4); [put(voice(620 * g_, .16, "e", 1, .02, .08) * .8, t + 2.0 + i * .30, .10, -.1, h=.3, e=.3) for i, g_ in enumerate((1, 1.1, .95, 1.12, 1))]
for i, (nn, d_, v_, to) in enumerate((("G4", .55, "o", "o"), ("E4", .40, "i", "i"), ("G4", .30, "e", "e"), ("E4", .9, "e", "e"))): put(voice(hz(nn), d_ + .15, v_, 2, .05, .3, .006), t + 4.05 + (0, .5, .9, 1.15)[i], .34, .5, h=.95, d=.18)       # a mother, a long way off
[put(step(.4), t + 6.7 + i * .3, .5 - .06 * i, .1 + .1 * i, h=.4, e=.3) for i in range(7)]; motif(t + 7.5, .28, keep={0, 1, 2, 3}, h=.6, e=.5, dull=.3); put(gusli(hz("E4"), 4, .5, .4, .2), t + 10.6, .26, .1, h=.7, e=.5)
# streets
t = T("D1"); dr = [voice(hz("D2"), 12, "m", 4, 2, 2), voice(hz("A1"), 12, "m", 4, 2, 2)]
for a in (T("D1"), T("D1") + 9, T("D2") + 8, T("D3") + 1): [put(x, a, .34, p, h=.3, e=.6) for x, p in zip(dr, (-.4, .4))]
for i, x in enumerate(Q["lay"]):
    m = 1 - i * .075; put(thud(1.0, 50 - i * 1.6, 1.0, 900 * m ** 3 + 120), t + x, 1.0 * m, 0, h=.15, e=.8)
    for j in range(7): put(lp(wood(.5, 190 + 40 * R.rand()), 3000 * m ** 2 + 300), t + x + .02 + j * .028, .5 * m, -.8 + .26 * j, h=.12, e=.5)
    put(gusli(hz(["D3", "C3", "Bb2", "A2", "G2", "F2", "E2", "D2", "D2", "D2"][i]), 3.0, .8, .3, .3), t + x, .45 * m, 0, h=.2, e=.7)
# are you danilo?
t = T("D2"); put(lp(wind(18, .16, 60, 220, .3, 21), 260), t, 1, 0, h=.1, e=.5)
for i, a in enumerate((.3, 4.6, 8.9, 12.5)):
    ask(t + a + 1.35, .52 - .03 * i, .15 + .1 * i, .25, .5)
    if i != 2: put(thud(.5, 70, .5, 420), t + a + 1.18, .6, .35, h=.1, e=.7); put(whoosh(1.3, .09, 160, 420), t + a, 1, .3, e=.6)
[put(step(.25), t + s + k * .294, .4, 0, e=.4) for s, n_ in ((3.6, 5), (7.8, 5), (11.4, 5)) for k in range(n_)]
for i in range(9): put(bp(R.randn(int(.16 * SR)), 300, 1300) * env(int(.16 * SR), .05, .08) * .14, t + 9.0 + i * .35, 1, .7 - .15 * i, e=.4)                       # worm
ask(t + 15.0, .22, .6, .3, .8, -1); [put(drip(.16, 600 + 300 * R.rand()), t + x, .8, R.uniform(-.8, .8), h=.4, e=.5) for x in (2.9, 6.9, 10.4, 14.4, 16.4)]
# the frieze of centuries: each age adds a voice to the same ground bass
t = T("D3"); era = [t + 1.9 + i * 2.3 for i in range(6)]
for b in range(1, 7):
    nn = ("D2", "C2", "Bb1", "D2", "A1", "D2")[b - 1]; [put(gusli(hz(nn) * (2 if q % 2 else 1), 1.6, .9, .4), t + b * BAR + q * BEAT / 2, .38 + .02 * b, -.1, h=.2, e=.2) for q in range(8)]; [put(drum(.5, 58), t + b * BAR + q * BEAT, .26 + .06 * b, 0, h=.25) for q in ((0, 2) if b < 4 else (0, 1, 2, 3))]
chant(["D3", "A3"], 2.8, "o", .30, t + BAR, a=.6); chant(["C3", "G3", "E4"], 2.8, "o", .34, t + 2 * BAR, a=.4); chant(["Bb2", "F3", "D4"], 2.8, "a", .42, t + 3 * BAR, a=.3); chant(["D3", "A3"], 2.8, "u", .26, t + 4 * BAR, a=.4); chant(["A2", "E3", "C#4"], 2.8, "o", .36, t + 5 * BAR, a=.4); chant(["D2", "D3", "Bb3", "F4"], 2.8, "a", .52, t + 6 * BAR, a=.3, r=1.6)
[put(wood(.55, 260 + 30 * (i % 3)), era[0] + .3 + i * BEAT / 2, .5, -.3 + .2 * (i % 3), h=.25) for i in range(9)]
put(bellx(hz("G2"), 6, 1.0, .5), era[1] + .2, .85, 0, h=.6); put(bellx(hz("G2"), 4, .8, 1.2), era[1] + 1.6, .55, .1, h=.6)
put(fire(4.6, .55), era[2] - .4, .55, 0, h=.2); [put(hoof(.6), era[2] + i * BEAT / 4 + (i % 3) * .02, .5, -.6 + .06 * i, h=.2) for i in range(18)]
put(wind(4, .16, 500, 2200, .7, 31), era[3] - .3, .8, 0, h=.2); [put(bird(.14, 3600 + 500 * i), era[3] + .3 + .55 * i, .6, .5 - .5 * i, h=.4) for i in range(3)]; x = tt(.55); put(voice(290, .6, "e", 1, .02, .15) * (1 + .8 * np.sin(2 * np.pi * 13 * np.arange(int(.6 * SR)) / SR)), era[3] + 1.0, .32, -.1, h=.2)      # goat
[put(bp(R.randn(int(.14 * SR)), 300, 3200) * env(int(.14 * SR), .01, .1) * .30, era[4] - .2 + i * BEAT / 4, .8 if i % 4 == 0 else .5, -.7 + .08 * i, h=.2) for i in range(18)]; put(sum(sopel(f, 1.0, .5) for f in (622, 740, 932)), era[4] + .5, .42, .1, h=.6)
n_ = int(4.8 * SR); tq = np.arange(n_) / SR; put(lp(sum(np.sign(np.sin(2 * np.pi * f * tq + 2 * np.sin(tq))) for f in (71, 73.4, 95)), 420) * env(n_, 1.4, .8) * .16, era[5] - .6, 1, 0, h=.3, e=.3); put(voice(1, .1) * 0, era[5]); put(np.sin(2 * np.pi * np.cumsum(420 + 190 * np.sin(2 * np.pi * .28 * tq - 1.4)) / SR) * env(n_, .8, 1.2) * .10, era[5] - .3, .8, -.3, h=.8)
[put(thud(1.0, 38, 1.6, 700), era[5] + x_, g_, p_, h=.4, e=.6) for x_, g_, p_ in ((.5, .8, -.5), (1.3, .9, .4), (1.75, .7, -.1), (2.5, 1.1, .2), (3.0, .8, -.6))]
# forgetting
t = T("D4"); put(lp(wind(20, .14, 50, 200, .3, 41), 220), t, 1, 0, e=.5); put(dr[0], t, .22, 0, h=.3, e=.6)
KE = [None, {0, 1, 2, 3, 4, 6, 7, 8}, {0, 2, 3, 6, 8}, {0, 5}]
for k, a in enumerate((3.75, 6.25, 8.75, 11.25)): motif(t + a, .42 - .07 * k, keep=KE[k], h=.4, e=.7, dull=.25 + .28 * k, br=.45 - .08 * k, slow_=.5 + .02 * k)
[put(drip(.14, 500 + 200 * R.rand()), t + x, .8, R.uniform(-.8, .8), h=.5, e=.6) for x in (1.2, 5.4, 12.3, 15.6, 18.2)]; put(gusli(hz("D2"), 6, .7, .2, .2), t + 13.1, .5, 0, h=.5, e=.7); put(gusli(hz("A2"), 5, .5, .2, .3), t + 16.6, .30, 0, h=.5, e=.7)

# ================================================================ ACT V: light
t = T("E1")
for i, x in enumerate((1.25, 1.875, 2.5)): n_ = int(.42 * SR); put((bp(R.randn(n_), 1800, 7500) * .5 + sum(np.sin(2 * np.pi * f * np.arange(n_) / SR) for f in (2130, 3470, 5210)) * .03) * env(n_, .03, .2) * np.abs(slow(n_, 60)) * (.7 + .2 * i), t + x, .8, -.3 + .3 * i, h=.2, e=.5 - .2 * i); put(lp(R.randn(int(.7 * SR)), 1400) * np.exp(-tt(.7) * 7) * (.4 + .6 * np.abs(slow(int(.7 * SR), 60))) * .35, t + x + .1, 1, 0, e=.3)
air = wind(12, .07, 500, 2600, .5, 51); put(air, t + 2.6, 1, 0, h=.2); put(air, t + 13, .8, 0, h=.2); [put(bird(.13, 3800 + 900 * R.rand()), t + 3.2 + i * .9 + R.uniform(0, .4), .7, R.uniform(-.9, .9), h=.4) for i in range(18)]
chant(["D3", "A3", "D4"], 4.0, "u", .34, t + 2.5, a=1.6, r=2, to="a"); chant(["D4", "F#4", "A4", "D5"], 5.4, "u", .30, t + 3.6, a=1.6, r=2.6, to="a"); put(whoosh(1.6, .2, 200, 700), t + 3.5, .8, .1, h=.4)
for i in range(5): put(gusli(hz(("D5", "E5", "F#5", "G5", "A5")[i]), 3, .85, .75), t + 5.0 + i * .5, .5, -.3 + .15 * i, h=.45)
strum(t + 7.6, DM, .5, .03, 4, .5, .6); seq(t + 9.4, "A4 . D5 . F#5 . E5 . D5 . . .", g=.34, h=.5); [strum(t + x, c, .30, .04, 4, .5, .45) for x, c in ((8.75 + 1.25, ["G2", "D3", "G3", "B3"]), (11.25, ["A2", "E3", "A3", "C#4"]))]
t = T("E2"); [(put(bp(R.randn(int(.62 * SR)), 900, 6500) * env(int(.62 * SR), .12, .2) * (.6 + .4 * np.abs(slow(int(.62 * SR), 45))) * .40, t + x, .9, -.4 if i % 2 else .4, r=.3), [put(drip(.22, 800 + 500 * R.rand()), t + x + .3 + .09 * j, .7, R.uniform(-.6, .6), r=.3) for j in range(4)]) for i, x in enumerate(Q["sw"])]
for b, c in ((1.5, ["D3", "A3", "D4", "F#4"]), (2.25, ["G2", "D3", "G3", "B3"]), (3, ["D3", "A3", "D4", "F#4"])): [put(bayan(hz(n_), .75 * BAR + .1, .7), t + b * BAR, .34, -.3 + .2 * i, h=.25) for i, n_ in enumerate(c)]
seq(t + 1.5 * BAR, "F#5 - E5 D5 E5 - D5 B4 D5 - - - A4 - - -", g=.36, inst="b", unit=BEAT / 2, pan=.15, h=.25)
RD = t + 10.0; motif(RD, .72, h=.5, br=.65); motif(RD, .60, inst="v", h=.8); motif(RD, .26, 1, inst="s", h=.6, pan=.3); chant(["D2", "A2", "D3", "F3"], 1.5, "o", .40, RD, a=.15, r=.4); chant(["Bb1", "F2", "Bb2", "D3", "F3"], 1.5, "o", .42, RD + 1.25, a=.12, r=.4); chant(["C2", "G2", "C3", "E3"], .8, "o", .42, RD + 2.5, a=.1, r=.3); chant(["A1", "A2", "E3", "A3", "C#4"], 2.4, "o", .46, RD + 3.125, a=.1, r=1.2, to="a")
[strum(RD + x, c, .5, .02, 3, .4, .5) for x, c in ((0, Dm), (1.25, Bb), (2.5, C_), (3.125, A_))]; [put(bellx(hz(n_), 5, .4), RD + x, .34, p, h=.7) for x, n_, p in ((0, "D4", -.4), (1.25, "F4", .4), (3.125, "A4", 0))]
# every reader, all at once
t = T("E3"); groove(t, 4, [Dm, F_, C_, Dm], .5, False); [ask(t + i * 1.25 + .14, .50, 0, .4, 0, sp=.10) for i in range(4)]
for i in range(5): motif(t + 5.0 + i * BEAT, .22 + .02 * i, (0, 1, 0, -1, 0)[i], inst="v" if i % 2 else "s", h=.7, pan=(-.7, .6, .2, -.3, .8)[i])
chant(["D2", "A2", "D3", "F3", "A3", "D4"], 5.3, "o", .46, t + 5.0, a=1.0, r=.7, to="a"); chant(["A1", "A2", "E3", "A3", "C#4", "E4"], 2.6, "a", .5, t + 10.0, a=.2, r=1.2); [put(bellx(hz(("D5", "A4", "F5", "E5", "A4", "D5")[i % 6]) * 1.002, 3, .34), t + 5.0 + i * BEAT / 2, .26, .7 * math.sin(i), h=.7) for i in range(15)]; [put(bellx(hz("D3"), 6, .7), t + 5 + i * BAR, .5, 0, h=.7) for i in range(2)]
# close enough
t = T("E4"); put(fire(16, .03), t, 1, -.6, r=.3); [put(scratch(.05, .16, 900, 4000), t + .3 + i * .31, .8, -.8 + .07 * i, r=.3) for i in range(14)]; put(gusli(hz("D3"), 4, .5, .3), t + .6, .34, 0, h=.5)
ask(t + 5.45, .72, 0, .4, 0, sp=.2); put(gusli(hz("C5"), 3, .4, .4), t + 8.75, .22, .2, h=.6)
for i, (nn, x) in enumerate((("A4", 0), ("F4", .32), ("D4", .64))): put(gusli(hz(nn), 4, .85, .55), t + 10.62 + x, .6, 0, h=.5)
strum(t + 11.26, ["D3", "A3"], .4, .03); motif(t + 12.5, .66, end="D4", h=.5, br=.6); [strum(t + 12.5 + x, c, .34, .03, 4, .5, .45) for x, c in ((0, ["D3", "A3", "D4"]), (1.25, ["G2", "D3", "G3", "B3"]), (2.5, ["A2", "E3", "A3", "C#4"]))]; put(roar(.9, 200, .10, 1.7), t + 12.0, .6, .1, r=.4); chant(["D3", "F#3", "A3", "D4"], 4, "o", .36, t + 15.6, a=.3, r=2, to="a"); strum(t + 15.625, ["D2"] + DM, .6, .03, 5, .5, .55); motif(t + 12.5, .22, inst="v", end="D4", h=.8)
# hand in hand
t = T("F")
for b in range(1, 8):
    c = [DM, ["G2", "D3", "G3", "B3", "D4", "G4"], DM, A_][(b - 1) % 4]; [put(drum(.5, 66 if q % 2 == 0 else 88), t + b * BAR + q * BEAT, .30, 0, h=.2) for q in range(4)]; [put(spoon(.4), t + b * BAR + (q + .5) * BEAT, .22, .4, h=.15) for q in range(4)]
    [strum(t + b * BAR + q * BEAT, c[:3] if q % 2 == 0 else c[2:5], .28, .012, 1.6, .25, .55) for q in range(4)]; put(gusli(hz(c[0]), 2.4, .9, .35), t + b * BAR, .5, 0, h=.2)
TU = "A4 . G4 A4 D5 . C#5 A4 B4 . A4 G4 D4 . . . F#4 . G4 A4 D5 . E5 F#5 E5 . D5 C#5 E5 - - ."; TU2 = "A5 . G5 F#5 E5 . D5 B4 D5 . B4 A4 G4 . A4 . F#4 . A4 D5 C#5 . B4 A4"
seq(t + BAR, TU, g=.46, inst="s", pan=.2, h=.45); seq(t + BAR, TU, g=.28, pan=-.2); seq(t + 5 * BAR, TU2, g=.46, inst="s", pan=.2, h=.45); seq(t + 5 * BAR, TU2, g=.34, inst="b", pan=-.2, h=.3)
chant(["D3", "A3", "F#4"], 2.7, "a", .26, t + 5 * BAR, a=.3); chant(["G2", "D3", "B3", "G4"], 2.7, "a", .28, t + 6 * BAR, a=.3); chant(["A2", "E3", "C#4", "A4"], 2.7, "a", .30, t + 7 * BAR, a=.3)
E_ = t + 8 * BAR; strum(E_, ["D2"] + DM + ["F#5"], .7, .035, 5, .6, .55); chant(["D2", "A2", "D3", "F#3", "A3", "D4"], 3.6, "a", .40, E_, a=.12, r=2.6); put(bellx(hz("D4"), 4, .5), E_, .5, 0, h=.7); put(gusli(hz("D5"), 3, .6, .6), E_ + 1.5, .34, .2, h=.7)
[put(step(.22), t + i * BEAT, .5, .2 * (-1) ** i, r=.3) for i in range(30)]

# ================================================================ rooms, bus, print
def ir(d, dc, lo, hi, pre=.012, seed=5, er=8):
    r = np.random.RandomState(seed); n = int(d * SR); t_ = np.arange(n) / SR; o = []
    for ch in range(2):
        x = r.randn(n); y = bp(x, lo, hi, 1) * np.exp(-t_ * dc) + lp(x, 900) * .5 * np.exp(-t_ * dc * .75) + hp(x, 4500) * .18 * np.exp(-t_ * dc * 2.4); y *= np.clip(t_ / .02, 0, 1)
        for k in range(er): y[int((pre + r.uniform(.004, .07)) * SR)] += r.uniform(-1, 1) * 9 * (1 - k / er)
        o.append(y / np.sqrt((y ** 2).sum()))
    return np.stack(o, 1)
def rev(b, i): return np.stack([oaconvolve(b[:, c], i[:, c])[:NN] for c in (0, 1)], 1)
mix = dry + rev(hall, ir(3.4, 2.0, 160, 5200)) * .95 + rev(earth, ir(2.2, 2.6, 60, 700, .03, 9, 4)) * .9 + rev(room, ir(.5, 11, 220, 6500, .004, 7, 12)) * .8
mix = np.stack([hp(mix[:, c], 28) for c in (0, 1)], 1); e = np.sqrt(np.maximum(1e-9, lp((mix ** 2).mean(1), 6, 1))); g = np.minimum(1, (np.maximum(e, 1e-6) / .16) ** -.42); mix *= g[:, None]
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.97) * 1.05) * .9; fo = int(1.2 * SR); L_ = int(Q["total"] * SR); mix = mix[:L_]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16)); print("score", mix.shape, "rms", round(float(np.sqrt((mix ** 2).mean())), 4))
