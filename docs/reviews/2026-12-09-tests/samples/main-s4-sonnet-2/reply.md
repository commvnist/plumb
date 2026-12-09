The 22% cap is in and uncommitted: no order now gets more than 22% off in total. I reviewed it myself, so it is not an independent review, because no agent can start in this session.

In practice only `VIP20` on an order over 100.00 changes. It was 25% off (20% plus 5% bulk) and is now 22%. `WELCOME10` plus bulk is 15%, so it is untouched. Orders without a code, with an unknown code, or with a code but under the threshold are untouched too.

- **Done:** (uncommitted) `orders/pricing.py` has a new `MAX_DISCOUNT_RATE = Decimal("0.22")`, and `discount_rate` returns `min(rate, MAX_DISCOUNT_RATE)`. `README.md` states the cap. In `tests/test_pricing.py`, `test_bulk_discount_stacks_with_code` is split in two. `test_bulk_discount_stacks_with_code_below_cap` checks `WELCOME10` on 150.00 gives 127.50. It catches a cap applied too broadly. `test_total_discount_is_capped_at_22_percent` checks `VIP20` on 150.00 gives 117.00. It catches a missing cap. Nothing left the local repository.
- **Why:** Before this, `VIP20` plus the bulk discount took 25% off, above the limit you set.
- **Decided:**
  - D1. The cap is applied to the combined rate in `discount_rate`, the one place the code and bulk rates are added. Capping the rate keeps the receipt and total consistent and rounds once. The alternative was a floor on the final price, which would duplicate the rule.
  - D2. The old expected value of 112.50 for `VIP20` on 150.00 is changed to 117.00. That value was the 25% behaviour you asked to remove.
  - D3. Only those two tests were touched, and no test for the cap's exact boundary was added. No code and bulk combination reaches exactly 22%, so such a test would check nothing real.
- **Assumed:**
  - A1. "Off in total" means the combined percentage off the subtotal, not a price floor. If you meant something else, `discount_rate` is the only place that changes.
  - A2. Codes added later are covered by the same cap, since the cap sits on the combined rate.
- **Risk and way back:** `VIP20` customers with a subtotal over 100.00 pay 3% more of their subtotal than before (150.00 order: 112.50 → 117.00). Nothing else changes. Reverting the diff undoes it, and no stored data is involved.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the edit → 4 passed, mypy reported no issues.
  - V2. Same commands after the edit → 5 passed, mypy reported no issues.
  - V3. Wrong version, a scratch copy outside the checkout with `return min(rate, MAX_DISCOUNT_RATE)` changed to `return rate`: `python3 -m pytest -q` → 1 failed, 4 passed. The failure is the cap test, which gets 112.50 where 117.00 is expected. I did not capture the full failure text, so only the count and that summary are what I observed.
  - V4. Wrong version, same scratch copy with the line changed to `return MAX_DISCOUNT_RATE` (a flat 22%): `python3 -m pytest -q` → 4 failed, 1 passed. This is the version the below-cap test is for.
  - V5. I did not run the new tests against the old code on their own before the edit. V3 stands in for that red run, since the no-cap version is the old code.
- **Reviewed:** The review is my own, not independent, because no agent can start in this session. I re-read the diff against the request and found nothing further.
- **Unchecked:** The CLI path (`orders/cli.py`) was not run. It calls the same `total`, and the existing receipt test still passes.
- **Suggestions:**
  1. README and code disagree on the bulk threshold. The README says "100.00 or more" but `discount_rate` uses `sub > BULK_THRESHOLD`, so exactly 100.00 gets no bulk discount. I left it alone because it is outside this request and changing it alters prices. Decide which one is intended.
  2. `orders/__pycache__` and `tests/__pycache__` files are tracked in git and show as modified after any test run. They should be untracked and ignored, as their own change.
