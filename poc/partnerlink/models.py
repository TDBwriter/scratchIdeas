"""Shared data model. Contracts from spec/00-overview.md — implemented in full
(pure data, no logic). `time` is a float of UNIX seconds (system clock on the
POC, GPS-derived on hardware; decisions.md D3)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


@dataclass(frozen=True)
class AudioChunk:
    seq: int                 # monotonic, 0-based, contiguous
    start_time: float
    end_time: float
    sample_rate: int         # 16000
    pcm: bytes               # 16-bit mono PCM


@dataclass(frozen=True)
class TranscriptSegment:
    chunk_seq: int
    start_time: float
    end_time: float
    text: str
    speaker: Optional[str]   # None in the MVP unless diarization is on
    confidence: float


class LabelType(Enum):
    PERSON = "PERSON"
    LOCATION = "LOCATION"
    TIME = "TIME"
    VEHICLE = "VEHICLE"
    CALLSIGN = "CALLSIGN"
    PLATE = "PLATE"
    PROWORD_FRAME = "PROWORD_FRAME"


@dataclass(frozen=True)
class Label:
    chunk_seq: int
    start_char: int          # offset within the segment text
    end_char: int
    type: LabelType
    value: str
    confidence: float


@dataclass(frozen=True)
class Frame:                 # a parsed proword message
    addressee: str
    sender: str
    body: str
    terminator: str          # "over" | "out"
    chunk_seq: int


@dataclass(frozen=True)
class Message:               # what crosses the link
    msg_id: str              # uuid4 hex (16 bytes)
    sender: str
    recipient: str
    sent_at: float
    body: str
    sig: bytes               # Ed25519 over the canonical bytes


@dataclass(frozen=True)
class Fragment:              # what the link actually carries (decisions.md D6)
    msg_id: str              # matches the Message
    idx: int                 # 0-based
    count: int               # total fragments
    data: bytes              # slice of the CBOR-encoded Message


@dataclass(frozen=True)
class LogRecord:             # one secured entry
    seq: int
    timestamp: float
    audio_ref: str           # path/id of the encrypted chunk blob
    audio_hash: str          # SHA-256 of plaintext PCM (hex)
    transcript: tuple[TranscriptSegment, ...]
    labels: tuple[Label, ...]
    prev_hash: str           # hex
    hash: str                # SHA-256 over the record's canonical bytes (hex)
    sig: bytes               # Ed25519 over hash


# --- Routing / vocal control (spec 06, feature add A1) ---

class Intent(Enum):
    TO_PARTNER = "TO_PARTNER"
    TO_KIT = "TO_KIT"
    AMBIENT = "AMBIENT"


@dataclass(frozen=True)
class Command:               # a parsed kit invocation
    skill: str               # resolved skill name
    args_text: str           # the utterance after the invocation
    segment: TranscriptSegment


@dataclass(frozen=True)
class Response:              # what a skill returns, rendered to display + TTS
    text: str                # shown on HUD / console
    speech: Optional[str] = None   # spoken via TTS; None = silent
    hold_floor: bool = False # True if the skill now owns subsequent utterances


@dataclass(frozen=True)
class RouteResult:
    intent: Intent
    frame: Optional[Frame] = None        # when TO_PARTNER
    response: Optional[Response] = None   # when TO_KIT
