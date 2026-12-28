---
name: widescreen-loading-stats
description: The opening theme's loading screen, the second half of the opening theme (after game-over-cut) - V in the clothes of her gear era on the black loading screen, with her stats typed out as a console log (profile, attributes, skills, loadout and a session log derived from the whole clip), and the game's loading bar top right; the card lasts exactly as long as the loading bar, then a VHS glitch into the gameplay. Widescreen, and the same card in the vertical Short's 9:16 window. Use when the user wants the stats loading screen, an era screen, or the loading screen of an opening.
---

# Opening Loading Screen (console log)

Part of the **opening theme** (`opening-theme`): it follows the `game-over-cut` and sits on that cut's
black loading screen. The style is a console log, not cut-out menu icons (decided 2026-12-18).

## The card
- **V** on the left (wide) or along the bottom (vertical), in the clothes of her gear era: her turn from
  an inventory visit, or a still model where the clip has none (`Eras with no turn`). Cut from the menu
  with the backdrop keyed out: crush blacks under 22, key the menu's dark red gradient, keep only V's
  own shape (the largest connected outline), and clear any menu bracket at the box's edge. Check her
  edges on a still: no red specks around her head or shoulders, and her own red clothing untouched.
- **The console log** beside her: a header, then her stats in sections, typed line by line and
  scrolling up, cyan on black (consolas), section titles green, unknown values printed as the key
  with dim dots and no value. Sections:
  - **USER PROFILE:** handle, level, street cred, health, eddies, carry weight (what she carries),
    carrying capacity.
  - **ATTRIBUTES:** body, reflexes, technical ability, intelligence, cool.
  - **SKILLS / SKILL XP:** the five skills' levels where a menu shows them; otherwise the XP each
    gained in the clip, from the pop-ups.
  - **LOADOUT:** the weapons and cyberware she carries, with tiers (inventory, loot pop-ups).
  - **SESSION LOG:** derived from the **whole** clip, not one menu: session length, the city clock
    from first to last, eddies earned, the gig and its location, status and payout, anything she
    watched or scanned of note, shards read, items looted.
  - **SHARDS:** each shard and message read, by title.
  - Footer: PROFILE SYNC COMPLETE.
  Typing runs from 0.6 s to 82% of the card; the full log then holds. Scanlines on the text, a line
  jittering now and then, as the KIROSHI console has.
- **The loading bar** top right, the real bar filling and the eye spinning
  (`2026-11-13at22h50m20-001-LoadingBar.mkv` in the template folder, blended Lighten): at x 2440,
  y 20 on the wide card; at the vertical template's place (x 250, y 24 in the 810x1440 window).
- **Length:** exactly the loading bar's fill, **14.6 s**. Then a **VHS glitch** into the gameplay.
- Tool: `tools/skate-short/console_card.py wide|vertical STATS.json V.png BAR.mkv OUT.mkv`, the stats
  in a JSON of sections (see the tool). Wide is 3440x1440; vertical is 810x1440, laid into the skate
  crop's window at x 1315 on the 3440x1440 frame.
- **Reading the whole clip:** every frame a second through Windows OCR (`win_ocr.ps1`); collect the
  menus' top bar (level, street cred, carry weight, eddies), the HUD (health, clock), XP and loot
  pop-ups, quest objectives and JOB COMPLETE, shard titles, scanner readouts, and the Steam overlay's
  session length. OCR frame N is second N-1 of the clip.
- **Sound:** the game over's sound runs on, the loading screen's own sound under the card; where the
  card outlasts the loading screen, carry that sound on with a 1 s crossfade into a repeat of it, so
  it never drops out.
- **Sound check (every card):** the sound must carry on under the whole card, never cut out. Measure the
  card's audio RMS every half second against the last 2 s of the game over before it: no stretch may
  fall more than 10 dB below it or under -40 dB. Some loading screens are near silent in the game
  (Rite of Passage's sits at -47 dB against the Esteban card's steady -30 dB). The reference is
  `LoChrome-SubCon-001-AssassinationOfEstabanRamirez` (library top level): the flatline and loading carry
  one unbroken, purposeful bed through to the restart of gameplay. If a card fails, warn and replace its
  sound from the flatline on with that bed, saved in the template folder as
  `flatline and loading sound bed (Esteban).wav` (7.2 s), crossfaded in over 1 s starting 1.8 s after
  the clip's FLATLINED.

## Eras with no turn
Use any model of V in that era's outfit from a menu visit, held still for the whole card (a frame
looped as the source). The Jan 6, 2026 V (white hair and beard, denim overalls, red-sleeved jacket)
never turns in her menus: still model from her equipment screen.

## Gear eras
| # | Era | Turn source |
|---|---|---|
| 1 | Starting kit, Copperhead rifle | none found (V only stands) |
| 2 | Starting kit, DA8 Umbra | none found |
| 3 | Maxiwear pants, pink/teal sneakers | none found (only shop previews) |
| 3b | Wolf School T-shirt, V's own dark pants, white shoes, rifle in hand (before the red pants and vest; Esteban Ramirez's era) | no turn: still model, session bg_1091500_20261114_161635 at 2121.5 s (Nov 14 11:51) |
| 4 | Muddy NCPD vest, low tennis shoes | Nov 14 13:27:21 (5 s turn, quarter 1.25 s) |
| 5 | Green high-tops | Nov 22 22:46:47 |
| 6 | Gold aviators | Dec 11 00:05:32 |
| 7 | Police Ballistic Vest | Dec 11 00:49:15 |

## Stats
- **Which moment:** the values at the **end** of the clip or mission, increases earned in it
  included.
- **Where from:** the clip's own menus and HUD first (the last menu visit, the level-up and skill
  pop-ups), then `stat timeline.json` in the template folder: every level, street cred and skill
  pop-up in the Steam recordings, by local clock time. The file name's clock time
  (`<YYYY-MM-DD>at<HH>h<MM>m<SS>-...`) places the clip; check it by matching the clip's own pop-ups
  to the timeline, since a saved MP4's time can be a day off. To rebuild the timeline from new
  recordings: `tl_run.py` (scans every Steam session and saved MP4 a frame a second and OCRs the
  pop-up, HUD and full frames), then `tl_parse.py`, both in `tools/skate-short`.
- **The era** is the outfit V wears in the clip itself (its menus, its reflections, its cutscenes),
  not the date: the user may replay a save. Match it to the era table; if it isn't there, add it.
- **Still unknown:** use the **earliest value known in game after that moment** (the next menu,
  skill screen, stats panel or scanner readout that shows it, in any recording, even after the
  mission). Search the recordings' OCR for it before giving up; blank only what no recording shows.
## Open
Eras 1-3 have no turn; V never holds the rifle while turning.
