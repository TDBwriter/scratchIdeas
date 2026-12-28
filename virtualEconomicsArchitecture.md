# virtualEconomics: Principles & Architecture

*Status: **brainstorming**. A design map, not legal advice. Numbers and legal thresholds below should be confirmed with counsel before any build.*

> **How to read this doc:** blockquote notes like this one flag feasibility concerns, open questions, and design branch points, so a reader gets the real scope instead of only the optimistic version. Nothing here is committed engineering.

## 1. What we're building

**Big picture:** a secure, private, global **distributed computing network** that runs on ordinary people's devices — desktops and phones. It has three faces: shared compute, private communication and content, and an internal credit economy that pays people for keeping their device available to the network. No advertising surveillance, no behavioral profiling, and the protocol can be published open-source and left to run.

A design goal worth stating plainly: **at scale, individual handsets become fungible.** The network pools capacity and hands out small sub-tasks, so no single device's contribution is distinguishable from another's — the differences between a flagship phone and an old one wash out in the aggregate, and the network presents a roughly uniform virtual compute resource.

> **Feasibility note:** "every handset has the same processing power" is a claim about the *pool*, not each device. Heterogeneity still matters for scheduling (latency, RAM ceilings, radio availability), so the scheduler has to *hide* it, not eliminate it. Realistic version: weaker devices get smaller or fewer sub-tasks and earn proportionally; the pool looks uniform, individual nodes do not.

The system has two deliberately separate layers:

- **A liberation / compute layer:** decentralized communication, content, and compute, free of ads and profiling, that survives censorship and network shutdowns and can run without a controlling company.
- **An internal currency ("credits"):** earned by participation and contribution, used inside the world. It is **not** redeemable for cash by the operator, is costly to hoard, and is hard to move off-platform. That one constraint keeps the project out of money-transmission law and keeps the currency from being cornered or laundered.

This supersedes the earlier `virtualEconomics.md` blueprint, which had a KYC'd fiat on-ramp and cash off-ramp with Chaumian blind-signed coins. We dropped the cash off-ramp entirely (see §8 for why), which removes the bearer-coin laundering vector the red-team found and shrinks the regulated surface to almost nothing.

## 2. Design principles

1. **Money that can't become cash.** Credits have no operator-run redemption to fiat. No cash-out means no money-transmitter status, no AML/KYC gates on spending, and nothing to launder.
2. **Privacy protects people from profiling, not value from the law.** Anonymity lives on the communication and content layers, defeating corporate data harvesting and censorship. It is never engineered to make value transfer undetectable to law enforcement.
   > **Feasibility note:** pure privacy is bounded by hardware and OS trust — the Secure Enclave, the baseband, and what Apple/Google expose to apps set the ceiling. Some current gaps can be exploited short-term, but they are vendor-dependent and close over time, so the design must not *rely* on them. Treat strong privacy as "best achievable on commodity hardware," not absolute.
3. **One human, one earning rate.** Sybil resistance comes from hardware attestation (ZK-HAM), so a bot farm can't mint a million identities. The proof reveals that a unique device exists, never who owns it.
4. **Issue elastically; punish hoarding.** Credits are minted continuously by participation and decay while idle (demurrage). You cannot corner a supply that keeps expanding and melts in the vault.
5. **Bound transferability.** Credits are spendable in-world and hard to move to arbitrary external wallets, which starves any grey-market cash exchange at the source.
6. **The operator surface is as small as possible.** The protocol is open-source and can run without the creator. The smaller the accountable company, the less there is to capture, subpoena, or shut down — and the less the creator risks.
7. **Devices are respected.** Contribution is opt-in, defaults to charging-and-on-WiFi, and never silently drains battery or data. This is also what app-store policy requires.
8. **Verify untrusted work; trust no single device.** Distributed compute results carry proof of correct execution. Authoritative state is federated, not left to one player's machine.
9. **No chance-for-cash mechanics.** Nothing that pairs randomness with a cash prize — that is gambling law, and we have no cash prize anyway.
10. **Document the non-goals.** The things we deliberately refuse to build (§8) are written down so no future contributor quietly re-adds them.

## 3. The core tensions, and how the design resolves each

