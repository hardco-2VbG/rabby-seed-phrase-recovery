#!/usr/bin/env python3
"""Executable entry point for the rabby-seed-phrase CLI."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from rabbyseed.engine import main


if __name__ == "__main__":
    raise SystemExit(main())
