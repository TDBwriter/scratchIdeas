"""Config loading. Matches config.toml / spec 00. Implemented (plumbing)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore


@dataclass
class AudioCfg:
    sample_rate: int = 16000
    chunk_seconds: int = 2


@dataclass
class SttCfg:
    model: str = "small"


@dataclass
class LinkCfg:
    max_payload_bytes: int = 200
    bandwidth_bps: int = 1000
    latency_ms: int = 300
    loss_rate: float = 0.05


@dataclass
class IdentityCfg:
    node_name: str = "A"
    partner_name: str = "B"


@dataclass
class Config:
    audio: AudioCfg
    stt: SttCfg
    link: LinkCfg
    identity: IdentityCfg

    @staticmethod
    def load(path: str | Path) -> "Config":
        data = tomllib.loads(Path(path).read_text())
        return Config(
            audio=AudioCfg(**data.get("audio", {})),
            stt=SttCfg(**data.get("stt", {})),
            link=LinkCfg(**data.get("link", {})),
            identity=IdentityCfg(**data.get("identity", {})),
        )
