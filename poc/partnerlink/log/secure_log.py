"""SecureLog (spec 02). Append-only hash chain: each record is AES-GCM encrypted
at rest, SHA-256 hash-chained to its predecessor, and Ed25519 signed. verify()
recomputes the chain and reports the first broken seq."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from ..models import AudioChunk, Label, LogRecord, TranscriptSegment

GENESIS_PREV_HASH = "0" * 64


@dataclass
class VerifyResult:
    ok: bool
    first_broken_seq: Optional[int]
    reason: Optional[str]


class SecureLog:
    def __init__(self, dir: str | Path, device_key: Ed25519PrivateKey, aes_key: bytes) -> None:
        self.dir = Path(dir)
        self.device_key = device_key
        self.aes_key = aes_key

    def append(
        self,
        chunk: AudioChunk,
        transcript: list[TranscriptSegment],
        labels: list[Label],
    ) -> LogRecord:
        """Encrypt the pcm, write the blob, fsync, then append the record.
        Atomic: a crash MUST NOT leave a partial record in the chain."""
        raise NotImplementedError  # build step 1

    def read(self, seq: int) -> LogRecord:
        raise NotImplementedError  # build step 1

    def verify(self) -> VerifyResult:
        """Recompute every hash, check every signature and prev_hash linkage."""
        raise NotImplementedError  # build step 1
