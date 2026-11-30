"""Spec 05 acceptance (MVP "done"). End-to-end; xfail until all components and
Node exist (build step 5). Latency is measured single-host (D8)."""

import pytest


@pytest.mark.xfail(reason="end-to-end: needs all components + Node (build step 5)", strict=False)
def test_framed_message_delivered_end_to_end():
    # Feed a known frame into node A; assert node B shows + speaks it, under the
    # configured link loss, while both logs verify() ok.
    raise AssertionError("TODO once Node is implemented")


@pytest.mark.xfail(reason="needs end-to-end run for real numbers (D9)", strict=False)
def test_delivery_rate_at_5pct_loss():
    raise AssertionError("delivery_rate >= 0.90 target, measured after build step 5")
