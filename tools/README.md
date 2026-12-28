# Tools

The working tools for the Cyberpunk 2077 narrative playthrough project. They were copied in from a temporary session folder on November 16, 2026 (2026:320), so that they aren't lost with it.

Nothing here is part of the zine or the crew's storyline. The two silos don't depend on it.

## `planning-log/`: the pre-Heist planning log's source

- `planner_data.py`: the 61 entries, with their type, requirements, beats, methods and crew. Their order is a checklist, not the order the game is being played in.
- `build_planner.py`: lays the entries out as the print-and-write PDF.
- `fonts/`: the three Rajdhani weights the layout uses, with their license (SIL Open Font License 1.1).

To rebuild `cyberpunk2077PreHeistPlanningLog.pdf` at the repo root:

```
pip install reportlab
python3 tools/planning-log/build_planner.py cyberpunk2077PreHeistPlanningLog.pdf
```

It prints the page count. The current data gives 141 pages. A rebuild from this copy was checked against the PDF in the repo: same page count, same text on the pages compared.

To change the log, edit `planner_data.py` and rebuild.

## `issue-checker/`: the scripted zine tests

`mdcheck.py` runs the checks marked **[auto]** for groups A and H in `Cheap-Truth-screamsheet/Cheap-Truth-screamsheet-TESTS.md`: the closing brackets (A7), raw HTML (H1), non-ASCII characters (H2), setext headings and trailing-space breaks (H3). It also counts fenced blocks, headings, rules and images.

```
pip install markdown-it-py
python3 tools/issue-checker/mdcheck.py Cheap-Truth-screamsheet/Cheap-Truth-screamsheet-ISSUE-00.md
```

It also writes an HTML preview of each file into the folder it is run from, so run it from a scratch folder, or delete the `.html` file afterward.

It doesn't cover the tests marked **[read]**, or the **[auto]** tests in the other groups.

## `mastheads/`: the masthead shortlist

`masthead-faces.txt` lists the FIGlet faces (from pyfiglet 1.0.2) that draw `CHEAP TRUTH` within 100 columns. Each line is a face name, then the width and height of the result in characters.

Test A2 says no two issues may use the same face. The faces already used are in the register in `Cheap-Truth-screamsheet/Cheap-Truth-screamsheet-ISSUES.md`.

```
pip install pyfiglet
python3 -c "import pyfiglet; print(pyfiglet.figlet_format('CHEAP TRUTH [0]', font='doom', width=200))"
```

## `cheap-truth-original/`: the original zine's text

Machine-read text of the original *Cheap Truth* (1983 to 1986), one file per scanned page. Every quotation from the original in the zine's rules comes from these files.

- The text is OCR, so it has errors. Check a quotation against the scans before printing it.
- The scans themselves are not in the repo.
- The original was published NOT COPYRIGHTED.

## `skate-short/`: skate-style Shorts from raw recordings

`skate_short.py` turns a raw Cyberpunk 2077 recording into a vertical Short in the style of `cyberpunk2077ShortsTreatment.md`, ready to cut in DaVinci Resolve. It never changes the recording; it writes new files into a folder next to it.

**What it makes**

Every clip gets the same kit, with the same names, so it works the same way in Resolve whatever the clip. `<mission>` is the mission's name in lower case with dashes.

- **`<mission>_guide.mp4`, the frame of reference for finishing in Resolve:** the whole recording frame, uncropped, in the Short's order and timing: V's stats, the action less the cuts, V's stats again. The 9:16 window is drawn in red wherever the crop plan puts it, through every cut, pan, tilt and punch-in; on V's stats frames the slices are drawn in yellow. Top left is the phase, in its marker's color. Under it is the crop move in progress and where it lands, and under that each jump cut, with how much was cut and why. Bottom left is the timeline timecode (starting at 01:00:00:00, as the markers do) and the recording time. It keeps the recording's sound, for syncing.
- **`<mission>_cuts.csv`, the cut list:** the Short's pieces in order, each with its timeline in and out and its recording in and out, then every stretch that was cut and why (a menu, or `--cut`).
- **`<mission>_stats-open.jpg` and `_stats-close.jpg`:** a still from V's stats frames with the slices outlined and numbered, beside the 9:16 frame they make.
- **`<mission>_crop-plan.csv`:** the same plan as numbers, one row per keyframe. Each row has its timeline timecode, recording time, the move, the position (across, down and zoom), the window in the recording's pixels, and the Zoom and Position to set in Resolve's Inspector.
- **`<mission>_markers.edl` and `.csv`:** the phase markers, for Resolve's Edit page (Timelines > Import > Timeline Markers from EDL).
- **`<mission>_skate.mp4`, a preview of the Short:** cut and cropped to the plan, opening and closing on V's stats, with the MiniDV grade, tape grain and scanlines, a VHS glitch on each jump cut and each change of phase, the camcorder overlay (`PLAY`, `SP` and the publish date as YYYY:DDD) for a moment at each phase, the fisheye on the phases you name, and the title card over the loading screen. `--no-preview` skips it.
- **`<mission>_titlecard.png`:** the mission's name, the minimap location and V's profile, from images you supply. A missing image leaves a labelled empty box.
- **Contact sheets:** stills every 5 seconds, each labelled with its time in the recording and outlined in red where the 9:16 crop falls, for picking the phases and the crop. A still in a cut is labelled CUT and has no outline. Each still is the frame at its label (before November 21, 2026 each came from half a step later, 2.5 seconds at the default spacing).
- **`minidv.cube`:** the grade as a LUT, so it can also be applied in Resolve.

**What it finds on its own, and what it doesn't**

