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
| 6 | Voice messages | Push-to-talk through the glasses mic, transcribed on the brick, shortened to fit the link, read aloud to the partner | 2 |
| 7 | Offline reasoning | The brick's local model answers from documents it stores (statutes, policy, hazmat, first aid) and quotes the source | 2 |
| 8 | Silent mode | HUD-only and vibration cues, no audio | 2 |
| 9 | Offline translation | Basic two-way translation with residents, on the brick | 3 |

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
- **Measure:** location error in meters (partner ranging and presence), count accuracy against the known devices, detection range, alert latency, local-model response time, and power draw per subsystem.
- **Demo:** split screen — the scene on one side, the officer's HUD/map on the other — showing partner positions, presence areas and alerts as they happen.

## Before real-world use

Not a factor for the proof of concept. Kept short because reviewers in this field look for it.

- Criminal justice information (plate, name, records) needs FIPS-validated encryption, which off-the-shelf LoRa encryption isn't.
- Logs and transcripts can become public records and evidence.
- Surveillance law: sensing into homes (Kyllo v. United States, 2001), collecting device identifiers (pen register rules, state laws), city approval of new surveillance technology.
- Officer health data; department approval for on-duty gear.

## What gets built

Everything exists except the integration:

- brick software on the Jetson: ties together the radios, presence fusion, partner ranging, alerts, status, voice pipeline and the offline model
- the Wi-Fi/Bluetooth monitor firmware and the three-receiver fusion math
- the glasses HUD layouts and the push-to-talk audio pipeline
- a radio, relay and sensor setup for the patrol car
- an optional phone app for setup and map display

## Open questions

- **Jetson model:** Orin Nano (cheaper, lighter) or Orin NX (more compute for a larger local model)?
- **Glasses:** confirm Even Realities G2, and whether its HUD and mic are open enough to build on.
- **Live voice:** is transcribed voice enough, or is live voice needed? Encrypted live voice needs a higher-bandwidth radio than LoRa.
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
