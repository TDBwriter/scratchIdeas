"""One animated loading-screen card for a gear era: the no-numbers backdrop with V turning.
usage: [QUARTER=secs] era_screen.py BACKDROP.png SESSION_OR_MP4 FROM SECS OUT.mp4
V's turn is cut from the equipment screen (FROM..FROM+SECS in the Steam session), the menu backdrop
removed per frame, played once (the card lasts as long as the turn); the scale bars sweep up and down once per quarter turn."""
import glob, sys, os, subprocess, numpy as np
from PIL import Image
bd, sess, t0, secs, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
FPS, FADE = 60, 0.8
V = glob.glob(r"C:\Program Files (x86)\Steam\userdata\*\gamerecordings\video")[0]
src = os.path.join(V, sess, "session.mpd") if not sess.lower().endswith(".mp4") else sess
X0, Y0, X1, Y1 = 1370, 200, 1930, 1440            # V on the equipment screen
PX, PY = 200, 60                                 # where V stands on the card
w, h = X1 - X0, Y1 - Y0
back = np.asarray(Image.open(bd).convert("RGB"), np.float32)

# ---- animated scale bars: level and street cred fills, and the five skill markers
Y0B, Y1B = 194, 206
prof = lambda x: back[Y0B:Y1B, x:x + 1].copy()
FILL, TIP, DOT = prof(1350), prof(1395), back[Y0B:Y1B, 1429:1432].copy()
TOPBARS = [(1263, 1490), (1511, 1765)]            # level, street cred: scale start, scale end
SKILLY = [436, 602, 769, 936, 1103]; SX0, SX1 = 2066, 2676
MK = []
for y in SKILLY:                                   # cut each marker (with its glow) and mend the line
    r = back[y - 1:y + 2, 2060:2690].max(2).max(0); mx = 2060 + int(r.argmax())
    MK.append(back[y - 9:y + 14, mx - 44:mx + 44].copy())
    back[y - 9:y + 14, mx - 44:mx + 44] = back[y - 9:y + 14, mx - 44 + (120 if mx < 2500 else -120):mx + 44 + (120 if mx < 2500 else -120)]
for x0, x1 in TOPBARS:
    back[Y0B:Y1B, x0 - 4:x1 + 4] = 0
import json
KNOWN = json.loads(os.environ.get("KNOWN", "{}"))   # {"0": [12, 0.0], "2": [14, 0.0]}: skill row -> [level, progress]
LAY = np.asarray(Image.open(os.environ["LAYOUT"]).convert("RGB"), np.float32)
g1 = LAY[392:420, 2018:2027]; g4 = LAY[559:587, 2031:2049]
w2 = LAY[146:181, 2035:2055].max(2); w2 = np.asarray(Image.fromarray(w2.astype(np.uint8)).resize((16, 28), Image.LANCZOS), np.float32)
tint = g1.reshape(-1, 3)[g1.max(2).reshape(-1).argmax()] / 255
g2 = w2[..., None] * tint
GL = {"1": g1, "2": g2, "4": g4, "6": LAY[392:420, 2031:2048]}
for row, (lv, _) in ([] if os.environ.get("NODIGITS") else KNOWN.items()):
    y = 392 + (SKILLY[int(row)] - SKILLY[0]); x = 2049
    for ch in reversed(str(lv)):
        g = GL[ch]; x -= g.shape[1]
        back[y:y + 28, x:x + g.shape[1]] = np.maximum(back[y:y + 28, x:x + g.shape[1]], g); x -= 4
LV = None if os.environ.get("NODIGITS") else os.environ.get("LEVEL")
if LV:                                             # V's level in the top row, cyan like the game's
    g = LAY[392:420, 2031:2048].max(2); g = np.asarray(Image.fromarray(g.astype(np.uint8)).resize((26, 42), Image.LANCZOS), np.float32) / 255
    col = np.array([74, 245, 243], np.float32)
    back[140:182, 1280:1306] = np.maximum(back[140:182, 1280:1306], g[..., None] * col)
