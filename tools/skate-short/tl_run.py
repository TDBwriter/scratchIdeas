import os, re, glob, subprocess, json, datetime as dt, sys
SC = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(SC, "..", "tl")
V = glob.glob(r"C:\Program Files (x86)\Steam\userdata\*\gamerecordings\video")[0]
srcs = []
for d in sorted(os.listdir(V)):
    p = os.path.join(V, d); sz = sum(os.path.getsize(os.path.join(p, f)) for f in os.listdir(p))
    if sz < 300e6: continue
    m = re.search(r"(\d{8})_(\d{6})", d)
    utc = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc)
    srcs.append((d, os.path.join(p, "session.mpd"), utc.timestamp()))
for f in sorted(glob.glob(os.path.expanduser(r"~\Videos\Cyberpunk 2077 - *.mp4"))) + [os.path.expanduser(r"~\Videos\545R-NCPD-Assassination-EstabanRamirez.mp4")]:
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    m = re.search(r"(\d{4}-\d{2}-\d{2}) (\d+)-(\d+)-(\d+) (AM|PM)", f)
    if m:
        t = dt.datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}:{m.group(4)} {m.group(5)}", "%Y-%m-%d %I:%M:%S %p")
    else:
        t = dt.datetime(2026, 11, 18, 21, 52, 55)          # Esteban: saved 21:52:55 (mtime estimate)
    start = t.timestamp() - dur                              # local clock
    srcs.append(("mp4_" + os.path.basename(f)[:-4].replace(" ", "_"), f, start))
json.dump(srcs, open(os.path.join(OUT, "sources.json"), "w"), indent=1)
for name, src, st in srcs:
    o = os.path.join(OUT, name)
    if os.path.exists(os.path.join(o, "ocr_full.txt")): continue
    if not os.path.exists(os.path.join(o, "scan.json")):
        subprocess.run([sys.executable, os.path.join(SC, "tl_scan.py"), src, o, str(st)])
    for r in ("pop", "hud", "full"):
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(SC, "ocr.ps1"), os.path.join(o, r), os.path.join(o, f"ocr_{r}.txt")])
    print("done", name, flush=True)
