# Rendering prior art

Source order follows PROTOCOL §17. The standard library answers both functions, so the search stops at the first source.

## render_counts

- Function: `render_counts`
- Source: [Format Specification Mini-Language](https://docs.python.org/3/library/string.html#format-specification-mini-language), with [`str.join`](https://docs.python.org/3/library/stdtypes.html#str.join)
- Author: Python Software Foundation
- Licence: PSF-2.0
- Use: pattern-only (the body is written fresh; no text is copied)
- Test rows traced: RND-001, RND-002, RND-003, RND-004, RND-007, RND-008
- Snippet:

```python
>>> format(1, ">8")
'       1'
>>> format(123456789, ">8")
'123456789'
>>> "\n".join([])
''
```

The `>8` alignment spec yields the eight-column right alignment the contract fixes; `str.join` with a newline separator yields `""` for no rows. One trailing newline is appended only when at least one line was joined.

## render_frequencies

- Function: `render_frequencies`
- Source: [Format Specification Mini-Language](https://docs.python.org/3/library/string.html#format-specification-mini-language), with [`str.join`](https://docs.python.org/3/library/stdtypes.html#str.join)
- Author: Python Software Foundation
- Licence: PSF-2.0
- Use: pattern-only (the body is written fresh; no text is copied)
- Test rows traced: RND-005, RND-006
- Snippet:

```python
>>> format(3, ">8")
'       3'
>>> "\n".join([])
''
```

Each pair becomes one line through the same right-aligned integer format and the same newline join, so an empty pair sequence renders `""`.
