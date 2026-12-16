# Partner Link — MVP specs

Spec-driven development for the MVP proof of concept. These documents define the contracts — data types, interfaces, behavior, acceptance tests — before any implementation, so the build is filling in verified contracts.

Scope: the MVP from [`../partnerLink.md`](../partnerLink.md) — capture, transcribe, parse, label, secure, and active-listen proword messaging between two nodes. No spell/magic layer; comms protocol only. Python (see the stack table in `../partnerLink.md`).

## Documents
- [`00-overview.md`](00-overview.md) — system overview, component map, data flow, shared data model
- [`01-audio-pipeline.md`](01-audio-pipeline.md) — capture → chunk → transcribe → parse/label
- [`02-secure-log.md`](02-secure-log.md) — append-only hash chain, signing, encryption, tamper verification
- [`03-messaging.md`](03-messaging.md) — active-listen frame detection, send/receive, present + speak
- [`04-link-shim.md`](04-link-shim.md) — LoRa-constraint link emulator
- [`05-test-harness.md`](05-test-harness.md) — two-node run, metrics, acceptance
- [`06-router-and-vocal-control.md`](06-router-and-vocal-control.md) — feature add A1: three-intent router + vocal control + the Skill interface
- [`decisions.md`](decisions.md) — spec-review decisions (resolved open questions)

Specs 00–05 are the **foundation** (the old minimal MVP). Specs 06+ are the **feature adds** that build the demo MVP (A1 here; A2 trauma, A3 translation, A4 hunter's mark to follow). See `../partnerLink.md` → MVP.

## Conventions
- Each spec: **Purpose · Data · Interface · Behavior · Acceptance tests · Deferred · Open questions** (resolved ones move to a **Resolved** section citing `decisions.md`).
- Interfaces are shown as Python type/function signatures. They are contracts, not final code.
- MUST / SHOULD / MAY carry their usual weight.
- Tests use pytest; a spec's acceptance tests are its definition of done.
- Config lives in one `config.toml`; defaults are given in `00-overview.md`.
- Terminology: a **node** is one running instance — a laptop for the POC, the wearable on real hardware. Two nodes form the pair.

## Status
Specs reviewed 2026-11-30; decisions locked in [`decisions.md`](decisions.md). Nothing implemented.
