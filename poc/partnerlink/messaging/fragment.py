"""Fragmentation (spec 03/04, decisions.md D6). A Message is CBOR-encoded, then
split into Fragments that each fit max_payload_bytes. Reassembled data is the
CBOR Message; the Ed25519 signature covers the whole Message."""

from __future__ import annotations

from typing import Optional

from ..models import Fragment, Message


def fragment(msg: Message, max_payload_bytes: int) -> list[Fragment]:
    raise NotImplementedError  # build step 4


class Reassembler:
    """Collects Fragments by msg_id; returns the Message once all arrive."""

    def add(self, frag: Fragment) -> Optional[Message]:
        raise NotImplementedError  # build step 4
