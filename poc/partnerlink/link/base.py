"""Link interface + config (spec 04)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol


@dataclass
class LinkConfig:
    max_payload_bytes: int = 200
    bandwidth_bps: int = 1000
    latency_ms: int = 300
    loss_rate: float = 0.05


class Link(Protocol):
    def send(self, payload: bytes) -> None:
        """Send to the peer. Payloads over max_payload_bytes are dropped (D7)."""
        ...

    def recv(self, timeout: float) -> Optional[bytes]:
        ...

    @property
    def config(self) -> LinkConfig:
        ...
