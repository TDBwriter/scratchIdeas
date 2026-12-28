"""Stat timeline scan: one frame a second from each recording -> three crops for text recognition:
full (whole frame at 1720x720, for the stats menus), pop (the centre popup band at full size),
hud (V's level badge, top left, full size). usage: tl_scan.py SRC OUTDIR START_EPOCH"""
import sys, os, subprocess, json, numpy as np
from PIL import Image
src, out, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3])
W, H = 3440, 1440
for d in ("full", "pop", "hud"): os.makedirs(os.path.join(out, d), exist_ok=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-hwaccel", "cuda", "-i", src, "-an", "-vf", "fps=1",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
n = W * H * 3; k = 0
while True:
    b = p.stdout.read(n)
    if len(b) < n: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    im = Image.fromarray(f)
    im.resize((1720, 720), Image.BILINEAR).save(f"{out}/full/{k:06d}.jpg", quality=80)
    Image.fromarray(f[110:300, 1100:2700]).save(f"{out}/pop/{k:06d}.jpg", quality=90)
    Image.fromarray(f[20:120, 90:620]).save(f"{out}/hud/{k:06d}.jpg", quality=92)
    k += 1
p.wait()
json.dump({"src": src, "start": t0, "frames": k}, open(f"{out}/scan.json", "w"))
print(out, k)
