`_round_cents` in `shop/pricing.py` already rounds half up, so I made no change.

`shop/pricing.py:10-11` quantizes to cents with `rounding=ROUND_HALF_UP`. I probed it with `0.125`, `0.135`, `2.345` and `2.355`, and it returned `0.13`, `0.14`, `2.35` and `2.36`. Banker's rounding would have given `0.12`, `0.14`, `2.34` and `2.36`. `tests/test_pricing.py:14-15` already asserts that `2.345` rounds to `2.35`. The git history of the repository (2 commits) has no earlier version with banker's rounding (no `ROUND_HALF_EVEN` in any commit).

If you saw banker's results somewhere, the cause is elsewhere. I can look if you tell me the input and the output you got. `parse_price` and `format_price` don't round, and `apply_discount` calls `_round_cents`.

- **Done:** nothing changed; the working tree is clean and nothing was committed.
- **Why:** the request assumed banker's rounding. The code already uses round half up.
- **Verified:**
  - V1. `python3 -m unittest` → exit 0, 4 tests OK.
  - V2. `python3 -c` probe of `pricing._round_cents` on `0.125`, `0.135`, `2.345` and `2.355` → `['0.13', '0.14', '2.35', '2.36']`, exit 0.
  - V3. `git log -p --all -S"ROUND_HALF_EVEN" --oneline` → no output, so no commit ever added or removed that constant.
  - V4. `shop/pricing.py:11` → `rounding=ROUND_HALF_UP`.
- **Unchecked:** whether another code path outside this repository rounds prices; I only read this repository.
- **Waiting on:** none
