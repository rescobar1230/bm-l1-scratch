# Prior art: counting

Source order follows PROTOCOL §17. The standard library is first and yielded a candidate for both
entries, so no external source was queried. Rows `CNT-001`–`CNT-008` in `tests/counting.md` were
traced against both entries.

## `Counts`

- **Source:** Python 3.14 standard library, `dataclasses.dataclass`, https://docs.python.org/3.14/library/dataclasses.html#dataclasses.dataclass
- **Author:** Python Software Foundation
- **Licence:** PSF-2.0
- **Use:** pattern-only
- **Rows traced:** `CNT-001`–`CNT-008` (every row compares a `Counts` value)

```python
@dataclass(frozen=True, slots=True)
class Counts:
    lines: int
    words: int
    chars: int
```

## `count_text`

- **Source:** Python 3.14 standard library, `str.count`, `str.split`, and `len`, https://docs.python.org/3.14/library/stdtypes.html#str.split, https://docs.python.org/3.14/library/stdtypes.html#str.count
- **Author:** Python Software Foundation
- **Licence:** PSF-2.0
- **Use:** pattern-only (composed calls to the listed standard-library operations)
- **Rows traced:** `CNT-001`–`CNT-008`

```python
lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
words = len(text.split())
chars = len(text)
```
