"""Deterministic CBOR serialization (decisions.md D2). Used for the log-record
canonical bytes and the Message wire format."""

from __future__ import annotations

from typing import Any


def dumps(obj: Any) -> bytes:
    """Encode to deterministic/canonical CBOR (sorted keys, definite lengths)."""
    raise NotImplementedError  # build step 1


def loads(data: bytes) -> Any:
    raise NotImplementedError  # build step 1
