---
name: gang-encounter
description: Make a gang-encounter Short from a Cyberpunk 2077 clip. V comes upon a gang, scouts and tags them, fights them, and leaves the scene. It's cut to under three minutes with the looting taken out, then cropped to 9:16 with the skate look. Use when the user has a random gang encounter (Maelstrom, Tyger Claws, Scavs, Valentinos and the like) to turn into a Short, or asks for a gang-encounter, street-fight or random-encounter Short.
---

# Gang Encounter

**Approved December 8, 2026** ("Yes, lock it in") on the first gang encounter, `Cyberpunk 2077 - 2026-12-04 10-44-52 PM`: V scouts a Maelstrom camp in a junkyard, blows two tanks with quickhacks and wins a gunfight over a wall. The approved Short is `545R-Gangers-001.mp4` in the library's `_Finals` (later the canon, once the user uploads it). Its picks and options are in `_Templates\gang encounter Short (approved, 2026-12-04 10-44-52 PM)`. Follow this recipe for every gang encounter unless the user says otherwise.

Gang encounters are one of the three kinds of Shorts, decided December 3, 2026. The other two are street life scenes and other items of interest. The tool is `tools/skate-short/skate_short.py`, and `tools/README.md` has the details. The clip itself is never changed.

## The recipe

The user's direction for a gang encounter, December 8, 2026:

> These need a vertical crop, skate look, cut out item collection, and trim to highlight the action staying under three minutes. Should show player discovery of the encounter and leaving the scene afterwards.

| Phase | What it shows |
|---|---|
| `cold-open` | **The discovery:** V coming upon the gang, from the approach to the first clear look at them. The Short opens here. |
| `run` | **The scout:** a few beats of the scanner tagging them, then the gang glowing red through the scene once the scan ends. |
| `skit` | **Each setup and its payoff:** a quickhack and what it does (the explosive tank and the blast), a grenade, and the start of the fight. |
| (none) | **The fight:** V firing and the kills. Keep the hits and the close calls; drop the reloads and the waits behind cover. |
| `coup` | **The last kill.** |
| `close` | **Leaving the scene,** to the end of the clip. Keep whatever happens on the way out. On the first one, V trips over a body coming out of a shipping container, and the user asked for that in the exit. |

Rules that apply to every piece:

- **No item collection anywhere:** cut every body search, crate and pickup, and the item pop-ups they bring, the ones on the way out included.
- **Under three minutes.** The first came to 2:01.
- **Every shard whole and readable** (decided December 10, 2026): "all shard data needs to be readable by viewers and should stay on screen for five seconds (they can pause to read)." A shard panel is wider than the 9:16 window, so lay it into the Short with `--inset`, scaled to the frame's width (1040 pixels), over the shard's own stretch. Show every page of it, each for at least five seconds; where the recording scrolls past a page faster, the page has to be held. Messages with a little text in a big panel: inset just the heading and the text, so it shows larger. While a shard is inset, cut the 9:16 window to the frame's edge (`--crop <t>=0`), where there's only the blurred background: in the middle it shows the same panel larger and cut off, behind the inset. Keep the shards that tell the story (on the scav den: the warning about the sunk wheels, and the message found in the van).
- **The scanner's data under the ganger** (decided December 10, 2026): when V tags a ganger, the DATA panel on the right (name, affiliation, NCPD record, what they're wanted for) falls outside the 9:16 window. Inset it under the tagged ganger for as long as it's up: `--inset FROM-TO=2282,365,570,775@0.74@560` on 3440x1440 footage. Only enemy panels; an object's panel is shorter and would show gameplay below it.

**No opening gate** (approved with the template). A gang encounter has no game over or loading screen, and usually no menus, so `opening-theme` would only warn about everything. Don't run it on an encounter.

## Finding the beats

You can't watch video, so work from stills and measurements, and say so when you report. Gather these first:

- **Stills** two a second, laid out on labelled sheets with each tile's loudest moment (ffmpeg's `ebur128`, momentary). Gunfire, grenades and explosions stand out as -15 LUFS and up; the quiet stretches are -25 and below.
- **The scanner** turns the frame green, not red, with the gang outlined in red and a DATA panel on the right. Don't start or end a piece in the middle of a scan unless the scan is the beat.
- **Looting:** item pop-ups (a dark box with an item's name), crates opened up close, and V standing over bodies once the shooting stops.
- **Before rendering,** check each piece's ends on stills half a second apart.

## Steps

1. **Map the clip** and make a table of the beats, with their times in the clip.

2. **Write the picks** as a CSV, one piece per row, in the clip's time: `from,to,beat`. An empty `to` runs to the end of the clip.

3. **Place the crop.** The 9:16 window keeps about a quarter of an ultrawide frame. Put it on stills of each piece:
   - **Centre (0.5)** is the default: in first person the crosshair and the gun are in the middle.
   - **Move it** where the gang stands away from the middle.
   - **Punch in** (1.4x) only on a close kill.
   - **Insets** for every enemy DATA panel and every shard page (the rules above); find when each is up on stills half a second apart.

4. **Check the plan** without rendering:

   ```
   python tools/skate-short/skate_short.py "<clip>" --mission "<name>" --picks picks.csv --no-loading --keep-menus --phase run=<t> --phase skit=<t> ... --phase coup=<t> --phase close=<t> --crop <t>=<x> ... --punch <t>=1.4 --punch <t>=out --series Gangers --out "<library>\_Versions and tests\<clip> gang encounter skate" --detect-only
   ```

   The first pick is the cold open. Read the report: the pieces, the total, the phases, the crop plan.

5. **Render:** the same command without `--detect-only`.
   - Every jump cut and phase change gets a VHS glitch.
   - Each phase opens with the camcorder overlay.
   - The look is the MiniDV grade, tape grain and scanlines.
   - The fisheye goes only on phases the user names.

   `--series Gangers` moves the finished Short into the library's `_Finals` as the next gang encounter: `545R-Gangers-002.mp4`, then `003` and so on (the user's naming, December 8, 2026).

6. **Report:**
   - the file;
   - the beats as a table in the Short's time;
   - the crop moves;
   - what was cut;
   - what was judged from stills: which stretch is looting, where the fight ends.

## Limits

- **No title card.** It goes over a loading screen, and an encounter has none. Where it goes on these is open.
- **No closing stats.** V's stats close a mission Short, but an encounter clip usually has no menu with V in it.
- **Subtitles get cut.** The 9:16 window cuts off on-screen subtitles, which run wide across the frame. On the first one, a Maelstrom line during the search (0:41 in the Short) is half out of frame.
- **The approved one's picks and options** are in `_Templates\gang encounter Short (approved, 2026-12-04 10-44-52 PM)` (`picks.csv`, `command options.txt`). Its full kit, with the guide for Resolve, is in `_Versions and tests\Cyberpunk 2077 - 2026-12-04 10-44-52 PM gang encounter skate`.
