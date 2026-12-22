"""dry run: collect every caption and pen-stroke time so the sound can be cut to the picture"""
import json
from shots import *
s = skia.Surface(64, 36); c = s.getCanvas(); c.scale(1 / 30, 1 / 30)
for n, f, b in SHOTS:
    for k in (.2, .5, .9): render(c, int((START[n] + b * BAR * k) * FPS))
for tt in (5.2, 8): render(c, int((START["D4"] + tt) * FPS))
json.dump(dict(start=START, total=TOTAL, caps=sorted([[a, b, c_, d, e] for a, b, c_, d, e in REG["caps"]], key=lambda q: START[q[0]] + q[2]), strokes=[[k[0], *v] for k, v in REG["strokes"].items()],
     glt=[glt(i) for i in range(22)], lay=[a for a, _ in LAY], sw=[a for a, *_ in SW]), open(os.path.join(CACHE, "cues.json"), "w"), ensure_ascii=False)
print(len(REG["caps"]), "captions;", len(REG["strokes"]), "drawings;", TOTAL, "s")
