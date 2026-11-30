"""Key bootstrap (decisions.md D10). Implemented (plumbing), so gen_keys works.

Each node holds a keys/ dir:
  node.key    Ed25519 private (32 raw bytes)
  node.pub    Ed25519 public  (32 raw bytes)
  aes.key     32 random bytes (AES-256-GCM at-rest key)
  partner.pub Ed25519 public of the partner, copied in before the run
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

_RAW = serialization.Encoding.Raw
_PRIV = serialization.PrivateFormat.Raw
_PUB = serialization.PublicFormat.Raw
_NOENC = serialization.NoEncryption()


@dataclass
class NodeKeys:
    signing: Ed25519PrivateKey
    verify_self: Ed25519PublicKey
    partner_verify: Optional[Ed25519PublicKey]
    aes_key: bytes


def generate(keys_dir: str | Path) -> None:
    """Create node.key, node.pub and aes.key. Does not overwrite existing keys."""
    d = Path(keys_dir)
    d.mkdir(parents=True, exist_ok=True)
    if (d / "node.key").exists():
        raise FileExistsError(f"{d/'node.key'} already exists; refusing to overwrite")
    priv = Ed25519PrivateKey.generate()
    (d / "node.key").write_bytes(priv.private_bytes(_RAW, _PRIV, _NOENC))
    (d / "node.pub").write_bytes(priv.public_key().public_bytes(_RAW, _PUB))
    (d / "aes.key").write_bytes(os.urandom(32))


def load(keys_dir: str | Path) -> NodeKeys:
    d = Path(keys_dir)
    signing = Ed25519PrivateKey.from_private_bytes((d / "node.key").read_bytes())
    verify_self = Ed25519PublicKey.from_public_bytes((d / "node.pub").read_bytes())
    partner = None
    if (d / "partner.pub").exists():
        partner = Ed25519PublicKey.from_public_bytes((d / "partner.pub").read_bytes())
    aes_key = (d / "aes.key").read_bytes()
    return NodeKeys(signing, verify_self, partner, aes_key)
