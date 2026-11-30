# 03 — Messaging

## Purpose
Detect a proword frame in the operator's own transcript, send it to the partner over the link, and present inbound messages (display + speak). This is the MVP's "active listening."

## Data
Consumes: `TranscriptSegment[]` (from 01), inbound bytes (from 04). Produces: `Message` (see 00), outbound bytes, presented and spoken output.

## Interface
```python
class FrameParser:
    def __init__(self, sender: str, partner: str): ...
    def feed(self, segment: TranscriptSegment) -> Optional[Frame]: ...   # None until a frame closes

class Messenger:
    def __init__(self, link: Link, signer: Ed25519PrivateKey,
                 partner_key: Ed25519PublicKey, identity: Identity): ...
    def send(self, frame: Frame) -> Message: ...
    def poll(self) -> Optional[Message]: ...   # verified inbound, or None

class Presenter(Protocol):
    def show(self, msg: Message) -> None: ...   # console / HUD stub
    def speak(self, msg: Message) -> None: ...  # Piper TTS
```

## Behavior
- Frame grammar: `<addressee>, this is <sender> [<body>] over|out`. FrameParser MUST match case-insensitively, tolerate filler and ASR noise around the anchors ("this is", "over"), and close the frame on the terminator.
- Only a frame addressed to the partner (addressee ≈ partner, sender ≈ self) is sent; all else is ignored and logged only by 01. This realizes the two MVP intents: framed-to-partner vs ambient.
- A `Message` MUST be signed (Ed25519 over the canonical bytes of `msg_id|sender|recipient|sent_at|body`). The receiver MUST verify and drop invalid messages.
- The serialized `Message` is carried as one or more `Fragment`s (D6); a `Message` over the link limit MUST be fragmented and reassembled. The Ed25519 signature covers the whole `Message`, verified after reassembly. Truncation is not used.
- `Presenter.show` writes to the console/HUD stub; `Presenter.speak` uses Piper. In the MVP both run on receipt (stealth/whisper routing deferred, so delivery is always audio).
- Delivery uses a stop-and-wait ACK with up to 2 retries per fragment (D5); full reliability (windowing, store-and-forward) is Phase 1.

## Acceptance tests
- "Bravo, this is Alpha, suspect heading north, over" yields exactly one `Frame`, body `suspect heading north`, terminator `over`.
- Ambient speech with no frame yields no `Frame` over a 2-minute sample.
- A sent `Message` round-trips the link and is shown and spoken on the partner node.
- A `Message` with a flipped body byte fails signature verification and is dropped.
- A body longer than `max_payload_bytes` is fragmented and reassembled intact.

## Deferred
Stealth whisper routing and the audio/HUD-only delivery flag (Phase 1); team addressing beyond the pair; the spell / "to-the-kit" intent.

## Resolved (spec review — see decisions.md)
- **Frame parser: anchored + fuzzy** (D4) — anchor on "this is" and the terminator, fuzzy-match for ASR noise, match callsigns from config; thresholds tuned empirically in build step 4.
- **Reliability: stop-and-wait ACK with ≤2 retries per fragment** (D5); windowing and store-and-forward are Phase 1.
- **Wire framing: `Fragment` envelope** (D6) — the signature covers the whole reassembled `Message`.
