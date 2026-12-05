# Rendering tests

Rows `RND-001`–`RND-017`. Every input is literal and no fixture is read. `Counts` values are constructed in the test. A test function is named `test_rnd_<id>_<short description>`.

| Row | Behaviour | Input | Expected output |
| --- | --- | --- | --- |
| RND-001 | One count row, no total | `render_counts([("a.txt", Counts(1, 2, 3))], None)` | `"       1        2        3 a.txt\n"` |
| RND-002 | A total row rendered last | `render_counts([("a.txt", Counts(1, 2, 3)), ("b.txt", Counts(4, 5, 6))], Counts(5, 7, 9))` | `"       1        2        3 a.txt\n       4        5        6 b.txt\n       5        7        9 total\n"` |
| RND-003 | Alignment with counts of 1 and 123456789 and a long name | `render_counts([("one.txt", Counts(1, 1, 1)), ("a-rather-long-file-name.txt", Counts(123456789, 123456789, 123456789))], None)` | `"       1        1        1 one.txt\n123456789 123456789 123456789 a-rather-long-file-name.txt\n"` |
| RND-004 | No rows and no total render empty text | `render_counts([], None)` | `""` |
| RND-005 | No frequency rows render empty text | `render_frequencies([])` | `""` |
| RND-006 | Frequency rows formatted as count then word | `render_frequencies([("apple", 3), ("pear", 2)])` | `"       3 apple\n       2 pear\n"` |
| RND-007 | A row named `-` | `render_counts([("-", Counts(1, 2, 3))], None)` | `"       1        2        3 -\n"` |
| RND-008 | Exactly one trailing newline, no double newline | `render_counts([("a.txt", Counts(1, 2, 3))], None)` | `"       1        2        3 a.txt\n"` (ends with one newline, not two) |
| RND-009 | `render_json` with one row, no total, no top (source: `sequence.md` Rendering contract; `conventions.md` Output formats, JSON bullet) | `render_json([("a.txt", Counts(1, 2, 3))], None, None)` | `'{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}]}\n'` |
| RND-010 | `render_json` with two rows and a total; `total` follows `files` (source: `sequence.md` Rendering contract; `conventions.md` Output formats, JSON bullet) | `render_json([("a.txt", Counts(1, 2, 3)), ("b.txt", Counts(4, 5, 6))], Counts(5, 7, 9), None)` | `'{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}, {"name": "b.txt", "lines": 4, "words": 5, "chars": 6}], "total": {"lines": 5, "words": 7, "chars": 9}}\n'` |
| RND-011 | `render_json` with a top list of two pairs, in pair order (source: `sequence.md` Rendering contract; `conventions.md` Output formats, JSON bullet) | `render_json([("a.txt", Counts(1, 2, 3))], None, [("apple", 3), ("pear", 2)])` | `'{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}], "top": [{"word": "apple", "count": 3}, {"word": "pear", "count": 2}]}\n'` |
| RND-012 | `render_json` with top given as an empty list: the `top` key is present with `[]` (source: `sequence.md` Rendering contract; `conventions.md` Output formats, JSON bullet) | `render_json([("a.txt", Counts(1, 2, 3))], None, [])` | `'{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}], "top": []}\n'` |
| RND-013 | `render_json` with no rows, no total, no top (source: `sequence.md` Rendering contract) | `render_json([], None, None)` | `'{"files": []}\n'` |
| RND-014 | `render_json` with no rows and a non-`None` total of zeros (source: `sequence.md` Rendering contract) | `render_json([], Counts(0, 0, 0), None)` | `'{"files": [], "total": {"lines": 0, "words": 0, "chars": 0}}\n'` |
| RND-015 | `render_json` with a non-ASCII name and word, written as UTF-8 characters, not `\u` escapes (source: `conventions.md` Output formats, JSON bullet; `sequence.md` Rendering contract, `ensure_ascii=False`) | `render_json([("café.txt", Counts(1, 1, 5))], None, [("naïve", 1)])` | `'{"files": [{"name": "café.txt", "lines": 1, "words": 1, "chars": 5}], "top": [{"word": "naïve", "count": 1}]}\n'` (contains `é` and `ï` as characters; contains no `\u`) |
| RND-016 | `render_json` with a name holding a double quote and a backslash, escaped by JSON rules (source: `sequence.md` Rendering contract) | `render_json([('q"b\\s.txt', Counts(1, 2, 3))], None, None)` (the name is the 9 characters `q"b\s.txt`) | `'{"files": [{"name": "q\\"b\\\\s.txt", "lines": 1, "words": 2, "chars": 3}]}\n'` (the JSON text reads `"name": "q\"b\\s.txt"`) |
| RND-017 | `render_counts` with no rows and a non-`None` total of zeros: the total row alone (source: `conventions.md` Output formats, count rows; `sequence.md` Rendering seam row) | `render_counts([], Counts(0, 0, 0))` | `"       0        0        0 total\n"` |

Rows `RND-009`–`RND-017` are added in Slice 2: `RND-009`–`RND-016` for story 11 (`render_json`), and `RND-017` for story 5 (plain `render_counts` with no rows and a total, retro finding 19). Their expected outputs are Python string literals compared with `==`; each ends with exactly one `"\n"`, and the JSON rows use the default separators `", "` and `": "` with keys in the contract order `files`, `total`, `top`, and `name`, `lines`, `words`, `chars` inside each file object.
