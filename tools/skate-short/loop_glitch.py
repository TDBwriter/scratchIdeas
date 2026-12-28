"""Make a Short loop on replay (decided 2026-12-18): one VHS glitch across the seam between its end and
its start, so the glitch's second half opens the Short and its first half closes it.

usage: loop_glitch.py SHORT.mp4 OUT.mp4 [SECONDS]
Joins the last SECONDS (default 2) to the first SECONDS, glitches that join with vhs_transitions.py,
then puts the halves back: the glitched start replaces the start, the glitched end replaces the end.
The length is unchanged."""
import os, subprocess, sys, tempfile
src, out = sys.argv[1], sys.argv[2]
S = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
here = os.path.dirname(os.path.abspath(__file__))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True).stdout)
tmp = tempfile.mkdtemp()
seam, glitched = os.path.join(tmp, "seam.mp4"), os.path.join(tmp, "seam glitched.mp4")
enc = ["-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur - S:.3f}", "-i", src, "-t", f"{S:.3f}", "-i", src,
                "-filter_complex", f"[0:v]setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[0:a]asetpts=PTS-STARTPTS[x];"
                f"[1:a]asetpts=PTS-STARTPTS[y];[a][x][b][y]concat=n=2:v=1:a=1[v][au]", "-map", "[v]", "-map", "[au]",
                *enc, seam], check=True)
subprocess.run([sys.executable, os.path.join(here, "vhs_transitions.py"), seam, "--at", f"{S:.3f}", "--out", glitched],
               check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", glitched, "-i", src, "-filter_complex",
                f"[0:v]trim={S:.3f}:{2 * S:.3f},setpts=PTS-STARTPTS[h2];[0:a]atrim={S:.3f}:{2 * S:.3f},asetpts=PTS-STARTPTS[a2];"
                f"[1:v]trim={S:.3f}:{dur - S:.3f},setpts=PTS-STARTPTS[m];[1:a]atrim={S:.3f}:{dur - S:.3f},asetpts=PTS-STARTPTS[am];"
                f"[0:v]trim=0:{S:.3f},setpts=PTS-STARTPTS[h1];[0:a]atrim=0:{S:.3f},asetpts=PTS-STARTPTS[a1];"
                f"[h2][a2][m][am][h1][a1]concat=n=3:v=1:a=1[v][au]", "-map", "[v]", "-map", "[au]",
                *enc, "-movflags", "+faststart", out], check=True)
print(f"{out}: loops on replay ({dur:.2f} s; the glitch's second half opens it, its first half closes it)")
