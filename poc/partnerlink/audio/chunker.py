"""Chunker (spec 01). Assembles frames into contiguous AudioChunks of
chunk_seconds (decisions.md D1: 2 s)."""

from __future__ import annotations

from typing import Optional

from ..models import AudioChunk


class Chunker:
    def __init__(self, sample_rate: int, chunk_seconds: int) -> None:
        self.sample_rate = sample_rate
        self.chunk_seconds = chunk_seconds

    def push(self, frame: bytes) -> Optional[AudioChunk]:
        """Accept a PCM frame; return an AudioChunk when one fills, else None.

        MUST emit contiguous chunks: chunk[n].end_time == chunk[n+1].start_time,
        seq monotonic from 0, no gaps or overlaps.
        """
        raise NotImplementedError  # build step 1