def bars(f, u, settle=lambda r: False):
    """u in [0,1]: how far up the scale every bar sits"""
    for i, (x0, x1) in enumerate(TOPBARS):
        ut = TOPK[i] if i < len(TOPK) and TOPK[i] is not None and settle("t%d" % i) else u
        xf = int(x0 + ut * (x1 - x0))
        for x in range(xf + 6, x1, 28):
            f[Y0B:Y1B, x:x + 3] = np.maximum(f[Y0B:Y1B, x:x + 3], DOT)
        if xf > x0 + 11:
            f[Y0B:Y1B, x0:xf - 11] = np.maximum(f[Y0B:Y1B, x0:xf - 11], FILL)
        f[Y0B:Y1B, max(x0, xf - 11):xf] = np.maximum(f[Y0B:Y1B, max(x0, xf - 11):xf], TIP)
    for r, (y, m) in enumerate(zip(SKILLY, MK)):
        uu = KNOWN[str(r)][1] if str(r) in KNOWN and settle(r) else u
        mx = int(SX0 + uu * (SX1 - SX0))
        f[y - 9:y + 14, mx - 44:mx + 44] = np.maximum(f[y - 9:y + 14, mx - 44:mx + 44], m)
p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t0:.3f}", "-t", f"{secs:.3f}", "-i", src,
                    "-vf", f"fps={FPS},crop={w}:{h}:{X0}:{Y0}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                   capture_output=True)
fr = np.frombuffer(p.stdout, np.uint8); n = len(fr) // (w * h * 3)
fr = fr[:n * w * h * 3].reshape(n, h, w, 3)
# the turn plays once, start to finish, never reversed: the card runs as long as the turn
seq = list(range(n)); LEN = n / FPS
QUARTER = max(1, int(float(os.environ.get("QUARTER", "2.0")) * FPS))   # frames per quarter turn of V
if os.environ.get('DRY'): sys.exit(0)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", "3440x1440", "-r", str(FPS), "-i", "-", "-c:v", "hevc_nvenc", "-rc", "constqp",
                        "-qp", "16", "-tag:v", "hvc1", "-pix_fmt", "yuv420p", "-color_range", "pc",
                        "-movflags", "+faststart", out], stdin=subprocess.PIPE)
cache = {}; SET = {}
TOPK = json.loads(os.environ.get('TOPKNOWN', '[]'))   # level, street cred progress [0-1] or null
# the game's own loading bar (top right), at real speed, timed so it finishes filling as the card ends
LB = os.environ.get("LOADING_BAR"); LBX, LBY = 2440, 20
if LB:
    lw, lh = 1000, 220
    q = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", LB, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    lbf = np.frombuffer(q.stdout, np.uint8); lbf = lbf[:len(lbf) // (lw * lh * 3) * lw * lh * 3].reshape(-1, lh, lw, 3)
for k in range(int(LEN * FPS)):
    i = seq[min(k, n - 1)]
    if i not in cache:
        c = fr[i].astype(np.float32)
        bg = np.median(np.concatenate([c[:, :12], c[:, -12:]], 1), axis=1, keepdims=True)
        cache[i] = np.clip(c - bg * 1.05, 0, 255)
    f = back.copy()
    if LB:
        j = min(len(lbf) - 1, int(k / max(1, LEN * FPS - 1) * (len(lbf) - 1)))   # empty as the turn starts, full as it completes
        f[LBY:LBY + 220, LBX:LBX + 1000] = np.maximum(f[LBY:LBY + 220, LBX:LBX + 1000], lbf[j])
    ph = (k % QUARTER) / QUARTER; u = 1 - abs(2 * ph - 1)
    for r, (_, tgt) in KNOWN.items():          # from halfway through the turn, catch it on the way up
        if r not in SET and ph < 0.5 and u >= tgt: SET[r] = k      # first time the sweep passes it, in the first quarter
    for j, tgt in enumerate(TOPK):
        if tgt is not None and "t%d" % j not in SET and ph < 0.5 and u >= tgt: SET["t%d" % j] = k
    bars(f, u, settle=lambda r: str(r) in SET)   # up and back down each quarter turn
    f[PY:PY + h, PX:PX + w] = np.maximum(f[PY:PY + h, PX:PX + w], cache[i])
    t = k / FPS
    a = min(1.0, t / FADE, (LEN - t) / FADE)
    enc.stdin.write((f * max(a, 0)).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print(out, n, "turn frames")
