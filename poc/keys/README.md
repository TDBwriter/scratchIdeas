# Keys

Key bootstrap for the POC (see `../../spec/decisions.md` D10). **Real key files are gitignored** — only this README is committed.

```
python scripts/gen_keys.py keys      # creates node.key, node.pub, aes.key here
```

Then, before a two-node run, copy your partner's `node.pub` into this directory as `partner.pub` (the in-person pairing stand-in). No network key exchange in the POC.

Files:
- `node.key` — Ed25519 private (32 raw bytes)
- `node.pub` — Ed25519 public
- `aes.key` — 32 random bytes, AES-256-GCM at-rest key
- `partner.pub` — partner's Ed25519 public, copied in before the run
