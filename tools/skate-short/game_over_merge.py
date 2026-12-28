#!/usr/bin/env python3
"""Cut the game overs out of a Cyberpunk 2077 clip and hide each join under V's optics rebooting.

Where a game over, and the attempt it ends, is cut out and the run merged with the take that
succeeds (decided December 2, 2026), the join is covered like this, the template's
"game_over_merge" section (cyberpunk2077-opening-template.json):

  1. the failed take glitches (tears, colour split, corrupt blocks, a red optics-fault warning)
     and collapses to black, like an old monitor switching off;
  2. a boot screen floods in: the refurbished optics restarting, then V's stats as they are at
     that point, read from the clip's own menus with Windows' text recognition: Level, Street
     Cred, attribute and perk points, eddies, carry weight, the weapons in the inventory, Skill
     Progression. Anything that can't be read from the video is left out;
  3. the take that succeeds powers back on, and once play has resumed V says "Uhh... Need to
     see Vik." (her own lines, cut from the clips the template names), over the game's sound,
     dipped under her.

A merge is FROM-TO in the clip: FROM is where the failed take is left (its last 0.6 seconds
glitch), TO is where the take that succeeds picks up (its first 0.7 seconds power on). Pick TO
just after the respawn, and FROM at the same spot in the earlier take: --suggest finds both
for every game over. The stats come from the menu visit closest before FROM; an element with
none before it comes from the closest after.

The result is "<clip> no game overs.mp4" beside the clip, with a .json of each merge and what
was read; the clip itself is never changed. HEVC at constant quality on an NVIDIA card (no
bitrate cap, so the frame rate can't starve it), else x264.

Needs ffmpeg and ffprobe on the PATH, Windows (PowerShell, for the text recognition), and
Python 3 with numpy, scipy and Pillow.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import opening_stats as o  # noqa: E402
import library  # noqa: E402  (where the results go: library.py)

W, H = 3440, 1440
SR = 48000
ENC_NVENC = ["-c:v", "hevc_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "constqp",
             "-init_qpI", "16", "-init_qpP", "18", "-init_qpB", "20", "-tag:v", "hvc1"]
ENC_X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "14"]
FONT_DIRS = [Path(r"C:\Windows\Fonts"), HERE]


# ---------------------------------------------------------------- reading V's stats

def ocr(images):
    """{name: PIL image} -> {name: text, lines joined with ' | '}, through Windows' own OCR."""
    with tempfile.TemporaryDirectory() as d:
        for n, im in images.items():
            im.save(Path(d) / f"{n}.png")
        out = Path(d) / "ocr.txt"
        p = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "win_ocr.ps1"),
                            "-Dir", d, "-Out", str(out)], capture_output=True, text=True)
        if p.returncode or not out.exists():
            print("note: Windows text recognition didn't run, so no stats are read:", p.stderr.strip()[-300:])
            return {}
        res = {}
        for line in out.read_text(encoding="utf-8-sig").splitlines():
            name, _, text = line.partition("\t")
            res[name.removesuffix(".png")] = text
        return res


def big(a, s=2, pad=20):
    im = Image.fromarray(np.asarray(a).astype(np.uint8))
    im = im.resize((im.width * s, im.height * s), Image.LANCZOS)
    return ImageOps.expand(im, border=pad, fill=(0, 0, 0) if im.mode == "RGB" else 0)


def badge_digits(hub, box):
    """The LEVEL UP badge's two numbers sit dark on bright squares: the darkest channel, stretched and enlarged."""
    x0, y0, x1, y1 = box
    b = hub[max(0, y0 - 6):y1 + 6, x0 + 105:x1 + 10]
    g = b.min(axis=2).astype(np.float32)
    g = np.clip((g - g.min()) / (np.percentile(g, 90) - g.min() + 1) * 255, 0, 255).astype(np.uint8)
    im = Image.fromarray(g)
    return ImageOps.expand(im.resize((im.width * 6, im.height * 6), Image.BICUBIC), border=80, fill=255)


