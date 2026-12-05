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
