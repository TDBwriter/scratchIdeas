# 02 — Secure log

## Purpose
Store every chunk as an append-only, encrypted, hash-chained, signed record, so the log is provably complete and unaltered.

## Data
Consumes: `AudioChunk`, `TranscriptSegment[]`, `Label[]`. Produces: `LogRecord[]` (see 00) and encrypted audio blobs on disk.

## Interface
```python
class SecureLog:
    def __init__(self, dir: Path, device_key: Ed25519PrivateKey, aes_key: bytes): ...
    def append(self, chunk: AudioChunk,
               transcript: list[TranscriptSegment],
               labels: list[Label]) -> LogRecord: ...
    def read(self, seq: int) -> LogRecord: ...
    def verify(self) -> VerifyResult: ...

@dataclass
class VerifyResult:
    ok: bool
    first_broken_seq: Optional[int]
    reason: Optional[str]
```

## Behavior
- The first record (`seq 0`) is genesis: `prev_hash` = 64 zero hex chars.
- Per record: `audio_hash = SHA256(pcm)`; the record's canonical bytes are a deterministic serialization of `(seq, timestamp, audio_ref, audio_hash, transcript, labels, prev_hash)`; `hash = SHA256(canonical)`; `sig = Ed25519.sign(hash)`. `prev_hash` of record `n` MUST equal `hash` of record `n-1`.
- Audio `pcm` MUST be encrypted at rest with AES-256-GCM (a fresh nonce per chunk) before the blob is written; plaintext PCM MUST NOT touch disk.
- `append` MUST be atomic and ordered: write the encrypted blob, fsync, then append the record. A crash MUST NOT leave a partial record in the chain.
- `verify()` recomputes every hash, checks every signature, and checks `prev_hash` linkage; on any mismatch it returns `ok=false` with the first broken seq and a reason.
- POC keys come from a local keyfile (`device_key`, `aes_key`). Key management and provisioning are out of scope.

## Acceptance tests
- Append N records; `verify()` → `ok`.
- Flip one byte of one stored audio blob → `verify()` → `ok=false`, `first_broken_seq` = that seq, reason names the audio hash.
- Edit one transcript or label field in a record → `verify()` fails at that seq.
- Delete record `k` → `verify()` fails at `k` (broken linkage).
- Verify with the wrong public key → signature check fails.
- On-disk audio blobs are ciphertext — not decodable as PCM without the key.
- Kill the process mid-`append` → `verify()` still `ok` (the last complete record is the tip; no partial record in the chain).

## Deferred
External anchoring (send the running hash to the partner/car node) — Phase 1. Hardware-backed keys, provisioning, rotation.

## Resolved (spec review — see decisions.md)
- **Serialization: deterministic CBOR** (D2) for the canonical record bytes.
- **Timestamp: system clock** on the POC, GPS on hardware; same field, and integrity does not depend on clock accuracy (D3).
- **Keys** (D10): `keys/node.key` (Ed25519), `keys/aes.key` (AES-256-GCM); provisioning and rotation are Phase 7.