BOXES = {"hub": (520, 20, 2925, 700)}


def pick(src, hits, classes, t, box):
    """The most typical frame of one of `classes` (o.medoid), from the menu visit closest before t,
    else the closest after. Returns (time, 'before' or 'after') or None."""
    hs = sorted(h[0] for h in hits if h[1] in classes)
    if not hs:
        return None
    visits, cur = [], [hs[0]]
    for x in hs[1:]:
        if x - cur[-1] > 20:
            visits.append(cur); cur = []
        cur.append(x)
    visits.append(cur)
    before = [v for v in visits if v[0] < t]
    visit, when = (before[-1], "before") if before else (visits[0], "after")
    if when == "before":
        visit = [x for x in visit if x < t] or visit
    mid = visit[len(visit) // 5: max(len(visit) // 5 + 1, len(visit) * 4 // 5)]        # away from the fades in and out
    times = [mid[int(k)] for k in np.linspace(0, len(mid) - 1, min(9, len(mid)))]
    return float(o.medoid(src, times, box)), when


def read_stats(src, hits, t):
    got, notes = {}, []
    inv_box = (o.INV_X[0], o.INV_ROW0, o.INV_X[1], o.INV_ROW0 + 2 * o.INV_PITCH)
    hub = pick(src, hits, ("hub",), t, BOXES["hub"])
    # the inventory: a view from before the merge wins, cursor-free or not; then from after
    inv = next((r for r in (pick(src, hits, ("inventory clear",), t, inv_box),
                            pick(src, hits, ("inventory clear", "inventory"), t, inv_box)) if r and r[1] == "before"),
               None) or pick(src, hits, ("inventory clear",), t, inv_box) or pick(src, hits, ("inventory",), t, inv_box)
    sk = pick(src, hits, ("skills",), t, o.SKILLS_CROP)
    frames = {k: (o.grab(src, v[0]), v) for k, v in (("hub", hub), ("inventory", inv), ("skills", sk)) if v}
    images = {}
    page = next((k for k in ("hub", "inventory", "skills") if k in frames), None)
    if page:
        f = frames[page][0]
        for n, b in o.stat_boxes(f).items():
            if n != "level up":
                x0, y0, x1, y1 = b
                images[n.replace(" ", "_")] = big(f[y0:y1, x0:x1])
    if "hub" in frames:
        lu = o.stat_boxes(frames["hub"][0]).get("level up")
        if lu:
            images["level_up"] = badge_digits(frames["hub"][0], lu)
    if "inventory" in frames:
        f = frames["inventory"][0]
        rows = max(1, o.inventory_rows(f))
        images["inventory"] = big(f[o.INV_ROW0:o.INV_ROW0 + rows * o.INV_PITCH + 5, o.INV_X[0]:o.INV_X[1]])
    if "skills" in frames:
        x0, y0, x1, y1 = o.SKILLS_CROP
        images["skills"] = big(frames["skills"][0][y0:y1, x0:x1])
    # Windows' OCR reads some crops only at their own size and others only enlarged, so each goes in
    # at both sizes and the richer reading wins (the LEVEL UP badge is already prepared at its own scale)
    sized = {}
    for n, im in images.items():
        sized[f"{n}@a"] = im
        if n != "level_up":
            sized[f"{n}@b"] = im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.LANCZOS)
    raw = ocr(sized) if sized else {}
    text = {}
    for n in images:
        cands = [raw.get(f"{n}@a", ""), raw.get(f"{n}@b", "")]
        text[n] = max(cands, key=lambda s: len(re.sub(r"[^A-Za-z0-9]", "", s)))

    def num(s):
        m = re.search(r"(\d{1,3})", s or "")
        return int(m.group(1)) if m else None
    if num(text.get("level")) is not None and re.search(r"LEVEL", text.get("level", ""), re.I):
        got["level"] = num(text["level"])
    if num(text.get("street_cred")) is not None and re.search(r"CRED", text.get("street_cred", ""), re.I):
        got["street cred"] = num(text["street_cred"])
    m = re.search(r"(\d{1,4})\s*/\s*(\d{2,4})", text.get("carry_weight", ""))
    if m:
        got["carry weight"] = f"{m.group(1)} / {m.group(2)}"
    m = re.findall(r"\d[\d,\.]{1,}", text.get("money", ""))
    if m:
        got["eddies"] = int(re.sub(r"[^\d]", "", max(m, key=len)))
    m = re.search(r"\b(\d{1,2})\s+(\d{1,2})\b", text.get("level_up", ""))
    if m:
        got["attribute points"], got["perk points"] = int(m.group(1)), int(m.group(2))
    if text.get("inventory"):
        items, ammo = [], None
        for seg in text["inventory"].split("|"):
            ammo = ammo or next((int(x) for x in re.findall(r"\b(\d{2,4})\b", seg)), None)
            words = [w for w in re.findall(r"\b[A-Z][A-Z\-]{2,}\b", seg) if not re.fullmatch(r"I+L*|[IL]+", w)]
            # each run of capital words is one item's label
            for run in re.split(r"\s{2,}|\|", " ".join(words)):
                if run.strip():
                    items.append(run.strip())
        items = [i for n, i in enumerate(items) if i not in items[:n]]
        if items:
            got["inventory"] = items
            if ammo:
                got["ammo"] = ammo
    if text.get("skills"):
        skills = re.findall(r"\b(\d{1,2})\s+([A-Z][A-Z]{3,})\b", text["skills"])
        if skills:
            got["skills"] = [(n, int(lv)) for lv, n in skills]
    for k, (_, (tt, when)) in frames.items():
        if when == "after":
            notes.append(f"{k} read from the menus at {o.hms(tt)}, after the merge: none before it")
    got["_from"] = {k: round(v[1][0], 2) for k, v in frames.items()}
    got["_raw"] = text
    return got, notes