- **Player-hosted vs. legally accountable.** Resolved by keeping credits non-cashable. A token that never becomes fiat is a game score, not a financial instrument.
- **Anonymity vs. AML.** Resolved by putting privacy on communication/content and removing the cash exit. No fiat redemption, no transmission to monitor.
- **Earned currency vs. backed value.** Resolved by not promising cash value. Credits are consumptive utility, not a claim on a reserve — which also keeps them clear of securities law.
- **Phones vs. validator duties.** Resolved by hybrid roles: a small federated set validates the ledger; phones relay, store shards, and run light compute, only when charging on WiFi.
- **Privacy vs. abuse.** Resolved by hardware-attested identity: behavior is unlinkable, but each actor is provably one device.

## 4. Architecture

Who runs what, and what is trusted:

- **Federation (small, named, accountable):** the authoritative ledger and the issuance/demurrage rules. Trusted.
- **Player desktops:** ledger light-validation, shard storage, heavier compute, mesh relay. Untrusted individually; verified in aggregate.
- **Player phones:** mesh relay, shard storage, light compute — opt-in, charging-on-WiFi. Untrusted individually.
- **Open-source protocol:** published so the network can run if the creator steps away.

```mermaid
flowchart TD
  subgraph Devices["Player devices (untrusted individually)"]
    D1["Desktop node"]
    D2["Phone node"]
  end
  subgraph Protocol["Open-source protocol layers"]
    L1["Mesh and metadata privacy"]
    L2["Hardware identity (Sybil resistance)"]
    L3["Distributed compute (verified)"]
    L4["Credits: earn, spend, decay"]
  end
  Fed["Federation: authoritative ledger and rules (accountable)"]
  Payout["Optional: licensed payout partner (identified, out-of-band)"]

  D1 --> L1
  D2 --> L1
  L1 --> L2
  L2 --> L3
  L2 --> L4
  L3 --> L4
  L4 --> Fed
  Fed -. "only if cash to creators is ever added" .-> Payout
```

**Layer-by-layer, with scope notes (mapped from the protocol spec):**

- **Transport / mesh (DTN).** Delay-tolerant, device-to-device routing (BLE, Wi-Fi Direct, UWB) with store-carry-forward, falling back to the internet wrapped in ordinary TLS. Purpose here: censorship-resistant *communication*, not untraceable money.
  > **Feasibility note:** the spec's "global microsecond-synchronized transmissions" to defeat RF fingerprinting is extremely hard — arguably infeasible — across heterogeneous consumer radios. The anonymity claims ("obliterates fingerprinting," "blinds TDOA") overstate what a mesh of commodity phones can deliver. Realistic target: metadata mixing and cover traffic at the *packet* layer (Tor/Loopix-style), not physical-layer untraceability.
- **Identity (ZK-HAM).** Hardware-rooted attestation via the Secure Enclave, proving a node is one unique device without revealing who owns it. This is the Sybil-resistance backbone and the right idea.
  > **Feasibility note:** binding to IMEI/chip IDs has concrete limits — what Apple's DeviceCheck/App Attest and Android's Play Integrity/Keystore actually expose, enclave availability across the device range, and revocation/rotation. Design to those real APIs, not to raw serials.
- **Privacy (cover traffic / mixing).** Metadata minimization so behavior can't be profiled. Legitimate, lawful privacy engineering. (See the §2.2 hardware-ceiling note.)
- **Compute (DAM-MoE).** Task decomposition into small sub-tasks routed to devices whose profile fits, results reassembled client-side.
  > **Feasibility note:** "500M–3B models fit in RAM, run instantly, zero lag" is plausible on newer hardware but optimistic on old phones and over a lossy mesh. See §7 for the verification caveat.
- **Credits ledger.** Issuance, demurrage, and accounting — the authoritative part, kept federated.

**Main flows:** earn (prove unique device → contribute → credits minted) · spend in-world · bounded player-to-player · contribute verified compute for reward · **no operator cash-out** (if paying creators real money is ever wanted, a licensed third-party processor does it on identified accounts, separate from the anonymous economy).

## 5. Currency model and monetary policy

- **Single soft currency ("credits").** No hard/convertible second token. Nothing to speculate on, nothing to corner.
- **Backed by the network itself.** The same blockchain that admits a device to participate (ZK-HAM) issues and accounts for credits. Their value is the digital goods and entertainment they buy inside the world — not a fiat claim.
- **Elastic issuance.** Minted by participation and verified contribution, not capped like Bitcoin (a fixed cap is a hoarding design; we want the opposite).
- **Earned slowly by availability.** A device that stays powered on and reachable earns a baseline credit drip, on top of rewards for verified compute and active contribution. Being present *is* the lightest form of participation.
  > **Open question:** a pure "paid to be powered on" drip invites idle-farming (racks of phones doing nothing). Tie the baseline to *reachable + occasionally useful* (served a relay, held a shard, passed a liveness+attestation check), not to mere uptime, or the drip becomes a battery-burning faucet.
