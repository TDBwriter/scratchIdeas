---
name: game-over-merge
description: Cut the game overs out of a Cyberpunk 2077 clip and merge the run with the take that succeeds, hiding each join under V's optics glitching and rebooting, with a boot screen of V's stats read from the clip's own menus and V saying "Uhh... Need to see Vik." once play resumes. Use when the user wants game overs, failed attempts or retries removed from a clip, a run made continuous, or a join between two takes hidden.
---

# Game Over Merge

Removes the game overs, and the failed attempts they end, from a clip and joins the run to the take that succeeds (decided December 2, 2026, on `Cyberpunk 2077 - 2026-11-24 7-09-30 PM`). The two takes never line up exactly, so a plain dissolve shows; the join is hidden instead under the template's merge, the `game_over_merge` section of `cyberpunk2077-opening-template.json`:

1. the failed take glitches (tears, colour split, corrupt blocks, a red optics-fault warning) and collapses to black;
2. a boot screen floods in: the refurbished optics restarting, then V's stats as they are at that point, read from the clip's own menus;
3. the take that succeeds powers back on, and once the text has cleared and play has resumed, V says "Uhh... Need to see Vik."

The tool is `tools/skate-short/game_over_merge.py`; `tools/README.md` has the details. The clip is never changed: the result is `<clip> no game overs.mp4` beside it.

## The user's rules

- **Only stats the video shows.** "The template should just leave out any stat that can't be gleaned from the original video file." The boot text lists what Windows' text recognition reads off the clip's menus (Level, Street Cred, attribute and perk points, eddies, carry weight, the weapons in the inventory and their ammo, Skill Progression) and nothing else: no placeholders, no guesses.
- **Current stats.** Each merge reads the menu visit closest before it, so the numbers are V's at that moment (unspent points disappear once she spends them; ammo is what she had then). An element with no menu visit before the merge comes from the closest after, and the tool says so.
- **V's line after the text clears**, once play has resumed: her own voice, cut from `545R-004-LoChrome-HowToBlendInTheAfterlife.mp4` ("Uhh...") and `545R-000-LoChrome-Choices.mp4` ("Need to see Vik."), found beside the clip. The game's sound dips under her.

## What you need

- **The clip:** a 3440x1440 recording with its menus still in (the stats come from them). Run this before `menu-cut`, or on the clip itself.
- **Windows,** for the text recognition (PowerShell and `win_ocr.ps1`, beside the tool).
- **The two clips V's line comes from,** in the same folder. If either is missing, the merge renders without her line and says so.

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

   It writes `<clip> merge/merges.json` (what was read, from which menu frame, and the boot text) and a still of each boot screen. Tell the user what it read and what it left out.

3. **Render.** The same command without `--check-only`. Report the new length, where V's line falls, and the stills of each merge (glitch, boot, power-on). Say that the stats come from text recognition and V's line from waveforms and subtitles, not from listening.

## Limits

- Ultrawide 3440x1440 only; the glitch and boot text are made for that frame.
- The merge adds the boot screen's 2.5 seconds at each join; the glitch and power-on reuse the takes' own frames.
- Text recognition reads the game's menus well, but check `merges.json`: a stat it misreads would show wrong. Fix it in the template's text or leave the merge's read in place and say so.
