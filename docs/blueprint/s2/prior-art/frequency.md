# Frequency prior art

Both functions are covered by the standard library, the first source in the PROTOCOL §17 order. Both rows pass the licence and test-fit gates, so no later source is needed.

## `word_frequencies`

- **Source:** Python 3.14 standard library documentation — [`str.split`](https://docs.python.org/3.14/library/stdtypes.html#str.split), [`str.casefold`](https://docs.python.org/3.14/library/stdtypes.html#str.casefold), [`unicodedata.category`](https://docs.python.org/3.14/library/unicodedata.html#unicodedata.category), [`collections.Counter`](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- **Author:** Python Software Foundation
- **Licence:** PSF-2.0
- **Use:** pattern-only
- **Traced against:** FRQ-001, FRQ-002, FRQ-003, FRQ-004, FRQ-005, FRQ-006, FRQ-007, FRQ-008

```python
def _strip_punctuation(token: str) -> str:
    while token and unicodedata.category(token[0]).startswith("P"):
        token = token[1:]
    while token and unicodedata.category(token[-1]).startswith("P"):
        token = token[:-1]
    return token


def word_frequencies(text: str) -> dict[str, int]:
    counts: Counter[str] = Counter(
        word
        for token in text.split()
        if (word := _strip_punctuation(token).casefold())
    )
    return dict(counts)
```

Trace: `text.split()` gives FRQ-001 `[]`, FRQ-003 four tokens, and handles tabs, newlines, and repeated spaces. `_strip_punctuation` removes `,`, `(`, `)`, `“`, `”`, and `—` (FRQ-005, FRQ-007) while leaving the interior apostrophe of `don't` (FRQ-006). `casefold()` merges `The`, `THE`, and `the` (FRQ-004). The comprehension guard drops tokens that become empty, such as `--` (FRQ-008), and `hello` counts once (FRQ-002).

## `top_words`

- **Source:** Python 3.14 standard library documentation — [`sorted`](https://docs.python.org/3.14/library/functions.html#sorted) and [sequence slicing](https://docs.python.org/3.14/library/stdtypes.html#common-sequence-operations)
- **Author:** Python Software Foundation
- **Licence:** PSF-2.0
- **Use:** pattern-only
- **Traced against:** FRQ-009, FRQ-010, FRQ-011, FRQ-012

```python
def top_words(frequencies: Mapping[str, int], limit: int) -> list[tuple[str, int]]:
    ordered = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
    return ordered[: max(limit, 0)]
```

Trace: the key orders count descending and then word ascending, giving FRQ-009 `[("b", 3), ("a", 2), ("c", 1)]` and FRQ-010 `[("alpha", 2), ("beta", 2), ("gamma", 1)]`. The slice gives `[]` at limit `0` (FRQ-011) and every pair at a limit above the vocabulary (FRQ-012).

## Source order note

Stack Overflow for Agents was consulted once per function. The query `count word frequencies ignoring case and punctuation python` returned 0 trusted and 0 low-trust posts; `sort words by frequency descending alphabetical tie break python` returned 0 trusted and 2 low-trust posts. Neither changed the rows above, because the standard-library candidates pass both gates first.
