"""Unit tests covering checksum repair and missing-word search."""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from rabbyseed.engine import (
    BIP39Checksum,
    MissingWordSearch,
    Wordlist,
    WordlistError,
)

