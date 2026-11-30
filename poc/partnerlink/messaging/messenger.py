"""Messenger (spec 03). Signs and sends a Frame as a Message over the Link
(fragmented, stop-and-wait ACK + <=2 retries per fragment, decisions.md D5);
polls, verifies and reassembles inbound messages."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from ..link.base import Link
from ..models import Frame, Message


@dataclass
class Identity:
    node_name: str
    partner_name: str


class Messenger:
    def __init__(
        self,
        link: Link,
        signer: Ed25519PrivateKey,
        partner_key: Ed25519PublicKey,
        identity: Identity,
    ) -> None:
        self.link = link
        self.signer = signer
        self.partner_key = partner_key
        self.identity = identity

    def send(self, frame: Frame) -> Message:
        raise NotImplementedError  # build step 4

    def poll(self) -> Optional[Message]:
        """Verified inbound Message, or None. Invalid signatures are dropped."""
        raise NotImplementedError  # build step 4
