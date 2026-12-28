# Cyberpunk 2077 Narrative Playthrough: Cohesion Plan

Audit of every project file on the branch `cyberpunk2077-narrative-playthroughs`, as of November 10, 2026 (2026:314), commit `d999b6b`. Brought up to date on November 16, 2026 (2026:320). The companion file `cyberpunk2077ProjectReference.md` says what the project is. This file says what has to happen for the documents to agree with each other and be usable for production.

## What the audit found

1. **The playthrough itself is not written down.** The seed file `cyberpunk2077Playthroughs.md` was still an empty template (since filled in). The difficulty, the build, the weapons, the two saves, the ending and the YouTube pipeline exist only in the planning conversation. The reference file now records them, marked as such.
2. **Thirteen decisions are holding up everything downstream.** Five of them block recording. They're listed below with their options. (Several have since been decided; see the next section. Recording has since started anyway.)
3. **The documents contradict each other in 22 places.** Most trace back to those decisions. Seven are mechanical fixes.
4. **The working tools were not in the repo** (since copied into `tools/`). The planning log's source, the issue checker and the original zine's text live in a session scratch folder that disappears when this session ends. Without the source, the 141-page planning log can't be regenerated or updated.
5. **Nothing exists past The Heist.** The planning log, the crew scenes and the arcs all stop there, and about 21 of the projected 28-29 issues come after it.
6. **The Streetkid's issue (drafted as [0]) passes every scripted check on structure and voice, and fails on content:** its Top Ten is all placeholders, it has no photos and no puzzle clue. (Its Gripe Time was off-topic under the old rule. The rule has since been lifted.)

## Decided since the audit

