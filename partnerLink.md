# Partner Link

Planning notes for a portfolio proof of concept. Nothing here is implemented yet.

## Goal

A worn edge node that keeps two police partners linked and aware of their surroundings: each other's location, status, alerts, short messages, and signs of other people nearby. It runs on the officer and the kit's own nodes, with no outside resources: no AI services, no cellular or internet, no dependence on agency radio coverage.

A dedicated wearable device (the **brick**) does the on-body compute and radio work, as one tier of a mesh that reaches a more powerful node in the patrol car (see Tiered mesh architecture). Glasses and headphones are the officer's interface. A phone is an optional liaison, not the core. Its capabilities are organized as skills the operator invokes by voice as needed, on top of a few always-on safety guardians (see Operator skills).

## Human in the loop

The kit never takes decisive operational action on its own. Every action is invoked and approved by the operator; the kit informs, drafts and guides, but the human acts. It exists to improve performance and survivability, not to operate.

The one exception is recovery: if the operator is incapacitated and unresponsive for a set period, the kit broadcasts a distress call with the last known location so the operator can be found — a dead-man's switch, not an operational decision.

This shapes the whole design: EMS and HQ requests are drafted for the operator to send, never sent automatically; the analysis layer suggests and flags but never decides; nothing is dispatched, triggered or transmitted off the operator's person without the operator, except the distress beacon.

## MVP

The MVP is a **funding demo**: the marquee capabilities on two devices with no infrastructure, built as a **foundation plus feature adds**. Start with the old minimal MVP; once it functions, each further capability is an independent, demoable feature add.

**The always-on listening app (the spine).** The app captures audio continuously, and that one stream feeds everything: the secure log (consumes all of it, in the background), the transcriber, and a **router** that decides what each utterance means — three intents:
- **To the partner** — send a message.
- **To the kit** — a voice command / skill.
- **To no one** — ambient, logged only.

This supersedes the earlier two-intent, no-voice-layer MVP: the demo needs vocal control, so the "to-the-kit" intent and the skill router are now in (see the decision log).

**Foundation (old minimal MVP, adapted)**
- **Capture + log:** continuous full-fidelity audio, 100% kept, append-only in hashed, signed, encrypted chunks (the tamper-evident chain) — running in the background.
- **Transcribe + parse/label:** a running transcript with relevant details tagged (names, locations, times, vehicle/callsign mentions).
- **P2P speech-to-text messaging:** speak to the partner; it transcribes and sends the text over the P2P link (no network); the partner sees it and hears it read aloud.
- Two devices, so the pair can talk.

**Feature adds (one at a time, each demoable)**
- **A1 — Vocal control + audible response:** the command router on the "to-the-kit" intent, with spoken (TTS) replies. The spine every skill plugs into.
- **A2 — Trauma response assistant:** first skill — a bundled, vetted protocol paced hands-free; advisory, not improvised.
- **A3 — Intent translation (the listener):** second skill — surface a non-English speaker's intent as a word or phrase, on request.
- **A4 — Hunter's mark:** third skill — real BLE gradient on a planted device + the behavioral classifier on labeled scenario data.

= **Demo MVP.**

**Still deferred (post-funding / later phases):** wide passive RF sensing and presence mapping, UWB ranging, the ADS-B positioning aid, gunshot and threat detection, the distress beacon and separation alerts, the full knowledge repository, comms monitoring, external anchoring of the log, and all dedicated hardware (Jetson, LoRa, SDR, G2 glasses).

**Runs on commodity devices**

The demo runs on two phones (or laptops standing in for them) — no Jetson, LoRa node, glasses or SDR to show it; those are the funded hardware the demo pitches for.

| Piece | Demo | Real part (if funded) |
|---|---|---|
| Compute | A phone (or laptop) + a small on-device model | Jetson Orin + the large model on the car node |
| The link | Phone P2P — BLE / WiFi Direct / Multipeer / Nearby (or a throttled local socket on laptops) | LoRa node + the adaptive-radio layer |
| Mic / display / audio | The device's own mic, screen and speakers | G2 glasses + open-ear headphones |
| Hunter's-mark sensing | Real BLE gradient on a planted device; classifier on scenario data | Dedicated RX sensor board (full passive monitoring) |
| Log, transcription, skills, voice UX | Real, offline | The same logic on the brick |

Keep the demo offline end to end — local P2P, on-device speech-to-text and reasoning — so it matches the no-outside-resources thesis. Be honest about live vs simulated: the hunter's-mark wide sensing is the one simulated piece; everything else genuinely runs.

**Stack — iterate fast in Python, port when locked**

Iterate in Python on laptops (the phone stand-in): it wires the pieces together fastest and the heavy work is native underneath.

| Component | Library |
|---|---|
| Speech-to-text | faster-whisper (CTranslate2) |
| Audio capture | sounddevice (PortAudio) |
| Parse and label | spaCy (small model) + rules |
| Secure log | hashlib (SHA-256), cryptography (Ed25519, AES-GCM) |
| On-device reasoning | a small local model (llama.cpp / MLC) for intent routing + short answers |
| P2P transport | asyncio sockets + throttle shim now; a phone P2P `Link` impl later |
| Text-to-speech | Piper |

Port to a native always-on phone app (Swift/Kotlin or Flutter + on-device ML) once the feature set is locked; the `Link` abstraction makes the P2P swap clean and nothing above it changes. If the pitch must run on real phones sooner, that's the native track from the start.

**Build order** — foundation first, then the feature adds in sequence:
1. Capture + append-only hashed log on one node; verify that altering a chunk breaks the chain.
2. Add transcription + the running transcript; parse and label it.
3. P2P speech-to-text messaging between two nodes; display + read aloud (foundation complete).
4. **A1** vocal control: the to-the-kit intent + command router + TTS replies.
5. **A2** trauma assistant · **A3** intent translation · **A4** hunter's mark — each a skill on the router, added one at a time.

Measure as you go: speak-to-seen latency, transcription WER, label accuracy, delivery under link limits, storage per hour, and per-skill success.

**Done looks like (Demo MVP):** on two devices with no network — an officer speaks to their partner and it arrives as text, read aloud; speaks a command and the kit answers by voice; invokes the trauma assistant and is walked through a protocol hands-free; gets a non-English speaker's intent surfaced on request; and casts hunter's mark to track a planted device by its signal — all while both devices keep a continuous, tamper-evident log in the background.

## Architecture

