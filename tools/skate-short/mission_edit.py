"""Mission edit: blocks of pieces joined by crossfades; pop-ups retimed to a fixed length.
usage: mission_edit.py PLAN.json OUT.mp4
plan: {"blocks": [[{"src":..,"a":..,"b":..,"len":optional}, ...], ...], "xfade": 0.25}
Pieces in a block are contiguous (concat); blocks join with a video+audio crossfade."""
import sys, json, subprocess, os
plan = json.load(open(sys.argv[1])); out = sys.argv[2]; X = plan.get("xfade", 0.25)
inputs, g, blk = [], [], []
k = 0
for bi, block in enumerate(plan["blocks"]):
    vs, as_ = [], []
    for p in block:
        a, b = p["a"], p["b"]; L = p.get("len"); d = b - a
        inputs += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", p["src"]]
        f = d / L if L else 1.0
        g.append(f"[{k}:v]fps=60,scale=in_range=pc:out_range=pc,format=yuv420p,setsar=1,setpts=(PTS-STARTPTS)/{f:.6f},fps=60,trim=duration={(L or d):.3f}[v{k}]")
        g.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,atrim=duration={(L or d):.3f},apad=whole_dur={(L or d):.3f},afade=t=in:d=0.02,afade=t=out:st={(L or d)-0.02:.3f}:d=0.02[a{k}]")
        vs.append(f"[v{k}]"); as_.append(f"[a{k}]"); k += 1
    n = len(vs)
    g.append("".join(v + a for v, a in zip(vs, as_)) + f"concat=n={n}:v=1:a=1[bv{bi}][ba{bi}]")
    blk.append(sum((p.get("len") or p["b"] - p["a"]) for p in block))
cv, ca, t = "[bv0]", "[ba0]", blk[0]
for i in range(1, len(blk)):
    g.append(f"{cv}[bv{i}]xfade=transition=fade:duration={X}:offset={t - X:.3f}[xv{i}]")
    g.append(f"{ca}[ba{i}]acrossfade=d={X}[xa{i}]")
    cv, ca, t = f"[xv{i}]", f"[xa{i}]", t + blk[i] - X
gf = out + ".graph.txt"; open(gf, "w").write(";\n".join(g))
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-stats", "-y"] + inputs + ["-/filter_complex", gf, "-map", cv, "-map", ca,
       "-c:v", "hevc_nvenc", "-preset", "p6", "-rc", "constqp", "-qp", "18", "-tag:v", "hvc1",
       "-color_range", "pc", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
       "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out]
print(f"{k} pieces, {len(blk)} blocks, {t/60:.2f} min"); sys.exit(subprocess.run(cmd).returncode)
