# Rendering tests

Rows `RND-001`–`RND-008`. Every input is literal and no fixture is read. `Counts` values are constructed in the test. A test function is named `test_rnd_<id>_<short description>`.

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
