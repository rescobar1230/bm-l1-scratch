# Rendering prior art

Source order follows PROTOCOL §17. The standard library answers every function, so the search stops at the first source.

## render_counts

- Function: `render_counts`
- Source: [Format Specification Mini-Language](https://docs.python.org/3/library/string.html#format-specification-mini-language), with [`str.join`](https://docs.python.org/3/library/stdtypes.html#str.join)
- Author: Python Software Foundation
- Licence: PSF-2.0
- Use: pattern-only (the body is written fresh; no text is copied)
- Test rows traced: RND-001, RND-002, RND-003, RND-004, RND-007, RND-008, RND-017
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

## render_json

- Function: `render_json`
- Source: [`json.dumps`](https://docs.python.org/3/library/json.html#json.dumps) (Python 3 standard library, `ensure_ascii` and `separators` parameters), with [`dict`](https://docs.python.org/3/library/stdtypes.html#dict) insertion order
- Author: Python Software Foundation
- Licence: PSF-2.0
- Use: pattern-only (the body is written fresh; no text is copied)
- Test rows traced: RND-009, RND-010, RND-011, RND-012, RND-013, RND-014, RND-015, RND-016
- Snippet:

```python
>>> import json
>>> json.dumps({"files": [], "total": {"lines": 0, "words": 0, "chars": 0}}, ensure_ascii=False)
'{"files": [], "total": {"lines": 0, "words": 0, "chars": 0}}'
>>> json.dumps({"name": "café.txt"}, ensure_ascii=False)
'{"name": "café.txt"}'
>>> json.dumps({"name": 'q"b\\s.txt'}, ensure_ascii=False)
'{"name": "q\\"b\\\\s.txt"}'
```

`json.dumps` with no `indent` writes one line, and with `indent=None` its default separators are `", "` and `": "`, the separators the contract fixes. It emits object members in the dict's insertion order, so a dict built `files`, then `total` (only when `total` is not `None`), then `top` (only when `top` is not `None`), and each file object built `name`, `lines`, `words`, `chars`, gives the contract key order; an empty `top` sequence becomes `[]` (RND-012) and empty `rows` becomes `"files": []` (RND-013, RND-014). `ensure_ascii=False` writes non-ASCII characters as themselves instead of `\u` escapes (RND-015), while `"` and `\` are still escaped as `\"` and `\\` (RND-016). The function appends one `"\n"` to the dumped text.

Hand trace of RND-010: the document is `{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}, {"name": "b.txt", "lines": 4, "words": 5, "chars": 6}], "total": {"lines": 5, "words": 7, "chars": 9}}`; `json.dumps` joins members with `", "` and keys with `": "`, giving exactly the RND-010 text before the trailing newline. RND-009 and RND-011 follow the same way with `total` omitted and `top` present or absent.