- It finds the near-black loading screen and puts the title card there. The cold open is the start of the range you give it.
- It finds the menus and cuts them, so the Short is the action and nothing else: the inventory, the map, the journal, breach protocol, the pause menu. On an ultrawide recording the game draws every menu at 16:9 with black bars down both sides, while gameplay fills the frame and its HUD reaches the edges; on your recordings the bars measure 2 out of 255 in a menu and 55 or more in gameplay. `--keep-menus` keeps them in. In-world screens, like a terminal V reads, fill the frame and aren't menus; cut those, and any other dead space, with `--cut FROM-TO` in recording time. Or give the pieces to keep instead: `--picks picks.csv` takes the story cut's CSV (`from,to,beat`, recording time, an empty `to` running to the end), starts the Short at the first piece, ends it at the last, and cuts everything between them (added December 8, 2026, for the gang-encounter Shorts). The sound fades over 15 milliseconds at each jump cut, so the cuts don't click. `--inset FROM-TO=X,Y,W,H@PLACE@WIDTH` lays a panel of the full frame into the Short, scaled, over that stretch: X,Y,W,H in the recording's pixels, PLACE where its middle sits from top (0) to bottom (1), WIDTH its width in the Short (default 1040). It's for what the 9:16 window cuts off: a shard, which has to be whole and readable for at least five seconds a page, and the scanner's DATA panel under a tagged ganger (both decided December 10, 2026). While a shard is inset, move the window to the frame's edge (`--crop <t>=0`), or the same panel shows behind the inset, larger and cut off. `--number N` with `--series` replaces that number's file, for a redo.
- It doesn't choose V's stats. `--stats FROM-TO` names frames of a menu with V in it (the inventory screen, say), anywhere in the recording; they open and close the Short, sliced to fit its frame. `--stats-open` and `--stats-close` take different frames for each end. Since November 21 the opening template (`opening_stats.py`, below) puts V's stats on the loading screen instead, so a Short takes them with `--stats-close` only; how the template sits in the 9:16 frame is still to be decided. The default slices take Level and Street Cred from the inventory screen's top left, then V head to toe; `--stats-slices` sets others, top to bottom, each as x,y,w,h from 0 to 1 across the game's 16:9 menu. Every jump cut, including the ones into and out of V's stats, gets a VHS glitch.
- It can't tell where the run, the skit breaks, the flashbacks, the coup de grace and the close begin. Those come from `--phase`. With Claude Code, the `skate-short` skill reads the contact sheets and proposes the times for you to check.
- It doesn't choose the crop. The window sits in the middle, full height, until `--crop` and `--punch` move it, in recording time:
  - `--crop TIME=X,Y` cuts there at TIME. `--crop FROM-TO=X,Y` pans or tilts there between FROM and TO, easing in and out like a camera. X is `left`, `center`, `right`, or 0 (against the left edge) to 1 (against the right); Y is `top`, `center`, `bottom`, or 0 to 1. Leave either blank to keep it where it is (`--crop 1:05=,top` only tilts).
  - `--punch TIME=ZOOM` cuts to a window ZOOM times tighter (2 is half the height, up to 4). `--punch TIME=out` comes back out.
  - Each holds until the next, and crop moves can't overlap. On wide footage a full-height window can only move sideways, so a tilt needs a punch-in first.

  With Claude Code, the skill proposes the crop from the stills and runs the sheets again, so the red outlines show its suggestions before anything is rendered.

**Setting it up on Windows**

```
winget install Python.Python.3.12
winget install Gyan.FFmpeg
python -m pip install Pillow
```

Open a new terminal after installing so `python`, `ffmpeg` and `ffprobe` are found.

**Running it**

Find the loading screen and make contact sheets first:

```
python tools/skate-short/skate_short.py "D:\Recordings\gig.mp4" --mission "Woman of La Mancha" --detect-only
```

To see where a crop falls, run it again with `--crop`. The new sheets draw each red outline where you put it:

```
python tools/skate-short/skate_short.py "D:\Recordings\gig.mp4" --mission "Woman of La Mancha" --start 12:40 --end 15:30 --detect-only --crop 13:05=0.3 --crop 14:50-14:53=right --punch 14:55=2 --crop 14:56-14:57=,bottom --punch 15:20=out --crop 15:20=center
```

That cuts to 0.3 at 13:05, pans to the right edge between 14:50 and 14:53, punches in to 2x at 14:55, tilts down to the bottom over the next second, and at 15:20 comes back out to the middle. Add `--sheet-every 1` to see a move's outline a second at a time.

Then make the kit, with the phase and crop times in recording time:

```
python tools/skate-short/skate_short.py "D:\Recordings\gig.mp4" --mission "Woman of La Mancha" --start 12:40 --end 15:30 --phase run=13:05 --phase skit=13:40 --phase skit=14:10 --phase coup=14:55 --phase close=15:20 --crop 13:05=0.3 --crop 14:50-14:53=right --punch 14:55=2 --crop 14:56-14:57=,bottom --punch 15:20=out --crop 15:20=center --stats 15:41-15:43.5 --cut 13:20-13:31 --minimap minimap.png --profile profile.png --fisheye coup-de-grace
```

That also opens and closes on V's stats from 15:41 to 15:43.5 and cuts 13:20 to 13:31; the menus in the range are cut without being named.

`--help` lists every option. With Claude Code, give it the video's location and the mission's name and it follows `.claude/skills/skate-short/SKILL.md`.

**Finishing in Resolve**

The guide, the crop plan and the markers share one clock: the timeline starts at 01:00:00:00 on the first frame of the range (`--start`). Resolve can't open a Steam `session.mpd`, so export the recording from Steam as an MP4 for the edit.

