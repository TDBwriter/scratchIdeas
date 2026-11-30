"""LoopbackLink (spec 04): in-process queue applying the same drop/latency/
throttle model as the socket link. For unit tests and single-host metrics."""

from __future__ import annotations

from typing import Optional

from .base import LinkConfig


class LoopbackLink:
    def __init__(self, config: Optional[LinkConfig] = None) -> None:
        self._config = config or LinkConfig()

    def pair_with(self, other: "LoopbackLink") -> None:
        """Connect two loopback links so one's send reaches the other's recv."""
        raise NotImplementedError  # build step 1

    def send(self, payload: bytes) -> None:
        raise NotImplementedError  # build step 1

    def recv(self, timeout: float) -> Optional[bytes]:
        raise NotImplementedError  # build step 1

    @property
    def config(self) -> LinkConfig:
        return self._config
