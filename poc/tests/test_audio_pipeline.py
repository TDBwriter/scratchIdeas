"""Spec 01 acceptance. Chunker test is red until implemented (build step 1);
transcription/labeling need a fixture + model (xfail for now)."""

import pytest

from partnerlink.audio.chunker import Chunker


def test_chunks_contiguous():
    ch = Chunker(sample_rate=16000, chunk_seconds=2)
    frame = b"\x00\x00" * 1600  # 0.1 s at 16 kHz
    chunks = []
    for _ in range(50):  # ~5 s of audio
        c = ch.push(frame)
        if c is not None:
            chunks.append(c)
    assert len(chunks) >= 2
    for a, b in zip(chunks, chunks[1:]):
        assert a.end_time == b.start_time   # contiguous
        assert b.seq == a.seq + 1           # monotonic


@pytest.mark.xfail(reason="needs an audio fixture + model (build step 2)", strict=False)
def test_transcription_wer_baseline():
    raise AssertionError("fixture + WER baseline TODO")


@pytest.mark.xfail(reason="needs a labeled fixture (build step 3)", strict=False)
def test_label_precision_recall():
    raise AssertionError("labeled fixture TODO")
