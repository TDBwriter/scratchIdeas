# Partner Link

Planning notes for a portfolio proof of concept. Nothing here is implemented yet.

## Goal

A worn edge node that keeps two police partners linked and aware of their surroundings: each other's location, status, alerts, short messages, and signs of other people nearby. It runs entirely on the officer, with no outside resources: no AI services, no cellular or internet, no dependence on agency radio coverage.

A dedicated device (the **brick**) does the compute and the radio work. Glasses and headphones are the officer's interface. A phone is an optional liaison, not the core.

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

**Why a dedicated brick instead of a phone.** Phones can't do the signals work. iPhone and Android sandbox every app and never expose Wi-Fi monitor mode, so an app can't survey nearby devices however it's installed. The brick owns the whole stack down to the antenna: full monitor mode, dedicated AI compute, and radios chosen for the job. See "Why not just a phone" below.

## The brick

Target: **NVIDIA Jetson Orin Nano or Orin NX**. Enough GPU and NPU to run a quantized local language model, Whisper speech-to-text, and the sensor-fusion math at once, with CUDA support that most edge AI tooling already targets.

| Subsystem | Part class | Job |
|---|---|---|
| Compute | Jetson Orin Nano / NX | Local language model, speech-to-text, sensor fusion, the map |
| Partner link | LoRa node (Meshtastic) | Encrypted officer-to-officer data in the 915 MHz band, km range |
| Presence sensing | Wi-Fi NIC in monitor mode (Atheros / MediaTek) + Bluetooth sniffer | Hears nearby devices; full monitor mode, since the brick owns the driver |
| Partner ranging | Ultra-wideband module | Indoor distance and direction to the partner |
| Position | GPS receiver + IMU | Location outdoors; dead-reckoning when GPS drops |
| Power | Hot-swappable battery pack | Runs a shift; the main engineering challenge (see Power and thermal) |
| Case | Rugged worn enclosure | Protects the board, manages heat, mounts to the vest |

**Patrol car:** a mains-powered node with a roof antenna and its own Wi-Fi/Bluetooth sensor. It relays the LoRa link to extend range, adds a third listening point for presence sensing, and charges bricks and batteries.

## Worn interface

- **Glasses (HUD + microphone):** reading "G2" as the Even Realities G2. The HUD shows partner direction and distance, status codes, presence markers and short messages. The microphone feeds push-to-talk into the brick. The G2 has no camera, which avoids the recording-law and optics problems camera glasses bring. *Confirm the exact model.*
- **Open-ear headphones:** bone-conduction or open-ear, so the officer hears the AI and the partner while keeping both ears on the street.
- **Contact microphone:** a bone-conduction or throat contact mic (glasses temple or earpiece) captures the officer's own quiet and whispered speech with high noise rejection, for stealth messaging and clean voice capture. The glasses' air mic still records the scene for the log.

## The phone (optional liaison)

Not load-bearing. Nothing depends on it. When present, it provides:

- setup and config on a real screen (pairing, loading maps, settings)
- a larger map display on demand
- optional backhaul: if cell or Wi-Fi happens to be available, the phone can bridge it; the kit never relies on this

## What it must do

| # | Feature | What it does | Priority |
|---|---|---|---|
| 1 | Partner location | Outdoors: GPS shared over the LoRa link. Indoors: ultra-wideband distance and direction to the partner | 1 |
| 2 | Presence sensing | Hears nearby phones and wearables by Wi-Fi and Bluetooth, maps rough counts and areas (see Signal sensing) | 1 |
| 3 | Separation alert | Warns both partners when they're too far apart, or when the link drops | 1 |
| 4 | Officer-down alert | Manual button, or automatic on a fall or no movement; partner gets a HUD and vibration alert with last location | 1 |
| 5 | Quick status | Preset codes sent with a button press (on scene, in pursuit, need backup, all clear) | 1 |
| 6 | Voice messages | Spoken in radio-proword form ("you, this is me ... over"); the frame itself sends. Normal or shouted speech is spoken aloud to the partner; whispered or subvocalized speech arrives as HUD text only (stealth). See The link | 1 |
| 7 | Offline reasoning | The brick's local model answers from documents it stores (statutes, policy, hazmat, first aid) and quotes the source | 2 |
| 8 | Silent mode | HUD-only and vibration cues, no audio | 2 |
| 9 | Offline translation | Basic two-way translation with residents, on the brick | 3 |
| 10 | Audio log | Continuous full-fidelity audio recorded and kept on the brick (100%), tamper-evident, for AI context, legal audit and after-action review | 1 |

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

**Compute load:** running speech-to-text non-stop is a steady GPU and power draw that competes with the local model. This favors the Orin NX 16GB: headroom to transcribe continuously and answer queries at once. A lighter streaming model can do the live transcript, with the larger model reserved for questions.

**Officer-privacy note:** 100% retention and personal privacy pull against each other (breaks, personal calls). Departments usually allow a mute that itself leaves a logged, tamper-evident gap. Not a factor for the proof of concept; flagged because it always comes up.

## The link: proword send and stealth delivery

Sending is a deliberate radio-style pattern, not an open mic. The officer speaks the frame:

> "[Partner], this is [me]. [message]. Over."

The brick listens for that frame in the continuous audio, parses the addressee and the body, and treats "over" as send. The frame is what separates an intended transmission from everything else the mic hears: the always-on log records all audio, but only a framed message crosses the link. The push-to-talk button stays as a manual alternative.

