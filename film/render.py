"""python render.py OUTDIR [SHOT ...]   render every shot to its own near-lossless segment, several at a time, then join them.
Re-rendering a single shot after a change only costs that shot."""
import sys, os, subprocess, time
from multiprocessing import Pool
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); WORKERS = int(os.environ.get("WORKERS", os.cpu_count()))
def job(a):
    n, f0, f1 = a
    import cv2; cv2.setNumThreads(1)
    from shots import render, skia, W, H, FPS; from post import finish
    fn = f"{OUT}/{f0:05d}.mp4"; s = skia.Surface(W, H); c = s.getCanvas(); t = time.time()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-threads", "1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", fn], stdin=subprocess.PIPE)
    for f in range(f0, f1): c.resetMatrix(); c.clear(0xff000000); nm = render(c, f); p.stdin.write(finish(s, f, nm).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(n, f0, f1, f"{time.time() - t:.0f}s", flush=True)
if __name__ == "__main__":
    from shots import SHOTS, START, BAR, FPS
    J = []; want = sys.argv[2:]
    for n, _, b in SHOTS:
        a, z = int(START[n] * FPS), int((START[n] + b * BAR) * FPS)
        for q in range(a, z, 180): J.append((n, q, min(z, q + 180)))
    todo = [j for j in J if not want or j[0] in want]
    with Pool(WORKERS, maxtasksperchild=4) as p: list(p.imap_unordered(job, todo))
    open(f"{OUT}/list.txt", "w").write("".join(f"file '{j[1]:05d}.mp4'\n" for j in J)); print("DONE", len(todo), "segments", flush=True)
