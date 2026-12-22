"""contact sheets: python sheet.py out.png SHOT:t SHOT:t ...  (or a list of absolute seconds)"""
import sys, time
from shots import *; from post import finish
out = sys.argv[1]; items = sys.argv[2:]; cols = 3 if len(items) > 4 else 2; tw = 640 if cols == 3 else 960; th = tw * 9 // 16
sh = np.zeros((((len(items) + cols - 1) // cols) * th, cols * tw, 3), np.uint8); s = skia.Surface(W, H); c = s.getCanvas()
for i, it in enumerate(items):
    n, tt = it.split(":"); f = int(round((START[n] + float(tt)) * FPS)); c.resetMatrix(); c.clear(0xff000000); a = time.time(); nm = render(c, f); im = finish(s, f, nm); print(it, round(time.time() - a, 2))
    sh[(i // cols) * th:(i // cols + 1) * th, (i % cols) * tw:(i % cols + 1) * tw] = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, sh)
