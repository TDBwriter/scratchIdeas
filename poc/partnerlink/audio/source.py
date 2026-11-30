"""Audio sources (spec 01). 16 kHz mono 16-bit PCM frames."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator, Protocol


class AudioSource(Protocol):
    def frames(self) -> Iterator[bytes]:
        """Yield 16-bit mono PCM frames at sample_rate."""
        ...


class SoundDeviceSource:
    """Live mic capture via sounddevice. For the live demo."""

    def __init__(self, sample_rate: int = 16000, frame_ms: int = 100) -> None:
        self.sample_rate = sample_rate
        self.frame_ms = frame_ms

    def frames(self) -> Iterator[bytes]:
        raise NotImplementedError  # build step 1


class FileSource:
    """Replay a WAV file as frames. For CI and fixtures."""

    def __init__(self, path: str | Path, sample_rate: int = 16000, frame_ms: int = 100) -> None:
        self.path = Path(path)
        self.sample_rate = sample_rate
        self.frame_ms = frame_ms

    def frames(self) -> Iterator[bytes]:
        raise NotImplementedError  # build step 1
