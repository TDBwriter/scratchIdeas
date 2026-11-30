# Spec review decisions — 2026-11-30

Resolves the open questions across the MVP specs. Each decision is locked unless a later review reopens it.

## D1 — Chunk length: 2 seconds (01)
Fixed 2 s chunks are the single unit for capture, log and transcription. Balances messaging latency (a frame waits at most ~2 s for its chunk to close) against Whisper's per-call overhead; 5 s was too slow for the latency goal, sub-second would multiply STT overhead.
- `config.audio.chunk_seconds = 2`.
- Lever if latency still misses: VAD/streaming transcription on the messaging path (deferred to Phase 1).

## D2 — Serialization: deterministic CBOR (02, 03)
The canonical bytes for the log-record hash, and the message wire format, both use CBOR with deterministic encoding (sorted keys, definite lengths). Compact (matters on a 200-byte link), deterministic (required for stable hashing), well supported (`cbor2`). JSON-canonical was the alternative; CBOR wins on size.

## D3 — Timestamps: system clock on the POC (02)
`timestamp` is `time.time()` captured at chunk close on the POC; GPS-derived on hardware. Same `float` UNIX-seconds field either way. Integrity rides the hash chain, not clock accuracy.

## D4 — Frame parser: anchored + fuzzy (03)
The parser anchors on the two fixed tokens ("this is" and the terminator "over"/"out"), fuzzy-matched for ASR noise (bounded edit distance + homophones), and matches addressee/sender against the known callsigns in config. The fuzzy thresholds are set empirically in build step 4 against the WER baseline from 01 — a tuning task, not a spec constant.

## D5 — Reliability: stop-and-wait ACK, ≤2 retries (03)
Each fragment is acknowledged; the sender retries a fragment up to twice on timeout (timeout = 2 × (latency + serialize)). Needed to meet `delivery_rate ≥ 0.9` at 5 % loss once messages fragment. Windowing, store-and-forward and full DTN are Phase 1.

## D6 — Wire framing: fragment envelope (03, 04)
The link carries fragments, CBOR-encoded and ≤ `max_payload_bytes`:
```
Fragment = { msg_id: 16B, idx: u8, count: u8, data: bytes }
```
The reassembled `data` concatenation is the CBOR `Message`; the Ed25519 signature covers the whole `Message` and is verified after reassembly. A single-fragment message is `idx=0, count=1`.

## D7 — Transport: UDP (04)
`SocketLink` uses UDP (lossy, unordered — closest to LoRa). `LoopbackLink` is an in-process queue applying the same drop/latency/throttle model. TCP is rejected: it would hide the loss the POC exists to demonstrate.

## D8 — Latency measured on a single host (05)
`speak_to_seen` is measured with both nodes on one machine (loopback or two local processes) so the clock is shared. The two-laptop run validates function and delivery over a real socket, not precise latency — cross-machine clock skew would corrupt a millisecond figure.

## D9 — POC targets (05)
- `speak_to_seen` median ≤ 2500 ms — goal, measure-and-report (D1's lever applies if missed).
- `delivery_rate` ≥ 0.90 at `loss_rate` 0.05 — hard, with D5 retries.
- WER, label precision/recall — measure-and-report, no gate.
- `storage_bytes_per_hour` < 200 MB/hr — hard (sanity bound).

Revisit after the first end-to-end run gives real numbers.

## D10 — Key bootstrap (02, 03)
Each node holds a `keys/` dir: `node.key` (Ed25519 private), `node.pub` (public), `aes.key` (32 random bytes, at-rest encryption). The partner's public key is placed as `partner.pub` before the run, copied out-of-band — the in-person pairing stand-in. No network key exchange in the POC; provisioning and rotation are Phase 7.
