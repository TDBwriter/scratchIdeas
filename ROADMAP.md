# Partner Link — development roadmap

Two arcs: **here → MVP** (the buildable POC) and **MVP → full realization** (the long vision). Concept in [`partnerLink.md`](partnerLink.md); specs in [`spec/`](spec/); code scaffold in [`poc/`](poc/). ✅ marks the acceptance tests a step turns green.

## Arc 1 — Here → MVP

```mermaid
flowchart TD
    S0["📍 You are here<br/>specs locked · scaffold · red tests"]

    subgraph BUILD["Here → MVP · Python POC on two laptops"]
        direction TB
        B1["Step 1 — Secure core<br/>hash-chain log + AES-GCM + link shim<br/>✅ test_secure_log · test_link_shim"]
        B2["Step 2 — Transcription<br/>capture → chunker → faster-whisper<br/>✅ chunk contiguity · WER baseline"]
        B3["Step 3 — Parse + label<br/>spaCy NER + rules<br/>✅ label precision/recall"]
        B4["Step 4 — Active-listen messaging<br/>proword frame + fragment + UDP link<br/>✅ test_messaging"]
        B5["Step 5 — Two-node end to end<br/>harness + metrics<br/>✅ test_harness"]
    end

    MVP(["🎯 MVP POC<br/>capture · transcribe · parse · label · secure log · partner messaging"])

    S0 --> B1 --> B2 --> B3 --> B4 --> B5 --> MVP
```

## Arc 2 — MVP → full realization

```mermaid
flowchart TD
    MVP(["🎯 MVP POC"])

    P1["Phase 1 — Link matured<br/>stealth whisper · reliability · first multi-bearer failover"]
    P2["Phase 2 — Onto the brick<br/>Jetson · LoRa · G2 glasses · power & thermal"]
    P3["Phase 3 — Skill platform<br/>voice router · skill registry · local LLM · spells begin"]
    P4["Phase 4 — Guardians & senses<br/>distress beacon · gunshot + DoA · presence · UWB"]
    P5["Phase 5 — Shared picture<br/>sensor fusion · common op picture · car node · CoT/ATAK · team mesh"]
    P6["Phase 6 — Positioning & autonomy<br/>ADS-B aid · GPS-denied PNT · the second brain"]
    P7["Phase 7 — Hardening & deployment<br/>FIPS crypto · key mgmt · agency/dispatch interop · rugged"]

    subgraph HORIZON["🌌 Full fantasy realization"]
        direction TB
        H1["Incident reconstruction<br/>replay from synced multi-node logs"]
        H2["Cross-shift analytics<br/>patterns for training & risk"]
        H3["Other domains<br/>SAR · fire · wilderness · military · events"]
        H4["Self-healing tactical mesh<br/>vehicle & fixed nodes as infrastructure"]
        H5["Edge vision + weapon ID<br/>optional camera branch"]
    end

    MVP --> P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> HORIZON
```

## The grimoire, by phase

The voice-invoked spells come online as the platform underneath them lands (see `partnerLink.md` → Spells).

| Phase | Spells / capabilities unlocked |
|---|---|
| 1 | `message` (stealth whisper routing) |
| 3 | skill router · `mending` · `identify` · `legend lore` (knowledge repository) · `comprehend languages` · `tongues` |
| 4 | `faerie fire` (threat highlight) · `spare the dying` (guided emergency care) · `clairaudience` (comms monitoring) |
| 5–6 | `scrying` (shared picture) · the second brain (proactive triage) |

## Gates

- **Arc 1** is portfolio-buildable as-is; each step is demoable. The whole arc ends in the 60-second split-screen demo.
- **Arc 2** stays advisory and human-in-the-loop throughout; the real-world legal and certification gates (FIPS, CJI, agency sign-off) live in Phase 7.
