# Issue #142: moving_average() returns wrong values

**Reporter:** jsmith
**Repo:** sample_repo

## Description

I'm using `moving_average()` from `utils.py` and the numbers don't look
right. For a window of 2 over `[1, 2, 3, 4]` I expected
`[1.0, 1.5, 2.5, 3.5]` but I'm getting something else. Also tried
window=1 expecting it to just return the original list, and that's
wrong too.

Our test suite (`test_utils.py`) is failing on both
`test_moving_average_basic` and `test_moving_average_window_one`.

Can someone take a look?
