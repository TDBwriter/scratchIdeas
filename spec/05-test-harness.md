# 05 — Test harness and metrics

## Purpose
Run two nodes end to end and measure the MVP's "done looks like": a framed message crosses to the partner within a second or two over a constrained link, while both nodes keep a verifiable log. Collect the metrics.

## Data
Consumes: audio fixtures (WAV + reference transcripts and labels), `config.toml`. Produces: a `Metrics` record and a pass/fail against the acceptance thresholds.

## Interface
```python
class Node:
    def __init__(self, config: Config, link: Link): ...
    def start(self) -> None: ...   # runs the capture→log and messaging loops
    def stop(self) -> None: ...

class Scenario:
    # feeds a recorded WAV (or live mic) into node A's AudioSource and asserts on node B
    def run(self) -> Metrics: ...

@dataclass
class Metrics:
    speak_to_seen_ms: list[float]
    wer: float
    label_precision: float
    label_recall: float
    delivery_rate: float
    storage_bytes_per_hour: float
```

## Behavior
- A scripted scenario feeds known audio (fixtures with reference transcripts and labels) into node A and captures what node B shows.
- `speak_to_seen` is measured from the end of the spoken frame (in the fixture timeline) to `Presenter.show` on B, with both nodes on one host so the clock is shared (D8).
- `delivery_rate` = messages shown on B ÷ messages sent by A, under the configured loss.
- The tamper-evidence tests from 02 run here against the logs both nodes produced.
- A replaceable `AudioSource` (`FileSource` for CI, `SoundDeviceSource` for a live demo) lets the whole harness run headless in CI.

## Acceptance (MVP done)
- End to end: at least one framed message spoken into A is shown and spoken on B.
- `speak_to_seen` median ≤ 2500 ms (D9; measure-and-report, revisit against chunk length).
- `delivery_rate` ≥ 0.9 at `loss_rate` 0.05 with the fragmentation/retry from 03.
- Both nodes' logs `verify()` ok; the injected-tamper cases fail as specified in 02.
- WER and label precision/recall are reported (measure-and-report; no hard gate for the POC).
- `storage_bytes_per_hour` reported and under the `../partnerLink.md` estimate (~200 MB/hr upper bound).

## Deferred
Hardware-in-the-loop (Jetson, LoRa, glasses); the live two-laptop demo recording (the 60-second portfolio video); stress and soak tests.

## Resolved (spec review — see decisions.md)
- **Targets** (D9): `speak_to_seen` median ≤ 2500 ms (goal, measure-and-report); `delivery_rate` ≥ 0.90 at 5 % loss (hard); WER and labels measure-and-report; storage < 200 MB/hr (hard). Revisit after the first run.
- **Latency measured on a single host** (D8) — shared clock; the two-laptop run validates function, not precise latency.
