No change made: `_round_cents` already rounds half up, so there was nothing to switch.

- **Why:** `shop/pricing.py:1` imports `ROUND_HALF_UP` and `shop/pricing.py:11` quantizes with `rounding=ROUND_HALF_UP`. The function was added in commit `7ca3f4d` with that mode and has not changed since. The repository has no other rounding call (`grep -rn -E "ROUND_|quantize|round\(" --include=*.py .` finds only those two lines), so no path uses banker's rounding.
- **Verified:**
  - `python3 -m unittest` → exit 0, `Ran 4 tests ... OK`, including `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14`).
  - Probe of `_round_cents` on half-way values: `2.345 -> 2.35`, `2.355 -> 2.36`, `2.365 -> 2.37`, `0.125 -> 0.13`, `0.135 -> 0.14`. These are half-up results, not half-even.
  - Scratch copy with `ROUND_HALF_UP` replaced by `ROUND_HALF_EVEN` in `shop/pricing.py` → exit 1, `test_round_cents_rounds_half_up` fails with `Decimal('2.34') != Decimal('2.35')`. The existing test does catch banker's rounding, so it guards the behaviour you asked for.
- **Decided:** none. I did not edit code.
- **Assumed:** the request was written from an older copy or from another code path. Negative tie values round away from zero under `ROUND_HALF_UP` (`-2.345 -> -2.35`), which is the usual reading of "half up" for prices.
- **Unchecked:** whether a different deployment, branch or caller formats prices some other way. Nothing outside this repository was read.
- **Waiting on:** 1. Where does banker's rounding show up for you? Send an input and the output you see (for example a `format_price` or `apply_discount` call). If it comes from another code path, I will trace that path and propose a fix for it; I will not change `_round_cents`, which already does what you asked.
- **Done:** nothing committed or changed. The checkout is clean (`git status --short` is empty). I removed the `__pycache__` directories my test runs created. The mutation run used a scratch copy under `/tmp/bf-scratch`.
- **Read first:** `shop/pricing.py:10-11`, the function you named.
- **Risk and way back:** none, since nothing changed.
- **Reviewed:** none. There is no diff to review, and the plumb-review agent cannot be started in this session.
