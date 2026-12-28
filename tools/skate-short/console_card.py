"""The opening theme's loading screen in console-log style (decided 2026-12-18): V's model on black, her
stats typed out line by line as a console log that scrolls up, and the game's loading bar top right,
filling over the whole card. The card lasts exactly as long as the loading bar (its 14.6 s fill); the
edit then glitches (VHS) into the gameplay.

usage: console_card.py wide|vertical STATS.json V.png BAR.mkv OUT.mkv
  STATS.json  {"header", "sections": [[title, [[key, value], ...]], ...], "footer"}; an empty value
              prints the key dimmed with no value (unknown in the clip)
  V.png       V cut from a menu (black around her); held still, or the first frame of a turn
  BAR.mkv     the loading bar clip (template: 2026-11-13at22h50m20-001-LoadingBar.mkv, 1000x220)
Writes OUT.mkv (FFV1, 60 fps, no sound): 3440x1440 for wide, 810x1440 for vertical (the skate crop's
9:16 window), and a still at two thirds."""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont

size, sj, vpng, bar, out = sys.argv[1:6]
S = json.load(open(sj, encoding="utf-8"))
FPS = 60
CYAN, RED, GREEN, DIM = (94, 246, 255), (255, 84, 72), (120, 255, 170), (70, 150, 160)
if size == "wide":
    W, H = 3440, 1440
    FS, LH, X0, TOP, BOTTOM, COLS = 30, 38, 1060, 250, 1330, 72
    VBOX = (60, 132, 980, 1440)            # V fits in here, bottom-aligned
    BAR = (2440, 20, 1.0)                  # x, y, scale (the widescreen template's place)
else:
    W, H = 810, 1440
    FS, LH, X0, TOP, BOTTOM, COLS = 19, 25, 28, 225, 735, 61
    VBOX = (60, 760, 750, 1440)
    BAR = (250, 24, 0.85 * 640 / 1000)     # the vertical template's bar scale, on the 1000-wide clip
F = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", FS)
FB = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", round(FS * 1.3))

def kv(k, v):
    if not k:
        return ("  " + v, CYAN)
    dots = max(2, COLS - 4 - len(k) - len(v))
    return (f"  {k.upper()} " + "." * dots + (f" {v}" if v else ""), CYAN if v else DIM)

L = [(S.get("header", ""), CYAN), ("[ OK ] cortex link ............ 3 ms".ljust(0), CYAN),
     ("[ .. ] reading user profile from cortex", CYAN), ("", CYAN)]
for title, rows in S["sections"]:
    L.append((title, GREEN))
    L += [kv(k, v) for k, v in rows]
    L.append(("", CYAN))
L.append((S.get("footer", ""), GREEN))
L = [(s[:COLS], c) for s, c in L]

# V: scaled to fit her box, bottom-aligned, blacks crushed so the menu panel behind her drops out.
v = Image.open(vpng).convert("RGB")
bw, bh = VBOX[2] - VBOX[0], VBOX[3] - VBOX[1]
k = min(bw / v.width, bh / v.height)
v = v.resize((round(v.width * k), round(v.height * k)), Image.LANCZOS)
va = np.asarray(v).astype(np.int16); va[va.max(axis=2) < 22] = 0
VX, VY = VBOX[0] + (bw - v.width) // 2, VBOX[3] - v.height

bx, by, bs = BAR
BW, BH = round(1000 * bs), round(220 * bs)
p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", bar, "-vf", f"fps={FPS},scale={BW}:{BH}:flags=lanczos",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
bars = np.frombuffer(p.stdout, np.uint8).reshape(-1, BH, BW, 3)
N = len(bars)                              # the card lasts as long as the loading bar
T = N / FPS

rng = np.random.default_rng(2077)
TY0, TY1 = 0.6, T * 0.82                   # typing runs from here to here; the full log then holds
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgr0", out],
                       stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    if t >= TY0:
        q = min(1.0, (t - TY0) / (TY1 - TY0)); x = q * len(L); n = min(len(L), int(x) + 1)
        rows = (BOTTOM - TOP) // LH
        first = max(0, n - rows)
        for j, (s, c) in enumerate(L[first:n]):
            idx = first + j
            if idx == n - 1 and q < 1:
                s = s[:int(len(s) * (x - int(x)))] + ("_" if (i // 15) % 2 == 0 else "")
            if s:
                d.text((X0, TOP + j * LH), s, fill=c, font=FB if c == GREEN and idx == len(L) - 1 else F)
    a = np.asarray(im).astype(np.int16)
    a[::3] = (a[::3] * 0.7).astype(np.int16)        # scanlines on the text, as the KIROSHI console has
    if rng.random() < 0.05:                          # a line of the log jitters now and then
        y = int(rng.integers(TOP, BOTTOM - 30)); a[y:y + 24] = np.roll(a[y:y + 24], int(rng.integers(-40, 40)), axis=1)
    reg = a[VY:VY + v.height, VX:VX + v.width]; np.maximum(reg, va, out=reg)
    reg = a[by:by + BH, bx:bx + BW]; np.maximum(reg, bars[i].astype(np.int16), out=reg)   # Lighten
    f = a.clip(0, 255).astype(np.uint8)
    enc.stdin.write(f.tobytes())
    if i == int(N * 0.66):
        Image.fromarray(f).save(out + ".still.png")
enc.stdin.close(); enc.wait()
print(f"{out}: {W}x{H}, {N} frames, {T:.2f} s, {len(L)} log lines")
