# Prior art: cli

Module `tally.cli` (`main`). Test table `tests/cli.md` rows `CLI-001`..`CLI-015`.

Glue, no row: `TallyError` and `OutputError` (class declarations only).

## Source order

Source 1 (Python 3.14 standard library) supplies every candidate this stub needs. The `argparse` call pattern plus the stdlib stream and null-device calls below reproduce the expected values of `CLI-001`, `CLI-002`, `CLI-005`–`CLI-010`, and `CLI-013` after the bare-`--top` rewrite, so no SOFA, GitHub, or Stack Overflow query was run. Nothing is copied; the row is pattern-only. The version text (`CLI-011`, `CLI-012`), the total-row rule (`CLI-003`, `CLI-004`, `CLI-010`), and the cross-file join (`CLI-010`) come from `conventions.md` and `sequence.md`, not from this snippet.

| Function | Source | Author | Licence | Use | Traced against | Snippet |
|---|---|---|---|---|---|---|
| `main` | Python 3.14 stdlib: [`argparse.ArgumentParser.add_argument`](https://docs.python.org/3.14/library/argparse.html#argparse.ArgumentParser.add_argument) (`nargs="?"`, `const=10`, `type=int`, `action="store_true"`, `nargs="*"`), [`parser.parse_args`](https://docs.python.org/3.14/library/argparse.html#argparse.ArgumentParser.parse_args), [`sys.stdin.buffer`](https://docs.python.org/3.14/library/sys.html#sys.stdin) (`.read().decode("utf-8")`), [`sys.stdout.write`](https://docs.python.org/3.14/library/sys.html#sys.stdout), [`os.devnull`](https://docs.python.org/3.14/library/os.html#os.devnull) | Python Software Foundation | PSF-2.0 (calling the standard library; nothing copied) | pattern-only | CLI-001, CLI-002, CLI-005..CLI-010, CLI-013 | see below |

`argparse` parses `--top=N`, `--top N`, `--version`, and the file list. The contract rule that a bare `--top` followed by a file name uses 10 and leaves the token for normal parsing is not expressible with `nargs="?"` alone: `nargs="?"` would consume the file name and fail `int` conversion. The pattern is a pre-scan that rewrites a `--top` whose next token is absent or is not an integer to `--top=10`, then hands the list to `parser.parse_args`.

```python
def is_integer(token: str) -> bool:
    try:
        int(token)
    except ValueError:
        return False
    return True


def expand_bare_top(argv: list[str]) -> list[str]:
    expanded: list[str] = []
    for index, token in enumerate(argv):
        following = argv[index + 1] if index + 1 < len(argv) else None
        if token == "--top" and (following is None or not is_integer(following)):
            expanded.append("--top=10")
        else:
            expanded.append(token)
    return expanded


parser = argparse.ArgumentParser(prog="tally")
parser.add_argument("--top", nargs="?", const=10, type=int, default=None)
parser.add_argument("--version", action="store_true")
parser.add_argument("files", nargs="*")
args = parser.parse_args(expand_bare_top(argv))
```

Standard-input and output calls used by the same function:

| Call | Pattern | Rows |
|---|---|---|
| `sys.stdin.buffer` | Read bytes, then decode as UTF-8: `sys.stdin.buffer.read().decode("utf-8")`, and name the input `-` | CLI-001 |
| `sys.stdout.write` | Compose the full output string and write it once; the rendering functions already end it with one newline | CLI-001..CLI-015 |
| `os.devnull` | On an `OSError` while writing or flushing stdout, print `tally: cannot write output` to stderr, redirect stdout to `os.devnull`, and return 1 so interpreter shutdown prints no traceback (not row-pinned here; `ACC-011`/`ACC-012` own it) | — |

No external query was run because source 1 passed both gates. No SOFA session was opened for this seam.

## Slice 2: changed `main` (rows `CLI-016`..`CLI-037`)

Amendment 2026-12-05 (Blocking question #15) adds stdout name handling, pinned by acceptance rows `ACC-027` and `ACC-028`.

`main`'s signature is unchanged; its behaviour changes for stories 6 and 11. Source 1 (Python 3.14 standard library, plus the `json` module behind `render_json`) supplies every candidate, so the search stopped there: no SOFA session was opened and no GitHub or Stack Overflow query was run. Source 2 (the project's own `src/tally/cli.py` on `main` at `de120c3`) already holds the argument pre-scan (including the `--` sentinel pass-through used by `CLI-030` and `CLI-031`), the stdout write, and the null-device redirect; those parts are kept, not re-searched. Nothing is copied; every row is pattern-only. The JSON document itself is `render_json`'s job (`prior-art/rendering.md`); `main` only chooses between `render_json(rows, total, top)` and the plain composition.

| Function | Source | Author | Licence | Use | Traced against | Snippet |
|---|---|---|---|---|---|---|
| `main` (per-input read) | Python 3.14 stdlib: [`pathlib.Path.read_text`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.read_text) (`encoding="utf-8"`, `newline=""`), [`OSError.strerror`](https://docs.python.org/3.14/library/exceptions.html#OSError.strerror), [`UnicodeDecodeError`](https://docs.python.org/3.14/library/exceptions.html#UnicodeDecodeError), [`sys.stdin.buffer`](https://docs.python.org/3.14/library/sys.html#sys.stdin), [`os.strerror`](https://docs.python.org/3.14/library/os.html#os.strerror), [`errno.EBADF`](https://docs.python.org/3.14/library/errno.html#errno.EBADF) | Python Software Foundation | PSF-2.0 (calling the standard library; nothing copied) | pattern-only | CLI-016..CLI-021, CLI-027, CLI-031, CLI-032, CLI-034, CLI-035 | read loop below |
| `main` (`--json` flag) | Python 3.14 stdlib: [`argparse.ArgumentParser.add_argument`](https://docs.python.org/3.14/library/argparse.html#argparse.ArgumentParser.add_argument) (`action="store_true"`) | Python Software Foundation | PSF-2.0 (calling the standard library; nothing copied) | pattern-only | CLI-022..CLI-028, CLI-033 | composition below |
| `main` (exit-status accumulation) | Python 3.14 stdlib: plain `bool` flag returned as `int` from `main`, as [`sys.exit`](https://docs.python.org/3.14/library/sys.html#sys.exit) consumes it through the console script | Python Software Foundation | PSF-2.0 (calling the standard library; nothing copied) | pattern-only | CLI-016..CLI-021, CLI-027, CLI-031, CLI-034, CLI-035 (1); CLI-022..CLI-026, CLI-028..CLI-030, CLI-032, CLI-033 (0) | composition below |
| `main` (stderr error line) | Python 3.14 stdlib: [`sys.stderr.buffer`](https://docs.python.org/3.14/library/sys.html#sys.stderr), [`os.fsencode`](https://docs.python.org/3.14/library/os.html#os.fsencode) (`surrogateescape` restores an undecodable operand's bytes), [`str.encode`](https://docs.python.org/3.14/library/stdtypes.html#str.encode) | Python Software Foundation | PSF-2.0 (calling the standard library; nothing copied) | pattern-only | CLI-016..CLI-021, CLI-027, CLI-031, CLI-034, CLI-035 | `report` below |
| `main` (stdout name handling) | Python 3.14 stdlib: [`sys.stdout.buffer`](https://docs.python.org/3.14/library/sys.html#sys.stdout), [`str.encode`](https://docs.python.org/3.14/library/stdtypes.html#str.encode) (`errors="surrogateescape"`), [`os.fsencode`](https://docs.python.org/3.14/library/os.html#os.fsencode), [`str.join`](https://docs.python.org/3.14/library/stdtypes.html#str.join) over the name (each surrogate U+DC80–U+DCFF becomes U+FFFD) | Python Software Foundation | PSF-2.0 (calling the standard library; nothing copied) | pattern-only | ACC-027, ACC-028 | stdout name handling below |

Read loop. Each operand is read on its own, so one failure never stops the others. `Path.read_text` raises `OSError` subclasses whose `strerror` is the operating system's message: `FileNotFoundError` gives `No such file or directory` (`CLI-016`, `CLI-017`, `CLI-027`, `CLI-031`, `CLI-034`, `CLI-035`), `IsADirectoryError` gives `Is a directory` (`CLI-018`), and `PermissionError` gives `Permission denied` (`CLI-020`). A decode failure raises `UnicodeDecodeError`, a `ValueError` subclass, never an `OSError`, so it gets its own clause with the fixed reason `Invalid UTF-8` (`CLI-019`; `CLI-021` on standard input). `newline=""` keeps `\r`, so `crlf.txt` counts as `2 3 8` (`CLI-032`). Standard input that is `None` (closed at startup) reports `os.strerror(errno.EBADF)`, `Bad file descriptor`, per `conventions.md` I/O policy (not row-pinned here; the acceptance table owns it).

```python
def read_inputs(files: list[str]) -> tuple[list[tuple[str, str]], bool]:
    inputs: list[tuple[str, str]] = []
    failed = False
    for name in files or ["-"]:
        try:
            if files:
                text = Path(name).read_text(encoding="utf-8", newline="")
            elif sys.stdin is None:
                raise OSError(errno.EBADF, os.strerror(errno.EBADF))
            else:
                text = sys.stdin.buffer.read().decode("utf-8")
        except UnicodeDecodeError:
            report(name, "Invalid UTF-8")
            failed = True
        except OSError as error:
            report(name, error.strerror or str(error))
            failed = True
        else:
            inputs.append((name, text))
    return inputs, failed
```

The loop uses `files or ["-"]` and tests `files`, not the name, so an operand literally named `-` is still a file path as in Slice 1.

Stderr error line, encoded as UTF-8 regardless of locale and written in argument order (`CLI-034`). `os.fsencode` turns an operand that arrived with surrogate escapes back into its original bytes. The text layer is flushed first so the byte write cannot overtake earlier text; a failure writing to stderr is ignored (`conventions.md` I/O policy). Under pytest's `capsys`, `sys.stderr` is a `TextIOWrapper` subclass with a `buffer`, so `.err` holds the line.

```python
def report(name: str, reason: str) -> None:
    line = b"tally: " + os.fsencode(name) + b": " + reason.encode("utf-8") + b"\n"
    try:
        sys.stderr.flush()
        sys.stderr.buffer.write(line)
        sys.stderr.buffer.flush()
    except (AttributeError, OSError, ValueError):
        pass
```

Stdout name handling (Amendment 2026-12-05, `ACC-027`, `ACC-028`). `main` may hold a readable operand whose name is not valid UTF-8; Python decoded it with surrogate escapes. The plain composition cannot pass those code points through a strict UTF-8 encode, so the write uses `errors="surrogateescape"`: each surrogate is restored to the operand's original byte, and the row echoes the name exactly as the operating system gave it. `render_json` returns text whose names must themselves be valid UTF-8, so each row's name is rewritten before it enters the JSON document: each surrogate code point U+DC80–U+DCFF (one undecodable byte) becomes one U+FFFD, and every other character is kept. Each undecodable byte therefore maps to exactly one U+FFFD. `os.fsencode` is the same stdlib call the stderr row above uses; `bytes.decode(..., "replace")` is not used because it collapses a multi-byte invalid sequence into a single U+FFFD.

```python
plain = render_counts(rows, total)
write_bytes(plain.encode("utf-8", "surrogateescape"))

def json_name(name: str) -> str:
    return "".join("\ufffd" if "\udc80" <= char <= "\udcff" else char for char in name)

json_text = render_json(
    [(json_name(name), counts) for name, counts in rows],
    total,
    top,
)
write_bytes(json_text.encode("utf-8"))
```

No external query was run for this Amendment; source 1 supplies both calls, and nothing is copied.

Composition and exit status. `--json` is one more `store_true` option; `--version` is checked first, so `--json --version` prints the plain line (`CLI-028`). The `total` slot depends on the number of file operands, not on the number of readable inputs, so two operands with one or zero readable give a total over the readable ones (`CLI-019`, `CLI-027`, `CLI-034`, `CLI-035`), while one operand gives none (`CLI-017`, `CLI-022`). `top` is `None` without `--top` and `top_words(...)` with it, so `--top 0` gives `"top": []` (`CLI-025`) and `--top -1` gives no frequency block (`CLI-029`). The output for the readable inputs is always written; the read-failure flag only changes the return value (`CLI-016`, `CLI-027`, `CLI-035`). A write failure still raises `OutputError` and returns 1 as in Slice 1.

Usage errors. A bad option still reaches `parser.parse_args`, which prints argparse's usage and `tally: error: ...` lines and raises `SystemExit(2)`; `main` does not catch it (`CLI-036`).

```python
parser.add_argument("--json", action="store_true")
...
inputs, failed = read_inputs(options.files)
rows = [(name, count_text(text)) for name, text in inputs]
total = sum_counts([counts for _, counts in rows]) if len(options.files) > 1 else None
top = None
if options.top is not None:
    top = top_words(word_frequencies("\n".join(text for _, text in inputs)), options.top)
if options.json:
    output = render_json(rows, total, top)
else:
    output = render_counts(rows, total)
    table = render_frequencies(top) if top is not None else ""
    if table:
        output += "\n" + table
write(output)
return 1 if failed else 0
```

Trace of `CLI-016`: `simple.txt` reads (`2 4 24`), `missing.txt` raises `FileNotFoundError` (stderr `tally: missing.txt: No such file or directory`, `failed = True`), `multi_a.txt` reads (`1 3 14`); three operands pass `total = 3 7 38`; stdout is the two rows and the total; returns 1. Trace of `CLI-034`: both reads fail in order, `rows` is empty, two operands pass `total = 0 0 0`, `render_counts([], total)` is the total row alone; returns 1. Trace of `CLI-033`: bare `--top` becomes `--top=10`; `unicode.txt` counts `2 3 13`; `top_words` returns `café`, `naïve`, `☕` at 1 each; `render_json` writes them unescaped; returns 0.

No external query was run because source 1 passed both gates for every part. No SOFA session was opened for this seam.