# ---------------------------------------------------------------- the boot text

def boot_lines(stats, tpl):
    lines = [tuple(x) for x in tpl["header"]] + [("", "text")]

    def pair(a, b):
        cells = [f"{k.upper()} {'.' * max(3, 26 - len(k) - len(str(stats[k])))} {stats[k]}" for k in (a, b) if k in stats]
        return "   ".join(cells)
    profile = [pair("level", "street cred"), pair("attribute points", "perk points"),
               pair("eddies", "carry weight")]
    if "eddies" in stats:                       # as read, with a thousands separator
        profile = [p.replace(f" {stats['eddies']}", f" {stats['eddies']:,}") for p in profile]
    profile = [p for p in profile if p]
    if profile:
        lines.append(("USER PROFILE " + "." * 40 + " V", "ok"))
        lines += [("  " + p, "text") for p in profile]
        lines.append(("", "text"))
    if stats.get("inventory"):
        lines.append(("INVENTORY SYNC", "ok"))
        inv = list(stats["inventory"])
        if stats.get("ammo"):
            inv[0] = f"{inv[0]} ... {stats['ammo']} RDS"
        for k in range(0, len(inv), 2):
            lines.append(("  " + "    ".join(f"[{k + j + 1:02d}] {x}" for j, x in enumerate(inv[k:k + 2])), "text"))
        lines.append(("", "text"))
    if stats.get("skills"):
        lines.append(("SKILL PROGRESSION", "ok"))
        lines += [("  " + "   ".join(f"{n} {lv}" for n, lv in stats["skills"][k:k + 3]), "text")
                  for k in range(0, len(stats["skills"]), 3)]
        lines.append(("", "text"))
    lines += [tuple(x) for x in tpl["footer"]]
    return lines


def font(name, size):
    for d in FONT_DIRS:
        if (d / name).exists():
            return ImageFont.truetype(str(d / name), size)
    return ImageFont.load_default()


