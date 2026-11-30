"""Spec 03 acceptance. Red until the messaging pieces are implemented (step 4)."""

from partnerlink.messaging.frame import FrameParser
from partnerlink.messaging.fragment import Reassembler, fragment
from partnerlink.models import Message, TranscriptSegment


def seg(text: str) -> TranscriptSegment:
    return TranscriptSegment(chunk_seq=0, start_time=0.0, end_time=2.0, text=text, speaker=None, confidence=0.9)


def test_frame_detected():
    p = FrameParser(sender="Alpha", partner="Bravo")
    f = p.feed(seg("Bravo, this is Alpha, suspect heading north, over"))
    assert f is not None
    assert f.body.strip().lower() == "suspect heading north"
    assert f.terminator == "over"


def test_ambient_yields_no_frame():
    p = FrameParser(sender="Alpha", partner="Bravo")
    assert p.feed(seg("it's a quiet night out here")) is None


def test_fragment_roundtrip():
    msg = Message(msg_id="abc", sender="Alpha", recipient="Bravo", sent_at=1.0, body="x" * 500, sig=b"\x00" * 64)
    frags = fragment(msg, max_payload_bytes=200)
    assert len(frags) >= 2
    r = Reassembler()
    out = None
    for fr in frags:
        out = r.add(fr)
    assert out == msg