- **V is always neutral** in every file (Q1).
- **V is a pacifist with a rule of force,** from the first job (Q2). V is deeply conscientious about the appropriate level of violence, doesn't start it and doesn't take life wantonly. V answers escalation by the other party with lethal force, goes loud in self-defense with a gun V carries, and keeps the tomahawk for silenced kills if the situation calls for one. Backup to Jackie.
- **After The Heist, V stops holding back:** quicker to escalate and readier to kill.
- **Who fights on screen:** first decided gig by gig, Jackie (the V-Jackie save) or V. Replaced: the V-Jackie save is dropped, so every fight is V's footage.
- **Main jobs are carried by their scenes,** not by four moments. The four-moments rule covers side content. The Streetkid's own block of four moments is removed.
- **How the crew leaves a sealed Watson is never explained.**
- **"Without leaving bodies" and "Nobody gets hurt. That's my cut." both stand** beside V's rule of force.
- **Which gun V carries: left blank** on purpose.
- **Regina's first call stays in The Ride,** where the game plays it. How her gigs begin in the story is open.
- **The montage's place: left blank** on purpose.
- **The two lines scene 1 left behind** go into an early side-gig scene. Which one isn't picked.
- **V-Jackie's clips were to be recorded before The Heist with stand-in pistols.** Replaced: the save is dropped.
- **The serial is written in the zine's voice throughout.** The samizdat note's closing "something to do" line is cut.
- **V's build waits for The Heist.** All attributes stay at 3 until then; V chromes up in response to it.
- **After The Heist V is a one-person powerhouse,** with quickhacks and guns, and hacks openly as V.
- **The crew's new lines are text only** (part of Q8).
- **"The final issue follows the money to V" is cut** (part of Q10).
- **The earlier build plan is the build after The Heist.** Before it, V has only the cyberware the game installs.
- **An issue uses only what's reachable** at that point in the game (Q5).
- **The reader isn't told which two Top Ten places make a line** (part of Q7).
- **Practice Makes Perfect gets its own issue:** it is [0], The Rescue [1], The Ripperdoc [2]. Nothing after that is numbered.
- **The Streetkid draft's sign-off stand-ins are blanked** (address, graphics credit, timestamp).
- **The Witcher clue is printed; the seven keypad codes are not.**
- **An issue runs 1,200 to 2,000 words** (part of Q10; test A9).
- **"NOT COPYRIGHTED" stays three times per issue** (part of Q10).
- **The optional departments are placeholders,** filled with what makes the most appropriate sense for the issue. Gripe Time no longer has to be about free-running.
- **Test IDs: renumbering waits.**
- **Recording has started:** hours of footage, with Steam's automatic recording. Played: The Streetkid, Practice Makes Perfect, The Rescue, The Ripperdoc, then NCPD jobs. Viktor is paid back, out of recovered weapons and ammo. Steam's automatic recording overwrites old footage unless it's saved.
- **Every entry gets a full video of its own,** each assault site included: 80 before The Heist. **Game overs, surprises and dumb deaths go into YouTube Shorts** (part of Q9). Changed on November 18: a few deaths stay in the full video too, and each mission's Short is a skate-video part with its deaths in it (`cyberpunk2077ShortsTreatment.md`).
- **Each Short's sequence** (November 19): the previous game over as the cold open, a title card over the loading screen, the run with slow parts sped up, skit breaks, the coup de grace, and V moving off into the city. Flashback slams of an enemy who killed V before. The title card carries V's whole profile. Takedowns in Shorts are V's, as played. What a Short opens on when V didn't die: left blank.
- **The crop tells the story in Shorts** (November 19): the 9:16 window is placed shot by shot and can cut, pan, tilt or punch in, with its only focus the action between V and the NPCs (a cool kill, a bad death, a funny moment), suggested as a red outline on stills before the Short is made. Shorts are finished in DaVinci Resolve from the same kit for every clip: a guide video with the planned crop, the crop plan with Resolve's numbers, and the phase markers. No dead space: every menu is cut, and V's stats frames, sliced to fit, open and close each Short (`cyberpunk2077ShortsTreatment.md`).
- **Not decided:** how a full video's narration treats a death the crew's story says didn't happen.
- **"Not leveling" means every attribute and perk point is banked.** Skills rise by use; equipment is gathered where possible.
- **One save. The V-Jackie save is dropped,** and its build file is retired. Every fight on screen is V's footage. Each fight is credited to Jackie or to V in the edit, decided as it's cut.
- **The 7 creation points were left unspent.** Every attribute is at 3.
- **The planning log keeps its checklist order.** The files no longer call it play order.
- **Housekeeping, all on your yes:** the tools are in `tools/`; Update 2.5's dual-wield perks are in the perks reference; the recording checklist is saved with notes; the playthrough file is filled in.
- **Issues are numbered in story order** (part of Q4). The Streetkid is no longer issue [0], and its number isn't set.
- **What the zine publishes during the side gigs: left blank** on purpose (part of Q6).
- **DISPATCH stays as written:** a crew member under an epithet, a stated exception to the voice rule (part of Q11).
- **The interview rule is widened** to any legend from Cyberpunk 2020 or Cyberpunk RED who is dead, believed dead, or whose fate is unknown by 2077 (part of Q11).
- **The player does every hack; the story credits T-Bug.** The edit covers each hack with a photo V appears to have snapped. T-Bug is a script kiddie who only uses tricks seen in gameplay (Q3).
- **The Streetkid is the first mission toward The Heist.** "Edgerunners 0" is every other job that can show the crew working together. The order of the gigs inside it is undecided (part of Q4). See "Two orders" below.
- **The Top Ten is "X marks the spot":** two lines through pairs of photo locations cross at a marked spot, up to three spots. Or all ten locations are themselves finds (part of Q7).
- **The extra sections carry the hidden clues.** A ten-clue list is drafted in `Cheap-Truth-screamsheet-CLUES.md` (part of Q7).
- **The two real-people interviews are fourth-wall easter eggs** and break the "no real names" rule on purpose (part of Q8).