class Boot:
    def __init__(self, lines, tpl, rng):
        self.lines, self.tpl, self.rng = lines, tpl, rng
        f = tpl["font"]
        self.reg, self.bold = font(f["regular"], f["size"]), font(f["bold"], f["heading"])
        self.lh = f["line"]
        self.col = {k: tuple(v) for k, v in tpl["colors"].items()}
        widths = [self.reg.getlength(t) for t, _ in lines] + [1400]
        self.x0 = int((W - max(widths)) / 2)
        self.h = (len(lines) + 4) * self.lh
        self.y0 = max(60, int((H - self.h) / 2))

    def frame(self, t):
        T = self.tpl["boot"]
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        typing = T * 0.62
        n = int(min(len(self.lines), t / typing * len(self.lines)) + 1)
        y0 = min(self.y0, H - 60 - (n + 4) * self.lh)            # scroll up if the text outgrows the screen
        for i, (txt, c) in enumerate(self.lines[:n]):
            if i == n - 1 and t < typing:
                txt = txt[:int(len(txt) * self.rng.uniform(0.3, 1.0))] + "_"
            d.text((self.x0, y0 + i * self.lh), txt, fill=self.col[c], font=self.reg)
        if t >= typing:
            p = min(1.0, (t - typing) / (T * 0.25))
            yb = y0 + (len(self.lines) + 1) * self.lh + 14          # a line clear of the text above
            d.text((self.x0, yb - self.lh), "RECALIBRATING", fill=self.col["text"], font=self.reg)
            d.rectangle([self.x0, yb, self.x0 + 1200, yb + 32], outline=self.col["text"], width=2)
            d.rectangle([self.x0 + 4, yb + 4, self.x0 + 4 + int(1192 * p), yb + 28], fill=self.col["text"])
            d.text((self.x0 + 1230, yb - 4), f"{int(p * 100):3d}%", fill=self.col["text"], font=self.reg)
            if p >= 1.0:
                d.text((self.x0, yb + 56), "REBOOT", fill=self.col["ok"], font=self.bold)
        if t > T - 0.12:                                          # the text clears before the power-on
            return np.zeros((H, W, 3), np.uint8)
        a = np.asarray(im).astype(np.int16)
        a[::3] = (a[::3] * 0.7).astype(np.int16)
        if self.rng.random() < 0.08:
            y = self.rng.integers(0, H - 40)
            a[y:y + 30] = np.roll(a[y:y + 30], int(self.rng.integers(-80, 80)), axis=1)
        return np.clip(a, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the glitch and the power-on

def glitch(f, g, rng):
    out = f.astype(np.int16)
    k = int(4 + 70 * g)
    out[:, :, 0] = np.roll(out[:, :, 0], k, axis=1)
    out[:, :, 2] = np.roll(out[:, :, 2], -k, axis=1)
    for _ in range(int(3 + 26 * g)):
        y = rng.integers(0, H - 10); h = int(rng.integers(6, 30 + 120 * g))
        out[y:y + h] = np.roll(out[y:y + h], int(rng.integers(-1, 2) * (20 + 520 * g * rng.random())), axis=1)
    for _ in range(int(60 * g * g)):
        bx, by = rng.integers(0, W // 32) * 32, rng.integers(0, H // 32) * 32
        if rng.random() < 0.5:
            out[by:by + 32, bx:bx + 96] = rng.choice([(94, 246, 255), (255, 84, 72), (255, 0, 160), (0, 0, 0)])
        else:
            sy = rng.integers(0, H - 32); out[by:by + 32, bx:bx + 96] = out[sy:sy + 32, bx:bx + 96]
    out[::2] = (out[::2] * (1 - 0.25 * g)).astype(np.int16)
    if rng.random() < 0.35 * g:
        out = (out * rng.uniform(0.3, 1.6)).astype(np.int16)
    return np.clip(out, 0, 255).astype(np.uint8)


def squeeze(f, h, gain):
    small = np.asarray(Image.fromarray(f).resize((W, max(2, h)), Image.BILINEAR)).astype(np.float32) * gain
    out = np.zeros((H, W, 3), np.float32); y0 = (H - small.shape[0]) // 2
    out[y0:y0 + small.shape[0]] = small
    return np.clip(out, 0, 255).astype(np.uint8)


def warning(f, text, rgb):
    im = Image.fromarray(f); d = ImageDraw.Draw(im)
    fb = font("consolab.ttf", 44)
    d.rectangle([140, 150, 200 + int(fb.getlength(text)), 215], outline=rgb, width=3)
    d.text((170, 158), text, fill=rgb, font=fb)
    return np.asarray(im)


def decode(src, a, d, fps):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a:.6f}", "-t", f"{d:.6f}", "-i", src, "-an",
                          "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    p.wait()


def pcm(src, a, d):
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a:.6f}", "-t", f"{d:.6f}", "-i", src, "-vn",
                        "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.int16).reshape(-1, 2).astype(np.float32) / 32768