```
  Even Realities G2 glasses            Open-ear headphones
  (HUD + microphone)                   (bone-conduction audio out)
            |                                   |
            +---------------- BLE --------------+
                             |
                   +---------------------+
                   |      THE BRICK      |   worn on vest or belt
                   |  Jetson Orin + radios|
                   +---------------------+
                     |     |      |     |
                   LoRa   Wi-Fi/  UWB  GPS
                   link   BT      range +IMU
                          monitor
                     |
         partner's brick (and patrol-car node)

        Phone <--- BLE/Wi-Fi ---> brick   (optional liaison: setup, big map, backhaul)
```

*The diagram shows one wearable; the full system is a tiered mesh (see Tiered mesh architecture), and the wearable also carries the SDR listed in the brick table.*

**Why a dedicated brick instead of a phone.** Phones can't do the signals work. iPhone and Android sandbox every app and never expose Wi-Fi monitor mode, so an app can't survey nearby devices however it's installed. The brick owns the whole stack down to the antenna: full monitor mode, dedicated AI compute, and radios chosen for the job. See "Why not just a phone" below.

## Tiered mesh architecture

The kit isn't one device but a mesh of nodes of different power, and it uses the most capable node it can currently reach — falling back to the wearable when it's on its own.

**Node tiers**

| Tier | Where | Power | Does |
|---|---|---|---|
| Wearable | On the officer — belt/vest, or a helmet counterweight | Battery, small | Always-on essentials: audio capture and the tamper-evident log, the LoRa link and proword messaging, the guardians, small-model speech-to-text. Never depends on anything else being reachable. |
| Car node | The parked patrol car (hundreds of yards is nothing for LoRa) | Vehicle power, no thermal limit | The heavy lifting: the large model, sensor fusion, the shared picture, bulk and long-term storage, relay and range extension, charging. A Jetson NX/AGX or a small server. |
| Opportunistic | Any capable device that appears on the mesh — another unit's car, a fixed station, a tablet, a drone | Varies | Lends spare compute, storage or bandwidth while in range; released when it leaves. |

**Capability-aware offload.** Nodes advertise what they have — compute, storage, power, sensors, bandwidth. The wearable runs the critical, instant things locally and hands heavy, latency-tolerant work (big-model queries, fusion, archival, the shared picture) to the most capable node in reach. Lose that node and it degrades gracefully to what it can do alone — never silent, just lighter.

**Link tiers.** LoRa reaches the parked car hundreds of yards off, even through walls, but at tiny bandwidth — fine for text queries and answers, position reports, event summaries and hashes, not raw audio. So far from the car you can still ask the big model a question (text out, text back) and share the picture, while the full audio stays on the wearable; near the car, a high-bandwidth radio (Wi-Fi/HaLow) moves the bulk — audio offload, archival, big-model context, firmware. The wearable carries both radios; the car node bridges them and throws a Wi-Fi bubble around itself.

**Why this shape:** the essentials are local, so the officer never loses them; everything heavier gets better the moment a stronger node is in reach; and the network grows out of whatever hardware is nearby. Fog computing with graceful degradation, over an off-grid mesh.

**Helmet-counterweight form:** where a helmet is worn, the wearable rides on the back as the counterweight a front HUD or visor needs anyway — the mass you'd add regardless becomes the compute. On patrol without a helmet, the same node is belt- or vest-worn.

This tiering also answers the worn power-and-thermal problem: the heaviest compute lives in the car, not on the body. It spans the roadmap — the wearable is the POC/Phase 2 node, the car node is the Phase 5 compute hub, and opportunistic devices are the horizon's self-healing mesh.

## Adaptive radio and routing

The messaging layer isn't bound to any one radio. The kit carries several bearers — LoRa, Wi-Fi, Bluetooth, Wi-Fi HaLow, ultra-wideband, and the agency radio — and an agent picks the best one for each message and moment, fails over seamlessly when it drops, and routes to the target by the best path.

**Bearer abstraction.** Messages are sealed and addressed above the radios; the bearer is just transport. The agent chooses it, and the connection and the encryption survive a bearer change — so pivoting radios never weakens security.

**Link assessment.** The agent continuously watches each radio: up or down, signal and noise, bandwidth, latency, loss, power cost, congestion, and who's reachable on it.

**Per-message selection.** It picks by the message's needs against each bearer's traits — a short urgent status over LoRa (long reach, tiny bandwidth is fine), a bulk audio-log sync over Wi-Fi/HaLow near the car, a stealth message over the most covert bearer or held until one is available — balancing range, bandwidth, power, stealth and reliability.

**Automatic PACE.** Each link keeps a Primary / Alternate / Contingency / Emergency ladder, and the agent fails over down it as conditions change — the comms plan an operator would make by hand, maintained automatically, with the session persisting across the hop.

