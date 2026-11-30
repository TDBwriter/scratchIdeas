# 04 — Link shim

## Purpose
Emulate a LoRa link over a local transport so messaging is proven under real constraints — tiny payloads, latency, loss — with no radio. One interface; swap the implementation for real hardware later.

## Data
Consumes and produces: opaque bytes (framed `Message`s from 03).

## Interface
```python
@dataclass
class LinkConfig:
    max_payload_bytes: int = 200
    bandwidth_bps: int = 1000
    latency_ms: int = 300
    loss_rate: float = 0.05

class Link(Protocol):
    def send(self, payload: bytes) -> None: ...        # to the peer
    def recv(self, timeout: float) -> Optional[bytes]: ...
    @property
    def config(self) -> LinkConfig: ...

class LoopbackLink(Link): ...   # same process, for unit tests
class SocketLink(Link): ...     # UDP between two processes or two laptops
```

## Behavior
- The shim MUST drop payloads larger than `max_payload_bytes` — forcing the fragmentation contract in 03 rather than hiding it.
- The shim MUST enforce `bandwidth_bps` (throttle), add `latency_ms` (with small jitter), and drop each payload independently with probability `loss_rate`.
- No ordering guarantee beyond the transport's (UDP: unordered, lossy); messaging handles reassembly and any reliability.
- `SocketLink` MUST work both across two machines on a LAN (two-laptop demo) and on loopback (one laptop, two processes).
- On real hardware a `MeshtasticLink` implements the same interface; nothing above 04 changes.

## Acceptance tests
- Measured throughput over 60 s ≈ `bandwidth_bps` (±10%).
- Measured loss ≈ `loss_rate` (±2 points) over 1000 sends.
- Added latency ≈ `latency_ms` (within jitter).
- A payload over `max_payload_bytes` is dropped by the shim.
- Two-process loopback and two-laptop socket both deliver a round-trip message.

## Deferred
Real LoRa (Meshtastic) binding; multi-bearer selection and PACE (the adaptive-radio layer, well past MVP); mesh and multi-hop routing.

## Resolved (spec review — see decisions.md)
- **Transport: UDP** for `SocketLink`; `LoopbackLink` is an in-process queue with the same drop/latency/throttle model (D7). TCP rejected — it would hide the loss the POC demonstrates.