def render_transition(src, a_end, b_start, lines, tpl, out_video, out_wav, stills, seed):
    """The glitch on the last seconds before a_end, the boot text, the power-on from b_start.
    Lossless RGB video at the template's frame rate, and its sound."""
    fps, G, T, P = tpl["fps"], tpl["glitch"], tpl["boot"], tpl["power_on"]
    rng = np.random.default_rng(seed)
    warn_rgb = tuple(tpl["colors"]["warn"])
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgr0",
                            str(out_video)], stdin=subprocess.PIPE)
    n = 0
    na = round(G * fps)
    for k, f in enumerate(decode(src, a_end - G, G, fps)):
        if k >= na:
            break
        g = (k + 1) / na
        f = glitch(f, min(1.0, g * 1.3), rng)
        if g > 0.15 and rng.random() < 0.7:
            f = warning(f, tpl["warning"], warn_rgb)
        if g > 0.8:
            s = (g - 0.8) / 0.2
            f = squeeze(f, int(H * (1 - s) ** 3), 1 + 2 * s)
        if k == na // 2:
            stills["glitch"] = f
        enc.stdin.write(f.tobytes()); n += 1
    boot = Boot(lines, tpl, rng)
    nb = round(T * fps)
    for k in range(nb):
        f = boot.frame(k / fps)
        if k == int(nb * 0.85):
            stills["boot"] = f
        enc.stdin.write(f.tobytes()); n += 1
    npw = round(P * fps)
    for k, f in enumerate(decode(src, b_start, P, fps)):
        if k >= npw:
            break
        s = k / npw
        if s < 0.25:
            f = squeeze(f, int(H * (s / 0.25) ** 2), 1.8)
        else:
            f = glitch(f, 0.6 * (1 - (s - 0.25) / 0.75) ** 2, rng)
        if k == int(npw * 0.5):
            stills["power on"] = f
        enc.stdin.write(f.tobytes()); n += 1
    enc.stdin.close(); enc.wait()
    # the sound: the failed take breaking up, the boot's chirps and hum, the good take fading in
    a = pcm(src, a_end - G, G); b = pcm(src, b_start, P)
    env = np.linspace(0, 1, len(a))[:, None]
    chop = (np.random.default_rng(seed + 1).random(len(a) // 400 + 1) > 0.35).repeat(400)[:len(a)][:, None]
    a = a * (1 - env * 0.8) * np.where(chop, 1, 0.1) + np.random.default_rng(seed + 2).normal(0, 0.15, a.shape) * env
    boot_a = np.zeros((round(T * SR), 2), np.float32)
    tt = np.arange(len(boot_a)) / SR
    boot_a += (0.02 * np.sin(2 * np.pi * 55 * tt))[:, None]
    r = np.random.default_rng(seed + 3)
    for _ in range(26):
        s0 = int(r.uniform(0, T * 0.62) * SR); m = int(0.025 * SR)
        boot_a[s0:s0 + m] += (0.08 * np.sin(2 * np.pi * r.choice([1200, 1800, 2400]) * tt[:m]))[:, None]
    s0 = int(T * 0.9 * SR); m = int(0.12 * SR)
    boot_a[s0:s0 + m] += (0.12 * np.sin(2 * np.pi * 880 * tt[:m]))[:, None]
    b = b * np.clip(np.arange(len(b)) / (0.6 * SR), 0, 1)[:, None]
    allp = np.clip(np.concatenate([a, boot_a, b]), -1, 1)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((allp * 32767).astype(np.int16).tobytes())
    return n / fps


def voice(tpl, folders):
    """V's line, cut from the clips the template names (looked for beside the video, then in the
    folder Steam saves to)."""
    v = tpl["voice"]
    parts, missing = [], []
    for p in v["pieces"]:
        f = next((d / p["clip"] for d in folders if (d / p["clip"]).exists()), None)
        if f is None:
            missing.append(p["clip"])
            continue
        x = pcm(str(f), p["from"], p["to"] - p["from"])
        k = int(0.03 * SR); ramp = np.linspace(0, 1, k)[:, None]
        x[:k] *= ramp; x[-k:] *= ramp[::-1]
        if parts:
            parts.append(np.zeros((int(v["gap"] * SR), 2), np.float32))
        parts.append(x)
    if missing:
        return None, missing
    return np.concatenate(parts) * 1.25, []


# ---------------------------------------------------------------- finding where to merge

def suggest(src, info, workdir):
    """For each game over: where the take after it respawns (just after its loading screen), and the
    moment in the take before it that looks most like that spot."""
    m = o.Matcher()
    kf = o.coarse(src, workdir)
    occ = o.find_openings(src, kf, info["duration"], m)
    out = []

    def small(a, d, fps=10):
        r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a}", "-t", f"{d}", "-i", src, "-an", "-vf",
                            f"fps={fps}:round=up,crop=2600:1160:400:140,scale=130:58", "-f", "rawvideo",
                            "-pix_fmt", "gray", "-"], capture_output=True)
        fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, 58 * 130).astype(np.float32)
        fr = (fr - fr.mean(1, keepdims=True)) / (fr.std(1, keepdims=True) + 1e-3)
        return a + np.arange(len(fr)) / fps, fr
    prev_respawn = 0.0
    for x in occ:
        go, load_end = x["game_over"][0], x["loading"][1]
        tb, db = small(load_end + 0.3, 3.0)
        a0 = max(prev_respawn, go - 150)
        ta, da = small(a0, max(1.0, go - 2 - a0))
        C = da @ db.T / da.shape[1]
        i, j = np.unravel_index(int(np.argmax(C)), C.shape)
        out.append({"game_over": round(go, 2), "respawn": round(load_end, 2),
                    "from": round(float(ta[i]), 2), "to": round(float(tb[j]), 2), "match": round(float(C[i, j]), 3)})
        prev_respawn = load_end
    return out


