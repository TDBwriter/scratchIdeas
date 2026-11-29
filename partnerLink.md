# Partner Link

Planning notes for a portfolio proof of concept. Nothing here is implemented yet.

## Goal

A worn kit that keeps two police partners linked and aware of their surroundings: each other's location, status, alerts, short messages, and signs of other people nearby. It works without outside resources: no AI services, no cellular or internet, no dependence on agency radio coverage.

In the scenario, the kit adds to the agency radio and dispatch rather than replacing them.

## When it matters

- **Radio dead zones:** basements, large buildings, rural areas
- **Busy channels:** partner-to-partner traffic stays off the dispatch channel
- **Separation:** foot pursuits, building searches, split perimeters
- **Outages:** disasters, cell or network failures

## What it must do

| # | Feature | What it does | Priority |
|---|---|---|---|
| 1 | Partner location | Outdoors: GPS position shared over the radio link. Indoors: distance and direction to the partner by ultra-wideband ranging between phones | 1 |
| 2 | Presence sensing | Detects nearby phones and wearables by their Wi-Fi and Bluetooth signals, and maps rough counts and areas (see Signal sensing) | 1 |
| 3 | Separation alert | Warns both partners when they're farther apart than a set distance, or when the link drops | 1 |
| 4 | Officer-down alert | Manual button, or automatic on a fall or no movement. The partner gets a vibration alert and the last known location | 1 |
| 5 | Quick status | Preset codes sent with a button press, such as on scene, in pursuit, need backup, all clear | 1 |
| 6 | Short messages | Push-to-talk voice, transcribed on the device, shortened to fit the link, then read aloud to the partner | 2 |
| 7 | Silent mode | Vibration patterns on the watch for status and the partner's direction | 2 |
| 8 | Offline reference | A local model answers from documents stored on the phone (statutes, department policy, hazmat guide, first aid) and quotes the source text | 3 |
| 9 | Offline translation | Basic two-way translation with residents, on the device | 3 |

## Kit (per officer)

| Item | Existing tech | Role |
|---|---|---|
| Phone | Phone with ultra-wideband (iPhone 11 or newer) | Compute, offline maps, indoor partner ranging, the app |
| Radio node | LoRa node running Meshtastic, worn high on the vest | Encrypted link in the license-free 915 MHz band, ranging into kilometers |
| Sensor board | ESP32-class board with Wi-Fi and Bluetooth (some LoRa boards include one) | Listens for nearby devices for presence sensing |
| Watch | Smartwatch | Vibration alerts, status buttons, fall and no-motion sensing |
| Push-to-talk button | Bluetooth button | Voice messages without handling the phone |
| Audio | Earpiece (see open questions) | Hears partner messages |

**Patrol car:** a higher-power radio node with a roof antenna and a sensor board, powered by the car. It relays between partners, extends range, adds a third listening point for presence sensing, and charges the kit.

## Signal sensing

### Partner signals (the kit's own devices)

- **Distance and direction between partners:** ultra-wideband ranging between phones (indoors, tens of meters), radio signal strength on the LoRa link (rough, outdoors), and GPS positions shared over the link.

### Presence sensing (other devices nearby)

**Idea:** phones and wearables give off Wi-Fi and Bluetooth signals even when idle. Sensors on both officers and in the car pick them up passively. A moving signal suggests a person moving. Several signals close together suggest a group.

**How it works:**
- Each sensor records which signals it hears and how strong they are.
- With three receivers (two officers and the car), the strengths combine into a rough area for each signal.
- The map shows counts and rough areas, each with a confidence level.

**Hardware:** phones can't do the listening, because iPhone and Android don't let apps hear other devices' Wi-Fi traffic. Each officer and the car carry a sensor board instead.

**Accuracy limits:**
- Signals aren't people. One person may carry a phone, a watch and earbuds. TVs, routers and cars also transmit. People without phones don't show up at all.
- Phones change their Wi-Fi and Bluetooth addresses, so one device can look like several and counts drift.
- Locked or idle phones can stay quiet for minutes.
- Signal strength gives an area, not a point. Walls and bodies weaken signals, so indoors the error can be several rooms.
- A cluster might be a group of people, or a set of smart-home devices.

**Scope:**
- Wi-Fi and Bluetooth, receive-only. Message contents are never captured.
- Out of scope: cellular interception and fake cell towers. Building or testing either is illegal without federal authorization, proof of concept or not.

**Design choices:**
- Device identifiers are replaced with per-session codes, so the map shows counts and areas, not whose device is whose.
- Every presence marker carries a confidence level.

## Testing and metrics

- **Ground truth:** place your own phones, watches and earbuds at known spots in a controlled space, indoors and outdoors. Known positions are the only way to measure accuracy.
- **Measure:** location error in meters (partner ranging and presence), count accuracy against the known devices, detection range, alert latency, and battery life over a shift.
- **Demo:** a split screen with the scene on one side and the live map on the other, showing partner positions, presence areas and alerts as they happen.

## Design constraints

- **Agency radio stays primary** in the scenario. The kit complements it.
- **Gear load:** little added weight, and nothing extra to hold.
- **Push-to-talk only:** the kit never listens continuously. This also saves battery.
- **Keys per shift:** partners pair in person at the start of a shift (for example, by scanning a QR code in the car), and the keys expire at the end of it.

## Before real-world use

Not a factor for the proof of concept. Kept short because reviewers in this field look for it.

- Criminal justice information (plate, name and records results) needs FIPS-validated encryption, which off-the-shelf LoRa encryption isn't.
- Logs and transcripts can become public records and evidence.
- Surveillance law: sensing into homes (Kyllo v. United States, 2001), collecting device identifiers (federal pen register rules, state laws), and city approval of new surveillance technology.
- Officer health data, and department approval for on-duty gear.

## What gets built

Everything above exists except the glue:

- a phone app that ties together the radio, indoor ranging, presence map, alerts, status codes and voice messages
- sensor firmware that reports what each board hears, and the logic that combines three receivers into areas
- a watch companion for vibration alerts, status buttons, and fall and no-motion detection
- a radio, relay and sensor setup for the patrol car

## Open questions

- **Voice:** is voice turned into text enough, or is live voice needed? Encrypted live voice needs a higher-bandwidth radio than LoRa.
- **Phone:** iPhone or Android? Indoor partner ranging is strongest on iPhone; the military mapping app ATAK runs on Android.
- **Audio:** share the officer's existing radio earpiece, or use a separate one?
- **GPS:** it only receives, so it needs no network. Does it count as an outside resource?
- **Portfolio:** which role is this aimed at, and in which main language? That decides which parts to build in depth.

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11-29 | Use case is a pair of police partners | Set by the project owner |
| 2026-11-29 | The kit supplements agency radio and dispatch, never replaces them | Officer safety, and the radio's emergency button stays the official one |
| 2026-11-29 | Add signal sensing: partner ranging, plus passive presence sensing of other devices | Requested by the project owner |
| 2026-11-29 | Presence sensing uses Wi-Fi and Bluetooth only, receive-only, no cellular | Cellular interception and fake cell towers are illegal to build or test without federal authorization |
| 2026-11-29 | This is a portfolio proof of concept; legal review is not a gate | Set by the project owner. Real-world deployment points stay as a short note |
