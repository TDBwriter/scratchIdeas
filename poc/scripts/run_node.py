#!/usr/bin/env python3
"""Run one node (demo). Scaffold: Node.start is not yet implemented (build step 5).

Usage: python scripts/run_node.py [config.toml]
"""

import sys

from partnerlink.config import Config
from partnerlink.link.loopback import LoopbackLink
from partnerlink.node import Node


def main() -> None:
    cfg = Config.load(sys.argv[1] if len(sys.argv) > 1 else "config.toml")
    node = Node(cfg, LoopbackLink())
    node.start()


if __name__ == "__main__":
    main()
