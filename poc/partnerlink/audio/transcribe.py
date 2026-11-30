"""Transcriber (spec 01). faster-whisper reference impl."""

from __future__ import annotations

from typing import Protocol

from ..models import AudioChunk, TranscriptSegment


class Transcriber(Protocol):
    def transcribe(self, chunk: AudioChunk) -> list[TranscriptSegment]:
        ...


class FasterWhisperTranscriber:
    def __init__(self, model: str = "small", device: str = "auto") -> None:
        self.model = model
        self.device = device

    def transcribe(self, chunk: AudioChunk) -> list[TranscriptSegment]:
        raise NotImplementedError  # build step 2
