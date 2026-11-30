"""SocketLink (spec 04): UDP between two processes or two laptops (decisions.md
D7). Same drop/latency/throttle model as loopback. Swappable for a real
MeshtasticLink on hardware."""

from __future__ import annotations

from typing import Optional

from .base import LinkConfig


class SocketLink:
    def __init__(
        self,
        bind: tuple[str, int],
        peer: tuple[str, int],
        config: Optional[LinkConfig] = None,
    ) -> None:
        self.bind = bind
        self.peer = peer
        self._config = config or LinkConfig()

    def send(self, payload: bytes) -> None:
        raise NotImplementedError  # build step 4

    def recv(self, timeout: float) -> Optional[bytes]:
        raise NotImplementedError  # build step 4

    @property
    def config(self) -> LinkConfig:
        return self._config
