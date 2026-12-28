"""Recut game overs: 8 s before FLATLINED, through the flatline screen, ending a few frames into the
black loading screen. usage: gameover_full.py ONSETS.json OUTDIR [RECORDINGS_DIR]"""
import glob, json, os, subprocess, sys, time, numpy as np
LEAD, TAIL, BLACK, LOOK = 8.0, 0.2, 1.2, 90.0   # black = fully black (mean < 1.2), not mid-fade
d = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
V = sys.argv[3] if len(sys.argv) > 3 else glob.glob(r"C:\Program Files (x86)\Steam\userdata\*\gamerecordings\video")[0]
W, H = 172, 72
log = {}
SERIAL = [0]   # numbered in gameplay order (recordings sorted, onsets in order)
for s, ts in sorted(d.items()):
    mpd = os.path.join(V, s, "session.mpd"); log[s] = []
    for t0 in ts:
        p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t0:.3f}", "-t", f"{LOOK}", "-i", mpd,
                            "-vf", f"fps=10,scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True)
        fr = np.frombuffer(p.stdout, np.uint8); n = len(fr) // (W * H)
        means = fr[:n * W * H].reshape(n, H, W).mean(axis=(1, 2))
        # the loading screen: black, held for at least half a second
        end = None
        for i in range(n - 5):
            if (means[i:i + 5] < BLACK).all():
                end = t0 + i / 10; break
        if end is None:
            print("no black screen within", LOOK, "s:", s, t0, flush=True); log[s].append([t0, None]); continue
        a, b = max(0, t0 - LEAD), end + TAIL
        # project naming (2026-12-17): the moment's local clock time, <YYYY-MM-DD>at<HH>h<MM>m<SS>-<serial>-<Title>
        # = recording start (Steam folder names are UTC; local = UTC-5) + time into the recording, whole seconds
        import datetime
        when = datetime.datetime.strptime(s[11:26], "%Y%m%d_%H%M%S") - datetime.timedelta(hours=5) + datetime.timedelta(seconds=int(t0))
        SERIAL[0] += 1
        fn = os.path.join(out, f"{when:%Y-%m-%d}at{when:%H}h{when:%M}m{when:%S}-{SERIAL[0]:03d}-GameOver.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{a:.3f}", "-i", mpd, "-t", f"{b-a:.3f}",
                        "-map", "0:v:0", "-map", "0:a:0", "-vf", "setpts=PTS-STARTPTS", "-af", "asetpts=PTS-STARTPTS",
                        "-c:v", "hevc_nvenc", "-rc", "constqp", "-qp", "18", "-bf", "0", "-tag:v", "hvc1",
                        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", fn])
        log[s].append([t0, round(end, 2)]); print(s, t0, "black at", round(end, 2), f"({b-a:.1f} s)", flush=True)
        json.dump(log, open(os.path.join(out, "gameovers.json"), "w"), indent=1)
