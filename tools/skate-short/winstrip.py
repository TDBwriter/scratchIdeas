"""The 9:16 window (or the whole frame) over a stretch, as a labelled strip of tiles.

usage: python winstrip.py RECORDING FROM TO RATE OUT [--x 0.5] [--cols 12] [--full]
"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def sec(x):
    if ":" not in x:
        return float(x)
    p = [float(v) for v in x.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2]

def hms(t):
    return f"{int(t)//3600}:{int(t)%3600//60:02d}:{t%60:04.1f}"

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("rate", type=float); ap.add_argument("out")
ap.add_argument("--x", type=float, default=0.5); ap.add_argument("--cols", type=int, default=12)
ap.add_argument("--full", action="store_true")
o = ap.parse_args()
SRC = o.src
a, b = sec(o.a), sec(o.b)
left = int(round(o.x * (3440 - 810)))
if o.full:
    vf, w, h = f"fps={o.rate},scale=688:288", 688, 288
else:
    vf, w, h = f"fps={o.rate},crop=810:1440:{left}:0,scale=216:384", 216, 384
r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", SRC,
                    "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
f = np.frombuffer(r.stdout, np.uint8)
n = f.size // (w * h * 3)
f = f[: n * w * h * 3].reshape(n, h, w, 3)
cols = o.cols if not o.full else 4
rows = (n + cols - 1) // cols
sh = Image.new("RGB", (cols * w, rows * (h + 18)), (15, 15, 15))
d = ImageDraw.Draw(sh)
font = ImageFont.truetype("arialbd.ttf", 13)
for i in range(n):
    x, y = (i % cols) * w, (i // cols) * (h + 18)
    sh.paste(Image.fromarray(f[i]), (x, y + 18))
    d.text((x + 3, y + 2), hms(a + i / o.rate), fill=(255, 220, 0), font=font)
sh.save(o.out, quality=80)
print(o.out, n)
