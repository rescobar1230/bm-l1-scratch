# Construction sequence

## Units

| Unit | Title | Owns | Blocked by |
| --- | --- | --- | --- |
| 01 | Foundation | scaffold, pinned materials, stubs, failing tests, CI, fixtures, shared helpers | none |
| 02 | Counting module | `src/tally/counting.py` | 01 |
| 03 | Frequency module | `src/tally/frequency.py` | 01 |
| 04 | Rendering module | `src/tally/rendering.py` | 01 |
| 05 | Assembly: CLI | `src/tally/cli.py`, `src/tally/errors.py` | 02, 03, 04 |

Units 02, 03, and 04 run concurrently after 01. Unit 05 runs after all three.

## Seams

Four seams. Each Drafters row below names the stub files, the test table, the Prior art Sheet, the row-id range, the stories it covers, the fixtures it may read, the shared types it imports, and the draft-scaffold target paths.

| Seam | Interfaces | Tests | Prior art | Row ids | Stories |
| --- | --- | --- | --- | --- | --- |
| counting | `interfaces/counting.py` | `tests/counting.md` | `prior-art/counting.md` | `CNT-001`–`CNT-008` | 1, 2, 3 |
| frequency | `interfaces/frequency.py` | `tests/frequency.md` | `prior-art/frequency.md` | `FRQ-001`–`FRQ-012` | 7, 8, 9 |
| rendering | `interfaces/rendering.py` | `tests/rendering.md` | `prior-art/rendering.md` | `RND-001`–`RND-008` | 1, 2, 3, 5, 7 |
| cli | `interfaces/cli.py`, `interfaces/errors.py` | `tests/cli.md` | `prior-art/cli.md` | `CLI-001`–`CLI-015` | 1, 2, 3, 4, 5, 7, 8, 9, 10, 12 |

Fixtures: the counting, frequency, and rendering rows use literal strings and read no fixture. The cli rows may read `tests/fixtures/simple.txt`, `unicode.txt`, `mixed.txt`, `ties.txt`, `many.txt`, `empty.txt`, `multi_a.txt`, `multi_b.txt`; the cli Drafter authors no fixture (the fixtures are already authored under `docs/blueprint/s1/fixtures/`).

Draft-scaffold target paths: `src/tally/<module>.py` and `tests/<file>.py` for each seam (`tests/test_counting.py`, `tests/test_frequency.py`, `tests/test_rendering.py`, `tests/acceptance/test_cli.py` for the cli seam).

### Shared surface (the stubs implement exactly this)

```python
# counting.py
@dataclass(frozen=True, slots=True)
class Counts:
    lines: int
    words: int
    chars: int

def count_text(text: str) -> Counts: ...

# frequency.py
def word_frequencies(text: str) -> dict[str, int]: ...
def top_words(frequencies: Mapping[str, int], limit: int) -> list[tuple[str, int]]: ...

# rendering.py
def render_counts(rows: Sequence[tuple[str, Counts]], total: Counts | None) -> str: ...
def render_frequencies(rows: Sequence[tuple[str, int]]) -> str: ...

# errors.py
class TallyError(Exception): ...
class OutputError(TallyError): ...

# cli.py
def main(argv: Sequence[str] | None = None) -> int: ...
```

The cli seam imports `Counts` from `tally.counting`, `word_frequencies` and `top_words` from `tally.frequency`, `render_counts` and `render_frequencies` from `tally.rendering`, and `OutputError` from `tally.errors`.

### Counting contract

- `lines`: one newline character ends a line; a final unterminated line counts as a line; empty text has 0 lines.
- `words`: maximal runs of non-whitespace characters, exactly like `wc -w`.
- `chars`: Unicode code points (`len(text)`).

### Frequency contract

- Tokenise on Unicode whitespace; strip leading and trailing characters whose Unicode category starts with `P`; case-fold with `str.casefold`; drop tokens that become empty.
- `word_frequencies` keeps every surviving token's count.
- `top_words` sorts by count descending, then word ascending (code-point order), and returns at most `limit` pairs; `limit` ≤ 0 returns `[]`.

### Rendering contract

- `render_counts` formats each row as `f"{lines:>8} {words:>8} {chars:>8} {name}"`, joins rows with `\n`, appends one `\n`, and appends the `total` row last when `total` is not `None`; no rows and no total render as `""`.
- `render_frequencies` formats each pair as `f"{count:>8} {word}"` the same way, and renders `""` for no pairs.

### CLI contract

- `main` parses `[--top [N]] [--version] [file ...]`, reads every file in order (no files means standard input), counts each input, and composes output as `render_counts(...)` plus, when `--top` is present and the frequency table is non-empty, one blank line and `render_frequencies(top_words(word_frequencies(all texts joined by "\n"), N))`.
- `--top` with no integer immediately after it uses 10 and leaves that token to be parsed normally; `--top=5` and `--top 5` use 5. An integer token after `--top` is consumed as N. N ≤ 0 yields no frequency rows.
- `--version` prints `tally <__version__>` and exits 0 without reading input.
- Write failure: catch `OSError` while writing or flushing stdout, raise `OutputError`, print `tally: cannot write output` to stderr, and return 1; redirect stdout to the null device before exit so shutdown prints no traceback.
- Success returns 0 and prints nothing to stderr.
