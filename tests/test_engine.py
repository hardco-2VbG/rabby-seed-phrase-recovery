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


def build_sample_wordlist() -> Wordlist:
    """Build a compact deterministic 2048-word list for testing."""
    words = ["word%04d" % index for index in range(2048)]
    return Wordlist(words)


class ChecksumRepairTests(unittest.TestCase):
    def setUp(self) -> None:
        self.wordlist = build_sample_wordlist()
        self.checksum = BIP39Checksum(self.wordlist)

    def test_repair_produces_valid_phrase(self) -> None:
        broken = ["word0000"] * 11 + ["word0001"]
        self.assertFalse(self.checksum.is_valid(broken))
        repaired = self.checksum.repair(broken)
        self.assertIsNotNone(repaired)
        self.assertEqual(len(repaired), 12)
        self.assertTrue(self.checksum.is_valid(repaired))

    def test_repair_keeps_already_valid_phrase(self) -> None:
        # Derive a valid phrase from the all-zero entropy seed, then confirm
        # that repair leaves the final checksum word untouched.
        seed = ["word0000"] * 12
        valid = self.checksum.repair(seed)
        self.assertIsNotNone(valid)
        self.assertTrue(self.checksum.is_valid(valid))
        repaired = self.checksum.repair(valid)
        self.assertEqual(repaired, valid)


class MissingWordSearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.wordlist = build_sample_wordlist()
        self.search = MissingWordSearch(self.wordlist)

    def test_search_finds_missing_word(self) -> None:
        phrase = ["word0000"] * 11 + ["word0001"]
        repaired = BIP39Checksum(self.wordlist).repair(phrase)
        self.assertIsNotNone(repaired)
        masked = list(repaired)
        masked[-1] = "?"
        matches = self.search.candidates(masked)
        self.assertIn(repaired, matches)
        self.assertTrue(all(len(match) == 12 for match in matches))

    def test_wordlist_rejects_wrong_size(self) -> None:
        with self.assertRaises(WordlistError):
            Wordlist(["alpha", "beta"])


if __name__ == "__main__":
    unittest.main()
