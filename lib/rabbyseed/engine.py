"""Core logic for BIP39 checksum repair and missing-word search.

All operations are deterministic and offline: the caller supplies the wordlist
file and the mnemonic phrase, and results are returned as plain data.
"""

