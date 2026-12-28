#!/usr/bin/env python3
"""LoChrome SubCon: a gig's mission edit (wide) and its Short (vertical), from one plan.

The direction (decided December 11, 2026, on Needle in a Haystack; the `subcon-story` skill): V is a
street journalist who pushes the Cheap Truth screamsheet, and photo mode is her micro-drone. The
mission edit is the whole gig, start to finish, opening on the first attempt's game over with V's
stats on the loading screen. The Short tells it as the facts of the case: the gig, the recon, the
evidence (each ganger scanned, photographed by the drone, taken down), the shards read off the
bodies, and the end of the job. Every cut in the Short is a VHS glitch, and its only HUD is the
gig's name at the top and the dialogue subtitles at the bottom.

    python subcon_cut.py PLAN.json [--versions wide,vertical] [--only 3,7] [--check] [--keep]

The plan is JSON (see the skill for every key): the recording, the sources (the opening's
populated copy and the vertical loading screen), the gig titles and shards to cut from the HUD,
and the pieces of each version in order. Piece kinds:

    clip    a stretch of a source:            {"kind": "clip", "from": "1:02:16.5", "to": "1:03:15.0"}
            (vertical: "x" the 9:16 window, 0 to 1; "data": [[from, to]] the scanner's DATA panel
            inset under the ganger; "subs": [[from, to]] the subtitles inset at the bottom)
    vload   the vertical loading screen over its stretch of the opening, sound and all
    drone   a photo-mode still flown in, snapped and flown out:  {"kind": "drone", "at": "0:59:58",
            "fx": 0.42}  (fx: where the subject is across the frame, 0 to 1)
    read    V looks at a body: the frame frozen while a shard pops in, five seconds to read:
            {"kind": "read", "at": "1:03:33.65", "x": 0.5, "shard": "ks"}
    slam    (vertical) a kill for a skate-video slams section: the clip, punching in with a shake and a
            frame of flash on each hit:  {"kind": "slam", "from": "0:07:47.0", "to": "0:07:50.2",
            "hits": ["0:07:47.7"], "cut": false}  (optional "punch", default 0.16; "shake", px, 30)

Any piece can come from another recording: name it under "sources" and give "source".

Every piece can carry "title" (a key of "titles", or null for none) and "beat" (what it shows);
"cut": false joins it to the piece before without a glitch (a freeze straight after its clip).
The recording is never changed. The pieces are rendered one by one into the work folder, joined,
then given the glitches (and, vertical, the MiniDV grade, grain and scanlines).
"""
import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import skate_short as sk  # noqa: E402  (the MiniDV LUT and scanlines)
import vhs_transitions as vhs  # noqa: E402  (the tracking band)

