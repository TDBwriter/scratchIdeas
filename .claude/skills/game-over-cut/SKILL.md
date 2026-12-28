---
name: game-over-cut
description: The recipe for game over cuts, the first half of the opening theme (opening-theme; widescreen-loading-stats follows): find each FLATLINED game over in the Steam recordings and cut from 8 s before the message, through the flatline screen, to 0.2 s into the black loading screen, with the game audio. Use when the user asks for game overs, game over cuts or openings from the recordings.
---

# Game Over Cut

Approved December 16-17, 2026 ("this is the recipe for game over cuts"). The template, with its README,
is `_Templates\game over capture (approved 2026-12-16)` in the library (`545R-LoChrome` in the Videos
folder). Locate it by name before use; the user moves folders freely.

## The cut
- **Start: 8 s before FLATLINED first appears**, so the unmuffled fight sound comes before the game
  muffles it in the last seconds before V flatlines.
- **Through the whole flatline screen.**
- **End: 0.2 s into the black loading screen**: the first half-second of *fully* black frames
  (mean brightness < 1.2), never mid-fade.
- Picture and game audio, full frame 3440x1440. Encode: both streams start at 0
  (`setpts/asetpts=PTS-STARTPTS`), HEVC hvc1 qp 18, no B-frames, AAC 256k, `+faststart`.

## Steps
1. **Find the game overs** (keyframe scan, FLATLINED matched with `opening_stats.py`'s template):
   `python tools/skate-short/capture_game_overs.py OUTDIR [RECORDINGS_DIR]` writes `OUTDIR/gameovers.json`.
2. **Cut them**: `python tools/skate-short/cut_game_overs_to_loading.py OUTDIR/gameovers.json OUTDIR2`.
3. **Name them** by gameplay, not by when they were made (decided 2026-12-17):
   `<YYYY-MM-DD>at<HH>h<MM>m<SS>-<###>-<Title>.mp4`, e.g. `2026-11-13at22h50m17-005-GameOver.mp4`: the local clock time when FLATLINED appears (recording start + time into it, whole seconds; Steam folder names are UTC, local = UTC-5; an exported MP4's name is when it was saved, so its start = that minus its length), a serial number in gameplay order, and a CamelCase title with no spaces (approved 2026-12-17, the project-wide rule; clock time makes every moment fall in exactly one recording and sorts in gameplay order).
4. **Check the ends on stills**: half a second before the end is the FLATLINED screen, the last frame
   is black. A game over where the user opened the load menu may never go fully black within 90 s:
   report it.
5. **Report** the count, any that didn't reach black, and the long ones (the clip runs as long as the
   user stayed on the FLATLINED menu: usually 10-12 s, sometimes up to a minute).

The output folder in `_Versions and tests` gets the next `###-` number.

## Limits
You can't hear or watch: judge audio by measurement (level above 250 Hz over time) and picture by stills, and say so.