1. Make a 1080x1920 timeline. Lay the recording's pieces on it in the cut list's order, each from its recording in to its recording out, so each lands at its timeline in. Then import the markers.
2. Open the guide in the Source viewer, or on a second timeline, and play it alongside. It shows where the window goes, which phase you're in, what move comes next, and where each jump cut falls.
3. Reframe each piece with the Inspector's Zoom and Position, keyframed at the crop plan's rows. Each piece is its own clip, so each starts with a "piece starts" row. A pan or tilt has a row where it starts and a row where it ends: keyframe both and set them to ease in and out. A cut or a punch-in happens on one frame: keyframe it there, or cut the clip with the blade. V's stats pieces are sliced, not cropped: build them from the stats stills' outlines.
4. Finish with the look: the LUT, grain, glitches, the camcorder overlay and the title card. The preview shows how the tool would do it.

The crop plan's Resolve numbers assume a 1080x1920 timeline and Resolve's default for clips of a different size (Image Scaling: "Scale entire image to fit"). Position is in timeline pixels from the middle, with +Y up. They haven't been checked in Resolve yet; the guide and the window's pixel columns are the reference if they're off.

**Things to know**

- **Steam recordings:** export the clip from Steam as an MP4 (Recordings and Screenshots, then Share > Export Video File), or point the tool at the clip's folder. Reading the folder directly needs an ffmpeg build that reads DASH manifests (`session.mpd`); the full build `winget` installs (Gyan.FFmpeg) does.
- **Where Steam keeps them:** background recordings are in `C:\Program Files (x86)\Steam\userdata\<your id>\gamerecordings\video\`, one folder per session, named `bg_1091500_<date>_<time>` in UTC (1091500 is Cyberpunk 2077). Each session also leaves a recording of a few seconds at 1280x768 just before the main one; skip it.
- **Frame rate:** read through `session.mpd`, ffprobe gets a Steam recording's frame rate wrong (about 26 fps, or a nominal 120 or 240, for footage that is really 60). The tool measures it from the frames' timestamps instead and snaps it to the nearest standard rate.
- **Recordings that start at launch:** the game's boot screens (the REDengine logo, the legal text, the seizure warning) count as six near-black stretches in the first 25 seconds. Give `--start` past them, or pick the right stretch with `--loading`.
- **Ultrawide footage:** on a 3440x1440 recording the 9:16 window is 810 pixels wide, scaled up to 1080x1920, so the crop leaves out more than three-quarters of the frame. In the middle it leaves out the HUD at the screen's edges (the minimap, the objective list); pushed hard to one side, it takes in that side's HUD. A 2x punch-in is a 405x720 window scaled up to 1080x1920, so it's soft.
- **Menus on 16:9 footage:** a 16:9 recording has no side bars, so no menus are found. Cut them with `--cut`.
- **Two passes:** the tool first cuts the pieces out of the recording (decoding it once, for both the preview and the guide) into working files, then joins them and adds the look. The working files are deleted at the end. A 70-second range with one menu cut and V's stats at both ends took under two minutes.
- **Speed:** `--detect-only` reads the whole range. On this PC it took about 3 minutes for a 10.5-minute 3440x1440 recording. Give `--start` and `--end` to scan less. A 45-second range from the same recording took about a minute from start to finish, render included.
- **File size:** grain doesn't compress, so the rendered Short is large: about 180 MB for those 45 seconds at the default quality (`--crf 18`). A higher `--crf`, such as 22, makes it smaller.
- **Levels:** Steam records full-range video, and the render keeps it full range and says so in the file. If it looks crushed or washed out in Resolve, set the clip's data levels to Full (Clip Attributes).
- **Loading screen not found:** loosen `--black-share` (default 0.92) or `--black-pixel` (default 0.10). If it picks the wrong dark stretch, `--loading 2` takes the second.
- **Markers:** import them before cutting. Timeline markers don't move with trimmed clips. The EDL's form follows what Resolve exports for timeline markers; it hasn't yet been tested in free Resolve, and the CSV lists the same times if it fails.
- **Tested** on a made-up recording in a Linux container, then on November 19, 2026 (2026:323) on Windows 11 with ffmpeg 9.0.2, Python 3.14 and Pillow 13, on a real Steam background recording read through its `session.mpd`: detection, contact sheets, and a 45-second render with the title card, glitches, camcorder overlay and fisheye, and three more with the crop cutting, panning, punching in and tilting, where the preview matched the red outlines and the guide; then a 70-second range with its menus cut (15 seconds of journal and map) and V's stats from the inventory screen at both ends, which came out at 60 seconds with the guide's recording times matching the cut list. The markers, the cut list and the crop plan's numbers haven't been tried in Resolve yet.

### The clip pipeline

Every clip goes through these steps, in this order (decided November 21, 2026):

1. **The opening template gates the clip and populates its loading screens** (`opening_stats.py`, the `opening-theme` skill). A clip missing a key element is rejected, and nothing after this runs on it. An accepted clip gets a full copy, `<clip> with stats.mp4`, with V's stats on every loading screen.
2. **You trim the populated copy for content,** in DaVinci Resolve or however you like, and export it.
3. **The menu cut** takes every menu and inventory screen out of your trimmed version (`menu_cut.py`, the `menu-cut` skill).
4. **The transitions** put a VHS glitch on the cuts you pick (`vhs_transitions.py`, the `vhs-transitions` skill).

Cutting the individual clips out of a longer recording comes later. The vertical Shorts (`skate_short.py`, the `skate-short` skill) also come after step 1.

**Game overs out** (decided December 2, 2026): `game_over_merge.py` (the `game-over-merge` skill) cuts a clip's game overs and failed attempts out and hides each join under V's optics rebooting, with her stats at that point and her line "Uhh... Need to see Vik."

**The story cut** (decided November 21, 2026) does the trim and the transitions to your direction, on the menu cut's version: `story_cut.py` (the `story-cut` skill) joins the pieces picked for your beats, with a VHS glitch on every join, into a wide version with the widescreen loading screen and a version ready for the vertical crop, with the vertical loading screen (`vertical_loading.py`). `skate_short.py` makes the vertical Short from the second.

### Where the files go: the library

The clips stay where Steam saves them, in your Videos folder. Everything the tools make goes into the library beside them, `545R-LoChrome` (decided December 3, 2026):

- **`545R-LoChrome\`**, the top level: the canon, the versions you've uploaded. You move them here yourself; a better edit or playthrough replaces one later.
- **`_Finals\`**: finished renders, ready to upload. The tools write their finished render here: `game_over_merge.py`'s `<clip> no game overs.mp4`, `story_cut.py`'s `<name> wide.mp4` and `vhs_transitions.py`'s `<clip> transitions.mp4`. The vertical Short made from a story cut is moved here from its kit.
- **`_Templates\`**: what every video is made from: `cyberpunk2077-opening-template.json`, the approved widescreen and vertical loading screens, the approved gang-encounter Short's picks and options, V's chosen line and the MiniDV LUT.
- **`_Versions and tests\`**: everything else the tools make: the opening checks and populated copies, the menu cuts, the story cuts' folders, the vertical loading screens, the merge folders, the skate kits, and drafts and discards.

`library.py` finds the library from the clip each tool is given: a folder above the clip that holds `_Templates` (the clip is in the library), else one beside the clip that does (the clip is in Videos). A tool given a clip from Videos, `_Finals` or the top level writes into `_Versions and tests`; given one already in `_Versions and tests`, it writes beside it, so a clip's versions stay together. Each tool's `--out` still overrides. With no library, everything goes beside the clip, as before.

**The template in use is the copy in `_Templates`.** The tools read it first, then a copy beside the video, then this repo's. Change the template by editing the `_Templates` copy, and copy it back here to keep the change.

**Two kinds of video** (decided December 3, 2026), for YouTube's Videos and Shorts:

- **Videos:** the long-take missions, like `545R-Regina-HippocraticOath`. Each tells the mission's story as a cinematic playthrough that's easy to follow. They go into playlists by fixer. `game_over_merge.py` is made for these.
- **Shorts,** of three kinds: random gang encounters, street life scenes, and other items of interest. `story_cut.py` and `skate_short.py` make them.

**Names, in sequence** (decided December 8, 2026): a finished Short is named `545R-<series>-<NNN>.mp4`. That's the library's prefix (the part of its name before the first dash), the series, and a three-digit number counting up within the series. The first three were:

- `545R-Gangers-001`: gang encounters;
- `545R-StreetVignette-001`: the woman in the fog;
- `545R-StreetVignette-002`: the grisly discovery, so a scene with no action counts as a street vignette.

The series for other items of interest isn't named yet. A Video is named for its fixer and mission instead, like `545R-Regina-HippocraticOath`. `skate_short.py --series <series>` moves the finished Short into `_Finals` as the next in its series, counting what's in `_Finals` and at the top level. `python tools/skate-short/library.py next "<clip>" <series>` prints that name for any other tool's output.

**The gang-encounter Short** (approved December 8, 2026, on `Cyberpunk 2077 - 2026-12-04 10-44-52 PM`; the `gang-encounter` skill): V comes upon a gang, scouts and tags them, fights them and leaves, cut to under three minutes with every bit of looting out, cropped to 9:16 with the skate look, all from `skate_short.py` with `--picks`. Encounters have no game over, so they skip the opening gate. The approved picks and options are in the library's `_Templates`.

### `skate-short/opening_stats.py`: the opening template

Every opening video opens with a game over, which leads to a loading screen with V's stats laid over its black (decided November 21, 2026; the approved edit is `545R-Takedown-000`, 0:11 to 0:20). `opening_stats.py` checks a clip for the template's key elements and builds that overlay from the clip's own menus. A clip missing a key element is rejected: it gets a report and a contact sheet of what was found, and nothing else, and the script exits with status 2. An accepted clip has **every** loading screen populated, not just the opening's, in a full copy of the clip (decided November 21, 2026).

**The key elements** (the only ones that block, decided November 21, 2026)

- **FLATLINE frames:** the game over screen;
- **LOADING BLANK:** the black loading screen straight after it;
- **SPINNING MODEL:** V turning in the inventory preview, or on the inventory's equipment screen (V in the middle, gear slots on the right; added December 11, 2026). On the equipment screen V only counts while actually turning: V's box has to change between frames a quarter second apart, since V also stands there still;
- **INVENTORY GRID:** the inventory screen's equipped items, taken where the cursor is parked off the items so no pop-up covers them;
- **SKILL PROGRESSION:** the skills page's list;
- **LEVEL, STREET CRED, ENCUMBRANCE and GOLD:** read from the top bar of the hub, the inventory or the skills page, whichever has all four.

**Minor details** never block; the report notes them. With no hub screen, the affinity card and the LEVEL UP badge are left out. The LEVEL UP badge (unspent attribute and perk points) shows only while there are points to spend. A game over more than 60 seconds into the clip (`--within`) is noted, as are a turn shorter than 3 seconds and an inventory with no frame clear of pop-ups (the most typical frame is used; check it).

They're found by matching parts of the game's UI that look the same in every clip: the FLATLINED title, the SKILL PROGRESSION label, the inventory's FILTERS and COMPONENTS labels, the hub's CYBERWARE button, the ROTATE prompt under V's preview and the menu cursor, all cut from `545R-Takedown-000`, and the equipment screen's LOWER BODY label, cut from `Cyberpunk 2077 - 2026-12-11 12-52-41 AM`.

**V's turn** (December 11, 2026): the longest turn long enough (`v_min_seconds`) in the main menu visit; if that visit has none, the one long enough nearest it, with a note that it comes from another visit. Before this, a turn in the main visit of any length, even a blip, shut out every other visit. On `Cyberpunk 2077 - 2026-12-11 12-52-41 AM` the full-screen preview is open for under a second, and V turns on the equipment screen at 34:17 and 34:40. A turn from the equipment screen is cut from V's box there (`layout.v_equipment` in the template), which leaves out the weapon slots, the tabs and the gear column, and padded with black to the preview's box, so it lands where the preview's would. V is at the same scale on both screens. The report records which screen it came from (`turn_source`), and `vertical_loading.py` cuts V from the same box.

**The template is one file,** `cyberpunk2077-opening-template.json`. It holds the key elements and minor details, every coordinate and timing in the layout, the detection settings, those UI references (as embedded PNGs) and the four crops that set the template. The copy in use is in the library's `_Templates` (see "Where the files go" above): the tool reads that one, then a copy beside the video, then the one beside the script (this repo's, the versioned record), and `--template` names another. The report says which it used. Change the template by editing that file; copy it back here to keep the change. The keyframes (one every 3 seconds in Steam's footage) locate the loading screen and the menu stretches; the menu stretches are then read four frames a second, and the edges of the game over, the loading screen and V's turn are found to the frame.

**What it makes,** in `<clip> opening` in the library's `_Versions and tests`, or in `--out`:

- `report.txt` and `report.json`: accepted or rejected, what's missing, where each key frame is, every game over that leads into a loading blank, and every loading screen populated;
- `key frames.jpg`: a still of each key frame it used, or NOT FOUND;
- once accepted: **`<clip> with stats.mp4`, beside that folder** (or `--video-out`): the whole clip with V's stats on every loading screen, blended with Lighten so the black drops out and each loading screen's counter shows through. The clip itself is never changed. Also `loading screens.jpg`, a still from each populated loading screen; `layout guide.png`, with every element boxed and the open slots marked; and `layer_static.png`, everything but V.

**Every loading screen** is found from the keyframes and then read frame by frame for where it starts and ends, game over or not. Each gets the same layout, cut from the same menu visit, for `--length` seconds or until it ends. Loading screens shorter than `--min-loading` (default 1.5 seconds) are left as they are and listed in the report. The copy is encoded in HEVC on an NVIDIA card where one works (it's tried on a few frames first), else in x264, keeping full-range color; the sound is copied untouched. Before November 21's change the tool made a ProRes layer for Resolve and a preview of the opening alone; those are gone.

**The layout** is the approved edit's, made for 3440x1440 footage: V's preview panel, ROTATE prompt and all, at the game's own scale on the left; Skill Progression from the top line (y 300) to the bottom line (y 1310); in the right column, the inventory bar on the bottom line with room above it for two more rows, and the affinity card and a two-column grid of stats above that, with three slots open for what the game adds later. The panels' backgrounds are keyed out by brightness. The stats cover `--length` seconds (default 8.98, as in the approved edit) from the moment the loading screen turns black, never past its end. V's turn is slowed to fill that, by up to 1.25x, and then its last frame is held, on each loading screen.

```
python -m pip install numpy scipy Pillow
python tools/skate-short/opening_stats.py "D:\Recordings\takedown.mp4" --check-only
python tools/skate-short/opening_stats.py "D:\Recordings\takedown.mp4"
```

**Tested** on November 21, 2026 (2026:325) on Windows 11 with ffmpeg 9.0.2, Python 3.14, scipy 1.17 and Pillow 13. On `545R-Takedown-000` it found the game over (0:09.3 to 0:10.9), the loading screen (0:10.96 to 0:23.87), V's turn (9:51.74 to 10:00.25), Skill Progression, a clear inventory frame (10:03.6) and the hub, and its build matched the hand-made edit; it took a minute and a half for the 15-minute clip, render included. Run on all 16 exported clips with the nine-element standard, only that one passed. The nearest misses had the game over and loading blank but no spinning model or Skill Progression (`545R-MarinePlaysVeryHardAndGetTriggered`, `545R-NCPD-Assassination-Ernesto`, `545R-Takedown-001.01`). The rest had no game over, or no menus at all. Checked against contact sheets of the whole clip, none of those rejections was a miss. The Steam session `545R-Takedown-000` was cut from (`bg_1091500_20261116_033455`, read through its folder) also passed, in about 3 minutes for its hour. Every element came from the menu visit that holds the most key elements, the same one the clip used. When an element has to come from another visit, the report says so.

The full copy (every loading screen) was added afterwards and tested only on a made-up 3440x1440 clip in a Linux container, with a stand-in stats layer: it found both loading screens to the frame (5.0 to 9.0 and 15.0 to 18.5 seconds), put the stats on both, left the gameplay around them untouched, and kept the clip's length. It took 91 seconds for 20 seconds of footage there, with x264. Not yet run on real footage.

### `skate-short/menu_cut.py`: cut the menus out of a clip

Cuts every menu and inventory screen out of a clip and writes the result into the library's `_Versions and tests` as `<clip> no menus.mp4`; the clip itself is never changed (decided November 21, 2026: "removing all the menus and inventory screens. not the loading screen"). With Claude Code it runs as the `menu-cut` skill, separate from `skate-short`.

- **Cut:** every stretch where both outer 240-pixel strips stay black (brightest pixel 12 or under, read at 344x144) and the frame isn't a loading screen: the hub, inventory and backpack, map, journal, skills and perks, crafting, cyberware, breach protocol and the pause menu. Stretches under 0.4 seconds are flickers, not menus; a tenth of a second goes either side of each cut.
- **Kept:** loading screens (mean brightness under 3, counter and all; the skills and game over screens are dark too, at 8 to 15, so ffmpeg's `blackdetect` won't separate them), and every game over: FLATLINED is looked for four times a second, and its whole stretch is kept, with the loading screen after it, until gameplay comes back. That also keeps a loading screen carrying the opening's stats overlay, which isn't black.
- **Its place in the pipeline:** after the opening template has accepted the clip and populated its loading screens, and after your own trim; the transitions come after it. The overlay is cut from the menus this removes, so the opening template always runs first.
- **Populated loading screens:** one that follows a game over is kept with it. One that doesn't is kept as long as its stats light the outer strips (V's preview starts 50 pixels from the left edge and the inventory column reaches 3347), but that hasn't been checked on real footage. Look at `cuts.jpg`: if a loading screen with stats is marked CUT, run it again with `--keep FROM-TO` around it. `--keep` protects any stretch.

```
python tools/skate-short/menu_cut.py "D:\Recordings\takedown.mp4" --check-only
python tools/skate-short/menu_cut.py "D:\Recordings\takedown.mp4"
```

`--check-only` writes the folder `<clip> menu cut` (`report.txt`, `cuts.csv`, and `cuts.jpg` with a still of each cut and each kept game over) and stops. The render joins the remaining pieces with ffmpeg's concat filter, in HEVC on an NVIDIA card (`hevc_nvenc`, tried on a few frames first, since ffmpeg lists it with no card too; else x264), keeping full-range color, with the sound re-encoded to AAC.

**Tested** on November 21, 2026 on `545R-Takedown-000` (with its opening overlay): it cut the 5 minutes 34 seconds of menus (8:57.8 to 14:32.1) and kept the game over and loading screen, taking the clip from 14:53 to 9:19 (written 9:19.08 against 9:19.06 expected; sound and picture within 43 milliseconds). Reading took 2 minutes and the render 3.

### `skate-short/vhs_transitions.py`: VHS glitches on the cuts you pick

The last step of the pipeline (decided November 21, 2026). It puts the treatment's VHS glitch on each cut you designate: the colors split, tape static washes over the picture, and a bright tracking line rolls down the frame, from 0.12 seconds before the cut to 0.18 after (`--before`, `--after`). The sound isn't touched. The result is written into the library's `_Finals` as `<clip> transitions.mp4`, with a CSV of where each transition went in `_Versions and tests`; the clip itself is never changed.

Pick the cuts any of three ways, and mix them:

- **`--at TIME`:** a time in the clip, as seconds, MM:SS or HH:MM:SS. Repeat it.
- **`--markers FILE.edl`:** markers you put on the cuts in DaVinci Resolve, exported with Timelines > Export > Timeline Markers to EDL, from a timeline holding the clip from its start. `--timeline-start` if the timeline doesn't start at 01:00:00:00.
- **`--cut N`:** a cut the menu cut made, by its number in that cut's report (`<clip> menu cut/report.json`, found with the clip's other versions). Repeat it, or give a list: `--cut 2,5,7`. A menu cut at the very start or end has no join, and is skipped with a note.

Two picks closer together than the glitch is long are merged. `--check-only` lists where the transitions go and stops.

```
python tools/skate-short/vhs_transitions.py "D:\Recordings\takedown no menus.mp4" --cut 2,3 --at 4:12 --check-only
python tools/skate-short/vhs_transitions.py "D:\Recordings\takedown no menus.mp4" --cut 2,3 --at 4:12 --markers trims.edl
```

**Tested** on a made-up 12-second clip in a Linux container: menu cuts, a time and a Resolve marker all landed where expected, the glitch showed on each cut and nowhere else, and the length and sound were unchanged. Then, on November 21, 2026, on real footage: the 15 and 18 joins of `545R-Takedown-000`'s story cuts, by `--at`, with every frame kept. Not yet run on a marker file exported from Resolve itself.

### `skate-short/vertical_loading.py`: the vertical loading screen

On the vertical (9:16) version of a clip, the loading screen after the game over gets its own layout, the whole loading screen long (decided November 21, 2026, on `545R-Takedown-000` story v3):

- **The whole time:** V turns once, lower left: one full turn, found inside the inventory preview's turn (the two poses a turn apart that match best, where V is moving), slowed to fill the loading screen exactly, with motion interpolation. The loading bar runs live, top right.
- **First half:** Level and Street Cred along the top, the affinity card under them, LEVEL UP (attribute and perk points) just above Skill Progression, which sits beside V over the ROTATE prompt. They come in one by one, Skill Progression line by line, and leave the same way in reverse by the midpoint.
- **Second half:** the eddies and carry weight, then every item tile one by one. The inventory grid is cut into its tiles on the game's slot pitch: the wide ones (the weapons) at the top, the rest in a column beside V.

Every piece is cut from the clip's own menus, at the frames `opening_stats.py` found (its `report.json`, which records them under `frames`). The layout, sizes and timings are the template's `vertical` section, in `cyberpunk2077-opening-template.json`. The result is an 810x1440 clip at 60 fps, lossless (FFV1, RGB): the size of the skate crop's 9:16 window on a 3440x1440 frame, at the window position the template gives (0.5, x 1315). `story_cut.py` lays it into that window. It also writes a still from each half and a `.json` of what it placed.

```
python tools/skate-short/opening_stats.py "D:\Recordings\takedown.mp4" --check-only
python tools/skate-short/vertical_loading.py "D:\Recordings\takedown.mp4"
```

`--loading FROM-TO` sets the loading screen when the report has none (a clip whose loading screen already carries the widescreen stats won't show a loading blank); `--bar-from` takes the loading bar from another clip with the loading screen at the same time.

**Tested** on November 21, 2026 on `545R-Takedown-000`: built from the untouched original's menus, it matched the approved v3 loading screen to within a quarter of a level in the first half, with the same tile layout in the second, and V turning through the last frame. About a minute for the 12.9-second loading screen.

### `skate-short/story_cut.py`: a story cut to your beats, wide and vertical

Cuts a clip down to a story the way you direct it, with the VHS glitch on every join, in two versions (decided November 21, 2026). It runs on the menu cut's `<clip> no menus.mp4`. The pieces come from a CSV, one per row, in the clip's time (seconds, MM:SS or HH:MM:SS; an empty `to` runs to the end):

```
from,to,beat
0,30,"Game over, the loading screen, sneaking in"
0:43,0:46.6,"Tag 1: the Racketeer by the dumpster"
```

Each piece's ends move to the nearest frame, and the sound fades over 15 milliseconds at each join, so nothing pops. The story has to stay under three minutes (`--max`).

- **Wide:** the pieces as they are, the widescreen loading screen and all, as `<name> wide.mp4` in the library's `_Finals`.
- **For the vertical crop:** the same, with the vertical loading screen (`vertical_loading.py`) over black for the whole loading screen, in the 9:16 window, as `<name> cut/<name> for vertical.mp4`. It looks wrong wide; `skate_short.py` makes the vertical Short from it with `--keep-menus --no-loading` and the crop at the window position (0.5) through the loading screen. The first piece has to run from the start of the clip through the loading screen.

The folder `<name> cut`, with the clip's other versions, gets `plan.csv` (each piece's place in the story and in the clip, and what happens), `joins.json`, `transitions.csv` and each version without its glitches. `--versions wide` or `vertical` makes one; `--check-only` plans and stops.

```
python tools/skate-short/story_cut.py "D:\Recordings\takedown no menus.mp4" --picks picks.csv --name "takedown story" --check-only
python tools/skate-short/story_cut.py "D:\Recordings\takedown no menus.mp4" --picks picks.csv --name "takedown story" --vertical-loading "D:\Recordings\takedown vertical loading.mkv"
```

With Claude Code it runs as the `story-cut` skill, which also holds the user's recipe for a takedown story (every enemy tagged, each stalk cut in two, distractions with their payoff, hiding until the alert is over, the quest loot, backing away from civilians, running from the scene) and how to find those beats in stills.

**Tested** on November 21, 2026 on `545R-Takedown-000` with the picks for its story v2 and v3 (19 pieces, 2:27.9): the wide version came out identical to v2, frame for frame, and the version for the vertical crop matched v3's but for V's starting pose on the loading screen; all 18 joins landed at the same times. About three and a half minutes for both versions.

### `skate-short/subcon_cut.py`: a SubCon gig's mission edit and Short from one plan

The LoChrome SubCon storyline (directed December 11, 2026; the `subcon-story` skill): V is a street journalist pushing Cheap Truth, and photo mode is her micro-drone. One JSON plan gives two cuts of a gig:

- **The mission edit:** wide, the whole gig, opening on the first attempt's game over with V's stats on the loading screen. It goes to `_Finals`.
- **The SubCon Short:** vertical, the facts of the case, as `LoChrome-SubCon-<NNN>-<GigName>.mp4` in `_Finals`.

Each is a list of pieces:

- **`clip`:** a stretch of the recording or another source. In the vertical version it's cropped to a 9:16 window and can carry the scanner's DATA panel and the subtitles as insets.
- **`vload`:** the vertical loading screen from `vertical_loading.py`.
- **`drone`:** a photo-mode still flown in, snapped (a flash and a shutter) and flown out. Wide shows the photo in its film frame; vertical shows it as a print.
- **`read`:** V's look at a body, frozen, while a shard pops in for five seconds.
- **`slam`** (vertical only): a kill for a skate-video slams section. On each of its `hits` the frame punches in, shakes and flashes white for a frame or two, then settles. Chain them with `"cut": false` for hard cuts.

A piece can come from another recording, named under `sources` (`"source": "junk"`). In the vertical version, a clip's `x` can be keyframes, `[["2:38:31.0", 0.578], ...]`, so the window follows a subject while the camera pans; linear between keys. A plan's `subs_box` (`[x, y, w, h]` on the 3440x1440 frame) sets the strip the subtitles are cut from. It's laid full width over the window's cut-off copy of the line, so a tight box makes the text larger.

Every vertical piece can carry the gig's name at the top. It's cut from the HUD (the quest tracker, NEW JOB, JOB COMPLETE) and keyed off its background.

The pieces render one by one into the plan's work folder. Then they're joined with a VHS glitch on every cut, except where a piece says `"cut": false`. The vertical version also gets the MiniDV grade, grain and scanlines, and is encoded with x264. The wide version is HEVC at constant quality.

```
python tools/skate-short/subcon_cut.py "<plan>.json" --check
python tools/skate-short/subcon_cut.py "<plan>.json" --only 12,20
python tools/skate-short/subcon_cut.py "<plan>.json" --versions vertical,wide --reuse
```

**Tested** on December 11, 2026 on Needle in a Haystack (`Cyberpunk 2077 - 2026-12-11 12-52-41 AM`): a 33-piece Short (5:14) and a 14-piece mission edit (12:15). The plan is `needle plan.json` in that gig's folder in `_Versions and tests`. Also used for the vest-to-body-armor Short, v2 (47 s): spins in the vest and the armor, a 27-second slams section of eleven Maelstrom kills from two recordings, and the vendor's lines. Its plan is `vest slams plan.json` in `...vest to body armor vertical\v2 slams`.

### `skate-short/game_over_merge.py`: game overs out, the join hidden under V's optics rebooting

Cuts the game overs, and the failed attempts they end, out of a clip and joins the run to the take that succeeds (decided December 2, 2026). The two takes never line up exactly (the camera is at a slightly different height and place each time), so a dissolve shows a double image; the join is hidden instead, as the template's `game_over_merge` section sets out:

- **The glitch:** the last 0.6 seconds of the failed take tear, split their colours, corrupt in blocks and flash a red `KIROSHI OPTICS // SIGNAL FAULT`, then collapse to a line and go black, like an old monitor switching off. Its sound breaks up into static.
- **The boot screen:** 2.5 seconds of the refurbished optics restarting (prior owners, warranty void, a drifting retinal mount), then V's stats as they are at that point, then a recalibration bar and REBOOT; the text clears before the picture comes back. Chirps land with the lines.
- **The power-on:** the first 0.7 seconds of the take that succeeds switch on from a bright line, the glitch fading out.
- **V's line:** once play has resumed, V says "Uhh... Need to see Vik.", her own voice cut from `545R-004-LoChrome-HowToBlendInTheAfterlife.mp4` (38.85 to 39.32 s) and `545R-000-LoChrome-Choices.mp4` (37.25 to 38.28 s), looked for beside the clip, then in the Videos folder that holds the library. The game's sound dips 9 dB under her.

