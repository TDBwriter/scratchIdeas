"""Shared test fixtures and synthetic-audio helpers."""

from __future__ import annotations

import math
import struct

import pytest

from partnerlink import keys
from partnerlink.models import AudioChunk


def make_pcm(seconds: float = 2.0, sample_rate: int = 16000, freq: float = 0.0) -> bytes:
    """16-bit mono PCM: silence (freq=0) or a test tone."""
    n = int(seconds * sample_rate)
    if freq == 0.0:
        return b"\x00\x00" * n
    out = bytearray()
    for i in range(n):
        v = int(3000 * math.sin(2 * math.pi * freq * i / sample_rate))
        out += struct.pack("<h", v)
    return bytes(out)


@pytest.fixture
def chunk() -> AudioChunk:
    return AudioChunk(seq=0, start_time=0.0, end_time=2.0, sample_rate=16000, pcm=make_pcm(2.0))


@pytest.fixture
def node_keys(tmp_path):
    kd = tmp_path / "keys"
    keys.generate(kd)
    return keys.load(kd)