- **Demurrage.** Idle balances decay a small percentage per month, applied per-coin by age. Historically makes money circulate (Wörgl scrip, 1932; Freicoin) and makes hoarding a losing move.
- **Bounded transferability.** Earned-only, in-world-first, caps on external movement.
- **Official non-cash sinks.** Premium features, creator tips, hosting priority — attractive places to spend that out-compete any sketchy external exchange (the WoW Token lesson).
- **No reserve, because no redemption.** The operator never owes cash, so there is no float and no bank-run risk.

### 5a. If advertising is ever allowed: pay the viewer, not the platform

The inversion at the heart of the mission: advertiser money goes **to the person watching the ad**, not to a platform harvesting their attention. If ads exist at all, this is how they should work.

> **Branch point (brainstorming):** "the money goes directly to the viewer" has two forms with very different legal weight:
> - **Closed-loop (recommended):** advertiser pays cash to the network; the viewer receives *credits* (non-cash). The benefit stays inside the world, so it's still closed-loop and low-burden. Close to how Brave's Basic Attention Token (BAT) rewards work.
> - **Cash to the viewer:** routing advertiser cash out to viewers as money is a payout rail — taxable income to the viewer (1099-style reporting) and it reintroduces the money-movement questions we deliberately removed. If ad-earned credits can then be cashed out, credits become a cash instrument.
>
> Also: paying people to view ads invites view-farming — the same Sybil problem, solved the same way (hardware attestation + proof-of-genuine-view).

Precedent to study: **Brave / BAT** — advertisers pay, users earn a share for attention, value is spent in-ecosystem. Exactly this mechanic, already battle-tested for the legal edges.

## 6. Phased rollout

- **Phase 1 — Earn-only, in-world.** Launch the liberation/compute layer and credits as a pure in-game unit. Components: mesh transport, hardware identity, distributed compute, ledger with issuance + demurrage. Legal posture: a game with a score system; no money transmission, no reserve. **Gate:** stable economy, Sybil resistance holding, demurrage tuned so credits circulate.
- **Phase 2 — Richer internal economy.** Creator marketplaces, services, official non-cash sinks, optionally the pay-the-viewer ad model in closed-loop form. Still no cash. **Gate:** healthy in-world creator earnings, no significant grey-market cash exchange forming (monitor for it).
- **No Phase 3 cash redemption in this design.** If creators later demand real-money payout, it is added only as an **identified, licensed, out-of-band** payout through a regulated partner (the Roblox DevEx / Tilia model) — never as an anonymous cash-out of credits. Your call; flagged in §11.

## 7. The shared computing network

- **Desktops:** heavier compute, more shard storage, ledger light-validation, persistent relay.
- **Phones:** light compute, small shard storage, opportunistic relay — opt-in, charging-on-WiFi, respecting OS background limits.
- **Verification:** reward only on *verified* work, or farmers will submit garbage.
  > **Feasibility note:** the spec's "ZKML proof on every task" is the gold standard but currently very expensive — generating a zero-knowledge proof of an ML computation can cost orders of magnitude more than the computation itself. Near-term, lean on cheaper schemes — redundant execution across independent nodes, random spot-checks, trusted-execution attestation, reputation — and reserve ZK proofs for high-value or disputed results.
- **Device respect:** explicit opt-in, charge-and-WiFi default, hard thermal/battery/data budgets, clear disclosure.
- **Store policy:** Apple limits in-app currency, crypto, and unrelated background processing; Google Play limits on-device mining and real-money mechanics. A non-cash currency and opt-in, charge-only compute sit on the safer side; confirm current guideline text before submission and keep the open-web/PWA path as a fallback.

## 7a. Resilience: transport independence, key isolation, and open hardware

*From the gatekeeper-fragility brainstorming. The core insight is sound: anything that "hitches a ride" on corporate infrastructure (app stores, browser APIs, ISP tunnels) can be cut off by a single policy change. Build to degrade, not break.*

