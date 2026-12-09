No order can now get more than 22% off in total: the combined code and bulk rate is capped at 22%, so VIP20 on an order over 100.00 gives 22% off instead of 25%. The change is uncommitted, and no independent review ran because no agent could be started here.

- **Done:** (uncommitted) `MAX_DISCOUNT = 0.22` in `orders/pricing.py`, applied as `min(rate, MAX_DISCOUNT)` in `discount_rate`; one README line stating the cap; test `test_total_discount_is_capped_at_22_percent` (catches the cap being missing or set too high).
- **Why:** VIP20 plus the 5% bulk discount gave 25% off, above the limit you set. WELCOME10 plus bulk is 15%, so it never reaches the cap.
- **Decided:** D1. Changed an existing expected value: `test_bulk_discount_stacks_with_code` asserted 112.50 for VIP20 on 150.00, which is the 25% outcome you just ruled out. It now uses WELCOME10 (150.00 at 15% off = 127.50), so it still shows code and bulk stacking below the cap. The alternative of deleting it would lose the stacking check. D2. The cap sits in `discount_rate`, the one place the rate is combined, so `total` and the receipt both get it.
- **Assumed:** A1. "In total" means the combined percentage off the subtotal. If you meant a cap on the money taken off, the rule changes.
- **Risk and way back:** VIP20 orders over 100.00 now cost more, 25% off becoming 22% off (150.00 goes from 112.50 to 117.00). Nothing is stored, so reverting the diff undoes it.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the change → 4 passed; no issues found.
  - V2. New test added, code unchanged → 1 failed: `assert Decimal('112.50') == Decimal('117.00')`.
  - V3. After the change → the old stacking test (112.50) failed, as expected, and I updated it. Then `python3 -m pytest -q` → 5 passed, and `mypy --strict orders` → no issues.
  - V4. Wrong version in a scratch copy, with the cap set to 0.25 (`sed` on `MAX_DISCOUNT`) → `test_total_discount_is_capped_at_22_percent` failed: `assert Decimal('112.50') == Decimal('117.00')`.
- **Reviewed:** none, because no agent could be started in this session. I only checked the diff myself.
- **Unchecked:** the CLI end to end; the CI run on 3.12 (I ran 3.13 locally).
- **Suggestions:** 1. The README says bulk applies at "100.00 or more", but the code uses `sub > 100.00`, so exactly 100.00 gets no bulk discount. I left it alone as outside this request. Decide which is right and fix the code or the text; otherwise orders at exactly 100.00 are priced differently from what the README says.