- **Two silos (Q13).** The zine lives in `Cheap-Truth-screamsheet/` and the crew's storyline in `Crew-Dialogue/`, each standing on its own, with a file per crew member. This also fixed X4 (the anonymity line), X12 (the issue file's number) and X18 (the style guide's title), and started the issue ledger (O3).

- **Every gig carries the four moments, no matter how small:** one development each for V, Jackie and T-Bug, and one bonding moment, all tied to the gig's subject. Each of the 24 assault sites is a gig of its own: 72 gigs and 288 moments.
- **Every supporting character who works with V before The Heist is in scope,** with unequal time, to serve the crew's development.
- **The game's own lines are repeated wherever possible.**
- **The zine's serial is numbered,** and each part still stands alone. "Cops' Cash" is the final reveal, in the serial and in the crew's NCPD arc: the cycle of money and violence that corporate rule keeps turning.

- **Two orders.** The Streetkid is played first, because the game requires it. The videos tell every side gig first, then The Streetkid, then the road to The Heist. Practice Makes Perfect, The Rescue and The Ripperdoc are told ahead of the side gigs.
- **No Phantom Liberty.** The playthrough is the base game with Update 2.5, so the level cap is 50 and there are 71 attribute points.
- **The chip:** Jackie slots it after the case is damaged. V slots it after Jackie is shot and dying.
- **The V-Jackie save's build** started from a dual-pistol idea, changed to fit the base game (`cyberpunk2077JackieBuild.md`). Retired with the save.

**New questions these raise**
- **After The Heist, who does the story credit with the hacks?** Answered: V, openly.
- **How is the ending played?** The first plan ended in a solo raid on Arasaka by an "unhinged" V. V now stops holding back after The Heist, which is close to that. The raid itself isn't planned.
- **The game still makes you pick a body and a voice** for V at character creation, even though the files stay neutral.

---

## 1. Decisions that need you

Ordered by how much each one touches. Each lists the options without a recommendation.

### Blocks recording

**Q1. Who is V on screen? Decided.** V is always neutral in the files. The game still asks for a body and a voice at creation.

**Q2. What does "pacifist" allow, and does it end at The Heist? Decided.** From the first job, V doesn't start violence or take life wantonly, answers escalation with lethal force, goes loud in self-defense with a gun V carries, and keeps the tomahawk for silenced kills if the situation calls for one. After The Heist, V stops holding back. Still open: which gun, and how the solo Arasaka ending is played.

**Q3. Who does the hacking on screen? Decided.** The player performs every hack. The edit covers it with a photo V appears to have snapped, and the story credits T-Bug, who only uses tricks seen in gameplay. After The Heist V hacks openly as V.

**Q4. Which missions get an issue, and in what order?**
- **Decided so far:** two orders. The Streetkid is played first and told after the side gigs. The order of the gigs is undecided. Phantom Liberty is out.
- **Now:** "one issue per main job," numbered from 0 in story order. Still unsettled:
  - The Streetkid is a lifepath mission, not a main job, and it is told after every side gig. Its draft still carries [0] as a placeholder.
  - Nothing is published during the side gigs under the current rule. That gap is left blank for now.
  - Practice Makes Perfect gets its own issue: decided. It is [0], The Rescue [1], The Ripperdoc [2].
  - The Information and The Pickup can be played in either order.
  - Act 2's three branches can be played in any order.
  - Love Like Fire, the interlude played as Johnny, is undecided.
- **Options:** fix one canonical list now / number by the order you actually play / number by act and position (for example 2.07).
- **Touches:** every issue ID after the first change (each ID is printed twice per issue); the puzzle's clue order; the total count.

**Q5. When is an issue published, given what V can reach? Decided:** only what's reachable. Each issue uses places V can reach at that point in the game. The options below are kept for the record.
- **Before:** "published after each main job." But Watson is locked down until The Heist. The Streetkid's issue is set in Heywood, the Afterlife opens at The Heist, and the known FF:06:B5 sites are in Corpo Plaza and the Badlands.
- **Options:**
  - Publish on time, using only what's reachable. The Streetkid issue's Top Ten would have to come from the prologue's fixed route (check in game).
  - Shoot photos on a separate scouting save with the whole map open. That bends the "this playthrough only" rule.
  - Hold issues until their places open. That breaks "after each mission."
- **Touches:** the Top Ten of all 7-8 pre-Heist issues; interview photos; the release schedule.

### Blocks writing issues

**Q6. How is side content assigned to issues?**
- **Now:** undecided. Before The Heist there are 9 side jobs, 22 gigs, 6 cyberpsychos and 14 NCPD entries to place in 7-8 issues.
- **Options:** by play order (it goes in the next main job's issue) / by distance to the main job's location / by theme, assigned by hand in a ledger.
- **Touches:** test E2; Top Ten places; the departments; 51 planning-log entries.

**Q7. How does the FF:06:B5 puzzle run? Partly decided.**
- **Decided:** the clue for the step that needs *The Witcher 3* is printed. The seven keypad codes are not, so the zine alone doesn't finish the hunt. The reader isn't told which two Top Ten places make a line. The extra sections carry the clues. The Top Ten marks up to three spots with crossing lines, or all ten places are finds. Ten clues are drafted in `Cheap-Truth-screamsheet-CLUES.md`.
- **Still open:**
  - which issue carries which clue;
  - how close a line must pass;
  - whether the map is printed.
- **To know:** before The Heist only the first clue can be followed, because every other place in the hunt is outside Watson.
- **Touches:** the Top Ten of every issue; tests E4 and E6; scouting time.

**Q8. Real people, voices and rights.**
- **Real people: decided.** The Pondsmith and CD Projekt interviews are fourth-wall easter eggs and break test F1 on purpose. The Kiciński in the piece is Adam. Neither interview carries a disclaimer.
- **Voices: decided.** The 17 crew scenes (13 numbered, and 4 for The Streetkid) are new dialogue for V, Jackie and T-Bug. They are text only: on-screen text and messages. Nobody speaks them.
- **Rights:** "NOT COPYRIGHTED" can only cover your own text and ASCII art. Footage and photos fall under CD Projekt's fan-content terms, which also govern monetization.
- **Touches:** test F1; every invented scene; the channel's risk.

**Q9. What is an episode, and how does it tie to an issue?**
- **Now:** "each mission will be a zine and an episode." Every entry, each assault site included, is edited into a full video of its own: 80 before The Heist. A few deaths stay in the full video. Each mission also gets a Short of up to 3 minutes, cut as a 90s skate-video part, with that mission's deaths in it.
- **Open:** one episode per issue or several; where the invented scenes sit; whether the video's narrator is the zine's eyewitness "I"; where the zine is published; where the photos are hosted, since every caption links to one.
- **Touches:** test G6; the pipeline; issue length.

### Blocks finishing issues

**Q10. The issue's fixed parts.**
- Length: decided. An issue runs 1,200 to 2,000 words, as the original did (test A9). The Streetkid's draft is about 1,150 with a blank Top Ten.
- What counts as an "article" for the three follow-the-money questions (test B1).
- "NOT COPYRIGHTED" appears three times: top, colophon, bottom. Decided: all three stay.
- The colophon's address, graphics credit and timestamp. They are now blank in The Streetkid's draft; the invented stand-ins are removed. You said you'd describe a fictional date pattern. The game shows no calendar date, so the in-world day can't be read off the screen.
- Decided: the line "the final issue follows the money to V" is cut from the rules.

**Q11. Which departments exist, and who qualifies?**
- **Interview with the Dead: decided.** The rule now admits any legend from Cyberpunk 2020 or Cyberpunk RED who is dead, believed dead, or whose fate is unknown by 2077. That covers the drafts for Trace Santiago, Spider Murphy and Miriam Night.
- **DISPATCH: decided.** It stays as a piece credited to a crew member under an epithet, and is the one stated exception to "never the crew's point of view."
- **STREET ART: decided.** The department is folded into the Top Ten.

**Q12. The build.**
- **Decided:** all of V-media's attributes stay at 3 until The Heist. In response to The Heist, V chromes up, and goes from sidekick to a one-person powerhouse with quickhacks and guns. This replaces the creation spread and "near maximum build by The Heist."
- **What follows from it:** no perks before The Heist, since the first perk tier opens at an attribute of 4. Attribute and perk points are banked through Act 1.
- **Checked:** the 7 creation points were left unspent, so every attribute is at 3.
- **Decided:** the earlier build plan (Intelligence to 20 first, then Reflexes and Cool, with Body and Technical Ability as dump stats; cyberware for stealth, free-running and reconnaissance) is the build after The Heist. Before it, V has only the cyberware the game installs.
- **Still a tension in that build:** brawling leans on Body, and Body is a dump stat.
- Q2 settled the tools: wits, a camera, a tomahawk, fists and a gun V carries. Which gun is blank. The first plan named the DA8 Umbra.
- The level cap is 50 without Phantom Liberty: 71 attribute points for V-media as well.
- Free-running cyberware (a double jump) comes after The Heist. Top Ten "ways up" before it have to work for a body with no added cyberware.
- The Cyberpunk RED sheet that mirrors the build isn't written down.

**Q13. Repo layout. Decided.** Two silos, `Cheap-Truth-screamsheet/` and `Crew-Dialogue/`, each independent. The playthrough files stay at the repo root for now.

---

## 2. Contradictions between documents

File names and line numbers in this table are from before the files were reorganized into silos. The reference file's map shows where everything is now.

| # | Where | The conflict | Fix |
|---|---|---|---|
| X1 | `cyberpunk2077Playthroughs.md` | Still the empty template; no decision is recorded | Resolved: V-media's entry is filled in from the reference |
| X2 | Journeys lines 43, 134, 389 | V-media "won't carry a gun," against the first plan's DA8 Umbra and tomahawk | Resolved: V carries a gun for self-defense, with wits, a camera, a tomahawk and fists |
| X3 | Profiles line 106; Journeys line 16 | "V does the hands-on hacking," against "T-Bug appears to do the hacking" | Resolved: the player hacks, the story credits T-Bug |
| X4 | Journeys line 49 | What V saw at The Heist is "the reason Cheap Truth is anonymous," but the zine is anonymous from issue [0] | Resolved: reworded, with no mention of the zine |
| X5 | Style guide lines 138, 194; template line 62 | DISPATCH and "crew dispatches," against "never the crew's point of view" | Resolved: DISPATCH stays, as a stated exception |
| X6 | Style guide section 0 | "The final issue follows the money to V," against "the crew is never named" | Resolved: the line is cut |
| X7 | Tests E6; style guide section 3 | One clue in every issue, against 8-14 clues over 28-29 issues | Resolved: ten clues, placed by a ledger |
| X8 | Style guide intro and section 5 | "One issue per main job," against issue [0] being a lifepath mission; "main-job order" isn't unique | Partly resolved: numbering follows story order; no number is final yet |
| X9 | Style guide intro | "Published after that main job," against the Watson lockdown | Q5 |
| X10 | Tests F1; style guide section 7 | No real person named, against two interviews with living people | Resolved: a written exception for the fourth-wall interviews |
| X11 | Interviews rule 1 | Cyberpunk 2020 and dead, against drafts for Trace Santiago, Spider Murphy and Miriam Night | Resolved: the rule is widened |
| X12 | `issues/01-the-streetkid.md` | The file is "01"; the issue is [0] | Resolved: now `Cheap-Truth-screamsheet-ISSUE-00.md` |
| X13 | Style guide section 5, rule 6 | "The timestamp is when the mission was completed, in the world's time," but the game shows no calendar date | Q10 |
| X14 | The Streetkid's issue | "Got lunch" and Padre's contact were cut as unconfirmed; both are sourced in the planning log | Resolved: both restored |
| X15 | The Streetkid's issue | Top Ten placeholders print the hidden pairing ("FF:06:B5 line with 9"); Gripe Time is about debt, not free-running | The Gripe Time half is resolved: the free-running requirement is lifted. The placeholders clear when the issue is written |
| X16 | Interviews rule 7 | Says "images"; photos are now caption links | Mechanical |
| X17 | `ISSUE_TESTS.md` | IDs out of order (now A1b, A1c, C1b and E4b, with D5 sitting before D3) | Decided: wait. Renumber once, with an old-to-new table, when the rules stop changing |
| X18 | `STYLE_GUIDE.md` title | "Voice & Pattern Guide" now also covers the puzzle, imagery and markup | Resolved: now `Cheap-Truth-screamsheet.md`, "Cheap Truth: the screamsheet" |
| X19 | Ten files | Open questions sit in about ten places under four different headings | One decisions register (O2) |
| X20 | Perks file; the build plan | Creation spread against the creation cap; boxing against dumping Body | Partly resolved: all attributes stay at 3 until The Heist; the build after it is open |
| X21 | Style guide sections 1 and 4 | "NOT COPYRIGHTED" three times per issue | Resolved: all three stay |
| X22 | Journeys, Jackie's arc | Quotes "Your way's harder," but no scene contains the line | Mechanical: write the scene or cut the line |

---

## 3. Gaps in organization

What's missing for the plan to be carried out.

| # | Gap | Why it matters |
|---|---|---|
| O1 | **No charter.** | Nothing states the project's settled decisions in one place. The reference file starts this. |
| O2 | **No decisions register.** | Open questions are scattered, and nothing records what was decided, when, and what it replaced. |
| O3 | **No issue ledger.** (Started: `Cheap-Truth-screamsheet-ISSUES.md`.) | No table of issue number, mission, title, masthead face, slogan, joke, clue, FF:06:B5 site, departments, side content, episode and status. Tests A2, A6, E2 and E6 all need one. |
| O4 | **No build document for V-media.** (The V-Jackie save's was drafted, and is retired with the save.) | The level-by-level build, cyberware and RED sheet are unrecorded (Q12). |
| O5 | **Nothing past The Heist.** | No mission order, planning log, scenes or arcs for about three-quarters of the run. |
| O6 | **No production pipeline.** (Started: `cyberpunk2077RecordingPipeline.md` holds the recording and export checklist, with notes. Recording has begun with Steam's automatic recording, which overwrites old footage unless it's saved. Saving and naming footage, the edit and publishing are still unwritten.) | Saving footage out of Steam before it is overwritten, capture settings, a per-mission capture checklist, the edit, voice and publishing steps. |
| O7 | **No in-game checklist.** | About fifteen "check in game" items are spread across the crew files and the zine files. Examples: whether photo mode can place Jackie and T-Bug; which montage locations can be reached. |
| O8 | **Tools outside the repo.** (Resolved: copied into `tools/`, and the planning log was rebuilt from the copy.) | The planning log's builder and data, the issue checker behind the scripted tests, the shortlist of ASCII faces (407 in the copy), and the text of the original zine that every quote comes from. All are in a session folder that is deleted when the session ends. |
| O9 | **No registries for the "never reused" tests.** | Mastheads (A2), slogans (A6) and copyright jokes have nothing to be checked against. |
| O10 | **No photo convention.** | File names, folders, the black-on-white conversion and hosting are undefined, and every caption needs a link target. |
| O11 | **No Top Ten layout tool.** | Finding ten real places that satisfy both pairings by eye isn't practical (Q7). |
| O12 | **No cross-index.** | Crew scenes, planning-log entries and issues don't reference each other. |
| O13 | **Source quality isn't marked.** | Some facts rest on fan wikis or scraped blogs. They're noted in place but not collected. |
| O14 | **Cyberpsychosis research is pending.** | You said you'd gather it. Test B2 and every cyberpsycho item wait on it. |

---

## 4. Layout

Decided: two silos, each independent of the other and of the video.

```
Cheap-Truth-screamsheet/     the zine V fictionally publishes
  Cheap-Truth-screamsheet.md             the rules
  Cheap-Truth-screamsheet-ISSUES.md      the ledger and registers
  Cheap-Truth-screamsheet-ISSUE-00.md    one file per issue
  Cheap-Truth-screamsheet-TEMPLATE.md
  Cheap-Truth-screamsheet-TESTS.md
  Cheap-Truth-screamsheet-INTERVIEWS.md  plus one INTERVIEW-<name> file per draft
  Cheap-Truth-screamsheet-CLUES.md
  Cheap-Truth-screamsheet-SERIAL.md      the NCPD serial
Crew-Dialogue/               our storyline, compatible with the game
  Crew-Dialogue.md                       the rules and the crew's arc
  Crew-Dialogue-V.md  -JACKIE.md  -T-BUG.md
  Crew-Dialogue-SCENES.md  -STREETKID-LATE.md
  Crew-Dialogue-GIGS.md  -NCPD.md
  Crew-Dialogue-REGINA.md  -SUPPORTING.md
  Crew-Dialogue-GAPS.md
tools/                       planning-log, issue-checker, mastheads, cheap-truth-original, skate-short
.claude/skills/                opening-theme (the gate, first: game-over-cut + widescreen-loading-stats), menu-cut, vhs-transitions, story-cut, game-over-merge, skate-short
(repo root)                  the playthrough: the playthrough entry, perks, the retired Jackie build, the recording pipeline, the Shorts treatment, planning log, this plan, the reference
```

**Still without a home:** the playthrough's own documents (V-media's build, mission order, the rest of the pipeline, in-game checklist), a decisions register, and photos.

---

## 5. Order of work

**Step 0. Save the tools. Done:** they are in `tools/`. The step was: copy the planning-log builder and data, the issue checker, the ASCII-face shortlist and the original zine's text into the repo. This is the only item with a deadline: the session folder doesn't survive the session.

**Step 1. Decisions.** Q1-Q5 first, since they block recording. Then Q6-Q9, then Q10-Q13.

**Step 2. Mechanical cleanup (no decision needed).**
- Done: the anonymity line (X4), the style guide's title (X18), the issue file's number (X12), "images" in the interview rules (X16), and the start of the ledger (O3).
- Done: "got lunch" and Padre's contact are back in The Streetkid's issue (X14).
- X22: write or cut "Your way's harder."
- Start a decisions register by collecting every open item from the files, leaving a pointer behind in each.
- Start the in-game checklist the same way.

**Step 3. Apply the decisions.** Each answer in Step 1 becomes edits to the files named in its "Touches" line, plus a dated row in the register. Renumber the tests (X17) and rename the issue file (X12) here, once.

**Step 4. Write what's missing.** The build document (O4), the pipeline (O6), the photo convention (O10), the Top Ten layout tool (O11), the cross-index (O12).

**Step 5. One pass in the game.** Work through the in-game checklist before recording starts, and write the answers back into the files.

**Step 6. Take the first issue to passing.** (When this was written that meant The Streetkid's draft. Issue [0] is now Practice Makes Perfect, which isn't drafted.) Scout its Top Ten, write its clue if it has one, shoot and link its photos, and run all 50 tests.

**Step 7. Extend past The Heist.** Mission order, planning log, scenes and arcs for the rest of the run (O5).