**Best-path routing.** To reach a target the agent routes by the best path — direct, via the partner, via the car node, or via another unit — and, when no path exists now, stores and forwards until one appears (delay-tolerant). "Best target" is also a service choice: a query routes to the node best able to answer it (the car's big model, the repository) — the same route-to-the-best-node logic as the compute offload.

**Opportunistic bearers.** A new radio or network that appears — another unit's car, a fixed station — is assessed and used if it helps, then released when it leaves.

**Stealth and emissions control.** In a covert posture the agent prefers low-probability-of-intercept bearers or goes silent (receive-only), trading reach for a smaller signature.

A cognitive-radio and delay-tolerant-mesh layer: resilient PACE comms over whatever radios are in reach, with no infrastructure.

## The brick

This is the **wearable tier** of the mesh (see Tiered mesh architecture). In the tiered design the large model lives on the car node, so the wearable can run a lighter board and stay cool.

Target: **NVIDIA Jetson Orin Nano or Orin NX**. Enough GPU and NPU to run a quantized local language model, Whisper speech-to-text, and the sensor-fusion math at once, with CUDA support that most edge AI tooling already targets.

| Subsystem | Part class | Job |
|---|---|---|
| Compute | Jetson Orin Nano / NX | Small local model, speech-to-text, sensor fusion, the map; the large model lives on the car node |
| Partner link | LoRa node (Meshtastic) | Encrypted officer-to-officer data in the 915 MHz band, km range |
| Presence sensing | Wi-Fi NIC in monitor mode (Atheros / MediaTek) + Bluetooth sniffer | Hears nearby devices; full monitor mode, since the brick owns the driver |
| Partner ranging | Ultra-wideband module | Indoor distance and direction to the partner |
| Position | GPS receiver + IMU | Location outdoors; dead-reckoning when GPS drops |
| Software-defined radio (proposed) | RTL-SDR + antenna | Receives aircraft ADS-B for the positioning aid, and scans open bands for communication monitoring; receive-only, no network |
| Power | Hot-swappable battery pack | Runs a shift; the main engineering challenge (see Power and thermal) |
| Case | Rugged worn enclosure | Protects the board, manages heat, mounts to the vest |

**Patrol car (the car node):** a mains-powered node with a roof antenna and its own Wi-Fi/Bluetooth sensor. It relays the LoRa link to extend range, adds a third listening point for presence sensing, charges bricks and batteries, and runs the heavy compute the wearable offloads to — the large model, fusion and bulk storage (see Tiered mesh architecture). A natural home for the ADS-B SDR, too.

## Worn interface

- **Glasses (HUD + microphones):** the Even Realities G2. The HUD shows partner direction and distance, status codes, presence markers and short messages. Its built-in microphones carry all voice capture — framed messages, the stealth whisper path, and the scene audio for the log. The G2 has no camera, which avoids the recording-law and optics problems camera glasses bring.
- **Open-ear headphones:** bone-conduction or open-ear, so the officer hears the AI and the partner while keeping both ears on the street.

## The phone (optional liaison)

Not load-bearing. Nothing depends on it. When present, it provides:

- setup and config on a real screen (pairing, loading maps, settings)
- a larger map display on demand
- optional backhaul: if cell or Wi-Fi happens to be available, the phone can bridge it; the kit never relies on this

## What it must do

Capabilities are either always-on guardians or skills the operator invokes by voice (see Operator skills).

| # | Capability | What it does | Mode | Priority |
|---|---|---|---|---|
| 1 | Partner location | Outdoors: GPS shared over the LoRa link. Indoors: ultra-wideband distance and direction to the partner | Always-on | 1 |
| 2 | Presence sensing | Hears nearby phones and wearables by Wi-Fi and Bluetooth, maps rough counts and areas (see Signal sensing) | Verbal | 1 |
| 3 | Separation alert | Warns both partners when they're too far apart, or when the link drops | Always-on | 1 |
| 4 | Distress beacon | Manual trigger, or — if the operator is unresponsive for a set period — an automatic distress broadcast with the last location so the operator can be recovered. The only action the kit takes on its own | Always-on | 1 |
| 5 | Quick status | Preset codes sent by voice or a button (on scene, in pursuit, need backup, all clear) | Verbal | 1 |
| 6 | Voice messages | Spoken in radio-proword form ("you, this is me ... over"); the frame itself sends. Normal or shouted speech is spoken aloud to the partner; whispered or mouthed speech arrives as HUD text only (stealth). See The link | Verbal | 1 |
| 7 | Knowledge repository | The local model answers from a curated offline library — law and policy, manuals and troubleshooting (clear a weapon jam, field-fix a vehicle), ballistic data, weapon identification and capabilities, hazmat, history — and quotes the source, to inform decisions, reports and theory validation | Verbal | 2 |
| 8 | Silent mode | HUD-only and vibration cues, no audio | Verbal | 2 |
| 9 | Language help | The listener surfaces a non-English speaker's intent as words or phrases on request; full two-way translation when there's time — on the brick | Verbal | 2 |
| 10 | Audio log | Continuous full-fidelity audio recorded and kept on the brick (100%), tamper-evident, for AI context, legal audit and after-action review | Always-on | 1 |
| 11 | Threat-sound detection | Detects gunshots and other threat sounds (scream, glass break, siren) and, with the mic array, their direction; alerts the partner (see Audio analytics) | Always-on | 2 |
| 12 | Acoustic positioning aid | In GPS-denied areas, bounds location to a map region by correlating heard aircraft with their ADS-B broadcasts (see Audio analytics) | Verbal | 3 (experimental) |
| 13 | Guided emergency care | Hands-free, voice-paced guidance for trauma (gunshots, cuts, blast, car accidents, falls) and common medical emergencies (cardiac arrest, overdose, seizure, diabetic, stroke, anaphylaxis, burns) from vetted protocols; plain officer terminology; drafts the EMS request on command, times interventions, logs a handoff (see Spells and the second brain) | Verbal | 2 |
| 14 | Adaptive comms | Chooses the best available radio per message, fails over seamlessly, and routes to the target by the best path — automatic PACE, delay-tolerant (see Adaptive radio and routing) | Always-on | 1 |
| 15 | Communication monitoring | Transcribes and triages the operator's own radio traffic (what's directed at us vs overheard, what's relevant), and on request passively monitors open, unencrypted comms nearby for situational awareness — receive-only (see Spells and the second brain) | Both | 2 |

## Operator skills

The brick is a voice-invoked skill platform. Safety-critical sensing runs in the background on its own; everything else is a skill the operator calls up by voice as needed, and the set is meant to grow.

**Three things the operator's voice can mean,** which the brick tells apart:
- **To the partner** — the proword frame ("[partner], this is me ... over"): transmit a message (see The link).
- **To the kit** — a spell: a magic-word incantation ("faerie fire") that invokes one or more skills (see Spells and the second brain).
- **To no one** — ambient speech: logged only, nothing sent or invoked.

**Always-on guardians** (never invoked, because they protect the officer): threat-sound and event detection, the distress beacon, separation and link-loss alerts, and the audio log. Only the distress beacon ever acts on its own (see Human in the loop).

**Verbally-invoked skills** (on demand): get a position fix (aircraft aid), scan for nearby devices, locate the partner, look something up in the offline reference, translate, flag or query the audio log, send a status, toggle stealth, or report the last shot's direction or the round count so far. Each is a tool the local model can run: the operator speaks a request, the model routes it to the right skill, runs it, and reports back on the HUD or in the headphones — HUD-only when in stealth.

**Why this shape:** a few guardians always on, with the heavy skills and the large model spun up only when invoked, keeps the GPU and battery budget down and matches how an officer works — hands and eyes on the scene, calling for a capability the moment it's needed.

**Extensible:** skills are modular, so new ones (another reference set, a new sensor readout) can be added without touching the core.

## Spells and the second brain

Operators invoke skills by **casting spells** — magic-word incantations in a shared lexicon ("faerie fire," "message," "mending"). It isn't only flavor: a fixed incantation is a distinctive trigger the voice router catches without false fires in ordinary speech, it's fast and unambiguous under stress, and it gives a team a compact shared vocabulary. Agencies can rename the lexicon to their own; the mechanism is the same.

**Spells compose skills.** A simple spell invokes one skill; a powerful one orchestrates several. The headline example:

> **"Cast faerie fire"** → the UI outlines every known threat in view, each flagged by whichever skill found it: weapon identification (a gun or blade seen), the behavior-and-speech analysis, or the guardians (a gunshot's bearing, a presence cluster). One word composes several skills into a single highlighted picture. (In the game, faerie fire outlines creatures and strips their concealment — the same idea: reveal what's hidden.)

A few more, to show the vocabulary (open and extensible):
- **"message"** — send a stealth whisper to the partner (the proword link).
- **"comprehend languages"** — the listener: surface a non-English speaker's intent as a word or phrase, on request.
- **"tongues"** — full two-way translation when there's time.
- **"spare the dying"** — hands-free guided emergency care (trauma and medical): state the situation, follow the protocol step by step (see New skills).
- **"mending"** — field repair and troubleshooting: clear a weapon jam, field-fix a vehicle, fix gear.
- **"identify"** — name a weapon and pull its capabilities (caliber, range, capacity) for reporting and theory validation.
- **"legend lore"** — query the knowledge repository: law, policy, manuals, ballistics, history.
- **"scrying"** — show the shared picture, or what the car node and other nodes see.
- **"clairaudience"** — monitor radio traffic: surface what's for us vs overheard, and passively listen to open comms nearby.
- **"hunter's mark"** — designate a target and track it when sight is lost: lock on its RF fingerprint and/or motion pattern, then run the gradient-and-contain pursuit (e.g. `cast hunter's mark on alpha alpha one one`).

**New skills these spells draw on**
- **Weapon identification** (guns, blades): computer vision, so it needs a camera — the optional edge-vision branch (a body-cam or a car-node camera), not the camera-less G2. Flagged because the G2's no-camera choice was deliberate.
- **Behavior and speech analysis:** the speech side (tone, escalation markers, keywords) runs on the audio already captured; the body-language side needs the camera. It can suggest de-escalation options and flag when an encounter is escalating.
- **The listener (intent, not translation):** in a language the officer doesn't speak, it surfaces the speaker's likely intent as a single word or phrase on request — enough to establish basic understanding fast — and can suggest a word to say back. Lighter and quicker than full translation, and useful even with only partial language coverage; full translation ("tongues") is the heavier step when there's time.
- **Guided emergency care ("spare the dying"):** hands-free guidance across what officers actually meet — trauma (gunshots, cuts and stab wounds, blast injuries, car accidents, falls, assaults) and common medical emergencies (cardiac arrest with CPR/AED, opioid overdose and naloxone, seizures, diabetic episodes, stroke, anaphylaxis, choking, burns). The officer states the situation in plain words ("gunshot to the thigh, unresponsive"; "not breathing"; "found down, blue lips"); a quick primary assessment branches to the right vetted pathway (MARCH / TCCC-TECC for trauma, standard first-responder/BLS protocols for medical), then walks it one verification and one action at a time, paced to the officer's "done / next," read aloud and on the HUD so hands stay on the patient. It speaks and listens in **plain, officer-simplified terms** and maps them to clinical language for the protocol and the handoff. At the operator's word it drafts and sends the EMS request with the location; it times interventions (such as tourniquet-on or naloxone time), logs everything, and produces a MIST handoff summary on EMS arrival. **The content comes from a curated, cited protocol library — not free-form from the model — and it supplements the officer's training and EMS, never replaces them.**
- **Report drafting:** aggregates the logged, transcribed conversation into a draft incident report — a big time saver, drafted for a person to review and file.
- **HQ requests:** composes requests — backup, EMT, case updates — in the formats the existing 911/dispatch systems already transmit and receive, for the operator to send over the agency radio that's already in place. The off-grid mesh carries officer-to-officer traffic; the link to HQ rides the radio that's already there. Formatting is local; delivery uses existing comms, so no new bridge is needed.
- **Reference repository:** a curated, cited offline library the operator queries by voice — law, department policy and procedure, field and equipment manuals, weapon-malfunction and vehicle troubleshooting, ballistic data charts, weapon identification and capabilities, hazmat, and background and history. It informs decisions in the moment, and accurate reporting and theory validation afterward (a weapon's effective range, a caliber's characteristics). The big corpus lives on the car node, essentials cached on the wearable; everything is cited.
- **Communication monitoring ("clairaudience"):** two jobs. First, it transcribes and triages the operator's own radio traffic, which runs constantly — surfacing what's directed at the operator or their unit (a callsign match), or relevant to them (their location, a nearby incident, a BOLO match), and letting the rest pass; it tells a call meant for us from traffic we're only overhearing, so a directed call isn't missed in the noise. Second, on request, it passively monitors open, unencrypted radio activity nearby (via the SDR) for situational awareness and low-key investigation — detecting it and, where in the clear, gisting it. **Receive-only and passive: it never transmits, jams, decodes protected traffic, or touches cellular; it only hears what is broadcast in the clear.** It feeds the second brain and is advisory; any investigative use follows legal process.
- **Hunter's mark ("hunter's mark"):** designate a quarry and track it when line of sight is gone — turning a pursuit into a bounded search. The value is search-space collapse, not a pinpoint, so it works at RSSI-grade accuracy. Two lock modes, usually together: a **signature lock** on the target's RF fingerprint (device class, vendor, continuity signatures, advertising cadence, and the cluster of devices it travels with — robust across MAC rotation), and a **behavioral lock** on its motion pattern. The behavioral classifier is a trainable skill: in an active-shooter event, victims flee and cluster at exits while a threat moves against the flow, advances toward clusters, pauses at thresholds — a learnable trajectory signature that works even on coarse RSSI tracks, because it keys on relative direction and pace, not absolute position. Once locked, it runs the gradient-and-contain pursuit (closing rate + coarse bearing across the nodes) and, when the signal drops, hands back a last-seen area and heading to predict the search region. **Guardrails:** it tracks a device and a motion pattern, never a confirmed person; it surfaces candidates with confidence (a track moving against the crowd is flagged for attention, not accused — it could be a responding officer or a parent running in); it never cues force. The classifier is advisory and improves as a skill over time; its hard part is training data (drills, exercises, simulation — real event data is scarce).

**The second brain.** Taken together, these make the kit a cognitive aid: it fuses and triages the flood an operator faces — radio chatter, the shared picture, alerts, sensor data, the live conversation — and surfaces what matters, so the human isn't parsing every channel at once. Reducing overload is the real value.

**Boundaries.** This layer informs; it never decides. It can suggest de-escalation and flag that an encounter is escalating, but it never recommends, authorizes or directs force — that judgment is the officer's alone. An escalation flag is an alert to the human, not a determination, and the kit records that it was advisory. Reports and HQ requests are drafts a person reviews and sends. Medical guidance is vetted-protocol decision support from a curated, cited library — not model-generated — that supplements the officer's training and never replaces EMS. These are hard limits, not preferences.

## Signal sensing

### Partner signals (the kit's own devices)
Ultra-wideband ranging between bricks (indoors, tens of meters), LoRa signal strength (rough, outdoors), and GPS positions shared over the link.

### Presence sensing (other devices nearby)

**Idea:** phones and wearables emit Wi-Fi and Bluetooth signals even when idle. The two bricks and the car listen passively. A moving signal suggests a person moving; signals clustered together suggest a group.

**How it works:**
- Each brick records which signals it hears and how strong they are.
- Three receivers (two officers, the car) combine signal strengths into a rough area per device.
- The HUD and map show counts and areas, each with a confidence level.

**Accuracy limits:**
- Signals aren't people: one person may carry several devices; TVs, routers and cars transmit too; people without phones don't appear.
- Phones rotate their Wi-Fi and Bluetooth addresses, so one device can look like several and counts drift.
- Idle phones can stay quiet for minutes.
- Signal strength gives an area, not a point; indoors the error can be several rooms.

**Scope:** Wi-Fi and Bluetooth, receive-only; message contents are never captured. Cellular interception and fake cell towers are out — building or testing either is illegal without federal authorization, proof of concept or not.

**Design choices:** device identifiers are replaced with per-session codes, so the map shows counts and areas, not identities; every marker carries a confidence level.

## Audio log and chain of custody

Two different audio paths, easy to confuse:

- **The link** (feature 6): a deliberately framed message ("you, this is me ... over"). Only what the officer frames and sends goes to the partner, as text over the bandwidth-limited radio. See The link below.
- **The log** (feature 10): always on. The brick records continuous, full-fidelity audio locally and keeps 100% of it. Nothing is transmitted; it stays on the brick until offloaded.

**Why keep all of it:**
- feeds the local model a complete running transcript, so it can answer from anything heard during the shift
- a complete record for legal audit and after-action review, with no gaps to explain

**Storage is not the constraint.** Audio is small next to video: compressed speech is about 15–20 MB per hour, so an 8-hour shift is well under 200 MB and a 256 GB card holds months. Video would be the opposite; audio-only is cheap to keep in full.

**Tamper-evidence (the part reviewers care about).** For the log to hold up in an audit or in court, it has to be provably unaltered:
- audio is written append-only in short chunks
- each chunk is hashed, and each hash includes the previous one — a hash chain, so changing or deleting any chunk breaks every hash after it
- each chunk is signed with the brick's key and stamped with GPS-derived time
- the partner's brick and the car node receive the running hash (not the audio), anchoring the record externally so a lost or edited device is detectable

This is the cryptographic-chain idea sketched in `Binary.md` in this repo, applied to an evidence log.

**Offload:** with no network, the log lives on the brick until it docks — in the car or at the station — and syncs to long-term storage there. The car node can also pull audio when an officer is in range, so an officer-down event doesn't lose the record.

**Compute load:** running speech-to-text non-stop is a steady GPU and power draw. The wearable runs a light streaming transcriber for the live transcript, while the large model's queries go to the car node (see Tiered mesh architecture) — so the heavy work stays off the body.

**Officer-privacy note:** 100% retention and personal privacy pull against each other (breaks, personal calls). Departments usually allow a mute that itself leaves a logged, tamper-evident gap. Not a factor for the proof of concept; flagged because it always comes up.

## The link: proword send and stealth delivery

Sending is a deliberate radio-style pattern, not an open mic. The officer speaks the frame:

> "[Partner], this is [me]. [message]. Over."

The brick listens for that frame in the continuous audio, parses the addressee and the body, and treats "over" as send. The frame is what separates an intended transmission from everything else the mic hears: the always-on log records all audio, but only a framed message crosses the link. The push-to-talk button stays as a manual alternative.

**How it's spoken sets how it's received:**

| Spoken as | Partner receives |
|---|---|
| Normal or shouted | HUD subtitle + spoken aloud in the open-ear headphones |
| Whispered or mouthed | HUD text only, no audio (stealth) |

The HUD always shows subtitles for incoming messages (configurable: always / on request / off). The audio-or-silent choice rides as a one-bit flag with the message.

**What travels:** the bandwidth-limited link carries text, not audio — the transcript plus the delivery flag. In normal or shout mode the partner's brick speaks it with text-to-speech; in stealth mode it stays silent on the HUD. (A short compressed audio clip could follow later when a relay allows, but text plus text-to-speech is the baseline and fits LoRa.)

**Detecting how it was spoken:**
- Normal vs whisper is detectable from the signal, not just volume: whispered speech has no vocal-fold voicing, so its spectrum differs. A small on-device classifier labels whisper, normal or shout.
- The G2's built-in microphones do all the capture, including the quiet whisper path. "Subvocalized" here means barely-voiced, mouthed speech that still reaches the mic — not truly silent articulation, which only EMG sensors could catch and which is out of scope. How reliably the G2 mics catch a whisper in a loud scene is the thing to validate in testing.

**Prowords as a small grammar:** "over" (send), "out" (end), "say again" (repeat), plus a few status prowords, can be recognized by the same parser for hands-free control on top of plain messages.

**Scales past two:** in a pair the addressee is fixed, so the frame mainly marks intent to send. The same "[name], this is [name]" routing extends to a team later.

## Audio analytics

All of these ride on the existing capture and the Jetson — mostly loading another model, not new hardware (the one exception is flagged). The pattern: several small always-on detectors, with the large model invoked on demand.

**Real-time situational awareness**
- **Gunshot detection:** an impulsive-onset detector plus a small classifier separates shots from backfires, slams and fireworks. Caveat: the G2 mics clip above ~120 dB and a gunshot is 150+ dB, so you reliably detect the event but lose waveform detail on close shots.
- **Direction of arrival:** if the G2 is a multi-mic array, beamforming gives the bearing to a sound — "shots from your 2 o'clock." With two time-synced bricks, time-difference-of-arrival can localize the origin. The highest-value add; needs the G2 mic count and geometry.
- **Acoustic events:** one event classifier covers scream, glass break, siren and aggression/yelling, each raising an alert to the partner.
- **Duress keyword:** an always-on spotter for a distress word triggers the distress beacon silently, hands-free — operator-initiated, so human-in-the-loop.
- **Own-voice and partner-voice ID:** speaker embeddings confirm the wearer is the one speaking (so the proword trigger only fires for them) and recognize the partner.

**After-action review (log enrichment, not live)**
- **Round counting and rate of fire:** counting detected shots is reliable for single and slow fire but degrades with rapid or automatic fire, reverb and mic saturation. Its value is the reviewed record, not a live count. A weapon-mounted IMU would be the robust path if live counts were ever needed.
- **Speaker diarization:** labels the audio log by speaker, so the transcript shows who said what.

**GPS-denied positioning aid (experimental)**

Correlate heard aircraft with their own broadcasts to bound your location on the map:

- Aircraft broadcast GPS position and altitude on 1090 MHz (ADS-B). A small onboard software-defined radio (RTL-SDR) receives these directly from the aircraft — no internet, no flight-tracking service — so it stays off-grid, the same as GPS reception.
- A passing aircraft's sound arrives delayed and Doppler-shifted. The received-frequency curve is a characteristic S-shape whose inflection marks closest approach and whose steepness encodes your distance from the aircraft's ground track (the range-vs-time is a hyperbola). Since the track is known from ADS-B, fitting the acoustic curve solves for a band of possible positions. Several overflights over a few minutes intersect into a generous area.
- Alternatively, a bearing to the aircraft (from mic-array direction-of-arrival) plus its known position gives a line to you; two bearings give a fix.
- Limits: needs aircraft overhead (good over cities and flight corridors, nothing in empty country), coarse (hundreds of meters to kilometers, tightening with more overflights), intermittent, and easier in a quiet moment. It bounds dead-reckoning drift; it does not replace GPS. This is "signals of opportunity" navigation, a recognized GPS-denied approach.

**Considered and parked**
- **Active echolocation:** emitting chirps to map a space breaks the stealth posture and the hardware isn't suited to it. Passive room-size-from-reverberation is a coarse cousin, low priority.
- **Airplane noise alone, without ADS-B:** sound by itself can't locate you — the aircraft broadcasts are what make the method above work.
- **Voice-stress or emotion as fact:** unreliable; not treated as evidence.

**Shared caveats:** gunshots clip consumer mics (detect the event, not the fine detail); the few always-on guardians compete for the wearable's GPU, while heavier skills and the large model run on the car node when invoked (see Tiered mesh architecture).

## Why not just a phone

Three separate things, often confused. Presence sensing needs all three, and a phone gives you none of the deeper two:

| Mechanism | What it changes | Enables device sensing? |
|---|---|---|
| Sideloading | How an app is installed | No — same sandbox, same APIs |
| Custom OS + root | Removes the OS sandbox | Partly — low-level access, still bounded by the chip |
| Chipset firmware | What the radio hardware will do | Yes — this is what enables monitor mode |

The brick collapses all three into one device you own: its Wi-Fi hardware and driver are chosen for monitor mode, there's no sandbox, and you load whatever software you like.

## Power and thermal (the main challenge)

A Jetson running a language model plus several radios draws real watts and makes heat. On a worn device that means a sizable, hot-swappable battery so a shift never dies mid-call, and a thermal design that doesn't cook against the vest. The tiered mesh is the real relief: move the large model to the car node and the wearable runs a lighter board, with far less power and heat on the body (see Tiered mesh architecture).

For the proof of concept: demo on the bench with a large battery and active cooling, and document the wearable power and thermal budget as the known engineering problem. A measured budget reads better than a hand-wave.

## Testing and metrics

- **Ground truth:** place your own phones, watches and earbuds at known spots, indoors and outdoors. Known positions are the only way to measure accuracy.
- **Measure:** location error in meters (partner ranging and presence), count accuracy against the known devices, detection range, alert latency, local-model response time, power draw per subsystem, and audio-log storage per shift.
- **Integrity:** confirm the hash chain detects any edit or deletion, and that the car or partner anchor catches a tampered or missing log.
- **Stealth path:** measure how reliably the G2 mics separate whisper from normal speech and catch a whisper in a loud scene, since the kit relies on them alone.
- **Threat sounds:** gunshot detection rate and false alarms against recorded impulsive sounds; direction-of-arrival error if the mic array supports it.
- **Positioning aid:** the area size the aircraft method returns, and whether the true position falls inside it, across overflights.
- **Demo:** split screen — the scene on one side, the officer's HUD/map on the other — showing partner positions, presence areas and alerts as they happen.

## Before real-world use

Not a factor for the proof of concept. Kept short because reviewers in this field look for it.

- Criminal justice information (plate, name, records) needs FIPS-validated encryption, which off-the-shelf LoRa encryption isn't.
- Logs and transcripts can become public records and evidence; a 100% audio log makes that larger.
- Continuous audio recording: two-party-consent and wiretap laws in some states restrict recording private conversations; departments set mute and retention rules.
- Surveillance law: sensing into homes (Kyllo v. United States, 2001), collecting device identifiers (pen register rules, state laws), city approval of new surveillance technology.
- Communications monitoring: intercepting or recording others' radio traffic is limited by wiretap and interception law even when unencrypted; investigative use needs proper authority.
- Officer health data; department approval for on-duty gear.

## What gets built

Everything exists except the integration:

- brick software on the Jetson: ties together the radios, presence fusion, partner ranging, alerts, status, voice pipeline and the offline model
- the continuous audio log: capture, local transcription, and the tamper-evident hash-chain store with external anchoring
- the audio-analytics models: gunshot and event detection, direction-of-arrival, speaker ID, and the ADS-B acoustic positioning aid
- the skill platform: voice-intent routing (partner vs kit vs ambient), the skill registry and interface, and dispatch of results to the HUD and headphones
- the Wi-Fi/Bluetooth monitor firmware and the three-receiver fusion math
- the glasses HUD layouts, the proword send parser, the whisper/normal/shout classifier, and the text-to-speech delivery
- a radio, relay and sensor setup for the patrol car
- an optional phone app for setup and map display

## Development roadmap

Aspirational, not committed — the arc from the POC to the full vision. Each phase stands on its own and could be a stopping point or a demo. The real-world legal and certification gates live in the later phases; the early ones are portfolio-buildable as they stand. For a portfolio, each phase is its own artifact, each more impressive than the last.

**The arc:** POC → mature link → onto the brick → skill platform → guardians and senses → shared picture → positioning and autonomy → hardening and deployment → horizon.

**Phase 0 — Proof of concept** (the MVP above)
Audio logging and partner messaging on two laptops over an emulated LoRa link. Proves the evidence log and the off-grid link.

**Phase 1 — The link, matured**
Stealth whisper routing; message reliability under packet loss (acknowledgements, retries, store-and-forward); the preset status codes; the first multi-bearer failover (LoRa plus Wi-Fi) over a bearer-independent message layer (see Adaptive radio and routing). Proves the protocol holds up under real constraints.

**Phase 2 — Onto the brick**
Move the pipeline to a Jetson, a real LoRa node, and the G2 glasses with headphones. Settle the power and thermal budget and the G2 SDK. The first genuinely worn demo.

**Phase 3 — The skill platform**
The voice router (partner / kit / ambient), the skill registry, and the first invoked skills (offline reference lookup, position readout). The local model arrives here — the jump to the Orin NX 16GB. Turns the kit from a radio into an assistant.

**Phase 4 — Guardians and senses**
Always-on distress beacon (officer-down), separation and link-loss alerts; gunshot and threat-sound detection with direction-of-arrival; presence sensing (Wi-Fi/Bluetooth sensor board); UWB indoor partner ranging. The kit starts watching the officer's back on its own.

**Phase 5 — The shared picture**
Fuse both officers' positions, presence and alerts into one common operating picture on every HUD. Add the patrol-car node (relay, third sensor, charging), scale past two into a team mesh, and emit Cursor-on-Target (CoT) so the picture plugs into ATAK and the wider defense ecosystem.

**Phase 6 — Positioning and autonomy**
The ADS-B acoustic positioning aid; a full GPS-denied position estimate fusing IMU dead-reckoning with acoustic and RF signals of opportunity. A proactive assistant that watches the picture and surfaces things unprompted ("partner stopped ninety seconds ago," "third siren — something big is forming") — advisory only, never acting on its own. This is the **second brain**: triaging the flood of incoming information and surfacing what matters (see Spells and the second brain).

**Phase 7 — Hardening and deployment**
FIPS-validated crypto (which unlocks carrying criminal-justice information over the link), key management and provisioning, external anchoring of the log at scale, ruggedization and hot-swap power, and bridges to agency radio, dispatch/CAD and body cameras. Where the real-world legal and certification gates are met.

**Horizon — further daydreams**
- **Incident reconstruction:** replay an incident from the synchronized multi-node logs — audio, positions, shots and alerts on one timeline — for after-action review, training and court.
- **Cross-shift analytics:** patterns across many logs, for training and risk insight, with the privacy guardrails that implies.
- **Other domains:** the platform is domain-agnostic; the skills are the domain layer. Swap the reference set and sensors and it serves search-and-rescue, firefighting (building layouts, hazmat), wilderness teams, event security, or military fireteams.
- **Self-healing tactical mesh:** fixed and vehicle nodes become infrastructure with dynamic routing — a private, off-grid network that stands up wherever the team goes. (The off-grid mesh of `Binary.md`, in tactical form.)
- **Optional edge-vision branch:** a camera (body-cam or a separate sensor) adds object and person detection, closing the loop to the original edge-CV concept. This branch is also where **weapon identification** (guns, blades) lives. Kept optional and flagged, because the G2's no-camera choice was deliberate for privacy and optics.

## Open questions

- **Jetson model per tier:** a light Orin Nano on the wearable and an Orin NX/AGX on the car node, or a different split?
- **Glasses SDK:** does the Even Realities G2 expose its mic stream and HUD to third-party software enough to build on? This is now the main G2 unknown.
- **Live voice:** is transcribed voice enough, or is live voice needed? Encrypted live voice needs a higher-bandwidth radio than LoRa.
- **GPS:** it only receives, so it needs no network. Does it count as an outside resource?
- **Onboard SDR:** add an RTL-SDR, or leave it out? It enables both the acoustic positioning aid and communication monitoring; it adds a little weight and an antenna.
- **Spell lexicon:** which incantations map to which skills, fixed or agency-customizable, and kept distinct from the partner proword frame and ambient speech?
- **Weapon-ID camera:** weapon identification needs a camera (the optional edge-vision branch). Add one (body-cam or car-node camera), or leave weapon ID out?
- **HQ formats:** confirm the exact request formats the agency's 911/dispatch and radio accept (CAD codes, NG911/NENA, P25 data), so the kit composes to them. Delivery uses the existing radio, so no new bridge is needed.
- **Medical protocol and sign-off:** which protocol sets for the offline library — trauma (TCCC/TECC) and medical (first-responder/BLS, AHA CPR/AED, naloxone) — and who (a medical director) vets and signs them off?
- **Distress-beacon timeout:** how long unresponsive before it broadcasts, and how does the operator cancel a false trigger?
- **Repository sourcing:** which reference sets go in the offline library, and who keeps them current and authoritative?
- **Bearer set and policy:** which radios the wearable and car node carry, and the selection policy (how range, bandwidth, power, stealth and reliability are weighed) for choosing among them.
- **Monitoring scope and law:** which bands and traffic the environmental monitor covers, and the legal process for any investigative use (wiretap and interception limits).
- **Skill split:** confirm which capabilities are always-on guardians vs verbally invoked (draft in Operator skills).
- **Capability discovery:** how do nodes advertise compute, storage and bandwidth, and how does the wearable choose where to offload?
- **Local vs offloaded split:** confirm which functions must stay on the wearable (critical, instant) vs may offload (heavy, latency-tolerant).
- **Wearable form:** belt/vest, helmet counterweight, or both depending on role?
- **Portfolio:** which role is this aimed at? The POC is Python (fastest to deliver); a later edge build could move hot paths to C++/TensorRT, which the target role would decide.

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11-29 | Use case is a pair of police partners | Set by the project owner |
| 2026-11-29 | The kit supplements agency radio and dispatch, never replaces them | Officer safety; the radio's emergency button stays official |
| 2026-11-29 | Add signal sensing: partner ranging, plus passive presence sensing | Requested by the project owner |
| 2026-11-29 | Presence sensing is Wi-Fi and Bluetooth only, receive-only, no cellular | Cellular interception and fake cell towers are illegal to build or test without federal authorization |
| 2026-11-29 | Portfolio proof of concept; legal review is not a gate | Set by the project owner |
| 2026-11-29 | Architecture is a dedicated brick, not a phone; Jetson Orin compute | A phone can't do monitor-mode signal sensing; the brick owns the full stack |
| 2026-11-29 | Interface is Even Realities G2 glasses plus open-ear headphones; phone is an optional liaison | Hands-free HUD and audio; no camera avoids recording-law issues |
| 2026-11-29 | Audio log is continuous and kept 100% on the brick, separate from the push-to-talk link | Complete record for the AI, legal audit and after-action review |
| 2026-11-29 | Audio log is tamper-evident: signed hash chain, externally anchored to the partner and car | Must be provably unaltered for audit and court |
| 2026-11-29 | Sending uses a radio-proword frame ("you, this is me ... over"); the frame is the send trigger | Deliberate, hands-free send; separates a message from the always-on log |
| 2026-11-29 | How a message is spoken sets how it is received: normal/shout to audio, whisper/mouthed to HUD text only | Stealth tactical coordination |
| 2026-11-29 | The G2's built-in microphones are the only audio input; no contact mic, no EMG | The G2 mics are sufficient, whisper path included; keeps the kit simple. True silent subvocal is out of scope |
| 2026-11-29 | Round counting is for after-action review, not real-time use | Overlapping fire, reverb and mic saturation make live counts unreliable; the value is the reviewed record |
| 2026-11-29 | Add an acoustic positioning aid: correlate heard aircraft with locally received ADS-B to bound location when GPS is denied; needs an onboard SDR | Signals-of-opportunity GPS-denied aid, received off-grid |
| 2026-11-29 | The kit is a voice-invoked skill platform: always-on guardians plus on-demand skills, routed by the local model | Matches how an officer works, and spins up heavy skills only when needed |
| 2026-11-29 | MVP is audio logging + partner messaging; everything else is deferred | A minimum slice that proves the off-grid link and the evidence log |
| 2026-11-29 | Prove the MVP in software on commodity devices (laptops or phones); mock the LoRa link with a throttled local channel | No hardware spend to demonstrate; a funder pays for the Jetson, LoRa and glasses once the software is shown |
| 2026-11-29 | Record an aspirational phased roadmap from POC to full deployment | Keeps the long vision while the MVP stays small; each phase is a demo |
| 2026-11-29 | Architecture is a tiered mesh: a small always-on wearable, a powerful car node, and opportunistic devices; heavy work offloads to the most capable reachable node with graceful degradation | A mobile off-grid network that grows with whatever compute is nearby, without ever losing the essentials; also moves the heavy compute off the body |
| 2026-11-29 | Verbally-invoked skills are cast as "spells" — magic-word incantations in an extensible, agency-customizable lexicon | Memorable, a reliable distinct trigger, fast under stress, shared team vocabulary |
| 2026-11-29 | Add a perception/analysis layer (weapon ID, behavior/speech analysis, report drafting, HQ requests) and composite spells (e.g. faerie fire) that highlight known threats | Turns the kit into a second brain that triages the operator's incoming information |
| 2026-11-29 | The analysis layer is advisory only: it never recommends, authorizes or directs force; reports and HQ requests are human-reviewed drafts | Use-of-force judgment stays with the officer; accountability and trust |
| 2026-11-29 | HQ requests use the formats existing 911/dispatch and agency radio already handle; delivery rides the existing radio, not a new bridge | The link to HQ already exists; the mesh only adds the off-grid officer-to-officer layer |
| 2026-11-29 | Add a "listener" skill: surface a non-English speaker's intent as single words or phrases on request, short of full translation | Fast, low-cost basic understanding and de-escalation across a language barrier, even with partial language coverage |
| 2026-11-29 | Add guided emergency care ("spare the dying"): hands-free guidance for trauma and common medical emergencies from vetted protocols, in plain officer terms; the operator sends the EMS request, the kit drafts it | Covers what officers actually meet; content curated and cited, not model-generated, and never replaces EMS |
| 2026-11-29 | Human-in-the-loop: the kit never takes decisive action on its own; everything is operator-invoked and operator-sent. Sole exception: a distress beacon if the operator is incapacitated | A tool to improve performance and survivability, not to operate; accountability stays with the human |
| 2026-11-29 | Add a broad offline knowledge repository (law, policy, manuals, troubleshooting, ballistics, weapon ID and capabilities, history), cited | Informs in-the-moment decisions, accurate reporting and theory validation, offline |
| 2026-11-29 | Messaging rides a bearer-independent layer: an agent assesses the available radios, pivots to the best, and routes to the target by the best path (automatic PACE, delay-tolerant) | Keeps connections alive over whatever radios are in reach, with no infrastructure; security survives bearer pivots |
| 2026-11-29 | Add communication monitoring ("clairaudience"): triage the operator's own radio traffic (directed-at-us vs overheard) and passively monitor open, unencrypted comms nearby | Cuts the radio noise to what matters, and supports low-key situational awareness; receive-only, unencrypted only, advisory |
| 2026-11-29 | MVP/POC scope refined: capture, transcribe, parse, label relevant details, secure, and active-listen proword messaging between partners; no spell/magic layer, comms protocol only | The buildable slice and the base for spec-driven development; the parse-and-label groundwork serves later skills |
| 2026-11-29 | POC built in Python, chosen for fastest delivery; performance-critical work runs in native libraries (faster-whisper/CTranslate2, hashlib, cryptography) | Fastest path to a working demo with no runtime penalty where it matters; a later Jetson build can move hot paths to C++/TensorRT |
| 2026-12-16 | Add "hunter's mark": designate and track a quarry by RF fingerprint and/or a trainable behavioral (motion) pattern; gradient-and-contain pursuit with last-seen prediction | Turns a lost pursuit into a bounded search; value is search-space collapse, not a pinpoint; advisory, device/behavior not person, never a force cue |
| 2026-12-16 | The fundable artifact is a scoped two-phone demo: real BLE gradient tracking + the hunter's-mark UX + the behavioral classifier on labeled scenario data, honest about what is live vs simulated | Phones can't do the wide passive sensing (the reason for the brick), but can honestly show the concept and value to elicit funding for the real hardware build |
| 2026-12-16 | MVP redefined as a funding demo: foundation (capture, background secure log, transcribe, P2P messaging) plus feature adds (A1 vocal control + TTS, A2 trauma assistant, A3 intent translation, A4 hunter's mark), built one at a time | Start from the working old MVP and iterate; each add is independently demoable and strengthens the pitch |
| 2026-12-16 | Architecture spine is an always-on listening app: one capture loop feeds the background secure log, the transcript, and a three-intent router (partner / kit / ambient) | Vocal control needs the to-the-kit intent, so the skill router is now in the MVP — supersedes the earlier two-intent, no-voice-layer MVP |
| 2026-12-16 | Iterate in Python on laptops (phone stand-in); port to a native always-on phone app once the feature set is locked; the Link abstraction makes the P2P swap clean | Fastest iteration on the existing scaffold; the real-phone native build is a later port unless the pitch requires phones sooner |
