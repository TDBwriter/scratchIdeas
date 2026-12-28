---
name: subcon-story
description: Make a LoChrome SubCon gig into a mission edit (the whole gig, wide) and a SubCon Short (the facts of the case, vertical), in the #LoChrome #SubCon #CheapTruth storyline, where V is a street journalist who pushes the Cheap Truth screamsheet and photo mode is her micro-drone. Use when the user wants an NCPD scanner job, reported crime or other SubCon gig cut as a mission edit, a SubCon Short, or "facts of the case", or names a LoChrome-SubCon file.
---

# SubCon Story

**Directed December 11, 2026** on Needle in a Haystack (`Cyberpunk 2077 - 2026-12-11 12-52-41 AM`, 0:20 to 1:09). The user's direction, in their words:

> The directorial direction is that V is working as a street journalist who pushes a screamsheet called Cheap Truth; the photomode is a micro-drone that snaps pictures for art and photojournalism and NCPD evidence. Each ganger needs be shown scanned, photographed (the camera slides into motion and snaps the pic and flies out, edit out the photomode menus), and taken down.

The first ones made this way are waiting on the user's review:
- the mission edit, `_Finals\Cyberpunk 2077 - 2026-12-11 12-52-41 AM Needle in a Haystack.mp4`;
- the Short, `_Finals\LoChrome-SubCon-001-NeedleInAHaystack.mp4`.

Their plan is `needle plan.json` in `_Versions and tests\Cyberpunk 2077 - 2026-12-11 12-52-41 AM needle in a haystack mission`. Copy it for the next gig.

SubCon is the user's worldbuilding for the NCPD scanner jobs: the NCPD subcontracts calls that are likely to turn violent, takes the credit when they close, and calls it street violence when they don't. The zine's rules are in `Cheap-Truth-screamsheet/`. In the zine V is never an actor; on screen V is the journalist doing the job.

## Two cuts of every gig

### 1. The mission edit (wide, the whole gig)

The `full-mission-edit` recipe, start to finish of the whole gig; photo-mode sessions become drone shots (below).

### 2. The SubCon Short (vertical, the facts of the case)

Named `LoChrome-SubCon-<NNN>-<GigName>.mp4` in `_Finals`: the next number in the series, and the gig's name in CamelCase. The user's naming, December 11, 2026; `LoChrome-SubCon-001-NeedleInAHaystack` was the first. It can run past three minutes. Sub-3-minute clips get cut from it later.

The beats, in this order:

1. **The game over** from the first attempt, then the loading screen with **V's stats** (the opening theme's vertical loading screen: `opening-theme`).
2. **V getting the gig:** the gig's name comes up at the top as the HUD posts it.
3. **Recon:**
   - sneaking in;
   - eavesdropping on the perps' whole conversation, using the sound and subtitles from whichever attempt tells it most completely;
   - identifying and tagging each perp: the scan, with the scanner's DATA panel inset under the ganger;
   - capturing evidence with the drone: each ganger photographed.
4. **The takedown in one shot:** from V climbing up to choke the first ganger to the moment V starts reloading after the last. Never cut inside it.
5. **V checks all the bodies.** No collecting menus. V looks at the body, the shard pops in to be read (five seconds on screen), and V looks away. A body with no shard just gets the look.
6. **The end:** V starts to leave, turns back, climbs up and jumps down all the containers, finds the stash (its shard read the same way), the mission completes, and V runs off.

Rules for the Short:

- **Every cut is a VHS glitch.** Where a frozen frame follows its own clip directly, there's no cut, so no glitch.
- **No HUD, with two exceptions.** The 9:16 crop leaves out the HUD at the frame's edges. On top of that, only two things are laid in:
  - the **subtitles at the bottom** (the subtitle line, `1020,1285,1400,90`, inset 1040 wide);
  - the **gig's name at the top**, cut from the HUD itself and keyed off its background.

  The name changes as the HUD's does. On Needle it went the tracker's **REPORTED CRIME** → the NEW JOB notice's **REPORTED CRIME: NEEDLE IN A HAYSTACK** (when the shard names the job) → the **JOB COMPLETE** notice. Shards and the scanner's DATA panel are part of the story, so they're inset as well. Things in the middle of the frame can't be taken out: the crosshair, the scanner's outlines, small prompts like "Pick Up Body". Pick moments where they're absent, or freeze a clean frame.
- **The look:** the MiniDV grade, grain and scanlines (the LoChrome look), with no camcorder overlay and no fisheye.

## The drone

Photo mode freezes the world, and the user hides its UI to take each photo. Those hidden-UI moments are the snaps. For each one, `subcon_cut.py` builds:

- **Slide in** (1.05 s): the camera eases in from a zoomed, tilted offset onto the subject. Motion blur, viewfinder brackets, and a focus box that closes on the ganger and turns green.
- **Snap:** a white flash and a shutter click. Wide shows the photo as V took it, in its KIROSHI K-TSR 400 film frame, for 1.75 s. Vertical shows it as a print, 1000 px wide on a white border, over the blurred and darkened scene.
- **Fly out** (0.5 s): a whip with motion blur. Sideways in the wide version, up in the vertical one.

The sound is the ambient from that moment, a drone whir, the shutter and a whoosh. Give each photo `fx` and `fy`: where the subject sits, 0 to 1, across the full frame and down the photo.

## Finding the beats

You can't watch video, so work from stills and measurements, and say so when you report.

- **The attempts:** the scanner OCR names the same gangers in both attempts. Their warrants re-roll on a reload, so tag the attempt the takedown comes from.
- **Photo mode:** the UI's red border runs along the top rows. When it's absent and the frame isn't black, the UI is hidden: that's a snap. The scan script is `tools/skate-short/pm_scan.py`. Its banner check never found a "PHOTO SAVED" banner.
- **Subtitles:** look for bright, unsaturated text in the band at y 1290 to 1370, a few times a second. On Needle, neither attempt had a subtitled line from the gangers, and their talk is faint. Say so rather than invent captions.
- **Shards:** the full-screen shard overlay. The boxes used on Needle are `1160,345,1100,H`. Freeze V's look at the body on a frame **before** the loot pop-up appears; on Needle that was about a quarter second after the body comes into view.
- **The 9:16 window:** check every piece on strips of the window itself (`tools/skate-short/winstrip.py`). FLATLINED sits left of center (window 0.166 on Needle).

## Steps

1. **Map the gig:** the attempts, the game overs, the photo-mode sessions and their snaps, the scans and the DATA panel's full spans, the shards, the notices, the menus.
2. **Make the opening:**
   - Cut a source clip: the death, the loading screen, the menu visit after it, plus the skills page from the nearest visit before it if that visit has none.
   - Run `opening_stats.py` on it with `--out` and `--video-out`, then `vertical_loading.py` with `--report`. That way the stats show V as she was at the game over.
3. **Write the plan** (`needle plan.json` is the model).
4. **Check and test:**
   - `python tools/skate-short/subcon_cut.py PLAN --check` gives the pieces and lengths.
   - `--only N,M` renders sample pieces for a look.
5. **Render** with `--versions vertical,wide`, plus `--reuse` to keep pieces already rendered.
6. **Check** stills from every piece and both finals.
7. **Report:** the files, the beats with their times, and what was judged from stills or couldn't be done.
