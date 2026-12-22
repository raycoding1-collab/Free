"""lens & print: bloom, paper grain, gentle grade. BGR uint8 out."""
from engine import *
_g = None
def finish(s, frame, shot):
    global _g
    a = s.toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3]
    if _g is None:
        r = np.random.RandomState(7); _g = [cv2.GaussianBlur(r.randn(H, W).astype(np.float32), (0, 0), .8) * 3.4 for _ in range(4)]
    f = a.astype(np.float32); sm = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32); dark = shot in ("C3", "D1", "D2", "D4")
    th, k = (70, .62) if dark else (206, .26); b = np.clip(sm - th, 0, None); b = cv2.GaussianBlur(b, (0, 0), 5) * .6 + cv2.GaussianBlur(b, (0, 0), 20) * .55
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) * k; f = 255 - (255 - f) * (1 - np.clip(b, 0, 255) / 255)
    f += _g[(frame // 2) % 4][..., None] * (.8 if dark else 1.0); return np.clip(f, 0, 255).astype(np.uint8)
