# 00 — Overview

## What the MVP does

Two nodes. Each continuously captures audio, transcribes it, parses and labels the transcript, and writes it to a tamper-evident encrypted log. Each node also listens for the proword frame in its own audio; a framed utterance is sent as text over the (emulated) link to the partner node, which displays it and reads it aloud. Everything else is logged only. No network, no cloud.

## Component map

```
mic ─▶ Capture ─▶ Chunker ─┬─▶ Transcriber ─▶ Labeler ─┬─▶ SecureLog
                           │                            │
                           └────────── raw audio ───────┘
                                        │
      Transcriber segments ─▶ FrameParser ─▶ (frame?) ─▶ Messenger ─▶ Link ═══▶ partner
                                                            Messenger ◀═══ Link ◀══ partner
                       inbound message ─▶ Messenger.poll ─▶ Presenter (show + speak)
```

## Data flow

1. Capture yields fixed-length audio frames at 16 kHz mono.
2. Chunker assembles frames into `AudioChunk`s (fixed duration, default 2 s — see decisions.md D1).
3. Each `AudioChunk` → Transcriber → `TranscriptSegment`s.
4. Segments → Labeler → `Label`s.
5. `(AudioChunk, segments, labels)` → `SecureLog.append` (encrypted, hash-chained, signed).
6. Segments → FrameParser; a complete `Frame` → `Messenger.send` → Link.
7. Inbound Link bytes → Messenger (verify) → Presenter.show + Presenter.speak.

## Shared data model

`time` is a float of UNIX seconds (GPS-derived on hardware; system clock on the POC).

```python
@dataclass(frozen=True)
class AudioChunk:
    seq: int               # monotonic, 0-based, contiguous
    start_time: float
    end_time: float
    sample_rate: int       # 16000
    pcm: bytes             # 16-bit mono PCM

@dataclass(frozen=True)
class TranscriptSegment:
    chunk_seq: int
    start_time: float
    end_time: float
    text: str
    speaker: Optional[str] # None in the MVP unless diarization is on
    confidence: float

class LabelType(Enum):
    PERSON; LOCATION; TIME; VEHICLE; CALLSIGN; PLATE; PROWORD_FRAME

@dataclass(frozen=True)
class Label:
    chunk_seq: int
    start_char: int        # offset within the segment text
    end_char: int
    type: LabelType
    value: str
    confidence: float

@dataclass(frozen=True)
class Frame:               # a parsed proword message
    addressee: str
    sender: str
    body: str
    terminator: str        # "over" | "out"
    chunk_seq: int

@dataclass(frozen=True)
class Message:             # what crosses the link
    msg_id: str            # uuid4
    sender: str
    recipient: str
    sent_at: float
    body: str
    sig: bytes             # Ed25519 over the canonical bytes
    # delivery flag (audio vs stealth) reserved; stealth deferred past MVP

@dataclass(frozen=True)
class Fragment:            # what the link actually carries (decisions.md D6)
    msg_id: str            # 16-byte uuid, matches the Message
    idx: int               # 0-based
    count: int             # total fragments
    data: bytes            # slice of the CBOR-encoded Message

@dataclass(frozen=True)
class LogRecord:           # one secured entry
    seq: int
    timestamp: float
    audio_ref: str         # path/id of the encrypted chunk blob
    audio_hash: str        # SHA-256 of plaintext PCM
    transcript: list[TranscriptSegment]
    labels: list[Label]
    prev_hash: str
    hash: str              # SHA-256 over the record's canonical bytes incl prev_hash
    sig: bytes             # Ed25519 over hash
```

Records and messages are serialized with deterministic CBOR; the link carries `Fragment`s whose reassembled `data` is the CBOR `Message` (decisions.md D2, D6).

Identity and keys per node: `keys/node.key` (Ed25519 private), `keys/node.pub`, `keys/aes.key` (32 bytes), and the partner's `keys/partner.pub` copied in before the run (decisions.md D10).

## Config (defaults)

```toml
[audio]
sample_rate = 16000
chunk_seconds = 2

[stt]
model = "small"          # faster-whisper

[link]
max_payload_bytes = 200
bandwidth_bps = 1000
latency_ms = 300
loss_rate = 0.05

[identity]
node_name = "A"
partner_name = "B"
```

## Non-goals (MVP)

No spell/skill layer, no presence sensing, no mesh routing, no real radios, no external anchoring, no stealth routing, no cloud. See `../partnerLink.md` "Deferred past MVP."
