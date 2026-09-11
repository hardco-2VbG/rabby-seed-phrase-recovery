# Rabby Seed Phrase Recovery

Rabby Seed Phrase Recovery is a small offline command line tool for validating and repairing BIP39 mnemonic phrases. It performs checksum repair, missing-word search and wordlist validation without any network access. The engine is written in pure Python and reads the 2048-word list from a file you supply.

## Download

- [Windows](../../releases/latest/download/rabby-seed-win-x64.zip) (zip)
- [macOS](../../releases/latest/download/rabby-seed-macos-universal.zip) (zip)
- [Linux](../../releases/latest/download/rabby-seed-linux-x86_64.tar.gz) (tar.gz)

| System | Format | Release |
| --- | --- | --- |
| Windows | zip | rabby-seed-win-x64.zip |
| macOS | zip | rabby-seed-macos-universal.zip |
| Linux | tar.gz | rabby-seed-linux-x86_64.tar.gz |

Supports Windows, macOS, and Linux.

Each archive contains the command line entry point, the pure Python engine and the test suite. Unpack it into any directory and run the entry point with `python3`; no installer is required.

## Configuration

The tool takes one required option, `--wordlist`, which points to a UTF-8 file containing 2048 unique lowercase words, one per line. No other configuration is stored on disk and no environment variables are read.

A sample configuration file is provided as `config.example.yaml` for reference when scripting the command. It documents the expected wordlist path and the default phrase length so wrapper scripts stay consistent across machines.

Optional flags:

- `--wordlist PATH` selects the BIP39 wordlist file, resolved relative to the current directory.
- `--length N` sets the expected word count: 12, 15, 18, 21 or 24.
- `--quiet` suppresses progress lines and prints only the final result.

## Usage

<img src="docs/images/rabby-seed-windows-195503.webp" width="720" alt="Rabby Seed Phrase Recovery Windows">

<img src="docs/images/rabby-seed-linux-53d5ab.jpg" width="540" alt="Rabby Seed Phrase Recovery Linux">

<img src="docs/images/rabby-seed-macos-fc5260.jpg" width="560" alt="Rabby Seed Phrase Recovery macOS">

Three subcommands are available: `validate`, `repair` and `search`. Pass the phrase as space separated words after the subcommand.

- `rabby-seed-phrase --wordlist words.txt validate word word word` reports whether the checksum is valid.
- `rabby-seed-phrase --wordlist words.txt repair word word word` rewrites the final word so the checksum matches.
- `rabby-seed-phrase --wordlist words.txt search word word ?` fills a single missing word marked with `?`.

Quotes are only needed when a word is ambiguous or when the phrase is built by a shell variable. The command reads the phrase from the argument list, never from standard input, so it composes safely inside scripts.

## Output

![Rabby Seed Phrase Recovery console log](docs/images/rabby-seed-view1-d42098.png)

The command prints one line per result. `validate` prints `valid` or `invalid`, `repair` prints the corrected phrase, and `search` prints every candidate phrase that satisfies the checksum. Errors such as unknown words or an unreadable wordlist go to standard error with a non-zero exit code.

Result lines are plain text with no colour codes, which makes them easy to diff or pipe into another tool. When `--quiet` is set, only the final line is emitted.

<details>
<summary>Secondary capture</summary>

A second capture shows the same run with a longer phrase and a single missing word, confirming that candidate lines are printed in wordlist order.

</details>

## Local Build

```
rabby-seed-phrase-recovery/
  pyproject.toml
  config.example.yaml
  lib/rabbyseed/engine.py
  bin/rabby-seed-phrase.py
  tests/test_engine.py
```

Run the test suite with `python3 -m unittest discover -s tests -v` and check syntax with `python3 -m compileall -q .`. Both commands use only the Python standard library, so no virtual environment is needed.

To build a local archive for your own platform, copy the four directories above into a folder, zip or tar it, and keep the `bin` entry point executable. The engine module is importable on its own if you want to embed the checksum logic in another script.

## Limitations

Only a single missing word is searched at a time, and the wordlist must be supplied by the user. The tool does not derive keys, addresses or balances, and it never contacts a network. Recovery is limited to phrases whose remaining words are already correct.

Phrases with two or more unknown words are rejected with a clear error instead of being guessed. The tool also does not verify that a recovered phrase has ever been used on chain, so a checksum-valid phrase may still be unrelated to any real account.
