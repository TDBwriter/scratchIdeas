#!/usr/bin/env python3
"""Generate this node's keys (decisions.md D10).

Usage: python scripts/gen_keys.py [keys_dir]   (default: keys)
"""

import sys

from partnerlink import keys


def main() -> None:
    d = sys.argv[1] if len(sys.argv) > 1 else "keys"
    keys.generate(d)
    print(f"Wrote node.key, node.pub, aes.key to {d}/")
    print("Share node.pub with your partner; place their key here as partner.pub.")


if __name__ == "__main__":
    main()