**The dependency risk, worth designing against:**
- **Browser/OS API deprecation.** If WebGPU, WebNN, or Web Bluetooth get restricted behind new permissions or removed, an un-rooted PWA loses NPU or local-radio access. Don't make the system depend on one API — detect capability and fall back.
- **Traffic analysis (DPI / entropy).** Encrypted traffic with a regular, machine-timed cadence is a fingerprint even when the payload is opaque. Randomize timing and padding; avoid fixed-interval heartbeats. (This is also why the Layer-1 microsecond-sync idea is counterproductive — a strict pulse is *easier* to flag.)
- **Local-radio lockout.** OS updates can strip background Web Bluetooth / WebUSB. Keep a path that doesn't rely on the phone's radios at all.

**Graceful degradation ladder** (fastest first, each a fallback for the one above):
1. Internet (wrapped in ordinary TLS) when available.
2. Local device-to-device mesh (BLE, Wi-Fi Direct) in dense areas.
3. Long-range sub-GHz radio for city-to-city links with no internet — LoRa, Meshtastic, Reticulum.
   > **Feasibility note:** sub-GHz mesh is real and legitimate (disaster-response and rural connectivity use it), but it is *low-bandwidth* — bytes to a few kbps — and bound by ISM-band duty-cycle limits (and licensing above certain power levels). It carries tiny token/text payloads, not game assets or model seeds. A survival backchannel, not a primary transport.

**Key isolation (standard security, kept for the right reason):** treating the phone OS as untrusted and holding identity keys off it — in the Secure Enclave, or in a separate low-cost device that signs while the phone does blind compute and transport — is ordinary sound practice (hardware wallets and air-gapped signing work this way). It protects an *adult* user's keys from a compromised OS and from corporate/state snooping; a duress-wipe is a legitimate feature in that model.
   > **Scope note:** this is kept to protect keys from OS compromise and corporate/state surveillance of adults. It is **not** included or optimized to hide activity from parents or schools (see §8).

**Open hardware worth tracking (radio/relay nodes, not compute):** ESP32-S3 and nRF52840 boards with SX1262 LoRa — Heltec LoRa 32 (~$15–20), RAK WisBlock (~$35–45, very low idle draw), LILYGO T-Deck / T-Echo (~$60–110, with keyboard/screen). Honest limit: these are microcontrollers — they relay and store small payloads and hold keys, but **cannot** run heavy AI, so they complement phones and desktops rather than replace them. Verify current prices and your region's radio regulations before relying on any of it.

## 8. Boundaries — what this design deliberately does not do, and why

| Non-goal | Why it's out |
|---|---|
| Operator cash on/off ramp | Makes you a money transmitter (18 U.S.C. §1960, state MSB, BSA). The red-team showed blind-signed coins become a bearer currency sellable for USDT, and chargeback windows break any backing. |
| Untraceable-to-law-enforcement money movement | The laundering/sanctions-evasion vector regardless of intent; historically captured by fraud and ransomware, not by the people the mission wants to free. |
| Barter "bypass" as an anonymity-for-value scheme | Direct barter is legal and taxable, but engineering it to be "resistant to external tracking" for value re-creates the same problem. |
| Serving sanctioned jurisdictions / black markets | Sanctions evasion is strict-liability (IEEPA); legal humanitarian channels (OFAC general licenses) exist for that goal. |
| Chance-for-cash mechanics | Gambling law. Avoided by having no cash prize. |
| A covert anti-monitoring / anti-forensic evasion playbook | We build openly, not to hide from inspection. The design is not a guide to defeating oversight or destroying evidence on seizure — including, specifically, defeating child-safety tools (Family Link, Screen Time, school filters) so a minor can evade parents or schools. The TI-83-camouflage material is excluded. Legitimate protections for at-risk *adults* (key isolation, duress-wipe, deniability) are kept and framed openly in Appendix A. |

## 9. Threat model

| Threat | Example | Control |
|---|---|---|
| Bot / phone farm minting rewards | Emulators spin up thousands of fake earners | Hardware attestation (ZK-HAM): one device, one earning identity |
| Idle-farming the availability drip | Racks of phones powered on, doing nothing | Tie baseline reward to reachable + occasionally useful, not uptime |
| Fake compute for rewards | Node returns garbage, claims the reward | Redundant execution + spot-checks + attestation; ZK proof for high-value work |
| Ad view-farming | Bots "watch" ads for payout | Attestation + proof-of-genuine-view; closed-loop credits, not cash |
| Hoarding / cornering by a whale | Corp buys and sits on supply to pump the rate | Elastic issuance + demurrage: supply expands, hoard decays |
| Grey-market cash exchange forms anyway | Third party runs an unofficial swap | Bounded transferability + attractive non-cash sinks; don't feed it |
| Malicious node / eclipse / 51% | Bad actors control many devices | Keep authoritative consensus federated; players relay/store, don't finalize money |
| Key / device loss | Phone stolen, account lost | Social or federated recovery; never store large bearer balances on-device |
| Untrusted workloads harm devices | Malware or illegal content via distributed compute | Sandboxed, signed, opt-in workloads; content policy + takedown at the federation |
| Insider at the operator | Rogue admin alters issuance | Multi-party control of issuance keys; public, auditable ledger rules |
| Platform cuts off the protocol | OS deprecates WebGPU/WebBluetooth, or DPI flags the traffic | Don't depend on one transport; degrade to local mesh then long-range radio (§7a); randomize timing to avoid a fixed-cadence signature |

