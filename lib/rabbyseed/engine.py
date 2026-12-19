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

    The list must contain 2048 unique lowercase words, one per line. Blank
    lines and leading/trailing whitespace are ignored.
    """

    def __init__(self, words: Sequence[str]) -> None:
        cleaned = [word.strip() for word in words if word.strip()]
        if len(cleaned) != 2048:
            raise WordlistError(
                "wordlist must contain exactly 2048 words, got %d" % len(cleaned)
            )
        if len(set(cleaned)) != len(cleaned):
            raise WordlistError("wordlist contains duplicate entries")
        if any(word != word.lower() for word in cleaned):
            raise WordlistError("wordlist entries must be lowercase")
        self._words: Tuple[str, ...] = tuple(cleaned)
        self._index = {word: position for position, word in enumerate(self._words)}

    @classmethod
    def from_file(cls, path: str) -> "Wordlist":
        """Load a wordlist from a UTF-8 text file."""
        try:
            with open(path, "r", encoding="utf-8") as handle:
                raw = handle.read().splitlines()
        except OSError as exc:
            raise WordlistError("cannot read wordlist: %s" % exc) from exc
        return cls(raw)

    def __len__(self) -> int:
        return len(self._words)

    def __iter__(self) -> Iterable[str]:
        return iter(self._words)

    def words(self) -> Tuple[str, ...]:
        return self._words

    def index_of(self, word: str) -> int:
        try:
            return self._index[word]
        except KeyError as exc:
            raise WordlistError("word not in wordlist: %s" % word) from exc

    def contains(self, word: str) -> bool:
        return word in self._index

    def validate_phrase(self, words: Sequence[str]) -> List[str]:
        """Return every word in ``words`` that is absent from the wordlist."""
        return [word for word in words if word not in self._index]


class BIP39Checksum:
    """Encode, decode and repair BIP39 mnemonic checksums."""

    def __init__(self, wordlist: Wordlist) -> None:
        self.wordlist = wordlist

    @staticmethod
    def checksum_length(word_count: int) -> int:
        if word_count not in VALID_WORD_COUNTS:
            raise ValueError("unsupported word count: %d" % word_count)
        return word_count // 3

    def encode_indices(self, indices: Sequence[int]) -> str:
        """Convert 11-bit word indices into a bit string."""
        if len(indices) not in VALID_WORD_COUNTS:
            raise ValueError("unsupported word count: %d" % len(indices))
        chunks = []
        for index in indices:
            if not 0 <= index < 2048:
                raise ValueError("index out of range: %d" % index)
            chunks.append(format(index, "011b"))
        return "".join(chunks)

    def entropy_bits(self, indices: Sequence[int]) -> str:
        bits = self.encode_indices(indices)
        checksum_size = self.checksum_length(len(indices))
        return bits[: len(bits) - checksum_size]

    def expected_checksum(self, indices: Sequence[int]) -> str:
        entropy = self.entropy_bits(indices)
        byte_length = len(entropy) // 8
        entropy_bytes = int(entropy, 2).to_bytes(byte_length, "big")
        digest = hashlib.sha256(entropy_bytes).digest()
        first_bits = format(digest[0], "08b")
        return first_bits[: self.checksum_length(len(indices))]

    def is_valid(self, words: Sequence[str]) -> bool:
        if len(words) not in VALID_WORD_COUNTS:
            return False
        try:
            indices = [self.wordlist.index_of(word) for word in words]
        except WordlistError:
            return False
        bits = self.encode_indices(indices)
        checksum_size = self.checksum_length(len(indices))
        return bits[-checksum_size:] == self.expected_checksum(indices)

    def repair(self, words: Sequence[str]) -> Optional[List[str]]:
        """Repair the final word so the phrase carries a valid checksum."""
        if len(words) not in VALID_WORD_COUNTS:
            return None
        try:
            indices = [self.wordlist.index_of(word) for word in words]
        except WordlistError:
            return None
        bits = self.encode_indices(indices)
        checksum_size = self.checksum_length(len(indices))
        entropy = bits[: len(bits) - checksum_size]
        checksum = self.expected_checksum(indices)
        final_index = int(entropy[-11:] + checksum, 2)
        repaired = list(words)
        repaired[-1] = self.wordlist.words()[final_index]
        return repaired


class MissingWordSearch:
    """Search for a single missing word in a mnemonic phrase."""

    def __init__(self, wordlist: Wordlist) -> None:
        self.wordlist = wordlist
        self.checksum = BIP39Checksum(wordlist)

    def parse(self, phrase: str) -> List[str]:
        """Split a phrase, accepting ``?`` or ``_`` as a missing-word marker."""
        words = phrase.split()
        for position, word in enumerate(words):
            if word in ("?", "_"):
                words[position] = "?"
        return words

    def candidates(self, words: Sequence[str]) -> List[List[str]]:
        """Return every phrase that fills the single missing word validly."""
        if len(words) not in VALID_WORD_COUNTS:
            return []
        markers = [position for position, word in enumerate(words) if word == "?"]
        if len(markers) != 1:
            return []
        position = markers[0]
        results: List[List[str]] = []
        for candidate in self.wordlist.words():
            trial = list(words)
            trial[position] = candidate
            if self.checksum.is_valid(trial):
                results.append(trial)
        return results

    def search(self, phrase: str) -> List[List[str]]:
        return self.candidates(self.parse(phrase))


def _format_phrase(words: Sequence[str]) -> str:
    return " ".join(words)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rabby-seed-phrase",
        description="Offline BIP39 checksum repair and missing-word search.",
    )
    parser.add_argument("--wordlist", required=True, help="path to a 2048-word list file")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="check words and checksum")
    validate.add_argument("phrase", nargs="+", help="space separated mnemonic words")

    repair = subparsers.add_parser("repair", help="repair the final checksum word")
    repair.add_argument("phrase", nargs="+", help="space separated mnemonic words")

    search = subparsers.add_parser("search", help="fill one missing word marked with ?")
    search.add_argument("phrase", nargs="+", help="space separated mnemonic words")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        wordlist = Wordlist.from_file(args.wordlist)
    except WordlistError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2

    words = list(args.phrase)
    unknown = wordlist.validate_phrase(words)
    if unknown and args.command != "search":
        print("unknown words: %s" % ", ".join(unknown), file=sys.stderr)
        return 1

    checksum = BIP39Checksum(wordlist)
    if args.command == "validate":
        valid = checksum.is_valid(words)
        print("valid" if valid else "invalid")
        return 0 if valid else 1

    if args.command == "repair":
        repaired = checksum.repair(words)
        if repaired is None:
            print("error: phrase cannot be repaired", file=sys.stderr)
            return 1
        print(_format_phrase(repaired))
        return 0

    search = MissingWordSearch(wordlist)
    matches = search.search(" ".join(words))
    if not matches:
        print("no candidates found", file=sys.stderr)
        return 1
    for match in matches:
        print(_format_phrase(match))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
