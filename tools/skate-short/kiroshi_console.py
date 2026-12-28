"""Kiroshi crash console over live gameplay (Hippocratic Oath style): red fault warning, then log lines
scroll up the screen (crash, vision kept on passthrough, restage), then every stat parameter with its
value (blank when unknown), then RECALIBRATING bar, REBOOT, fade. Writes the joined clip.
usage: kiroshi_console.py SRC A0 A1 B0 B1 STATS.json OUT.mp4"""
import os, sys, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_over_merge import glitch
from PIL import Image, ImageDraw, ImageFont
src, A0, A1, B0, B1, sj, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6], sys.argv[7]
W, H, FPS = 3440, 1440, 60
S = json.load(open(sj))
CYAN, RED, GREEN, DIM = (94, 246, 255), (255, 84, 72), (120, 255, 170), (70, 150, 160)
F = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 30); FB = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 44)
def kv(k):
    v = S.get(k, ""); return (f"  {k.upper()} " + "." * (40 - len(k)) + (f" {v}" if v != "" else ""), CYAN if v != "" else DIM)
L = [("KIROSHI OPTICAL SYSTEMS   FIRMWARE 4.12.77   UNIT GEN-1 (REFURBISHED)", CYAN),
     ("[ !! ] OPTICS KERNEL PANIC  0x0000DEAD  thread: overlay_compositor", RED),
     ("[ !! ] HUD STACK CRASHED . VISUAL FEED HELD ON RAW PASSTHROUGH", RED),
     ("[ OK ] retinal passthrough ...................................... LIVE", CYAN),
     ("[ .. ] dumping core to /krs/var/crash/ ........................... 4.1 MB", DIM),
     ("[ .. ] restaging overlay services", CYAN),
     ("[ OK ] power rail ............................................... 0.98 V", CYAN),
     ("[ OK ] neural link handshake ...................................... 3 ms", CYAN),
     ("[WARN] retinal mount 2: tolerance drift +4.1%  (second-hand unit)", RED),
     ("[ OK ] threat tagging cache ............................... RESTORED", CYAN),
     ("[ OK ] scanner module .......................................... ONLINE", CYAN),
     ("[ OK ] zoom x1 x2 x4 x8 ............................................ OK", CYAN),
     ("[ .. ] resyncing user profile from cortex", CYAN), ("", CYAN),
     ("USER PROFILE ....................................................... V", GREEN)]
for k in ["level", "street cred", "eddies", "carry weight"]: L.append(kv(k))
L.append(("ATTRIBUTES", GREEN))
for k in ["body", "reflexes", "technical ability", "intelligence", "cool", "attribute points", "perk points"]: L.append(kv(k))
L.append(("SKILL PROGRESSION", GREEN))
for k in ["headhunter", "netrunner", "shinobi", "solo", "engineer"]: L.append(kv(k))
L.append(("VITALS", GREEN))
for k in ["armor", "health", "mitigation strength", "crit chance", "crit damage", "bonus ricochet damage", "stamina",
          "stamina regen rate", "oxygen", "carrying capacity", "movement speed", "visibility to enemies", "ram",
          "ram recovery rate in combat"]: L.append(kv(k))
