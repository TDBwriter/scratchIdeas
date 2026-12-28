# Handoff: Cyberpunk 2077 video editing
Written 2026-12-28. Read this first, then the recipes in `.claude/skills` and `tools/README.md`.

## Where things are
- **Recipes:** `.claude/skills` (start with `opening-theme`, `widescreen-loading-stats`, `full-mission-edit`, `skate-short`).
- **Tools:** `tools/skate-short`.
- **Video library:** `Videos\545R-LoChrome` in the user's home folder, on the PC only, not in git. Its top level is the canon: never move, rename or overwrite those files. `_Finals`, `_Templates` and `_Versions and tests` sit under it. Files get moved around freely, so search for a video before relying on a path.
- **Scratch files are gone:** the old scratchpad was cleared, including the Jan 6 stats JSON, V's cutout, the card renders and the Esteban console test renders.
- **Private things live elsewhere.** This repository is public. Claude's memory notes are in the private DESKTOP repository, in `claude-account-move/memory`. `Shade/` and `Friday-Night-Firefight/` are on the PC and in DESKTOP's branch `backup/scratchIdeas-uncommitted`; the user hasn't said to publish them here.

## The Shorts
- **Finished in `_Finals`:** `545R-Gangers-001` to `008`. The next number comes from `python tools/skate-short/library.py next "<clip>" Gangers`.
- **How to make one:** the `gang-encounter` recipe. A worked example, with its picks and options, is in `_Templates\gang encounter Short (approved, 2026-12-04 10-44-52 PM)`.
- **Two rules easy to miss:** every shard page is laid in whole for at least 5 seconds, and a tagged ganger's DATA panel goes under the model. Both use `--inset`. While a shard is up, move the crop to the frame's edge (`--crop <time>=0`), or the original panel shows behind it.
- **Not decided:** the "items of interest" series has no name.

## In progress: redesigning the opening stats screen
The user doesn't like the current console card (`console_card.py`: V on black with the log beside her). They want to **edit the layout together on a still** before anything is rendered.

- They were shown the approved layouts in `_Templates`, then asked for a widescreen stats screen with console text, which they remembered from the Esteban Ramirez video.
- Best match: the **KIROSHI crash console**, `kiroshi_console.py`. It runs over live gameplay: red crash warning and glitch, boot log, then profile, attributes, skills and vitals as dotted lines, "reminder: get Vik to take a look", a RECALIBRATING bar, REBOOT. The user has not confirmed it's the one they meant.
- The opening of the canon Esteban video uses the icon layout, not console text.
- Proposed, **not answered**: rebuild the opening card in that style, with the death and loading screen behind the text, the boot log and then the clip's stats, the RECALIBRATING bar matched to the loading bar's 14.6 s, then a VHS glitch into gameplay.

**Next step:** ask whether that console is the one and whether to build on it, then make one still at 3440x1440 and send it. Once the layout is agreed, do the vertical one, update `console_card.py` and `widescreen-loading-stats`, and re-render the two edits below.

## The two edits waiting on that screen
Source: `Videos\Cyberpunk 2077 (C) 2020 by CD Projekt RED 2026-01-06 15-33-00.mp4` (2560x1072, 1049 s).

| Edit | File in `_Versions and tests` | Length |
|---|---|---|
| Cyberpsycho Sighting: Seaside Cafe, widescreen | `003-Cyberpsycho Seaside Cafe edits\They.mp4` (rendered as `2026-01-06at15h39m00-001-CyberpsychoSeasideCafeFullMissionEdit.mp4`; the only MP4 there now is `They.mp4`, not opened to confirm) | 8:18 |
| NCPD PSA "Safe and Sound", vertical Short | `002-SafeAndSound skate\2026-01-06at15h36m30-002-SafeAndSoundShort.mp4` | 2:54 |

What the user asked for in them:
- Console log style, not icons. Stats read from the whole file.
- The loading screen lasts as long as the loading bar, then a VHS transition into gameplay.
- Skate filter over the whole Short, opening included; no fisheye on the opening.
- Ease into the PSA framing, no hard jump.
- The Short loops: second half of the VHS transition at the start, first half at the end (`loop_glitch.py`).

Checked on stills and loudness only, never watched or heard. To look at: static around 0:04 in the Short, whether the loop reads on replay (its first frame looks almost clean), and the menu blends.

The mission has no game over of its own. Both openings use a quiet one from another save: recording `bg_1091500_20261123_032645`, FLATLINED at 164.01 s, cut from 156.01 s.

### Rebuilding from the source clip
- **V:** no turn in this clip, so she's a still from its equipment screen near the end.
- **PSA Short:** 3:30 to 6:00. The zoom eases from 1x to 1.3x over 3.5 s.
- **Mission:** 360 s to 1028.9 s. Menus cut at 828.9-899.1, 972.9-1010.8 and 1016.6-1020.1.
- **Text pages held 5 s each:** Linh 613.83-618.3; Saigon Sisters 681.33-688, 688-695, 695-719.5; Dao 763-765.5, 765.5-768, 768-778, 778-790.9; Regina 903-922, 922-928, 928-969.6.
- **Stats:**
  - Level 36, street cred 50, health 418, eddies 747,502, carry weight 27/363.
  - XP: Solo +1,081, Engineer +916, level +92.
  - Loadout: DB-4 Igla T4, Overture T5, Tamayura T2, an SMG, an axe, Adrenaline Converter T4.
  - Session 28 min, city clock 7:34 to 8:45 PM, eddies earned 15,882 including the 7,950 payout.
  - PSA "Safe and Sound" watched, 4 shards read, about 12 items looted, scan "Killed while posing by the sea".
  - Attributes never appear in the clip.

## Waiting on the user
- **`_Templates` cleanup:** they want the new designs saved there, organized like the old ones. Proposed: delete the icon-era loading screen folders, add folders for the console card and the KIROSHI transition, and file the loose files. Not approved; delete nothing without a yes. Settle the stats screen first, since those old layouts are being looked at again.
- **The Short's final name:** offered as the next `545R-StreetVignette-NNN` in `_Finals`.
- **Rite of Passage:** leave it; the user will re-record it.

## Working rules
- Drive A: is off limits unless the user names it.
- Don't delete Steam background recordings without an explicit yes.
- Never overwrite a render; each one gets the next serial.
- Recipes warn about missing pieces and carry on; they don't reject a clip.
- When a rule changes, delete the old one everywhere.
- Claude can't watch or hear video: say what was judged from stills.
