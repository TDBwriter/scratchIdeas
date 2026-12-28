"""Photo mode, frame by frame: is the photo-mode UI up (its red border), is the camera moving, is a photo being saved.

usage: python pm_scan.py RECORDING OUT.tsv RATE FROM-TO [FROM-TO ...]
Prints the spans with the UI hidden (clean), the PHOTO SAVED banners, and writes every sample to OUT.tsv.
"""
import subprocess, sys
import numpy as np

SRC = sys.argv[1]
W, H = 860, 360  # quarter size

def sec(x):
    p = [float(v) for v in x.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2]

def hms(t):
    return f"{int(t)//3600}:{int(t)%3600//60:02d}:{t%60:05.2f}"

out = sys.argv[2]
rate = float(sys.argv[3])
rows = []
for rng in sys.argv[4:]:
    a, b = (sec(x) for x in rng.split("-"))
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", SRC,
                           "-vf", f"fps={rate},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    prev = None
    i = -1
    while True:
        buf = pr.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        i += 1
        x = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.int16)
        red = x[..., 0] - np.maximum(x[..., 1], x[..., 2])
        border = (red[0:2, :] > 50).mean()                     # red top border of the photo-mode UI
        cyan = ((x[..., 1] > 140) & (x[..., 2] > 140) & (x[..., 0] < 110))
        banner = cyan[95:125, 340:520].mean()                   # PHOTO SAVED IN GALLERY box
        g = x.mean(axis=2)
        small = g[::4, ::4]
        mot = 0.0 if prev is None else float(np.abs(small - prev).mean())
        prev = small
        lum = float(g.mean())
        rows.append((a + i / rate, border, banner, mot, lum))
rows.sort()
with open(out, "w") as fo:
    for t, bo, ba, mo, lu in rows:
        fo.write(f"{t:.2f}\t{hms(t)}\t{bo:.3f}\t{ba:.3f}\t{mo:.2f}\t{lu:.1f}\n")
# clean spans
print("UI hidden (no red border):")
span = None
for t, bo, ba, mo, lu in rows:
    clean = bo < 0.2 and lu > 3
    if clean:
        if span and t - span[1] <= 1.5 / rate:
            span[1] = t; span[2].append(mo)
        else:
            if span:
                print(f"  {hms(span[0])} - {hms(span[1])}  {span[1]-span[0]:5.2f}s  motion mean {np.mean(span[2]):.2f} max {np.max(span[2]):.2f}")
            span = [t, t, [mo]]
if span:
    print(f"  {hms(span[0])} - {hms(span[1])}  {span[1]-span[0]:5.2f}s  motion mean {np.mean(span[2]):.2f} max {np.max(span[2]):.2f}")
print("PHOTO SAVED banners:")
last = -9
for t, bo, ba, mo, lu in rows:
    if ba > 0.25 and t - last > 2:
        print(f"  {hms(t)}")
    if ba > 0.25:
        last = t
