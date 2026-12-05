# Conventions

## Naming

- Modules and functions `snake_case`; classes `PascalCase`; constants `UPPER_SNAKE`.
- Test functions are `test_<row-id lowercased>_<short description>`, for example `test_cnt_001_empty_text`. Row ids come from `tests/` and use the seam prefix and three digits.

## Types

- Every function has full type annotations; no explicit `Any` anywhere (`mypy --strict` plus `disallow_any_explicit`).
- Public data crosses modules as `collections.abc` sequence and mapping types and the `Counts` frozen dataclass from `tally.counting`.

## Errors

- Exception types live in `tally.errors`: `TallyError` is the base class, and `OutputError` means the program could not write its output.
- The CLI catches `TallyError`, prints one `<prog>: <message>` line to stderr, and exits 1. A missing, unreadable, or undecodable input file is out of scope for this Slice (Spec story 6).

## Logging

- No logging framework. Results go to stdout; errors go to stderr.

## Configuration

- The program reads no configuration file and no environment variable. File arguments, `--top`, and `--version` are the whole surface.
- The version string is `__version__` in `tally/__init__.py`; `--version` prints `tally <version>`.

## Imports

- Absolute imports only (`from tally.counting import Counts`); no relative imports.
- Import order: standard library, third-party, first-party; ruff's `I` rules enforce it.

## Output formats

- Count rows: `f"{lines:>8} {words:>8} {chars:>8} {name}"`, one per input in argument order. Standard input is named `-`. A `total` row named `total` follows when more than one input is read.
- Frequency rows: `f"{count:>8} {word}"`, most frequent first, ties alphabetical.
- The frequency block follows the count rows after exactly one blank line, and is omitted when it has no rows.
- Every run ends with exactly one trailing newline on stdout; nothing else is printed to stdout.

## I/O policy

- Input and output are UTF-8 regardless of locale: file text is decoded with `encoding="utf-8"`, standard input is decoded from `sys.stdin.buffer` as UTF-8, and stdout writes are encoded as UTF-8.
- Write failure (closed pipe, full disk): one `tally: cannot write output` line to stderr, exit 1, and no traceback at interpreter shutdown.
- Read failure and undecodable input: deferred to the Slice that implements Spec story 6. This Slice reads only valid UTF-8 inputs.

## Tests

- Tests live under `tests/`; one `test_<module>.py` per pure module.
- Command-line behaviour is covered by acceptance tests under `tests/acceptance/` that run the installed `tally` console script.
- One shared helper, `run_tally`, is exposed as the `run_cli` fixture in `tests/conftest.py`. Automated acceptance rows that run the console script use it; in-process CLI rows call `main` directly; a test that provokes a write failure may build its own `subprocess.run` call.
- Fixtures are read-only files under `tests/fixtures/`; tests never write there.
- Every test that runs the console script in a subprocess sets `LC_ALL=C.UTF-8`; in-process `main` rows set no environment.

## Prior art attribution

- Copied code carries `# Adapted from <url> (<licence>), <author>` on the line above it. GitHub URLs are pinned to a commit SHA; Stack Overflow URLs to the answer id.
