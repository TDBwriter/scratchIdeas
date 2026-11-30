"""Spec 04 acceptance. Red until LoopbackLink is implemented (build step 1)."""

from partnerlink.link.base import LinkConfig
from partnerlink.link.loopback import LoopbackLink


def make_pair(cfg: LinkConfig):
    a, b = LoopbackLink(cfg), LoopbackLink(cfg)
    a.pair_with(b)
    b.pair_with(a)
    return a, b


def test_roundtrip_delivers():
    a, b = make_pair(LinkConfig(loss_rate=0.0, latency_ms=0, bandwidth_bps=10_000))
    a.send(b"hello")
    assert b.recv(timeout=1.0) == b"hello"


def test_oversize_payload_dropped():
    # A payload over the limit is dropped by the shim, forcing fragmentation (D7).
    a, b = make_pair(LinkConfig(max_payload_bytes=10, loss_rate=0.0))
    a.send(b"x" * 50)
    assert b.recv(timeout=0.2) is None


def test_loss_rate_approx():
    a, b = make_pair(LinkConfig(loss_rate=0.5, latency_ms=0, bandwidth_bps=1_000_000))
    for _ in range(1000):
        a.send(b"p")
    got = 0
    while b.recv(timeout=0.01) is not None:
        got += 1
    assert 400 <= got <= 600  # ~50% within margin