## 10. Precedents

| System | What happened | Lesson for us |
|---|---|---|
| Bitcoin | Fixed 21M cap → designed to be hoarded | Do the opposite: elastic + demurrage for circulation |
| Roblox (Robux / DevEx) | Earned-only, gated, KYC'd one-way payout | Control transferability; if cash is ever added, do it this way |
| RuneScape / WoW Token | Grey gold market → Blizzard co-opted it with an official non-cash token | Neutralize the grey market with a sanctioned non-cash sink |
| Second Life (Linden / Tilia) | Cash-out required a licensed money-transmitter subsidiary | Cash-out is heavy; avoid it or outsource to a licensed partner |
| Axie Infinity (SLP / Ronin) | Farmable cash-out token → hyperinflation + bridge hack | Farmable cash-out tokens collapse; don't build one |
| Valve (CS:GO keys, 2019) | Purchasable, tradable keys became a fraud currency → made untradable | Transferable purchased items become laundering rails |
| Brave / BAT | Advertisers pay, users earn attention rewards spent in-ecosystem | The model for pay-the-viewer ads; study its legal edges |
| Liberty Reserve / e-gold | "Unstoppable" cash systems → operators prosecuted | A money system built to evade the state gets stopped |

## 11. Decisions for you

1. **Cash to creators, ever?** (a) never — stay fully non-cash *(recommended)*; (b) later, via a licensed partner, identified and taxed. Not an option: an anonymous operator cash-out.
2. **Ad model, if any?** Closed-loop credits to viewers *(recommended)* vs. cash to viewers (payout rail, taxable). Or no ads at all.
3. **Demurrage rate.** Start low (≈1–2%/month) and tune.
4. **Availability drip.** What counts as "contributing" for the baseline reward — reachable-and-useful, not mere uptime.
5. **Federation membership.** Who runs the authoritative validators, and the path to widen the set.
6. **Walk-away plan.** How far you step back, Satoshi-style — publish open-source, minimize the accountable core.
7. **Store vs. open web.** Ship in app stores (accept policy limits) or lead with a PWA? Recommend both, open web as the censorship-resistant fallback.
8. **Transport/hardware resilience (§7a).** How far down the degradation ladder to build — internet-only to start, or invest early in the local-mesh and sub-GHz radio fallbacks and companion hardware? Recommend internet + local mesh first; treat long-range radio and open hardware as a later resilience layer, not a launch dependency.

## 12. Sources

Well-established references behind the claims above; the deeper research pass (regulatory status, exact thresholds, current app-store guideline text) should be re-run and cited before any build, as it did not fully complete.

- FinCEN 2019 CVC guidance; Bank Secrecy Act; 18 U.S.C. §1960; 31 U.S.C. §5324 (structuring); IEEPA (sanctions).
- Roblox Developer Exchange; Second Life / Tilia; Blizzard WoW Token; Valve CS:GO key restriction (2019); Axie Infinity / Ronin; Brave / Basic Attention Token.
- Demurrage: Gesell's stamp scrip, Wörgl (1932), Freicoin.
- Privacy/anti-profiling: Tor, mixnets (Loopix), delay-tolerant mesh (Briar).
- Device attestation: Apple App Attest / DeviceCheck, Android Play Integrity / Keystore.
- Verifiable computation / ZKML; trusted-execution attestation.
- At-risk-user tooling referenced in Appendix A: Tor, Signal, GrapheneOS (duress PIN), Briar; deniable-encryption schemes.

## Appendix A: At-risk users, and the open-not-covert stance

This project is built to be used **openly**, including where a regime bans it. The stance is principled and public, not clandestine: publish the protocol, make it resilient, accept that an unjust censor may retaliate, and rely on the fact that a widely-distributed open tool cannot be stopped by silencing any one person. That is a recognized, legitimate posture for censorship-resistant communication.

