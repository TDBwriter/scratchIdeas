"""Game over capture (template, approved 2026-12-16): find every FLATLINED game over in the Steam
recordings and save the 8 s before the message, picture and game audio.
usage: capture_game_overs.py OUTDIR [RECORDINGS_DIR] [TEMPLATE_JSON]
Files are named "<YYYY-MM-DD HH-MM-SS>-<recording> at <time>.mp4"; gameovers.json logs every onset."""
import sys, os, glob, re, json, subprocess, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import opening_stats as os_
os_.load_template(sys.argv[3] if len(sys.argv) > 3 else os.path.expanduser(r"~\Videos\545R-LoChrome\_Templates\cyberpunk2077-opening-template.json")); M = os_.Matcher(); MATCH = os_.MATCH
LEAD = 8.0   # seconds before FLATLINED
W, H = 1720, 720
V = sys.argv[2] if len(sys.argv) > 2 else glob.glob(r"C:\Program Files (x86)\Steam\userdata\*\gamerecordings\video")[0]
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
logp = os.path.join(out, "gameovers.json")
res = json.load(open(logp)) if os.path.exists(logp) else {}

def keyscan(mpd):
    p = subprocess.Popen(["ffmpeg", "-v", "info", "-nostdin", "-skip_frame", "nokey", "-i", mpd, "-map", "0:v:0",
                          "-vf", f"scale={W}:{H}:flags=area,format=gray,showinfo", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    ts = []
    def rd():
        for l in p.stderr:
            m = re.search(rb"pts_time:\s*([\d.]+)", l)
            if m: ts.append(float(m.group(1)))
    th = threading.Thread(target=rd); th.start()
    hits, k = [], 0
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H: break
        f = np.frombuffer(b, np.uint8).reshape(H, W)
        if M.score(f, "flatlined") > MATCH: hits.append(k)
        k += 1
    th.join()
    return [ts[i] for i in hits if i < len(ts)]

def onset(mpd, t):
    a = max(0, t - 4)
    for tt, f in os_.scan(mpd, a, 4.5, 10, W, H):
        if M.score(f, "flatlined") > MATCH: return tt
    return t

for d in sorted(glob.glob(V + r"\bg_*")):
    name = os.path.basename(d); mpd = os.path.join(d, "session.mpd")
    if name in res or not os.path.exists(mpd): continue
    if sum(os.path.getsize(f) for f in glob.glob(d + r"\*.m4s")) < 3e8: res[name] = []; continue
    ks = keyscan(mpd); groups = []
    for t in ks:
        if groups and t - groups[-1][-1] < 30: groups[-1].append(t)
        else: groups.append([t])
    gos = []
    for g in groups:
        t0 = onset(mpd, g[0]); a = max(0, t0 - LEAD)
        import time
        fn = os.path.join(out, time.strftime("%Y-%m-%d %H-%M-%S-") + f"{name[11:]} at {int(t0//3600)}h{int(t0%3600//60):02d}m{t0%60:04.1f}s.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{a:.3f}", "-i", mpd, "-t", f"{t0-a:.3f}",
                        "-map", "0:v:0", "-map", "0:a:0", "-vf", "setpts=PTS-STARTPTS", "-af", "asetpts=PTS-STARTPTS", "-c:v", "hevc_nvenc", "-rc", "constqp", "-qp", "18", "-bf", "0", "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", fn])
        gos.append(round(t0, 2))
    res[name] = gos
    print(name, gos, flush=True)
    json.dump(res, open(logp, "w"), indent=1)
