# Conventions

## Naming

- Modules and functions `snake_case`; classes `PascalCase`; constants `UPPER_SNAKE`.
- Test functions are `test_<row-id lowercased>_<short description>`, for example `test_cnt_001_empty_text`. Row ids come from `tests/` and use the seam prefix and three digits.

## Types

- Every function has full type annotations; no explicit `Any` anywhere (`mypy --strict` plus `disallow_any_explicit`).
- Public data crosses modules as `collections.abc` sequence and mapping types and the `Counts` frozen dataclass from `tally.counting`.

## Errors

- Exception types live in `tally.errors`: `TallyError` is the base class, and `OutputError` means the program could not write its output.
- The CLI catches `TallyError`, prints one `<prog>: <message>` line to stderr, and exits 1.
- A read failure is not an exception that ends the run: the CLI reports it on stderr, skips that input, and keeps reading the others (I/O policy below).

## Logging

- No logging framework. Results go to stdout; errors go to stderr.

## Configuration

- The program reads no configuration file and no environment variable. File arguments, `--top`, `--json`, and `--version` are the whole surface; argparse's default `-h`/`--help` stays disabled.
- The version string is `__version__` in `tally/__init__.py`; `--version` prints `tally <version>`. `pyproject.toml` reads the package version from `tally.__version__`; no other file holds the version literal.

## Imports

- Absolute imports only (`from tally.counting import Counts`); no relative imports.
- Import order: standard library, third-party, first-party; ruff's `I` rules enforce it.

## Output formats

- Count rows: `f"{lines:>8} {words:>8} {chars:>8} {name}"`, one per readable input in argument order. Standard input is named `-`. A `total` row named `total` follows when more than one file operand is given; it sums the readable inputs only.
- Frequency rows: `f"{count:>8} {word}"`, most frequent first, ties alphabetical.
- The frequency block follows the count rows after exactly one blank line, and is omitted when it has no rows.
- JSON output (`--json`): one JSON object on one line, followed by one newline, and nothing else on stdout. Keys in this order: `files`, a list of `{"name", "lines", "words", "chars"}` objects, one per readable input in argument order; `total`, a `{"lines", "words", "chars"}` object, present under the same rule as the plain `total` row; `top`, a list of `{"word", "count"}` objects in frequency-row order, present exactly when `--top` is given (an empty list when it has no rows). Non-ASCII text is written as UTF-8, not as `\u` escapes; separators are `", "` and `": "`.
- `--version` prints its plain line with or without `--json`.
- Non-empty stdout ends with exactly one trailing newline; nothing else is printed to stdout.

## I/O policy

- Input and output are UTF-8 regardless of locale: file bytes are decoded with `encoding="utf-8"` and no newline translation, standard input is decoded from `sys.stdin.buffer` as UTF-8, and stdout writes are encoded as UTF-8, except a plain row's operand name, which is echoed as its original bytes (below).
- Stderr lines are encoded as UTF-8 regardless of locale; an operand that is not valid UTF-8 is echoed as its original bytes. A failure writing to stderr is ignored.
- Plain stdout rows echo an operand that is not valid UTF-8 as its original bytes; with `--json`, each undecodable byte of the `name` is replaced with U+FFFD (Amendment 2026-12-05, Blocking question #15).
- Read failure: an input that cannot be opened or read prints one `tally: <name>: <reason>` line to stderr, where `<name>` is the operand exactly as given (`-` for standard input) and `<reason>` is the operating system's message for the error (`OSError.strerror`), for example `No such file or directory`, `Permission denied`, `Is a directory`. Standard input that is closed at startup reports `Bad file descriptor`.
- Undecodable input: an input whose bytes are not valid UTF-8 prints `tally: <name>: Invalid UTF-8` to stderr. None of its text is counted.
- After a read failure or undecodable input, the remaining inputs are still read, counted, and printed, and the exit status is 1. Error lines appear in argument order.
- Write failure (closed pipe, closed stdout, full disk): one `tally: cannot write output` line to stderr, exit 1, and no traceback at interpreter shutdown.
- Exit status: 0 when every input was read and the output was written; 1 otherwise; argparse usage errors keep argparse's status 2.

## Tests

- Tests live under `tests/`; one `test_<module>.py` per pure module.
- Command-line behaviour is covered by acceptance tests under `tests/acceptance/` that run the installed `tally` console script, and by in-process rows in `tests/acceptance/test_cli.py` that call `main` directly.
- Shared test helpers live only in `tests/conftest.py`: `FIXTURES_DIR`, `TALLY_SCRIPT`, `tally_environment`, and the `run_cli` fixture. Test modules import them with `from conftest import ...` and never redefine them.
- Automated acceptance rows that run the console script use `run_cli`. A row that needs byte-level stdin or stdout, a closed or special descriptor, a file under `tmp_path`, a bytes argument, or an extra environment variable builds its own `subprocess.run` call with `cwd=FIXTURES_DIR` and `env=tally_environment(...)`.
- Fixtures are read-only files under `tests/fixtures/`; tests never write there. A row that needs a file with special permissions creates it under pytest's `tmp_path`.
- Every test that runs the console script in a subprocess sets `LC_ALL=C.UTF-8` through `tally_environment`; in-process `main` rows set no environment.

## Prior art attribution

- Copied code carries `# Adapted from <url> (<licence>), <author>` on the line above it. GitHub URLs are pinned to a commit SHA; Stack Overflow URLs to the answer id.
- The prior-art pattern style is binding: a `pattern-only` row fixes the approach, and departing from it is a Deviation (PROTOCOL §17).