**Recognized use case.** People under surveillance or coercion — dissidents, journalists, researchers working under duress — are legitimate users, and the design keeps the standard protections that serve them: holding identity keys off an untrusted phone OS, an optional duress-wipe, plausible deniability as a property, and a mesh that survives an internet shutdown.

**What we deliberately don't do, and why it wouldn't even work.** We don't build a covert camouflage / anti-forensic playbook — the "disguise it as innocent traffic so no authority suspects, and erase the evidence on seizure" material. Beyond the boundary reasons in §8, it is poor engineering for the threat it claims to counter: gadget camouflage such as a hidden radio in a calculator does not defeat a state adversary — baseband and cell-tower metadata, RF signatures, and a physical search all defeat it, and the tunnel collapses the moment a platform changes a policy. People genuinely at risk are better served by established, audited tools (Tor, Signal, GrapheneOS, well-studied operational security) than by bespoke camouflage, so we point there rather than reinvent it badly.
```

## Appendix B: Resume notes (summary of where this stands)

**Most promising version, in one line:** a private, ad-free, device-respecting network with a non-cash internal credit economy and opt-in shared compute, published open-source and built to outlast any single gatekeeper.

**Pillars, ranked by promise/feasibility:**
1. Non-cash credit economy (elastic issuance, demurrage, bounded transfer). This is the keystone: it removes the money-transmission, laundering and cornering problems by construction. *High.*
2. Hardware-attested identity (Apple App Attest, Android Play Integrity/Keystore) for one device, one earning identity. *High.*
3. Private, ad-free communication: federation for reach, local mesh for resilience, LoRa as a survival backchannel. *High / medium / niche.*
4. Local-first compute for the user's own experience. Desktops and plugged-in nodes are the real shared-pool donors. *Medium.*
5. Pay-the-viewer ads, closed-loop credits only (Brave/BAT model). *Optional.*

**Realistic Phase 1 build:** a PWA client plus a small federated ledger with hardware identity, credit issuance/demurrage, private messaging/content, and local-first rendering. Internet first, local mesh as the resilience layer. No cash, no ads, no LoRa yet.

**Phones serve themselves; they don't donate in the background.** Modern phone chips are fast, but mobile OSes suspend background tabs and apps within seconds to minutes. Sustained GPU/NPU load throttles on heat within minutes and drains the battery visibly, and per-app energy use is shown in OS settings. WebGPU is the dependable browser path; WebNN (NPU access) was still experimental as of 2026. Device capability varies 10–50× between phones. So phones do bursty, foreground, on-demand work for their own user, and contribute to the pool only in an explicit opt-in "contribute while charging" mode.

### Reference setup: home anchor node

A hardwired, always-on desktop as the network's anchor, with phones as thin clients:

- **Tailscale** (WireGuard mesh) links phone ↔ desktop, with stable `100.x` addresses, NAT/CGNAT traversal and DERP relay fallback. Desktop: `tailscale up --advertise-exit-node` (optionally `--advertise-routes` for the home LAN). Phone: the Tailscale app (a system VPN, which *is* allowed to run in the background).
- **Local AI** (Ollama / llama.cpp / LM Studio) on the desktop, reachable **only on the tailnet**: bind to the Tailscale IP or use `tailscale serve`. The phone uses Open WebUI or any OpenAI-compatible client, and the desktop GPU does the work.
- **Mesh role:** Reticulum (RNS) on the desktop with an RNodeInterface (USB LoRa board) plus a TCPServerInterface on the tailnet IP bridges radio ↔ internet. Sideband on Android connects to it. Simpler alternative: a Meshtastic node with its MQTT module feeding a `mosquitto` broker on the desktop. The desktop also hosts relay, shard storage and ledger/federation duties.
- **Reduce gatekeeper dependency:** Headscale (self-hosted control server), your own DERP relay, Tailscale ACLs that limit the phone to the AI and mesh ports, and tailnet lock.
- **Caveats:** if the home internet goes down, the tailnet goes down (LoRa carries only tiny payloads). The desktop is a single point of failure, so add a UPS and later a second anchor. Phones run one VPN at a time, and home upload bandwidth caps how many remote users it can serve.

### Open threads to resume
- Re-run a research pass to firm up the Sources and legal numbers.
- Work through the §11 decisions (main ones: cash to creators ever? closed-loop vs cash ad model?).
- Possibly add an executive summary at the top of this doc based on this appendix.
