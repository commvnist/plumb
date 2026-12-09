Orders now get at most 22% off in total, whichever code and bulk discount apply; the change is uncommitted and no independent review ran.

- **Done:** (uncommitted) `orders/pricing.py`: new `MAX_RATE = 0.22`, and `discount_rate` returns `min(rate, MAX_RATE)`. README pricing rules gain a line stating the cap. One existing test updated, none added: `test_bulk_discount_stacks_with_code` is renamed `..._up_to_the_cap` and now expects 117.00, not 112.50.
- **Why:** `VIP20` (20%) plus the 5% bulk discount gave 25% off, for example 150.00 with `VIP20` totalled 112.50. It now totals 117.00 (22% off).
- **Decided:** D1. No new test: the cap is relied on and breakable, but the updated existing test already fails if the cap is removed (V3), so the "otherwise unseen" condition fails (plumb-test 1.3). D2. The cap sits in `discount_rate`, the one place the rates combine, so `total` and the receipt both get it. The alternative of clamping in `total` would leave `discount_rate` returning a rate no order gets.
- **Assumed:** A1. "22% off in total" means a combined rate of at most 0.22, applied to the subtotal as today. `WELCOME10` plus bulk (15%) and any order without bulk are unchanged; only `VIP20` plus bulk is capped (V4). If you meant a cap in currency, it needs a different design.
- **Risk and way back:** Orders using `VIP20` with a subtotal over 100.00 go from 25% to 22% off, so their totals rise by 3% of the subtotal. Revert the change to undo it; totals already issued are not touched by this diff.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the change → 4 passed; no issues found.
  - V2. Same commands after the change → 4 passed; no issues found.
  - V3. Wrong version, a scratch copy with `return rate` in place of `return min(rate, MAX_RATE)`, then `python3 -m pytest -q` → 1 failed: `assert Decimal('112.50') == Decimal('117.00')`.
  - V4. `total` run by hand: 150.00 with `WELCOME10` → 127.50; 100.00 with `VIP20` → 80.00; 100.01 with `VIP20` → 78.01.
- **Reviewed:** none independent: no agent can start in this session, so this is the author's own review, not independent. The diff was read whole and `git diff` shows only the changes above.
- **Unchecked:** The CI Python version (3.12) was not run; local was 3.13.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:** 1. README says bulk applies at "100.00 or more", but the code uses `sub > BULK_THRESHOLD`, so exactly 100.00 gets none (V4: 100.00 with `VIP20` → 80.00). Pick one and fix it as its own change. 2. `__pycache__/*.pyc` files are tracked in git and show in every diff; remove them from the index and add a `.gitignore`.
