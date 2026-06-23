"""Core logic for BIP39 checksum repair and missing-word search.

All operations are deterministic and offline: the caller supplies the wordlist
file and the mnemonic phrase, and results are returned as plain data.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from typing import Iterable, List, Optional, Sequence, Tuple

VALID_WORD_COUNTS = (12, 15, 18, 21, 24)


class WordlistError(ValueError):
    """Raised when a wordlist file is missing, malformed or duplicated."""


class Wordlist:
    """A BIP39-style wordlist loaded from an external file.

