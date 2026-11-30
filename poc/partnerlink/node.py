"""Node (spec 05). Wires the capture->log pipeline and the messaging loop for one
node, over a given Link. Two Nodes form the pair."""

from __future__ import annotations

from .config import Config
from .link.base import Link


class Node:
    def __init__(self, config: Config, link: Link) -> None:
        self.config = config
        self.link = link

    def start(self) -> None:
        """Run the capture->log and messaging loops (threads/async)."""
        raise NotImplementedError  # build step 5

    def stop(self) -> None:
        raise NotImplementedError  # build step 5