L += [("", CYAN), ("  > reminder: get Vik to take a look", DIM), ("", CYAN)]
LEAD = A1 - A0; TOT = LEAD + (B1 - B0)
WARN_END = LEAD + 0.3; TY0, TY1 = LEAD - 0.3, TOT - 1.9; BAR0, BAR1 = TY1, TY1 + 0.6; OUT0 = TOT - 0.5
X0, LH, BOTTOM = 380, 36, 1180
rng = np.random.default_rng(2077)
def overlay(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fade = 1.0 if t < OUT0 else max(0.0, 1 - (t - OUT0) / (TOT - OUT0))
    def tx(xy, s, c, f): d.text(xy, s, fill=c + (int(255 * fade),), font=f, stroke_width=3, stroke_fill=(0, 0, 0, int(200 * fade)))
    if t < WARN_END and rng.random() < 0.7:
        s = "KIROSHI OPTICS // HUD CRASH - VISION HELD"; w = d.textlength(s, font=FB)
        d.rectangle([X0 - 30, 140, X0 + w + 30, 205], outline=(0, 0, 0, 170), width=7)
        d.rectangle([X0 - 30, 140, X0 + w + 30, 205], outline=RED + (255,), width=3); tx((X0, 148), s, RED, FB)
    if t >= TY0:
        p = min(1.0, (t - TY0) / (TY1 - TY0)); x = p * len(L); n = int(x) + 1
        scroll = x * LH                                   # the newest line sits at BOTTOM; the rest scroll up
        for i, (s, c) in enumerate(L[:n]):
            y = BOTTOM - scroll + i * LH
            if y < 240: continue
            if i == n - 1 and p < 1: s = s[:int(len(s) * rng.uniform(0.3, 1.0))] + "_"
            if s: tx((X0, y), s, c, F)
        if t >= BAR0:
            q = min(1.0, (t - BAR0) / (BAR1 - BAR0)); yb = BOTTOM + 30
            tx((X0, yb - 40), "RECALIBRATING", CYAN, F)
            d.rectangle([X0, yb, X0 + 1200, yb + 30], outline=(0, 0, 0, int(170 * fade)), width=6)
            d.rectangle([X0, yb, X0 + 1200, yb + 30], outline=CYAN + (int(255 * fade),), width=2)
            d.rectangle([X0 + 4, yb + 4, X0 + 4 + int(1192 * q), yb + 26], fill=CYAN + (int(230 * fade),))
            tx((X0 + 1230, yb - 2), f"{int(q * 100):3d}%", CYAN, F)
            if q >= 1: tx((X0 + 1400, yb - 10), "REBOOT", GREEN, FB)
    a = np.asarray(im).copy(); a[::3, :, 3] = (a[::3, :, 3] * 0.7).astype(np.uint8)
    if rng.random() < 0.08:
        y = int(rng.integers(0, H - 40)); a[y:y + 30] = np.roll(a[y:y + 30], int(rng.integers(-80, 80)), axis=1)
    return a
def dec(a, b):
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a}", "-t", f"{b - a}", "-i", src, "-vf", f"fps={FPS}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
import os
X = float(os.environ.get("BLEND", "0"))          # seconds of frame blend centred on the cut
h = round(X * FPS / 2)
FA = list(dec(A0, A1 + h / FPS)); FB_ = list(dec(B0 - h / FPS, B1)); na = round(LEAD * FPS)
if h:
    mid = [((FA[na - h + j].astype(np.float32) * (1 - (j + .5) / (2 * h)) + FB_[j].astype(np.float32) * ((j + .5) / (2 * h))).astype(np.uint8))
           for j in range(2 * h)]
    frames = FA[:na - h] + mid + FB_[2 * h:]
else:
    frames = FA[:na] + FB_
VO = os.path.expanduser(r"~\Videos\545R-LoChrome\_Templates\V - Uhh, need to see Vik (chosen, 2026-12-02).wav")
iu = next(i for i, (t_, _) in enumerate(L) if t_.startswith("USER PROFILE"))
VO_AT = TY0 + (TY1 - TY0) * iu / len(L)            # as the stat lines start printing
import wave; _w = wave.open(VO); VLEN = _w.getnframes() / _w.getframerate(); _w.close()
d0, d1 = VO_AT - 0.15, VO_AT + VLEN + 0.25
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-ss", f"{A0}", "-t", f"{A1 - A0}", "-i", src, "-ss", f"{B0}", "-t", f"{B1 - B0}", "-i", src,
    "-i", VO, "-filter_complex", "[1:a]afade=t=out:st=%.3f:d=0.03[a1];[2:a]afade=t=in:d=0.03[a2];[a1][a2]concat=n=2:v=0:a=1[m];[m]volume='1-0.645*clip(min((t-%.3f)/0.15,(%.3f-t)/0.25),0,1)':eval=frame[d];[3:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=%d|%d[v];[d][v]amix=inputs=2:normalize=0:duration=first[a]" % (A1 - A0 - 0.03, d0, d1, int(VO_AT * 1000), int(VO_AT * 1000)),
    "-map", "0:v", "-map", "[a]", "-c:v", "hevc_nvenc", "-rc", "constqp", "-qp", "18", "-bf", "0", "-tag:v", "hvc1",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out], stdin=subprocess.PIPE)
for k, f in enumerate(frames):
    t = k / FPS; f = f.astype(np.float32)
    HARD, SOFT = 0.75, 1.8
    if t < LEAD and t > LEAD - HARD:                 # hard fuzz building into the cut
        f = glitch(f.astype(np.uint8), 0.35 + 0.65 * (t - (LEAD - HARD)) / HARD, rng).astype(np.float32)
    elif LEAD <= t < LEAD + SOFT:                    # soft fuzz under the text, settling
        f = glitch(f.astype(np.uint8), 0.4 * (1 - (t - LEAD) / SOFT) ** 2, rng).astype(np.float32)
    o = overlay(t).astype(np.float32); al = o[..., 3:] / 255
    enc.stdin.write((f * (1 - al) + o[..., :3] * al).clip(0, 255).astype(np.uint8).tobytes())
    if k in (na - 20, na + 90, int(len(frames) * 0.75), len(frames) - 70):
        Image.fromarray((f * (1 - al) + o[..., :3] * al).clip(0, 255).astype(np.uint8)).resize((1720, 720)).save(f"{out}.{k}.jpg")
enc.stdin.close(); enc.wait(); print(len(frames), "frames", len(L), "lines")