FPS = 60
WW, WH = 3440, 1440            # the recording, and the wide version
VW, VH = 1080, 1920            # the vertical version
WIN = 810                      # the 9:16 window on a 3440x1440 frame
SR = 48000
TAGS = ["-color_range", "pc", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
WORK_V = ["-c:v", "hevc_nvenc", "-preset", "p5", "-rc", "constqp", "-qp", "14", "-pix_fmt", "yuv420p"] + TAGS
WORK_A = ["-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2"]


def sec(t):
    if isinstance(t, (int, float)):
        return float(t)
    p = [float(v) for v in str(t).split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else (p[0] * 60 + p[1] if len(p) == 2 else p[0])


def hms(t):
    return f"{int(t) // 3600}:{int(t) % 3600 // 60:02d}:{t % 60:05.2f}"


def run(cmd, inp=None):
    p = subprocess.run(cmd, input=inp, stderr=subprocess.PIPE)
    if p.returncode:
        sys.exit("ffmpeg failed:\n" + "\n".join(p.stderr.decode(errors="replace").splitlines()[-12:]))


def frames_of(d):
    return max(1, int(round(d * FPS)))


# ---------------------------------------------------------------- reading the recording

def still(src, t, size=None):
    """One frame at t (seconds) as RGB uint8, full range."""
    vf = "scale=in_range=pc:out_range=pc" + (f",scale={size[0]}:{size[1]}:flags=lanczos" if size else "")
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1",
                        "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    w, h = size or (WW, WH)
    a = np.frombuffer(r.stdout, np.uint8)
    if a.size < w * h * 3:
        sys.exit(f"couldn't read a frame at {hms(t)} of {src}")
    return a[: w * h * 3].reshape(h, w, 3)


def pcm(src, t, d):
    """d seconds of sound from t, as float32 stereo at 48 kHz (silence past the end)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t:.3f}", "-t", f"{d:.3f}", "-i", src,
                        "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
    n = int(round(d * SR))
    if len(a) < n:
        a = np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    return a[:n]


# ---------------------------------------------------------------- titles and shards from the HUD

def key_title(raw, keep, threshold=95, soft=50):
    """The HUD's text over the game, keyed out by brightness; only the boxes in keep are kept."""
    a = np.asarray(raw.convert("RGB")).astype(np.float32)
    alpha = np.clip((a.max(axis=2) - threshold) / soft, 0, 1)
    mask = np.zeros(alpha.shape, np.float32)
    for x, y, w, h in keep:
        mask[y:y + h, x:x + w] = 1
    alpha = alpha * mask
    rgba = np.dstack([a, alpha * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    bb = img.getbbox()
    return img.crop(bb) if bb else img


def title_layer(title_img, width=960, top=70):
    """A 1080x1920 layer: a dark band falling off down the top of the frame, the title on it."""
    layer = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
    band_h = 420
    grad = np.linspace(0.78, 0.0, band_h) ** 1.4
    band = np.zeros((band_h, VW, 4), np.uint8)
    band[..., 3] = (grad[:, None] * 255).astype(np.uint8)
    layer.alpha_composite(Image.fromarray(band, "RGBA"), (0, 0))
    t = title_img
    s = min(width / t.width, 230 / t.height)
    t = t.resize((int(t.width * s), int(t.height * s)), Image.LANCZOS)
    layer.alpha_composite(t, ((VW - t.width) // 2, top))
    return layer


# ---------------------------------------------------------------- the drone

def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = min(1.0, max(0.0, u))
    return u * u


def longest_run(on):
    best, start = (0, 0), None
    for i, v in enumerate(list(on) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start > best[1] - best[0]:
                best = (start, i)
            start = None
    return best


def photo_box(frame):
    """The photo inside photo mode's film frame: the longest runs of columns and rows that aren't
    black bars (the KIROSHI film edge's lettering sits apart in the left bar)."""
    g = frame.astype(np.float32).mean(axis=2)
    x0, x1 = longest_run(g.mean(axis=0) > 4)
    y0, y1 = longest_run(g[:, x0:x1].mean(axis=1) > 4)
    return x0 + 2, y0, x1 - 2, y1


def view(img, out_w, out_h, cx, cy, scale, rot):
    """The view of img centred on (cx, cy), at scale (output px per image px), rotated rot radians."""
    c, s = math.cos(rot), math.sin(rot)
    a, b = c / scale, s / scale
    d, e = -s / scale, c / scale
    return img.transform((out_w, out_h), Image.AFFINE,
                         (a, b, cx - a * out_w / 2 - b * out_h / 2, d, e, cy - d * out_w / 2 - e * out_h / 2),
                         resample=Image.BILINEAR, fillcolor=(0, 0, 0))


def blur_avg(fn, t, n, span):
    """Motion blur: the mean of n views over span seconds ending at t."""
    if n <= 1:
        return np.asarray(fn(t), np.float32)
    acc = None
    for k in range(n):
        f = np.asarray(fn(t - span * k / n), np.float32)
        acc = f if acc is None else acc + f
    return acc / n


def viewfinder(w, h, lock, at=None):
    """Drone viewfinder: corner brackets, a focus box closing on the subject (at), REC."""
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    m, L, lw = int(min(w, h) * 0.06), int(min(w, h) * 0.08), max(3, w // 400)
    col = (235, 235, 235, 200)
    for x, y, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        d.line([(x, y), (x + dx * L, y)], fill=col, width=lw)
        d.line([(x, y), (x, y + dy * L)], fill=col, width=lw)
    bs = int(min(w, h) * (0.34 - 0.12 * lock))
    fc = (90, 255, 140, 230) if lock >= 1 else (235, 235, 235, 170)
    cx, cy = at if at else (w // 2, h // 2)
    cx = int(min(max(cx, bs // 2 + m), w - bs // 2 - m))
    cy = int(min(max(cy, bs // 2 + m), h - bs // 2 - m))
    q = bs // 4
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        x, y = cx + sx * bs // 2, cy + sy * bs // 2
        d.line([(x, y), (x - sx * q, y)], fill=fc, width=lw)
        d.line([(x, y), (x, y - sy * q)], fill=fc, width=lw)
    r = max(8, w // 160)
    d.ellipse([m, m - 3 * r, m + 2 * r, m - r], fill=(230, 40, 40, 220))
    return ov


def drone_frames(frame, fx, fy, vertical, rng):
    """Frames of the drone shot: slide in, snap, hold the photo, fly out. Yields RGB uint8 arrays."""
    x0, y0, x1, y1 = photo_box(frame)
    inner = Image.fromarray(frame[y0:y1, x0:x1])
    iw, ih = inner.size
    framed = Image.fromarray(frame[:, max(0, x0 - 170):min(WW, x1 + 170)])   # the photo with its film edge
    t_in, t_hold, t_out = 1.05, 1.75, 0.5
    total = t_in + t_hold + t_out
    side = rng.choice([-1, 1])
    sx, sy = fx * WW - x0, (fy if fy is not None else 0.5) * ih
    if vertical:
        ow, oh = VW, VH
        base = oh / ih
    else:
        ow, oh = WW, WH
        base = max(ow / iw, oh / ih)

    def clamp_c(cx, cy, z):
        hw, hh = ow / (2 * base * z), oh / (2 * base * z)
        return min(max(cx, hw), iw - hw), min(max(cy, hh), ih - hh)

    z0, z1 = 1.55, (1.0 if vertical else 1.06)
    c1 = clamp_c(sx, sy, z1)
    c0 = clamp_c(sx + side * 0.2 * iw, sy - 0.1 * ih, z0)
    r0 = side * math.radians(6 if vertical else 4)

    def params(t):
        u = ease_out(t / t_in)
        z = z0 + (z1 - z0) * u
        return c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u, base * z, r0 * (1 - u)

    def slide(t):
        return view(inner, ow, oh, *params(t))

    def subject_at(t):
        cx, cy, sc, rot = params(t)
        dx, dy = sx - cx, sy - cy
        c, s = math.cos(rot), math.sin(rot)
        return ow / 2 + sc * (c * dx - s * dy), oh / 2 + sc * (s * dx + c * dy)

    end_view = slide(t_in)
    if vertical:
        bg = Image.fromarray((np.asarray(end_view.filter(ImageFilter.GaussianBlur(14)), np.float32) * 0.32)
                             .astype(np.uint8))
        pw = 1000
        ph = int(framed.height * pw / framed.width)
        border = 14
        card = Image.new("RGB", (pw + 2 * border, ph + 2 * border), (236, 233, 226))
        card.paste(framed.resize((pw, ph), Image.LANCZOS), (border, border))
        shadow = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rectangle([30, 36, card.width + 30, card.height + 36], fill=(0, 0, 0, 170))
        shadow = shadow.filter(ImageFilter.GaussianBlur(16))

        def held(t):
            k = t - t_in
            pop = 1 + 0.14 * max(0.0, 1 - k / 0.14) ** 2
            img = bg.copy().convert("RGBA")
            c = card.resize((int(card.width * pop), int(card.height * pop)), Image.BILINEAR) if pop > 1.001 else card
            cx, cy = VW // 2, int(VH * 0.5)
            img.alpha_composite(shadow, (cx - shadow.width // 2, cy - shadow.height // 2))
            img.paste(c, (cx - c.width // 2, cy - c.height // 2))
            return img.convert("RGB")
    else:
        def held(t):
            k = (t - t_in) / t_hold
            return view(framed, ow, oh, framed.width / 2, framed.height / 2,
                        min(ow / framed.width, oh / framed.height) * (1.0 + 0.015 * k), 0)

    held_still = None
    for i in range(frames_of(total)):
        t = i / FPS
        if t < t_in:
            speed = 1 - t / t_in
            a = blur_avg(slide, t, 3 if speed > 0.25 else 1, 1 / FPS)
            u = min(1.0, t / (t_in - 0.2))
            ov = viewfinder(ow, oh, u, subject_at(t))
            img = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
            img.alpha_composite(ov)
            out = np.asarray(img.convert("RGB"), np.float32)
        elif t < t_in + t_hold:
            if held_still is None or (t - t_in) < 0.2 or not vertical:
                cur = held(t)
                if (t - t_in) >= 0.2 and vertical:
                    held_still = cur
            else:
                cur = held_still
            out = np.asarray(cur, np.float32)
            k = t - t_in
            flash = 0.92 * max(0.0, 1 - k / 0.2) ** 2
            out = out * (1 - flash) + 255 * flash
        else:
            k = (t - t_in - t_hold) / t_out
            last = held(t_in + t_hold - 1e-3) if not vertical else (held_still or held(t_in + 0.3))
            last_a = np.asarray(last, np.float32)

            def moved(tt):
                kk = (tt - t_in - t_hold) / t_out
                off = ease_in(kk) * (oh * 1.25 if vertical else ow * 1.3)
                img = Image.new("RGB", (ow, oh), (0, 0, 0))
                im = Image.fromarray(last_a.astype(np.uint8))
                if vertical:
                    img.paste(im, (0, -int(off)))
                else:
                    img.paste(im, (-int(off), 0))
                return img
            out = blur_avg(moved, t, 6, 1 / FPS)
            out = out * (1 - 0.35 * k)
        yield np.clip(out, 0, 255).astype(np.uint8)


def drone_sound(src, at, total, t_in, t_hold):
    """Ambient from the moment the photo was taken, the drone's whir, the shutter, the whoosh out."""
    n = int(round(total * SR))
    t = np.arange(n) / SR
    amb = pcm(src, at, total) * 0.45
    vib = 1 + 0.03 * np.sin(2 * np.pi * 6 * t)
    ph = 2 * np.pi * np.cumsum(185 * vib) / SR
    whir = 0.5 * np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3.02 * ph)
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    hiss = np.convolve(noise, np.ones(12) / 12, mode="same")
    env = np.interp(t, [0, 0.15, t_in, t_in + 0.1, t_in + t_hold, total - 0.05, total],
                    [0, 1, 1, 0.35, 0.45, 1, 0])
    whir = (whir * 0.05 + hiss * 0.03) * env
    shut = np.zeros(n)
    for k, (dt, amp) in enumerate([(0.0, 0.5), (0.075, 0.35)]):
        i0 = int((t_in + dt) * SR)
        m = int(0.012 * SR)
        if i0 + m < n:
            burst = rng.standard_normal(m) * np.exp(-np.arange(m) / (0.0025 * SR))
            shut[i0:i0 + m] += amp * (burst - np.convolve(burst, np.ones(6) / 6, mode="same"))
    i0 = int(t_in * SR)
    m = int(0.06 * SR)
    if i0 + m < n:
        shut[i0:i0 + m] += 0.25 * np.sin(2 * np.pi * 95 * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.012 * SR))
    whoosh = np.zeros(n)
    i0 = int((t_in + t_hold) * SR)
    m = n - i0
    if m > 0:
        w = rng.standard_normal(m)
        k = np.linspace(0, 1, m)
        lp = np.zeros(m)
        acc = 0.0
        for i in range(m):
            a = 0.02 + 0.5 * k[i]
            acc += a * (w[i] - acc)
            lp[i] = acc
        whoosh[i0:] = lp * np.sin(np.pi * k) ** 1.5 * 0.4
    mono = whir + shut + whoosh
    out = amb + np.stack([mono, mono], axis=1).astype(np.float32)
    fade = min(len(out), int(0.015 * SR))
    out[:fade] *= np.linspace(0, 1, fade)[:, None]
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return np.clip(out, -1, 1)


# ---------------------------------------------------------------- reading a shard off a body

def with_title(frames, layer, fade):
    """Lay the gig's title over generated frames, fading it in over 0.35 s when it's new."""
    for i, f in enumerate(frames):
        if layer is None:
            yield f
            continue
        img = Image.fromarray(f).convert("RGBA")
        a = min(1.0, (i / FPS) / 0.35) if fade else 1.0
        if a < 1:
            lay = layer.copy()
            lay.putalpha(Image.fromarray((np.asarray(layer.getchannel("A"), np.float32) * a).astype(np.uint8)))
            img.alpha_composite(lay)
        else:
            img.alpha_composite(layer)
        yield np.asarray(img.convert("RGB"))


def read_frames(frame, x, shard_img, place, hold):
    """V looks at the body: the frame, slowly closing in, while the shard pops in and holds."""
    left = int(round(x * (WW - WIN)))
    win = Image.fromarray(frame[:, left:left + WIN]).resize((VW, VH), Image.LANCZOS)
    sw = 1040
    sh = shard_img.resize((sw, int(shard_img.height * sw / shard_img.width)), Image.LANCZOS)
    t_pop, t_close = 0.2, 0.18
    total = t_pop + hold + t_close
    for i in range(frames_of(total)):
        t = i / FPS
        z = 1.0 + 0.06 * t / total
        img = view(win, VW, VH, VW / 2, VH / 2, z, 0).convert("RGBA")
        if t < t_pop:
            a, s = t / t_pop, 0.94 + 0.06 * ease_out(t / t_pop)
        elif t > t_pop + hold:
            k = (t - t_pop - hold) / t_close
            a, s = 1 - k, 1.0 - 0.03 * k
        else:
            a, s = 1.0, 1.0
        if a > 0:
            p = sh.resize((max(1, int(sh.width * s)), max(1, int(sh.height * s))), Image.BILINEAR) if s != 1 else sh
            p = p.convert("RGBA")
            p.putalpha(int(255 * a))
            img.alpha_composite(p, ((VW - p.width) // 2, int(VH * place - p.height / 2)))
        yield np.asarray(img.convert("RGB"))


def slam_frames(src, a, d, x, hits, rng, punch=0.16, shake=30.0):
    """A kill in the 9:16 window, skate-slam style: on each hit the frame punches in, shakes and flashes
    for a frame or two, then settles. hits are seconds from the piece's start."""
    left = int(round(x * (WW - WIN)))
    n = frames_of(d)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a:.4f}", "-t", f"{d + 0.2:.4f}", "-i", src,
                          "-vf", f"fps={FPS},scale=in_range=pc:out_range=pc,crop={WIN}:{WH}:{left}:0,"
                                 f"scale={VW}:{VH}:flags=lanczos",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    jitter = {h: rng.uniform(-1, 1, (frames_of(0.5), 2)) for h in hits}
    last = None
    for i in range(n):
        buf = p.stdout.read(VW * VH * 3)
        if len(buf) == VW * VH * 3:
            last = np.frombuffer(buf, np.uint8).reshape(VH, VW, 3)
        if last is None:
            sys.exit(f"couldn't read {src} at {hms(a)}")
        t = i / FPS
        z, dx, dy, flash = 1.0, 0.0, 0.0, 0.0
        for h in hits:
            u = t - h
            if 0 <= u < 0.5:
                k = int(u * FPS)
                z = max(z, 1 + punch * math.exp(-u / 0.08))
                amp = shake * math.exp(-u / 0.10)
                dx += jitter[h][k][0] * amp
                dy += jitter[h][k][1] * amp
                flash = max(flash, 0.45 if k == 0 else (0.2 if k == 1 else 0.0))
        if z == 1.0 and not dx and not dy and not flash:
            yield last
            continue
        z = max(z, 1 + 2 * abs(dx) / VW + 0.004, 1 + 2 * abs(dy) / VH + 0.004)   # never show past the edge
        img = view(Image.fromarray(last), VW, VH, VW / 2 + dx, VH / 2 + dy, z, 0)
        f = np.asarray(img.convert("RGB"))
        if flash:
            f = (f.astype(np.float32) * (1 - flash) + 255 * flash).astype(np.uint8)
        yield f
    p.stdout.close()
    p.wait()


# ---------------------------------------------------------------- rendering the pieces

def encode_frames(frames, size, audio, out):
    """Pipe RGB frames and a float stereo sound into a working file."""
    wav = str(out) + ".f32"
    audio.astype(np.float32).tofile(wav)
    cmd = (["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-",
            "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", wav,
            "-vf", "scale=in_range=pc:out_range=pc:out_color_matrix=bt709,format=yuv420p",
            "-map", "0:v", "-map", "1:a", "-shortest"] + WORK_V + WORK_A + [str(out)])
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    n = 0
    for f in frames:
        p.stdin.write(f.tobytes())
        n += 1
    p.stdin.close()
    err = p.stderr.read()
    p.wait()
    os.remove(wav)
    if p.returncode:
        sys.exit("ffmpeg failed:\n" + err.decode(errors="replace")[-1500:])
    return n / FPS


def window_left(x, a):
    """The 9:16 window's left edge: a number, or [[time, x], ...] keyframes (times relative to the piece's
    source, a = the piece's start there), as an ffmpeg expression in the piece's t, linear between keys."""
    if not isinstance(x, list):
        return str(int(round(x * (WW - WIN))))
    keys = sorted((sec(t) - a, v * (WW - WIN)) for t, v in x)
    expr = f"{keys[-1][1]:.1f}"
    for (t0, x0), (t1, x1) in reversed(list(zip(keys, keys[1:]))):
        expr = f"if(lt(t,{t1:.4f}),{x0:.1f}+({x1 - x0:.1f})*clip((t-{t0:.4f})/{max(1e-3, t1 - t0):.4f},0,1),{expr})"
    return f"'{expr}'"


def clip_piece(src, a, b, vertical, x, data, subs, title_png, title_fade, out, fade_in=0.015, subs_box=None,
               hold=0.0, overlay_video=None, sfx=()):
    """hold: seconds the last frame is held past b (the sound runs on); overlay_video: an RGBA video laid over
    the whole frame from the piece's start; sfx: [(file, seconds into the piece, gain dB)] mixed in."""
    d_src = frames_of(b - a) / FPS
    d = frames_of(b - a + hold) / FPS
    af = (f"aresample={SR},afade=t=in:d={fade_in},afade=t=out:st={max(0.0, d - 0.015):.4f}:d=0.015,"
          f"apad,atrim=end={d:.4f}")
    inputs = ["-ss", f"{a:.4f}", "-t", f"{d + 0.2:.4f}", "-i", src]
    nin = 1
    tp = f",tpad=stop_mode=clone:stop_duration={hold + 0.1:.3f}" if hold > 0 else ""
    if not vertical:
        g = (f"[0:v]fps={FPS},trim=end_frame={frames_of(d_src)},setpts=PTS-STARTPTS{tp},trim=end_frame={frames_of(d)},"
             f"scale=in_range=pc:out_range=pc,format=yuv420p[v];")
    else:
        left = window_left(x, a)
        g = (f"[0:v]fps={FPS},trim=end_frame={frames_of(d_src)},setpts=PTS-STARTPTS{tp},trim=end_frame={frames_of(d)},"
             f"split=2[s0][full];")
        g += f"[s0]crop={WIN}:{WH}:{left}:0,scale={VW}:{VH}:flags=lanczos[w0];"
        layers = []
        for k, (t0, t1) in enumerate(data):
            layers.append((f"crop=570:775:2282:365,scale=560:-2:flags=lanczos", "(W-w)/2",
                           "min(H-h,H*0.74-h/2)", t0 - a, t1 - a))
        sx, sy, sw, sh = subs_box or (1020, 1285, 1400, 90)
        for k, (t0, t1) in enumerate(subs):
            # the whole line, full width, laid over the window's cut-off copy of it
            layers.append((f"crop={sw}:{sh}:{sx}:{sy},scale={VW}:-2:flags=lanczos", "(W-w)/2", "H*0.923-h/2",
                           t0 - a, t1 - a))
        if layers:
            g += f"[full]split={len(layers)}" + "".join(f"[f{k}]" for k in range(len(layers))) + ";"
        else:
            g += "[full]nullsink;"
        below = "w0"
        for k, (flt, ox, oy, l0, l1) in enumerate(layers):
            g += (f"[f{k}]{flt}[i{k}];[{below}][i{k}]overlay=x={ox}:y='{oy}':"
                  f"enable='between(t,{max(0.0, l0):.3f},{min(d, l1):.3f})'[o{k}];")
            below = f"o{k}"
        if title_png:
            inputs += ["-loop", "1", "-t", f"{d + 0.2:.4f}", "-i", str(title_png)]
            fade = f",fade=t=in:st={title_fade:.3f}:d=0.35:alpha=1" if title_fade is not None else ""
            g += f"[{nin}:v]format=rgba{fade}[tt];[{below}][tt]overlay=0:0:shortest=1[ot];"
            nin += 1
            below = "ot"
        if overlay_video:
            inputs += ["-i", str(overlay_video)]
            g += (f"[{nin}:v]fps={FPS},setpts=PTS-STARTPTS,format=rgba[ov];"
                  f"[{below}][ov]overlay=0:0:eof_action=repeat[oo];")
            nin += 1
            below = "oo"
        g += f"[{below}]scale=in_range=pc:out_range=pc,format=yuv420p[v];"
    g += f"[0:a]{af}[a0]"
    mix = ["[a0]"]
    for k, (path, at, gain) in enumerate(sfx):
        inputs += ["-i", str(path)]
        ms = int(round(at * 1000))
        g += (f";[{nin}:a]aresample={SR},aformat=channel_layouts=stereo,volume={gain}dB,adelay={ms}|{ms},"
              f"apad,atrim=end={d:.4f}[x{k}]")
        mix.append(f"[x{k}]")
        nin += 1
    if len(mix) > 1:
        g += f";{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first[aout]"
    else:
        g += ";[a0]anull[aout]"
    cmd = (["ffmpeg", "-v", "error", "-nostdin", "-y"] + inputs +
           ["-filter_complex", g, "-map", "[v]", "-map", "[aout]", "-frames:v", str(frames_of(d))]
           + WORK_V + WORK_A + [str(out)])
    run(cmd)
    return d


def vload_piece(vload, src, a, b, title_png, out):
    d = frames_of(b - a) / FPS
    af = f"aresample={SR},afade=t=in:d=0.015,afade=t=out:st={d - 0.015:.4f}:d=0.015,apad,atrim=end={d:.4f}"
    g = (f"[1:v]fps={FPS},setpts=PTS-STARTPTS,scale={VW}:{VH}:flags=lanczos,tpad=stop_mode=clone:stop_duration=1,"
         f"trim=end_frame={frames_of(d)},scale=in_range=pc:out_range=pc,format=yuv420p[v]")
    cmd = (["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{a:.4f}", "-t", f"{d + 0.2:.4f}", "-i", src,
            "-i", str(vload), "-filter_complex", g, "-af", af, "-map", "[v]", "-map", "0:a",
            "-frames:v", str(frames_of(d))] + WORK_V + WORK_A + [str(out)])
    run(cmd)
    return d


# ---------------------------------------------------------------- joining, glitches and the look

def finish(parts, joins, vertical, work, out):
    lst = work / ("_vertical_parts.txt" if vertical else "_wide_parts.txt")
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    w, h = (VW, VH) if vertical else (WW, WH)
    band = work / ("_band_v.png" if vertical else "_band_w.png")
    vhs.band_png(band, w, h)
    on = "+".join(f"between(t,{max(0, t - 0.12):.3f},{t + 0.18:.3f})" for t in joins) or "0"
    shift = 8 if vertical else max(4, round(w / 280))
    speed = h * 6
    if vertical:
        lut = work / "minidv.cube"
        sk.write_minidv_lut(str(lut))
        scan = work / "_scanlines.png"
        sk.write_scanlines(str(scan))
        g = (f"[0:v]lut3d=file=minidv.cube,noise=alls=6:allf=t,"
             f"rgbashift=rh={shift}:bh=-{shift}:gv=3:enable='{on}',noise=alls=45:allf=t:enable='{on}',"
             f"eq=brightness=0.04:contrast=1.12:enable='{on}'[g];"
             f"[g][1:v]overlay=0:0:shortest=1[s];"
             f"[s][2:v]overlay=x=0:y='mod(t*{speed},H)':shortest=1:enable='{on}',"
             f"scale=out_range=tv:out_color_matrix=bt709,format=yuv420p[v]")
        inputs = ["-f", "concat", "-safe", "0", "-i", str(lst), "-loop", "1", "-i", str(scan), "-loop", "1", "-i", str(band)]
        enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
               "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-c:a", "aac", "-b:a", "192k"]
    else:
        g = (f"[0:v]rgbashift=rh={shift}:bh=-{shift}:gv={max(2, shift // 3)}:enable='{on}',"
             f"noise=alls=55:allf=t:enable='{on}',eq=brightness=0.04:contrast=1.12:enable='{on}'[g];"
             f"[g][1:v]overlay=x=0:y='mod(t*{speed},H)':shortest=1:enable='{on}',"
             f"scale=in_range=pc:out_range=pc,format=yuv420p[v]")
        inputs = ["-f", "concat", "-safe", "0", "-i", str(lst), "-loop", "1", "-i", str(band)]
        enc = (["-c:v", "hevc_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "constqp", "-init_qpI", "15",
                "-init_qpP", "17", "-init_qpB", "19", "-tag:v", "hvc1"] + TAGS + ["-c:a", "aac", "-b:a", "256k"])
    gfile = work / ("_vertical_graph.txt" if vertical else "_wide_graph.txt")
    gfile.write_text(g, encoding="utf-8")
    cmd = (["ffmpeg", "-v", "error", "-stats", "-nostdin", "-y"] + inputs +
           ["-/filter_complex", str(gfile), "-map", "[v]", "-map", "0:a", "-shortest"] + enc +
           ["-movflags", "+faststart", str(out)])
    p = subprocess.run(cmd, cwd=str(work), stderr=subprocess.PIPE)
    if p.returncode:
        sys.exit("the finishing pass failed:\n" + p.stderr.decode(errors="replace")[-2000:])


# ---------------------------------------------------------------- the plan

def load(plan_path):
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8-sig"))
    rec = plan["recording"]
    sources = {"rec": (rec, 0.0)}
    for k, v in plan.get("sources", {}).items():
        sources[k] = (v["path"], float(v.get("offset", 0.0)))
    return plan, sources


def make_titles(plan, src, work):
    out = {}
    for k, t in plan.get("titles", {}).items():
        x, y, w, h = t["box"]
        raw = Image.fromarray(still(src, sec(t["at"]))[y:y + h, x:x + w])
        img = key_title(raw, t.get("keep", [[0, 0, w, h]]), t.get("threshold", 95))
        layer = title_layer(img, t.get("width", 960))
        p = work / f"_title_{k}.png"
        layer.save(p)
        out[k] = (p, layer)
    return out


def make_shards(plan, src):
    out = {}
    for k, s in plan.get("shards", {}).items():
        x, y, w, h = s["box"]
        out[k] = (Image.fromarray(still(src, sec(s["at"]))[y:y + h, x:x + w]), s.get("place", 0.38))
    return out


def main():
    ap = argparse.ArgumentParser(description="A LoChrome SubCon mission edit and Short from one plan.")
    ap.add_argument("plan")
    ap.add_argument("--versions", default="wide,vertical")
    ap.add_argument("--only", help="render just these pieces (1-based numbers, comma separated) into the work "
                                   "folder, for checking; nothing is joined")
    ap.add_argument("--check", action="store_true", help="list the pieces, their lengths and the joins; render nothing")
    ap.add_argument("--reuse", action="store_true", help="keep working pieces already rendered")
    args = ap.parse_args()
    plan, sources = load(args.plan)
    work = Path(plan["work"])
    work.mkdir(parents=True, exist_ok=True)
    rec = plan["recording"]
    rng = np.random.default_rng(11)
    titles = shards = None

    for version in [v.strip() for v in args.versions.split(",") if v.strip()]:
        vertical = version == "vertical"
        pieces = plan[version]
        only = {int(x) for x in args.only.split(",")} if args.only else None
        parts, joins, rows, acc, prev_title = [], [], [], 0.0, None
        if not args.check and titles is None:
            titles, shards = make_titles(plan, rec, work), make_shards(plan, rec)
        for n, pc in enumerate(pieces, 1):
            kind = pc.get("kind", "clip")
            title = pc.get("title") if vertical else None
            out = work / f"_{version[0]}{n:02d}.mkv"
            src, off = sources[pc.get("source", "open_src" if kind == "vload" else "rec")]
            if kind in ("clip", "vload", "slam"):
                a, b = sec(pc["from"]) - off, sec(pc["to"]) - off
                d = frames_of(b - a + (float(pc.get("hold", 0.0)) if kind == "clip" else 0.0)) / FPS
            elif kind == "drone":
                d = frames_of(1.05 + 1.75 + 0.5) / FPS
            elif kind == "read":
                d = frames_of(0.2 + pc.get("hold", 5.0) + 0.18) / FPS
            else:
                sys.exit(f"piece {n}: no kind '{kind}'")
            if pc.get("cut", True) and n > 1:
                joins.append(acc)
            rows.append((n, kind, acc, d, pc.get("beat", "")))
            new_title = vertical and title and title != prev_title
            prev_title = title
            acc += d
            skip = args.check or (only and n not in only) or (args.reuse and out.exists())
            if skip:
                if out.exists():
                    parts.append(out)
                continue
            tpng = titles[title][0] if (vertical and title) else None
            tlayer = titles[title][1] if (vertical and title) else None
            print(f"[{version} {n}/{len(pieces)}] {kind} {pc.get('beat', '')}", flush=True)
            if kind == "clip":
                fade = None
                if new_title:
                    fade = sec(pc["title_from"]) - sec(pc["from"]) if pc.get("title_from") else 0.0
                data = [(sec(x) - off, sec(y) - off) for x, y in pc.get("data", [])]
                subs = [(sec(x) - off, sec(y) - off) for x, y in pc.get("subs", [])]
                if vertical and pc.get("overlay"):
                    # a full-frame RGBA layer of the plan's own (e.g. painted-out HUD and V's stats), in place
                    # of a title; "overlay_from" fades it in at that recording time
                    tpng = Path(pc["overlay"])
                    fade = (sec(pc["overlay_from"]) - sec(pc["from"])) if pc.get("overlay_from") else None
                x = pc.get("x", 0.5)
                if isinstance(x, list):
                    x = [[sec(t) - off, v] for t, v in x]
                sfx = [(s["file"], float(s.get("at", 0.0)), float(s.get("gain", 0.0))) for s in pc.get("sfx", [])]
                clip_piece(src, a, b, vertical, x, data, subs, tpng, fade, out,
                           subs_box=pc.get("subs_box", plan.get("subs_box")), hold=float(pc.get("hold", 0.0)),
                           overlay_video=pc.get("overlay_video") if vertical else None, sfx=sfx)
            elif kind == "vload":
                vload_piece(Path(plan["sources"]["vload"]["path"]), src, a, b, tpng, out)
            elif kind == "slam":
                if not vertical:
                    sys.exit(f"piece {n}: a slam is made for the vertical version")
                hits = [sec(h) - off - a for h in pc.get("hits", [])]
                frames = slam_frames(src, a, d, pc.get("x", 0.5), hits, rng, pc.get("punch", 0.16),
                                     pc.get("shake", 30.0))
                if tlayer is not None:
                    frames = with_title(frames, tlayer, new_title)
                snd = pcm(src, a, d)
                fade_n = int(0.015 * SR)
                snd[:fade_n] *= np.linspace(0, 1, fade_n)[:, None]
                snd[-fade_n:] *= np.linspace(1, 0, fade_n)[:, None]
                encode_frames(frames, (VW, VH), snd, out)
            elif kind == "drone":
                at = sec(pc["at"])
                frames = drone_frames(still(rec, at), pc["fx"], pc.get("fy"), vertical, rng)
                if vertical:
                    frames = with_title(frames, tlayer, new_title)
                snd = drone_sound(rec, at, d, 1.05, 1.75)
                encode_frames(frames, (VW, VH) if vertical else (WW, WH), snd, out)
            elif kind == "read":
                at = sec(pc["at"])
                simg, place = shards[pc["shard"]]
                frames = with_title(read_frames(still(rec, at), pc.get("x", 0.5), simg, pc.get("place", place),
                                                pc.get("hold", 5.0)), tlayer, new_title)
                snd = pcm(rec, sec(pc.get("sound_from", pc["at"])), d)
                fade_n = int(0.015 * SR)
                snd[:fade_n] *= np.linspace(0, 1, fade_n)[:, None]
                snd[-fade_n:] *= np.linspace(1, 0, fade_n)[:, None]
                encode_frames(frames, (VW, VH), snd, out)
            parts.append(out)
        with open(work / f"{version} plan.csv", "w", encoding="utf-8", newline="") as fh:
            fh.write("piece,kind,in the cut,length,what it shows\n")
            for n, kind, t0, d, beat in rows:
                fh.write(f"{n},{kind},{hms(t0)},{d:.2f},\"{beat}\"\n")
        print(f"{version}: {len(pieces)} pieces, {hms(acc)}, {len(joins)} glitched joins")
        if args.check or only:
            continue
        out = Path(plan["vertical_out" if vertical else "wide_out"])
        print(f"finishing {out.name}...", flush=True)
        finish(parts, joins, vertical, work, out)
        (work / f"{version} joins.json").write_text(json.dumps({"joins": joins, "total": acc}, indent=1), encoding="utf-8")
        print(f"written: {out}")


if __name__ == "__main__":
    main()
