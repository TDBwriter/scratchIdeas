# Partner Link

Planning notes. Nothing here is implemented yet.

## Goal

A worn kit that keeps two police partners linked (location, status, alerts and short messages) without outside resources: no AI services, no cellular or internet, no dependence on agency radio coverage.

It adds to the agency radio and dispatch. It never replaces them.

## When it matters

- **Radio dead zones:** basements, large buildings, rural areas
- **Busy channels:** partner-to-partner traffic stays off the dispatch channel
- **Separation:** foot pursuits, building searches, split perimeters
- **Outages:** disasters, cell or network failures

## What it must do

| # | Feature | What it does | Priority |
|---|---|---|---|
| 1 | Partner location | Outdoors: GPS position shared over the radio link. Indoors: distance and direction to the partner by ultra-wideband ranging between phones | 1 |
| 2 | Separation alert | Warns both partners when they're farther apart than a set distance, or when the link drops | 1 |
| 3 | Officer-down alert | Manual button, or automatic on a fall or no movement. The partner gets a vibration alert and the last known location | 1 |
| 4 | Quick status | Preset codes sent with a button press, such as on scene, in pursuit, need backup, all clear | 1 |
| 5 | Short messages | Push-to-talk voice, transcribed on the device, shortened to fit the link, then read aloud to the partner | 2 |
| 6 | Silent mode | Vibration patterns on the watch for status and the partner's direction | 2 |
| 7 | Offline reference | A local model answers from documents stored on the phone (statutes, department policy, hazmat guide, first aid) and quotes the source text | 3 |
| 8 | Offline translation | Basic two-way translation with residents, on the device | 3 |
| 9 | Presence sensing | Detects other people's phones and wearables by their Wi-Fi and Bluetooth signals, and maps rough counts and areas (see Signal sensing) | Gated by legal review |

## Kit (per officer)

| Item | Existing tech | Role |
|---|---|---|
| Phone | Agency-issued or approved phone with ultra-wideband (iPhone 11 or newer) | Compute, offline maps, indoor partner ranging, the app |
| Radio node | LoRa node running Meshtastic, worn high on the vest | Encrypted link in the license-free 915 MHz band, ranging into kilometers |
| Watch | Smartwatch | Vibration alerts, status buttons, fall and no-motion sensing |
| Push-to-talk button | Bluetooth button | Voice messages without handling the phone |
| Audio | Earpiece (see open questions) | Hears partner messages |

**Patrol car:** a higher-power radio node with a roof antenna, powered by the car. It relays between partners, extends range and charges the kit.

## Signal sensing

Two kinds of signals, with very different rules.

### Partner signals (the kit's own devices)

- **Distance and direction between partners:** ultra-wideband ranging between phones (indoors, tens of meters), radio signal strength on the LoRa link (rough, outdoors), and GPS positions shared over the link.
- These stay inside the kit and raise no legal issues beyond the kit's own approval.

### Presence sensing (other people's devices)

**Idea:** phones and wearables give off Wi-Fi and Bluetooth signals even when idle. Sensors on both officers and in the car pick them up passively. A moving signal suggests a person moving. Several signals close together suggest a group.

**How it works:**
- Each sensor records which signals it hears and how strong they are.
- With three receivers (two officers and the car), the strengths combine into a rough area for each signal.
- The map shows counts and rough areas with a confidence level, never device identities.

**Hardware:** phones can't do this, because iPhone and Android don't let apps listen to other devices' Wi-Fi traffic. It needs a small sensor board (ESP32-class; some LoRa boards already include one) on each officer and in the car.

**Accuracy limits:**
- Signals aren't people. One person may carry a phone, a watch and earbuds. TVs, routers and cars also transmit. People without phones don't show up at all.
- Phones change their Wi-Fi and Bluetooth addresses, so one device can look like several and counts drift.
- Locked or idle phones can stay quiet for minutes.
- Signal strength gives an area, not a point. Walls and bodies weaken signals, so indoors the error can be several rooms.
- A cluster might be a family sheltering, a group of kids, or a set of smart-home devices.

**Legal limits (counsel signs off before any use):**
- **Cellular is out.** Decoding cell traffic or impersonating a cell tower (a cell-site simulator) is illegal without federal authorization, and federal policy requires a warrant to use one. This plan uses Wi-Fi and Bluetooth only.
- **Passive only.** Sensors never transmit to other people's devices and never capture message contents (federal wiretap law).
- **Homes and private spaces.** Courts may treat sensing into a home as a search (Kyllo v. United States, 2001), which needs a warrant or an emergency exception.
- **Device identifiers.** Federal pen register rules, and some state laws such as California's CalECPA, may require a court order to collect them.
- **Local approval.** Many cities require council approval before police adopt new surveillance technology.

**Safeguards built in:**
- Off by default, and turned on per incident.
- Device identifiers are never stored: they're replaced with codes that change every shift. Retention is set with the agency, with deletion at the end of the shift as the default.
- Presence is shown as a possibility with a confidence level, never as fact, and is never the only basis for entry or force.
- Each use is logged: time, place and legal basis.

## Constraints specific to policing

- **Criminal justice information:** plate, name and records results can't go over the link unless the encryption is FIPS-validated, which off-the-shelf LoRa encryption isn't. The link carries location, status and short tactical messages only.
- **Records and evidence:** transcripts and logs may be public records and discoverable evidence. What gets logged, where, and for how long is set with the agency.
- **Recording laws:** push-to-talk only. The kit never listens continuously, so it doesn't capture residents' conversations.
- **Agency radio stays primary:** the radio's emergency button remains the official emergency. The partner alert is in addition to it.
- **Gear load:** officers already carry a radio, shoulder mic and body camera. The kit must add little weight and nothing extra to hold.
- **Keys:** partners pair in person at the start of a shift (for example, by scanning a QR code in the car) and the keys expire at the end of it. With no network, a lost device can't be wiped remotely.
- **Officer health data:** heart rate and similar readings stay off by default.
- **Approval:** department policy and procurement sign-off before any on-duty use.

## What gets built

Everything above exists except the glue:

- a phone app that ties together the radio, indoor ranging, alerts, status codes and voice messages
- a watch companion for vibration alerts, status buttons, and fall and no-motion detection
- a radio and relay configuration for the patrol car
- sensor firmware and a map view for presence sensing, after legal review

## Open questions

- **Voice:** is voice turned into text enough, or is live voice needed? Encrypted live voice needs a higher-bandwidth radio than LoRa.
- **Phone:** iPhone or Android? Indoor partner ranging is strongest on iPhone; the military mapping app ATAK runs on Android.
- **Audio:** share the officer's existing radio earpiece, or use a separate one?
- **GPS:** it only receives, so it needs no network. Does it count as an outside resource?
- **Audience:** a pitch to an agency, a product idea, or a portfolio piece?
- **Presence sensing scope:** emergencies only (active threat, missing person, disaster search), or routine patrol too?
- **Jurisdiction:** which state? Device-data and surveillance laws vary a lot.

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11-29 | Use case is a pair of police partners | Set by the project owner |
| 2026-11-29 | The kit supplements agency radio and dispatch, never replaces them | Officer safety, and the radio's emergency button stays the official one |
| 2026-11-29 | Add signal sensing: partner ranging, plus passive presence sensing of other devices | Requested by the project owner; presence sensing is gated by legal review |
| 2026-11-29 | Presence sensing uses Wi-Fi and Bluetooth only, receive-only, no cellular | Cellular interception and cell-site simulators are illegal without federal authorization |
