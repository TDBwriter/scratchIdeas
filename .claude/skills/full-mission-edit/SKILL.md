---
name: full-mission-edit
description: Make a full mission edit, the channel's long-take Video - a whole Cyberpunk 2077 mission or gig, widescreen, opening on the opening theme built from a game over in that mission, then played through as one clean run with the menus, reloads and game overs cut out, game overs hidden under the KIROSHI reboot over gameplay, menus blended seamlessly, and every shard, message and pop-up held exactly five seconds. Use when the user wants a mission or gig edited into a Video, a tight edit, a clean run, or a mission cut.
---

# Full Mission Edit

The channel's **Videos**: each mission or gig told as a cinematic playthrough that's easy to follow, in
playlists by fixer. Widescreen 3440x1440.

## The cut

1. **Open on the opening theme** (`opening-theme`), built from a **game over in this mission**:
   - `game-over-cut`: 8 s before FLATLINED, through the flatline screen, into the black loading screen,
     with the game audio. Pick an action-packed death from the mission's own attempts.
   - `widescreen-loading-stats`: on that loading screen, V in her gear era and her stats **at the end of
     the mission** typed out as a console log, a session log derived from the whole clip included, with
     the loading bar; the card lasts the loading bar's 14.6 s, then a VHS glitch into the gameplay. Where
     the mission has no game over, use another quiet one from the recordings and say so.
2. **Then the mission as one clean run**, from the reload to the end of the mission (running off).
3. **Cut every menu, reload and game over:** hub, inventory, map, journal, skills, crafting, pause, and
   the failed attempts and the reloads after them.
4. **Game overs are hidden under the KIROSHI optics reboot** (`game-over-merge`): joined at a landmark
   seen in both takes, hard fuzz before the cut, then soft fuzz and the console of crash lines and V's
   stats **over the gameplay of the take that succeeds, never on a black screen**; the stats match the
   opening theme's. V says "Uhh... Need to see Vik." as the stats start printing.
5. **Menus are cut and blended as seamlessly as possible**: a short crossfade (0.25 s) across each menu
   cut, picture and sound, the frames either side chosen to match. Never the KIROSHI reboot on a menu.
   Cut out on a settled moment (a body that has stopped moving), and back in on the first frame after
   the menu has fully gone (find its fade-out by frame difference). Where the two sides still don't
   match, put a VHS glitch on the cut instead (`vhs-transitions`, `--at` the cut's time in the edit).
6. **Every shard, computer email, text message and pop-up text box stays on screen exactly 5 seconds,
   scrolling included.** Retime its span linearly to 5 s (slowed or sped up), so the scroll runs at an
   even pace to the end; its sound is the first 5 s of that span's own audio. Pages within one shard
   are timed the same way.
7. **Even pacing:** manipulate frames (retime, trim) so scrolling and reading beats move evenly.
8. **Photo mode** (V's micro-drone in the LoChrome storyline): each photo V took becomes one shot, in
   the order taken; none of photo mode's menus show (`subcon-story` has the drone shot's look).

## Finding the pieces

You can't watch video; work from stills and measurements, and say so.
- **Game overs:** the FLATLINED onsets (`game-over-cut`'s scan) and the reload after each.
- **Menus:** `menu_cut.py --check-only` lists them (both outer strips black and not a loading screen).
- **Shards, messages, pop-ups:** stills two a second of the mission, OCR'd (Windows OCR); a text panel is
  a frame with 35+ words in the reading area. Group consecutive frames into one span per text.
- **Check every join on stills half a second apart before rendering.**
- **Check the stats card's sound** before rendering (`widescreen-loading-stats`' sound check): it must persist
  under the whole card, not drop out.

## Render

`tools/skate-short/mission_edit.py PLAN.json OUT.mp4`. The plan is a list of blocks; each block is a
list of pieces `{"src", "a", "b"}` (seconds in that source), with `"len": 5.0` on a text span to retime
it. Pieces in a block join directly; blocks join with the 0.25 s crossfade (`"xfade"` sets it). The
opening theme opens the first block, joined to the gameplay by a hard cut that `vhs_transitions.py --at` then glitches. Encode: HEVC on the NVIDIA card, constqp 18, hvc1, full-range colour,
bt709, AAC 256k, faststart.

## Naming

Drafts in a numbered folder in `_Versions and tests`, named by the project rule
(`<YYYY-MM-DD>at<HH>h<MM>m<SS>-<###>-<CamelTitle>`, the moment's local clock time). Every new render
takes the next serial in that folder; never overwrite an earlier version. The user names the
uploaded version `545R-<fixer>-<mission>` and moves it to the library's top level as canon; leave both to
the user.

## Report

The file and its length, the game over used for the opening, each KIROSHI join and each menu blend with
their times, every text span retimed to 5 s, and what was judged from stills.

## Not built yet

The pieces are separate tools, run by hand: the opening's stats card (`widescreen-loading-stats`), each
KIROSHI join (`kiroshi_console.py`), then `mission_edit.py` and `vhs_transitions.py`. `game_over_merge.py`
still fades to black: don't use its render here.