**V's stats** are read from the clip's own menus with Windows' text recognition (`win_ocr.ps1`, Windows.Media.Ocr): Level, Street Cred, carry weight and eddies from the top bar; attribute and perk points from the hub's LEVEL UP badge (its dark digits on coloured squares are read from the darkest colour channel, enlarged); the weapons and their ammo from the inventory's labels; Skill Progression from the skills page. Each crop is read at two sizes and the richer reading wins. They come from the menu visit closest before the merge, its most typical frame; an element with no visit before comes from the closest after, with a note. **A stat that can't be read is left out** (the user's rule: "leave out any stat that can't be gleaned from the original video file").

```
python tools/skate-short/game_over_merge.py "D:\Recordings\gig.mp4" --suggest
python tools/skate-short/game_over_merge.py "D:\Recordings\gig.mp4" --merge 376.6-665.5 --check-only
python tools/skate-short/game_over_merge.py "D:\Recordings\gig.mp4" --merge 376.6-665.5
```

`--merge FROM-TO` leaves the failed take at FROM and picks up the take that succeeds at TO (clip times; repeat it for each join). `--suggest` finds each game over, puts TO just after its respawn and FROM at the moment in the take before that looks most like that spot. `--check-only` reads the stats and writes a still of each boot screen. The folder `<clip> merge`, in the library's `_Versions and tests`, gets `merges.json` (each merge's stats, the menu frames they came from, the raw readings and the boot text), the stills, and the merge pieces. The result, `<clip> no game overs.mp4` in the library's `_Finals`, is HEVC at constant quality.

