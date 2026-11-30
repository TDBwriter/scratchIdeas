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