# ---------------------------------------------------------------- the whole clip

def main():
    ap = argparse.ArgumentParser(description="Cut game overs out of a clip, hiding each join under V's optics rebooting.")
    ap.add_argument("video", help="the recording, 3440x1440")
    ap.add_argument("--merge", action="append", default=[], metavar="FROM-TO",
                    help="leave the failed take at FROM, pick up the take that succeeds at TO (clip times); repeat")
    ap.add_argument("--suggest", action="store_true", help="find the game overs and suggest FROM-TO for each; render nothing")
    ap.add_argument("--check-only", action="store_true", help="read the stats and write the stills; render no clip")
    ap.add_argument("--template", help="the template file (default: the library's _Templates, else beside the video, "
                                       "else beside this script)")
    ap.add_argument("--out", help="the result (default: '<clip> no game overs.mp4' in the library's _Finals, "
                                     "else beside the clip)")
    args = ap.parse_args()
    o.need("ffmpeg"), o.need("ffprobe")
    clip = Path(args.video)
    if not clip.is_file():
        o.die(f"can't find {clip}")
    o.load_template(o.find_template(args.video, args.template))
    if "game_over_merge" not in o.T:
        o.die("the template has no 'game_over_merge' section")
    tpl = o.T["game_over_merge"]
    src = str(clip)
    info = o.probe(src)
    if (info["width"], info["height"]) != (W, H):
        o.die(f"this is {info['width']}x{info['height']}; the merge is made for {W}x{H}")
    work = library.work_dir(clip) / f"{clip.stem} merge"
    work.mkdir(exist_ok=True)
    if args.suggest:
        for s in suggest(src, info, work):
            print(f"game over {o.hms(s['game_over'])}, respawn {o.hms(s['respawn'])}: "
                  f"--merge {s['from']:.2f}-{s['to']:.2f}  (leave at {o.hms(s['from'])}, pick up at {o.hms(s['to'])}, "
                  f"match {s['match']:.2f})")
        return
    if not args.merge:
        o.die("give --merge FROM-TO for each join, or --suggest")
    merges = []
    for m in args.merge:
        a, _, b = m.partition("-")
        merges.append((vhs_time(a), vhs_time(b)))
    merges.sort()
    for (a1, b1), (a2, _b2) in zip(merges, merges[1:]):
        if a2 <= b1 + tpl["power_on"] + 1:
            o.die("merges overlap; each FROM must come after the previous TO")
    print("reading the menus...")
    _sessions, hits = o.scan_menus(src, o.coarse(src, work), o.Matcher())

    pts = sorted(float(x) for x in o.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                           "packet=pts_time", "-of", "csv=p=0", src]).stdout.decode().split()
                 if x.strip() not in ("", "N/A"))

    def snap(t):
        i = int(np.searchsorted(pts, t))
        c = [pts[k] for k in (i - 1, i) if 0 <= k < len(pts)]
        return min(c, key=lambda p: abs(p - t))
    report = {"clip": src, "merges": []}
    pieces, trans = [], []          # pieces: (from, to) of the clip; trans: (video, wav, length)
    start = 0.0
    for k, (a, b) in enumerate(merges):
        a, b = snap(a), snap(b)
        stats, notes = read_stats(src, hits, a)
        lines = boot_lines(stats, tpl)
        stills = {}
        tv, tw = work / f"merge {k + 1}.mkv", work / f"merge {k + 1}.wav"
        if not args.check_only:
            print(f"merge {k + 1}: building the reboot ({o.hms(a)} -> {o.hms(b)})...")
            length = render_transition(src, a, b, lines, tpl, tv, tw, stills, seed=2077 + k)
        else:
            length = tpl["glitch"] + tpl["boot"] + tpl["power_on"]
            stills["boot"] = Boot(lines, tpl, np.random.default_rng(1)).frame(tpl["boot"] * 0.85)
        for name, f in stills.items():
            Image.fromarray(f).resize((1720, 720), Image.LANCZOS).save(work / f"merge {k + 1} {name}.jpg", quality=88)
        pieces.append((start, snap(a - tpl["glitch"])))
        trans.append((tv, tw, length))
        start = snap(b + tpl["power_on"])
        shown = {k2: v for k2, v in stats.items() if not k2.startswith("_")}
        report["merges"].append({"from": a, "to": b, "stats": shown, "read_from": stats["_from"], "notes": notes,
                                 "ocr": stats["_raw"], "boot_text": [t for t, _ in lines]})
        print(f"merge {k + 1}: stats read: " + (", ".join(f"{k2} {v}" for k2, v in shown.items()) or "none"))
        for nt in notes:
            print(f"  note: {nt}")
    pieces.append((start, info["duration"]))
    (work / "merges.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    if args.check_only:
        print(f"Check only: the stats and a still of each boot screen are in {work.name}.")
        return

    folders = library.sources(clip)
    vo, missing = voice(tpl, folders)
    if missing:
        print("note: V's line is left out; can't find " + ", ".join(missing) + " in " +
              " or ".join(str(d) for d in folders))
    inputs, chains, labels = [], [], []
    norm = "scale=in_range=pc:out_range=pc,format=yuv420p,setparams=range=pc"
    n_in = 0
    out_t, vo_at = 0.0, []
    for k, (p0, p1) in enumerate(pieces):
        d = p1 - p0
        inputs += ["-ss", f"{p0:.6f}", "-t", f"{d:.6f}", "-i", src]
        chains.append(f"[{n_in}:v]{norm}[v{n_in}]")
        chains.append(f"[{n_in}:a]afade=t=in:d=0.015,afade=t=out:st={max(0.0, d - 0.015):.6f}:d=0.015[a{n_in}]")
        labels.append(f"[v{n_in}][a{n_in}]"); n_in += 1
        out_t += d
        if k < len(trans):
            tv, tw, length = trans[k]
            inputs += ["-i", str(tv)]
            chains.append(f"[{n_in}:v]scale=out_range=pc,format=yuv420p,setparams=range=pc[v{n_in}]")
            vi = n_in; n_in += 1
            inputs += ["-i", str(tw)]
            labels.append(f"[v{vi}][{n_in}:a]"); n_in += 1
            out_t += length
            vo_at.append(out_t + tpl["voice"]["after_resume"])
    concat = "".join(labels) + f"concat=n={len(labels)}:v=1:a=1[v][amain]"
    fc = ";".join(chains + [concat])
    if vo is not None:
        vo_wav = work / "voice.wav"
        with wave.open(str(vo_wav), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(vo, -1, 1) * 32767).astype(np.int16).tobytes())
        vlen = len(vo) / SR
        dip = 1 - 10 ** (tpl["voice"]["duck_db"] / 20)
        ducks = "+".join(f"clip(min((t-{t0 - 0.15:.3f})/0.15,({t0 + vlen + 0.25:.3f}-t)/0.25),0,1)" for t0 in vo_at)
        fc += f";[amain]volume='1-{dip:.3f}*min(1,{ducks})':eval=frame[duck]"
        mixes = []
        for k, t0 in enumerate(vo_at):
            inputs += ["-i", str(vo_wav)]
            fc += f";[{n_in}:a]adelay={int(t0 * 1000)}|{int(t0 * 1000)}[vo{k}]"
            mixes.append(f"[vo{k}]"); n_in += 1
        fc += f";[duck]{''.join(mixes)}amix=inputs={1 + len(mixes)}:normalize=0:duration=first[a]"
        amap = "[a]"
    else:
        amap = "[amain]"
    out = Path(args.out) if args.out else library.finals_dir(clip) / f"{clip.stem} no game overs.mp4"
    enc = ENC_NVENC if o.encoder()[1] else ENC_X264
    cmd = (["ffmpeg", "-v", "error", "-stats", "-nostdin", "-y"] + inputs +
           ["-filter_complex", fc, "-map", "[v]", "-map", amap, "-c:a", "aac", "-b:a", "192k",
            "-fps_mode", "passthrough", "-pix_fmt", "yuv420p"] + enc +
           ["-color_range", "pc", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", str(out)])
    print("rendering the clip...")
    p = subprocess.run(cmd, stderr=subprocess.PIPE, text=True, errors="replace")
    if p.returncode:
        o.die("the render failed:\n" + "\n".join(p.stderr.splitlines()[-12:]))
    got = o.probe(str(out))["duration"]
    report["out"] = {"file": str(out), "length": got, "voice_at": vo_at}
    (work / "merges.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(f"Written: {out}, {o.hms(got)}; V's line at " + ", ".join(o.hms(t) for t in vo_at) +
          f". Stills and merges.json are in {work}. The clip is unchanged.")


def vhs_time(text):
    parts = text.strip().split(":")
    secs = 0.0
    for p in parts:
        secs = secs * 60 + float(p)
    return secs


if __name__ == "__main__":
    main()
