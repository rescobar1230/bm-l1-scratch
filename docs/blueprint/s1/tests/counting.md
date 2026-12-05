# Counting tests

Rows `CNT-001`–`CNT-008` for `tally.counting.count_text`. Each row imports `Counts` and
`count_text` from `tally.counting` and asserts that the returned `Counts` equals the expected
value. Inputs are literal Python string literals: `\n` is LF and `\r` is CR.

| Row | Test function | Input literal | Expected value | Behaviour |
| --- | --- | --- | --- | --- |
| `CNT-001` | `test_cnt_001_empty_text` | `""` | `Counts(lines=0, words=0, chars=0)` | Empty text counts nothing. |
| `CNT-002` | `test_cnt_002_one_newline_terminated_line` | `"alpha beta\n"` | `Counts(lines=1, words=2, chars=11)` | One newline-terminated line. |
| `CNT-003` | `test_cnt_003_final_line_without_trailing_newline` | `"alpha beta"` | `Counts(lines=1, words=2, chars=10)` | The final unterminated line counts as a line. |
| `CNT-004` | `test_cnt_004_interior_blank_line` | `"alpha\n\nbeta\n"` | `Counts(lines=3, words=2, chars=12)` | An interior blank line counts as a line. |
| `CNT-005` | `test_cnt_005_tabs_and_multiple_spaces` | `"alpha\t beta  gamma\n"` | `Counts(lines=1, words=3, chars=19)` | Tabs and repeated spaces separate words. |
| `CNT-006` | `test_cnt_006_non_ascii_code_points` | `"café ☕"` | `Counts(lines=1, words=2, chars=6)` | Characters are code points, not bytes. |
| `CNT-007` | `test_cnt_007_crlf` | `"one\r\ntwo\r\n"` | `Counts(lines=2, words=2, chars=10)` | CR is counted as a character; the two LF endings give two lines. |
| `CNT-008` | `test_cnt_008_whitespace_only` | `" \n\t\n"` | `Counts(lines=2, words=0, chars=4)` | Whitespace-only text has no words, but its lines and characters count. |
