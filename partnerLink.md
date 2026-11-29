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

## Kit (per officer)

| Item | Existing tech | Role |
|---|---|---|
| Phone | Agency-issued or approved phone with ultra-wideband (iPhone 11 or newer) | Compute, offline maps, indoor partner ranging, the app |
| Radio node | LoRa node running Meshtastic, worn high on the vest | Encrypted link in the license-free 915 MHz band, ranging into kilometers |
| Watch | Smartwatch | Vibration alerts, status buttons, fall and no-motion sensing |
| Push-to-talk button | Bluetooth button | Voice messages without handling the phone |
| Audio | Earpiece (see open questions) | Hears partner messages |

**Patrol car:** a higher-power radio node with a roof antenna, powered by the car. It relays between partners, extends range and charges the kit.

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

## Open questions

- **Voice:** is voice turned into text enough, or is live voice needed? Encrypted live voice needs a higher-bandwidth radio than LoRa.
- **Phone:** iPhone or Android? Indoor partner ranging is strongest on iPhone; the military mapping app ATAK runs on Android.
- **Audio:** share the officer's existing radio earpiece, or use a separate one?
- **GPS:** it only receives, so it needs no network. Does it count as an outside resource?
- **Audience:** a pitch to an agency, a product idea, or a portfolio piece?

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11-29 | Use case is a pair of police partners | Set by the project owner |
| 2026-11-29 | The kit supplements agency radio and dispatch, never replaces them | Officer safety, and the radio's emergency button stays the official one |
