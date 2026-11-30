# Partner Link — POC

MVP proof of concept. Specs in [`../spec/`](../spec/); concept in [`../partnerLink.md`](../partnerLink.md).

Test-first scaffold: the data model and plumbing (`models.py`, `config.py`, `keys.py`) are implemented; the component logic is stubbed and raises `NotImplementedError`; the acceptance tests encode each spec's criteria and are **red** until the stubs are filled in.

## Layout

```
partnerlink/
  models.py          shared data model (spec 00)   [done]
  config.py keys.py  config + key bootstrap          [done]
  audio/             capture, chunker, transcribe, label (spec 01)
  log/               secure_log, serialize (spec 02)
  messaging/         frame, fragment, messenger, present (spec 03)
  link/              base, loopback, socket_link (spec 04)
  node.py            two-node wiring (spec 05)
tests/               one test module per spec
scripts/             gen_keys.py, run_node.py
config.toml          defaults (spec 00 / decisions.md)
```

## Setup

```
cd poc
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
python -m spacy download en_core_web_sm    # for the labeler (build step 3)
python scripts/gen_keys.py keys
```

## Test

```
pytest            # red now; goes green as each build step lands
```

## Build order (spec 05 / partnerLink.md)

1. Secure log + hash chain + link shim — `log/`, `link/loopback.py`, `log/serialize.py`
2. Transcription — `audio/` capture, chunker, transcribe
3. Parse + label — `audio/label.py`
4. Active-listen framing + send/receive — `messaging/`, `link/socket_link.py`
5. Two-node end to end — `node.py`, the harness

Each step turns its spec's acceptance tests green.
