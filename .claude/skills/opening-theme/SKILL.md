---
name: opening-theme
description: The opening theme of every Cyberpunk 2077 show video, and the first step for every clip - a game over (game-over-cut) followed by the loading screen with V twirling in her gear era and her stats (widescreen-loading-stats; a vertical version for Shorts). Gate the clip (a game over, then a loading screen, plus the menu elements the stats are cut from) and warn about any key element that is missing; then populate every loading screen with V's stats in a full copy of the clip. Use when the user gives a clip to check, to gate, or to put the stats on its loading screens, and before menu-cut, vhs-transitions, story-cut or skate-short run on any clip.
---

# Opening Theme

Every opening video opens with a game over, which leads to a loading screen with V's stats laid over its
black. This file holds everything the opening needs.

## The two halves

1. **The game over** (`game-over-cut`): from 8 s before FLATLINED first appears, through the flatline
   screen, to 0.2 s into the fully black loading screen, with the game's audio.
2. **The loading screen** (`widescreen-loading-stats`): on the black, V in the clothes of her gear era
   (her turn, or a still model where she has none) and her stats typed out as a **console log**, with
   the game's own loading bar top right. The card lasts exactly as long as the loading bar (14.6 s),
   then a **VHS glitch** into the gameplay. Vertical Shorts use the same card in the 9:16 window.

## The gate: key elements

A clip missing one is **not rejected: warn and go on.** Name what's missing, show the contact sheet of
what was found, and build the opening from the other sources: the game over from the mission's own
attempts, V from the era's turn or still model, the stats from the clip's menus and the stat timeline.

- **FLATLINE frames:** the game over screen.
- **LOADING BLANK:** the black loading screen straight after it.
- **SPINNING MODEL:** V turning, in the inventory's full-screen preview or on its equipment screen (V in
  the middle, gear slots right). On the equipment screen V only counts while actually turning: V's box
  must change by more than 3.5 between frames a quarter second apart (standing still measures 0.6-1.7,
  turning 4-12).
- **INVENTORY GRID:** the equipped items, from a frame where the menu cursor is parked off them so no
  pop-up covers them.
- **SKILL PROGRESSION:** the skills page's list.
- **LEVEL, STREET CRED, ENCUMBRANCE, GOLD:** from the top bar of the hub, inventory or skills page,
  whichever shows all four.

**Minor details never block;** the report notes them: no hub screen (affinity card and LEVEL UP badge
left out; the badge only shows while there are points to spend), a game over more than 60 s into the
clip (`--within`), a turn shorter than 3 s, no inventory frame clear of pop-ups (the most typical frame is
used: check it), elements taken from another menu visit.

**How they're found:** by matching UI that looks the same in every clip, all stored as PNGs in
`cyberpunk2077-opening-template.json`: the FLATLINED title, the SKILL PROGRESSION label, the inventory's
FILTERS and COMPONENTS labels, the hub's CYBERWARE button, the ROTATE prompt under V's preview, the menu
cursor, and the equipment screen's LOWER BODY label. Keyframes (one every 3 s in Steam footage) locate
the loading screen and the menu stretches; menu stretches are then read four frames a second, and the
edges of the game over, the loading screen and V's turn found to the frame.

**V's turn:** the longest turn at least `v_min_seconds` long in the main menu visit; if that visit has
none, the nearest long-enough turn in another visit (noted). A turn on the equipment screen is cut from
V's box there (`layout.v_equipment`), padded with black to the preview's box; V is at the same scale on
both screens. The report records the screen (`turn_source`). If the gate says SPINNING MODEL is missing
but the user says V turns, make a filmstrip of V's screens two frames a second before trusting it; a turn
on a screen the template doesn't know needs a new reference in the template, then a rerun.

## Populating every loading screen

Every checked clip gets **every** loading screen populated, game over or not, in a full copy
`<clip> with stats.mp4`; the clip itself is never changed.
- Each loading screen is found from the keyframes, then read frame by frame for where it starts and ends.
- Each gets the same stats, cut from the same menu visit, blended **Lighten** so the black drops out and
  the game's loading bar and counter show through.
- The stats run `--length` seconds (default 8.98) from the moment the screen turns black, never past its
  end. V's turn is slowed by up to 1.25x to fill it, then its last frame held.
- Loading screens shorter than `--min-loading` (1.5 s) are left alone and listed.
- Encoded HEVC on the NVIDIA card where one works (tried on a few frames first), else x264; full-range
  colour kept; sound copied untouched.
- Also written: `report.txt`/`report.json` (accepted or not, what's missing, every key frame, every game
  over leading into a loading blank, every loading screen populated, and under `frames` the menu frames
  each element came from), `key frames.jpg`, `loading screens.jpg`, `layout guide.png`, `layer_static.png`.

**Layout used by `opening_stats.py`** (its own older layout; for an opening, build the card with
`widescreen-loading-stats` instead): V's preview panel,
ROTATE prompt and all, at the game's scale on the left; Skill Progression from y 300 to y 1310; in the
right column the inventory bar on the bottom line with room for two more rows above it, then the affinity
card and a two-column grid of stats, three slots open. Panel backgrounds keyed out by brightness. The
approved layout to move to is the `widescreen-loading-stats` one.

## The vertical loading screen (Shorts)

The same console-log card as the widescreen one (`widescreen-loading-stats`), 810x1440: the loading bar
top right, the console log above, V along the bottom. `console_card.py vertical ...`, laid into the
skate crop's 9:16 window at x 1315 (window position 0.5) on a 3440x1440 black frame, after the game over;
14.6 s, then the VHS glitch into the gameplay (the skate pass's glitch at the `run` phase). The skate
look runs over the whole Short, the opening theme included; the fisheye never goes on the opening theme.

## Steps

1. **Gate:** `python tools/skate-short/opening_stats.py "<clip>" --check-only`. Template: the copy in
   the library's `_Templates` first, then one beside the video, then `tools/skate-short/`'s; the report
   says which. If it says **REJECTED** (the tool still exits 2), warn: name the missing elements, show
   `key frames.jpg` (in `<clip> opening` in `_Versions and tests`), and carry on with the other sources.
2. **Populate:** the same command without `--check-only`. Keep `--length` at its default unless asked.
3. **Report:** the populated copy's name and length, the loading screens populated, anything noted (too
   short, V's turn slowed or held, elements from another visit), and `loading screens.jpg`. Next: the user
   trims the copy, then menu-cut.

**The pipeline after it:** the user trims for content; `menu-cut` takes the menus out; `vhs-transitions`
glitches the cuts the user picks. `skate-short` and `story-cut` also run after this check.

**Inputs:** a 3440x1440 MP4 or a Steam clip folder (`session.mpd`; give `--out` outside Steam's
folders). Results go to the library's `_Versions and tests`, named by the project rule
(`<YYYY-MM-DD>at<HH>h<MM>m<SS>-<###>-<CamelTitle>`, the moment's local clock time).

## Limits

- Ultrawide 3440x1440 only: key frames are matched and the layout made at that size.
- Every loading screen takes its stats from one menu visit, so a late loading screen in a long clip shows
  V as she was at that visit.
- You can't watch video: the gate works from matched UI elements; say so when a result looks odd.
