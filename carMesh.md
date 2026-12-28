# carMesh: the car as a mobile mesh node

Status: idea only. No code yet. Open decisions are at the bottom.

## Goal

A car that carries messages through an off-grid mesh. It stores messages and passes them along when it meets another node. Open broadcasts reach anyone nearby. Direct messages are encrypted so only the recipient can read them. This follows the network in `Binary.md`.

## Build on existing projects

- **Reticulum** (Python): encrypted mesh over LoRa, Wi-Fi, serial, or TCP. Each node has a key pair. Closest match to the goal.
- **Meshtastic**: LoRa mesh on cheap ESP32 or nRF boards, open protocol, phone apps.
- **batman-adv or Babel**: routing for Wi-Fi ad-hoc or 802.11s mesh, if IP traffic is needed.
- **Briar**: offline messaging over Bluetooth and Wi-Fi.

## Hardware

- **Easiest:** Meshtastic-compatible ESP32 LoRa board with GPS and battery. Roughly $30–60.
- **More flexible:** Raspberry Pi with a LoRa HAT, GPS module, and Wi-Fi adapter. Check the adapter supports ad-hoc or 802.11s before buying. Roughly $100–200.
- **Power:** Automotive-rated 12V-to-5V converter with ignition sensing or a low-voltage cutoff. Fuse at the battery.
- **Antenna:** Roof or magnet mount with good coax. This matters more for range than anything else.
- **Optional:** Read-only OBD-II reader for speed and engine state.
- **Not usable:** The car's own infotainment Wi-Fi and Bluetooth (locked), telematics cellular modem (carrier-controlled), keyless fob, and tire sensors (proprietary).

## Constraints

- **Bands and law:** Unlicensed bands (915 MHz in the US, 868 MHz in the EU, 2.4 and 5 GHz Wi-Fi) allow encryption within power and duty-cycle limits. Amateur bands need a license, and in the US 47 CFR 97.113 bans encryption that hides a message's meaning. Cellular carrier spectrum isn't available.
- **Moving topology:** Links at highway speed last seconds. Use store-and-forward (delay-tolerant networking), not real-time routing.
- **Density:** A car mesh only works near other nodes. Fixed relays on buildings (the solar stations in `Binary.md`) give it a backbone.
- **Privacy:** Use rotating pseudonyms. Don't broadcast a stable ID or position unless the owner chooses to.
- **Abuse:** Rate limits and signed identities against flooding and spam.
- **Driving:** The node runs with no interaction. Text or voice input is for parked use or a passenger.

## Decided boundaries

- The node is a separate box. The factory head unit's firmware is not modified.
- No writes to the vehicle bus. Only read-only OBD-II. Writing to safety-critical modules is dangerous, and it carries much higher legal exposure than a radio node. Matches the listen-only rule in `vehicleNFT.md`.
- Use off-the-shelf, certified radio modules. Don't change frequency or power beyond their certification.
- In the US, DMCA exemptions cover owner diagnosis, repair, and lawful modification. They don't cover trafficking in circumvention tools, or changes to safety or emissions systems. Other countries differ. Jurisdiction isn't confirmed yet.

## Open questions

1. **Country?** This decides the band and licensing rules.
2. **Messages:** private only, open broadcasts only, or both? Proposed: signed open broadcasts plus encrypted direct messages.
3. **Next step:** design doc first, or code now? If code, start in Python on Reticulum.
4. **Hardware:** what is already on hand?

## Links to other ideas

- `Binary.md`: the store-and-forward chain, solar charging stations, and the "we want communication without the middleman" premise.
- `vehicleNFT.md`: the car's key could serve as the node identity. Its tolls line needs revising: paying tolls needs a payment credential and a deal with each operator, not just a radio.
- `scratch0`: corporate interest in car and driver data, which the Ghost-by-default privacy mode would answer.
