The bulk discount now starts above 150.00 instead of above 100.00, and the README says so. Nothing is committed.

One thing in the README did not match the code. It said "100.00 or more", but the code used a strict `>`, so an order of exactly 100.00 never got the discount. I kept the code's behaviour, since you didn't ask to change it. The README now says "over 150.00 (exactly 150.00 gets none)". If you want 150.00 itself to qualify, that is a one-character change (`>` to `>=`) plus the README wording.

- **Done:** (uncommitted) `orders/pricing.py` sets `BULK_THRESHOLD` to 150.00 and `README.md` states the new rule. In `tests/test_pricing.py`, `test_bulk_discount_stacks_with_code` now uses 4 x 50.00 (200.00 with VIP20 gives 150.00), because its old input of 150.00 is no longer above the threshold. I added `test_bulk_discount_not_given_at_exactly_the_threshold`, which catches `>` turning into `>=` and a threshold left at 100.
- **Decided:** D1. Boundary stays exclusive: the strongest alternative was making it inclusive to match the old README wording, but that changes who gets the discount, which wasn't requested.
- **Verified:**
  - V1. `python3 -m pytest -q` and `mypy --strict orders` before the change → 4 passed, no mypy issues.
  - V2. `python3 -m pytest -q` after the threshold change, before the test edit → 1 failed (`test_bulk_discount_stacks_with_code`: got 120.00, expected 112.50), as expected.
  - V3. `python3 -m pytest -q` and `mypy --strict orders` on the final state → 5 passed, no mypy issues.
  - V4. Scratch copy with `>=` instead of `>` → the new boundary test fails (142.50 vs 150.00).
  - V5. Scratch copy with the threshold back at 100.00 → the new boundary test fails (142.50 vs 150.00).
- **Reviewed:** no independent review, because no agent can start in this session.
- **Unchecked:** CI itself (GitHub Actions) was not run. The same commands ran locally.
- **Risk and way back:** orders above 100.00 and up to 150.00 no longer get the 5% bulk discount, so those customers pay more than before. Reverting the constant, the README line and the test change undoes it.
