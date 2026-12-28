---
name: game-over-merge
description: Cut the game overs out of a Cyberpunk 2077 clip and merge the run with the take that succeeds, hiding each join under V's optics glitching and rebooting, with a KIROSHI console of crash and reboot lines and every stat of V's scrolling over the gameplay, and V saying "Uhh... Need to see Vik." as the stats print. Use when the user wants game overs, failed attempts or retries removed from a clip, a run made continuous, or a join between two takes hidden.
---

# Game Over Merge

Removes the game overs, and the failed attempts they end, from a clip and joins the run to the take that succeeds (decided December 2, 2026, on `Cyberpunk 2077 - 2026-11-24 7-09-30 PM`). The two takes never line up exactly, so a plain dissolve shows; the join is hidden instead under the template's merge, the `game_over_merge` section of `cyberpunk2077-opening-template.json`:

1. **The join point:** one landmark seen in both takes (on Esteban Ramirez, the camouflage tent), the
   frames either side matched on stills; the user names the place. The two takes cross-blend over
   0.4 s at the landmark.
2. **Hard fuzz before the cut:** the failed take glitches harder and harder over its last 0.75 s
   (tears, colour split, corrupt blocks) under a red warning, KIROSHI OPTICS // HUD CRASH - VISION HELD.
3. **Soft fuzz and the console after it:** the take that succeeds plays on, never black, while the
   fuzz fades over 1.8 s and a console types in, Hippocratic Oath style (Consolas, cyan, red warnings,
   green headers, scanlines), the newest line at the bottom, scrolling up:
   - the crash: the optics' kernel panics and the HUD stack goes down, but vision holds on raw
     passthrough;
   - the restage: services come back one by one (power rail, neural link, a drifting second-hand
     mount, threat tagging, scanner, zoom), then the user profile resyncs;
   - **every stat as parameter and value, as text, not menu imagery:** user profile (level, street
     cred, eddies, carry weight), attributes and points, the five skills, the fourteen stat rows;
   - a reminder to get Vik to look, then RECALIBRATING (a 0.6 s bar), REBOOT, and the overlay fades.
4. **V's line as the stats start printing:** "Uhh... Need to see Vik." from
   `_Templates\V - Uhh, need to see Vik (chosen, 2026-12-02).wav`, the game's sound dipped 9 dB
   under her.

The tool is `tools/skate-short/game_over_merge.py`; `tools/README.md` has the details. The clip is never changed: the result is `<clip> no game overs.mp4` in the library's `_Finals` (`545R-LoChrome` in the Videos folder; `tools/README.md`, "Where the files go"), and the work folder `<clip> merge` is in its `_Versions and tests`.

Its place: the `full-mission-edit` recipe uses it for every game over in a mission Video.

## The user's rules

- **No black screen in the merge:** "overlay the edit on game play with no black screen." The glitch
  and the console sit on the gameplay of the take that succeeds; nothing collapses to black.
- **The stats match the opening** (2026-12-17): every stat shown in this frame-discrepancy distractor is
  the same as what the opening theme (`opening-theme`, its `widescreen-loading-stats` screen) shows for
  the clip being edited: the same values, the same rules (end of the mission; anything still unknown
  takes the earliest value known in game after it; see `widescreen-loading-stats`), printed as
  console text. Carry weight is only what V carries.


## What you need

- **The clip:** a 3440x1440 recording with its menus still in (the stats come from them). Run this before `menu-cut`, or on the clip itself.
- **Windows,** for the text recognition (PowerShell and `win_ocr.ps1`, beside the tool).
- **V's line:** `V - Uhh, need to see Vik (chosen, 2026-12-02).wav` in the library's `_Templates`.

## Steps

1. **Find the merges.**

   ```
   python tools/skate-short/game_over_merge.py "<clip>" --suggest
   ```

   For each game over it gives `--merge FROM-TO`: TO just after the respawn (the end of the loading screen), FROM the moment in the take before that looks most like it. When the user names the place ("around the pipes", "before contact"), check stills there and adjust: FROM has to come before the contact that leads to the game over, and the takes to keep are the user's call (Takedown's 7:09 PM clip kept the first approach and the final run, and dropped the whole second attempt with one merge).

2. **Check the stats.**

   ```
   python tools/skate-short/game_over_merge.py "<clip>" --merge FROM-TO --check-only
   ```

   It writes `<clip> merge/merges.json` in `_Versions and tests` (what was read, from which menu frame, and the boot text) and a still of each boot screen. Tell the user what it read and what it left out.

3. **Render.** The same command without `--check-only`. Report the new length, where V's line falls, and the stills of each merge (glitch, boot, power-on). Say that the stats come from text recognition and V's line from waveforms and subtitles, not from listening.

## Limits

- Ultrawide 3440x1440 only; the glitch and boot text are made for that frame.
- The merge adds the boot screen's 2.5 seconds at each join; the glitch and power-on reuse the takes' own frames.
- **The join as described is `tools/skate-short/kiroshi_console.py`:** `kiroshi_console.py SRC A0 A1 B0 B1 STATS.json OUT.mp4` with `BLEND=0.4`: the failed take from A0 to the cut at A1, the take that succeeds from B0 (the landmark) to B1; STATS.json holds the values by stat name. `mission_edit.py` lays the result in as a piece. `game_over_merge.py` (above) is the older tool: it still collapses to black and reads stats from the nearest menu visit; don't use its render for a mission Video.
- Text recognition reads the game's menus well, but check `merges.json`: a stat it misreads would show wrong. Fix it in the template's text or leave the merge's read in place and say so.