**Tested** on December 2, 2026 on `Cyberpunk 2077 - 2026-11-24 7-09-30 PM` (25:36, two game overs): one merge from the first approach at 6:16.6 to the final run at 11:05.5 dropped both game overs and the second attempt. It read Level 6, Street Cred 12, 80,893 eddies, 15/210 carry weight and an assault rifle with 139 rounds and an axe from the menus at 0:18 to 0:25; it left out attribute and perk points, which V had spent by then (the badge is on the hub at 0:02 and gone at 0:25).

**Encoding** (all the skate-short tools, from December 2, 2026): HEVC on an NVIDIA card is constant quality (`-rc constqp`), with no bitrate cap. With a cap, NVENC divides it by the frame rate it's told; a joined, variable-frame-rate stream with a microsecond time base told it a million frames a second, and earlier renders came out at 0.8 to 6 Mbps against the recordings' 22.

### `skate-short/blind_test.py`: does the pattern pick what you would?

A blind test of how moments, key frames and framing get picked. You mark the moments you'd put in a Short, and the key frames of two or three of them, from a marking copy of a recording; Claude picks separately and seals its picks with a SHA-256 of each file, so it can be checked afterwards that nothing changed. The scoring is fixed in the script before anyone marks anything:

- **Moments:** recall (how many of yours Claude found) and precision (how many of Claude's you also marked). Two moments match if they overlap or come within a second of it.
- **Where to look:** for each of your moments, whether a still every 5, 2 or 1 seconds lands inside it, against whether a loudness or motion peak does, with what each way costs in stills.
- **Key frames:** how many frames off Claude's are, beat by beat (wind-up, hit, reaction, settle).
- **Framing:** you rate Claude's window on each matched moment as holds, partly or misses, from a sheet the comparison makes.

```
python tools/skate-short/blind_test.py prepare "<recording>" --start 0:36 --end 10:30 --out blind-tests/01
python tools/skate-short/blind_test.py signals blind-tests/01
python tools/skate-short/blind_test.py stills blind-tests/01 --signals --name candidates
python tools/skate-short/blind_test.py closeup blind-tests/01 --at 1:19 --span 6 --rate 6 --name m1
python tools/skate-short/blind_test.py seal blind-tests/01
python tools/skate-short/blind_test.py compare blind-tests/01
```

`prepare` writes the marking copy (the range at 1920 wide with the recording time burnt in), two blank sheets and `HOW-TO-MARK.txt`. The test folders hold large videos, so `blind-tests/` is kept out of git on this machine (`.git/info/exclude`); only the script is in the repo.

Test 01 (November 19, 2026) used the Nov 17 session from 0:36 to 10:30. It ended unmarked on November 20, when that clip was broken down group by group for editing by hand instead; Claude's sealed picks stay in its folder.
