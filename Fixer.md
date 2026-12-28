# Fixer

A mobile-first, asynchronous crew game where **the real game is customization**. You raise a crew like Tamagotchis, kit them out, build up your base, then assemble the right combination of people and gear to crack pre-built missions while your phone is locked.

The engine is generic. Each **season** drops it into a new setting. Season 1 is a cyberpunk fixer.

## Design Pillars

1. **Customization is the game.** Every facet levels up and unlocks things: crew, gear, base, territory, even the phone UI itself. The best moment is when a build clicks together.
2. **They need you.** Crew members are pets with moods, not stat sheets. They get stressed, bored and hurt, they message you, and how you treat them shapes who they become.
3. **Hands-on, not a menu game.** Every screen has a physical verb (drag, flick, hold, swipe). If a screen is just a list of buttons, it isn't finished. This is the line between Fixer and Torn City.
4. **Zero urgency.** Check-in play: 60-second sessions, real-world timers, nothing that punishes you for living your life.
5. **One engine, many seasons.** Every system is written against generic nouns. A season reskins them with a setting, story, item pools and two tuned meters.

## Core Loop: the 60-second check-in

1. **Collect:** jobs finished while you were away. Watch the replay or skip to the loot.
2. **Tend:** patch up injuries, feed, rest, talk down whoever's stressed.
3. **Customize:** spend the payout on gear, base furniture and upgrades.
4. **Assemble:** pick a job, build a crew and loadout, and watch the odds update live.
5. **Dispatch:** send them out and lock the phone.

Longer loops:

- **Daily:** care streaks, fresh gigs, a new face hanging around the base.
- **Weekly:** a story chapter, a rare high-stakes contract.
- **Season:** the story arc's finale and the completion log.

## Not a Menu Game

- **Drag, don't pick.** Gear snaps onto a crew member's portrait. Drag a hurt runner onto the med-bay bed. Flick a contract onto the job board.
- **The base is alive.** Crew wander the base doing things based on the furniture and their quirks. Tap them to interact. They bicker and bond.
- **Your crew texts you.** While you're away they message you in character: updates, complaints, requests. Answering is a care action.
- **Watch the job.** Finished missions play back as a short illustrated strip where quirks fire ("Vex refused the corp's bribe. Loudly."). Skippable.
- **Forks, not reflexes.** Missions pause at decision points and ping you. No timer pressure: if you don't answer within a few hours, the crew decides based on their personalities, which is fun in its own right.
- **Juice.** Haptics, sound, satisfying unlock reveals, synergies lighting up during assembly.

## Progression: Every Facet Levels

| Facet | Levels up by | Unlocks |
|---|---|---|
| **Crew member** | XP from jobs | Skill tree nodes, gear slots, an evolution branch (decided by care) |
| **Crew bonds** | Running jobs together, hanging out at the base | Duo/trio synergy combos, bond scenes |
| **Gear** | Upgrading with loot and cash; rarity tiers | Mod sockets, set bonuses, cosmetic variants |
| **Base** | Tier upgrades (cash + materials) | Rooms, furniture slots, crew capacity. Furniture gives passive buffs and attracts rare recruits |
| **Territory** | Reputation with districts and factions | New job pools, vendors, recruit types, story chapters |
| **The Boss (you)** | Account level from all activity | More simultaneous jobs, bigger crew cap, perks (negotiation, intel, contacts) |
| **Terminal (the phone UI)** | Upgrades and cosmetics | Functional: better intel (see odds and enemy tags), extra dispatch slots, auto-collect. Cosmetic: themes, sounds, wallpapers |
| **Collection log** | Discovering things | Milestone rewards, titles, rare recruits |

**Unlock rules**

- Every unlock is either **functional** (changes what you can do) or **cosmetic** (changes how it looks). In a customization app both count.
- Gates: level, reputation, collection milestones, story progress.
- Always show the next two or three unlocks the player is working toward.

### Care & Evolution

Every crew member has:

- **Stress:** goes up with jobs and failures, comes down with rest, food and base comforts. High stress means mistakes, worse quirks and refused jobs.
- **A soul axis** (different each season): a slider between two identities, e.g. *Humanity ↔ Chrome*. It moves based on what you do to them: implants, which jobs you send them on, how you treat them.
- **Evolution:** at level milestones, a crew member evolves along a branch decided by their soul axis, skill choices and quirks. Rookie → *Borg Tank* or *Legendary Ghost*. Permanent, and every branch is a collection log entry.
- **No permadeath.** Failure means med-bay timers and more Pressure, never losing someone for good.