**How it's spoken sets how it's received:**

| Spoken as | Partner receives |
|---|---|
| Normal or shouted | HUD subtitle + spoken aloud in the open-ear headphones |
| Whispered or subvocalized | HUD text only, no audio (stealth) |

The HUD always shows subtitles for incoming messages (configurable: always / on request / off). The audio-or-silent choice rides as a one-bit flag with the message.

**What travels:** the bandwidth-limited link carries text, not audio — the transcript plus the delivery flag. In normal or shout mode the partner's brick speaks it with text-to-speech; in stealth mode it stays silent on the HUD. (A short compressed audio clip could follow later when a relay allows, but text plus text-to-speech is the baseline and fits LoRa.)

**Detecting how it was spoken:**
- Normal vs whisper is detectable from the signal, not just volume: whispered speech has no vocal-fold voicing, so its spectrum differs. A small on-device classifier labels whisper, normal or shout.
- A contact or bone-conduction microphone (glasses temple or earpiece) captures the wearer's own quiet speech with high signal-to-noise and rejects ambient noise — needed to catch a whisper in a loud scene, and to separate the officer's voice from the environment. Added to the kit.
- True subvocalization (silent articulation, no sound) can't be caught by any microphone. It needs EMG sensors that read the muscle signals of silent speech (research-grade). A stretch goal with its own hardware; whisper via a contact mic covers most of the stealth need without it.

**Prowords as a small grammar:** "over" (send), "out" (end), "say again" (repeat), plus a few status prowords, can be recognized by the same parser for hands-free control on top of plain messages.

**Scales past two:** in a pair the addressee is fixed, so the frame mainly marks intent to send. The same "[name], this is [name]" routing extends to a team later.

## Why not just a phone

Three separate things, often confused. Presence sensing needs all three, and a phone gives you none of the deeper two:

| Mechanism | What it changes | Enables device sensing? |
|---|---|---|
| Sideloading | How an app is installed | No — same sandbox, same APIs |
| Custom OS + root | Removes the OS sandbox | Partly — low-level access, still bounded by the chip |
| Chipset firmware | What the radio hardware will do | Yes — this is what enables monitor mode |

The brick collapses all three into one device you own: its Wi-Fi hardware and driver are chosen for monitor mode, there's no sandbox, and you load whatever software you like.

## Power and thermal (the main challenge)

A Jetson running a language model plus several radios draws real watts and makes heat. On a worn device that means a sizable, hot-swappable battery so a shift never dies mid-call, and a thermal design that doesn't cook against the vest.

For the proof of concept: demo on the bench with a large battery and active cooling, and document the wearable power and thermal budget as the known engineering problem. A measured budget reads better than a hand-wave.

## Testing and metrics

- **Ground truth:** place your own phones, watches and earbuds at known spots, indoors and outdoors. Known positions are the only way to measure accuracy.
- **Measure:** location error in meters (partner ranging and presence), count accuracy against the known devices, detection range, alert latency, local-model response time, power draw per subsystem, and audio-log storage per shift.
- **Integrity:** confirm the hash chain detects any edit or deletion, and that the car or partner anchor catches a tampered or missing log.
- **Demo:** split screen — the scene on one side, the officer's HUD/map on the other — showing partner positions, presence areas and alerts as they happen.

## Before real-world use

Not a factor for the proof of concept. Kept short because reviewers in this field look for it.

- Criminal justice information (plate, name, records) needs FIPS-validated encryption, which off-the-shelf LoRa encryption isn't.
- Logs and transcripts can become public records and evidence; a 100% audio log makes that larger.
- Continuous audio recording: two-party-consent and wiretap laws in some states restrict recording private conversations; departments set mute and retention rules.
- Surveillance law: sensing into homes (Kyllo v. United States, 2001), collecting device identifiers (pen register rules, state laws), city approval of new surveillance technology.
- Officer health data; department approval for on-duty gear.

## What gets built

Everything exists except the integration:

- brick software on the Jetson: ties together the radios, presence fusion, partner ranging, alerts, status, voice pipeline and the offline model
- the continuous audio log: capture, local transcription, and the tamper-evident hash-chain store with external anchoring
- the Wi-Fi/Bluetooth monitor firmware and the three-receiver fusion math
- the glasses HUD layouts, the proword send parser, the whisper/normal/shout classifier, and the text-to-speech delivery
- a radio, relay and sensor setup for the patrol car
- an optional phone app for setup and map display

## Open questions

- **Jetson model:** Orin Nano (cheaper, lighter) or Orin NX (more compute for a larger local model)?
- **Glasses:** confirm Even Realities G2, and whether its HUD and mic are open enough to build on.
- **Live voice:** is transcribed voice enough, or is live voice needed? Encrypted live voice needs a higher-bandwidth radio than LoRa.
- **Stealth input:** is whisper via a contact mic enough, or is silent subvocal (EMG) wanted? EMG adds sensors and complexity.
- **GPS:** it only receives, so it needs no network. Does it count as an outside resource?
- **Portfolio:** which role is this aimed at, and in which main language? That decides which parts to build in depth.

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
| 2026-11-29 | How a message is spoken sets how it is received: normal/shout to audio, whisper/subvocal to HUD text only | Stealth tactical coordination |
