I made no change: `_round_cents` in `shop/pricing.py` already rounds half up, so the banker's rounding you described is not in this repository.

- **Why:** `shop/pricing.py:1` imports `ROUND_HALF_UP`, and `shop/pricing.py:10-11` defines `_round_cents` as `amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`. The function was added that way in commit 5fbbd3e and has not changed since (`git log -L` on those lines shows only that commit). Half-way values round up: 2.345 gives 2.35, 0.125 gives 0.13 (`format_price` returns `$0.13`), and -2.345 gives -2.35. `tests/test_pricing.py:14-15` asserts 2.345 rounds to 2.35. Banker's rounding would give 0.12 for 0.125, and it does not.
- **Verified:**
  - `python3 -m unittest` → Ran 4 tests, OK (exit 0)
  - A probe of `_round_cents` and `apply_discount` on 2.345, 2.355, 0.125, 0.135, 2.5 and -2.345 gave 2.35, 2.36, 0.13, 0.14, 2.50 and -2.35 (exit 0)
  - `git log --all -S 'ROUND_HALF_EVEN'` and `git log --all -S 'round('` each printed no commit (exit 0), so no commit in this repository ever used banker's rounding.
  - `git status` shows a clean working tree on `main`.
- **Reviewed:** none, because no diff was made.
- **Unchecked:** the search covered this repository only. Code outside it, or a different branch or copy of the project, could still use banker's rounding. I did not check any other place where Python's built-in `round()` is used for money; the search for `round(` found none in this repository's history.
- **Waiting on:** 1. Where did you see the banker's rounding? Send the file, the line or the output that showed it, and the branch or copy it came from. If it is in another copy of the project, I can run the same check there. If you want the rule changed anyway, the change is nothing to edit here, since the code already rounds half up.

Nothing was committed, pushed or changed.