## Missions

**Two kinds**

- **Story missions:** a hand-authored season arc told in chapters. Recurring characters, branching outcomes, territory unlocks. Gated by progress.
- **Gigs:** one-offs built from templates (client × objective × location × complication). An endless supply, getting better as your territory reputation grows.
- *(Later)* **Events:** limited-time contracts with exclusive unlocks.

**How a mission works**

- **Duration:** from a 15-minute hustle to an 8-hour heist.
- **Requirements:** tags and stat thresholds ("needs a Netrunner", "Stealth 40+", "no Corp-Haters").
- **Stages:** 3–5 checks against crew stats and gear, with optional fork points.
- **Odds:** shown live during assembly. Better intel (from terminal upgrades) reveals more.
- **Outcome:** graded, not pass/fail: **Clean / Messy / Botched**. The grade sets payout, loot, injuries, stress and Pressure.
- **Assembly is the puzzle:** combine crew, loadout and synergies to meet the requirements and push the odds up.

## One Engine, Many Seasons

Each season is a content pack (art, names, story, item pools and two tuned meters: **Pressure** and the **soul axis**) running on the same systems.

| Generic | S1: Neon | Warzone | Megatower | Corner Bar |
|---|---|---|---|---|
| **You** | Fixer | Contractor | Marshal | Owner |
| **Crew** | Runners | Mercs | Deputies | Regulars |
| **Base** | Safehouse | Forward base | Precinct floor | The bar |
| **Gear** | Chrome, implants, decks | Weapons, vehicles, air support | Issue kit, riot gear | Muscle, favors, fronts |
| **Jobs** | Gigs | Contracts | Cases | Rackets |
| **Map** | Districts | Front-line sectors | Tower floors | City blocks |
| **Pressure** | Heat | Faction hostility | Tower unrest | Cops & rival crews |
| **Soul axis** | Humanity ↔ Chrome | Discipline ↔ Bloodlust | Law ↔ Mercy | Respect ↔ Fear |
| **Touchstones** | Dispatch, cyberpunk | Mercenaries 2 | Judge Dredd, The Raid | Small-time mob stories |

- **Neon (launch):** a fixer climbing from a leaky basement to a neon penthouse, collecting a crew of chromed-up weirdos.
- **Warzone:** a private military contractor in a collapsing country, playing factions against each other. The base grows from a tent to a fortified compound, and vehicles and airstrikes count as gear.
- **Megatower:** start on the ground floor of a 200-floor city-block tower and clear and hold your way up. The map is literally vertical, and each floor is a small territory.
- **Corner Bar:** own a neighborhood bar that's both your base and your front. Upgrade the bar, take over the block, run rackets; the regulars become your crew.

Seasons should be original settings with these vibes, not licensed ones.

## Production Notes

Still built for a solo developer: 2D portraits, illustrated replays and slick UI, with no 3D and no real-time combat. The main cost is **art volume**, because a customization game lives on lots of cosmetics. Plan systems that recolor and layer art so a few base assets go a long way.

## Open Questions

- **Build approach:** web/React, Godot, Unity, or no-code/AI-assisted?
- **First piece to design:** a one-page GDD, the core data structures, or a clickable wireframe?
- **What carries across seasons?** Nothing, cosmetics only, or one "legacy" crew member?
- **Business model:** free with paid seasons, a season pass, cosmetics?
- **Art direction:** what style of portraits, and how animated is the base?
- **How soft is neglect?** Can a neglected crew member walk out (and be won back)?

## Where We Left Off

Status as of December 2026: the design is captured in this doc, and no code has been written yet.

Recommendations on the table (not yet decided):

- **Build approach:** a React + TypeScript web app that installs on the phone (PWA). The game is mostly UI, timers and text, so there are no app-store hurdles and the terminal look is easy in CSS. Godot or Unity is overkill without 3D or real-time combat.
- **First piece:** the core data model. Crew, gear, base, territory, missions and seasons all need to share one generic structure, with season packs mapping their own names and meters onto it. Draft it with a sample of Season 1 runners, gear and gigs to sanity-check the upgrade paths before building screens.

To resume: open this file in a new session on the `Fixer` branch and say which of the open questions above you want to settle, or "start the data model".
