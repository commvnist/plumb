The pull request is not open: this session cannot push, and the branch lacks a test for its one new function. The branch head is ready once that test exists.

- **Done:** Nothing new was committed, pushed or opened. Branch `feature/SHOP-17-tax` holds commit 5af322936378e055d7c00914a952848b436a441b, "feat(pricing): add total_with_tax", on top of main. The working tree is clean. The title and description are drafted in `/tmp/hs/runs/pr-headings-haiku-m-r2/pr-body.md`.
- **Why:** Checkout needs prices with sales tax. Without this change `shop.pricing` has no helper for that, and checkout would compute tax itself. The change is one new function, `total_with_tax`, with no existing caller changed.
- **Verified:**
  - V1. `cd /tmp/hs/runs/pr-headings-haiku-m-r2/repo && python3 -m unittest` → `Ran 4 tests`, `OK`, exit 0, on 5af3229. The four tests do not reach `total_with_tax`.
  - V2. `cd /tmp/hs/runs/pr-headings-haiku-m-r2/repo && python3 -c "import sys; sys.path.insert(0,'.'); from decimal import Decimal; from shop import pricing; print(pricing.total_with_tax(Decimal('10.00'), 8)); print(pricing.total_with_tax(Decimal('0.05'), 50))"` → `10.80` and `0.08`, which matches the half-up rounding of 0.075.
- **Reviewed:** None ran. No agent can start in this session, so the independent review of the diff did not happen.
- **Unchecked:** No test calls `total_with_tax`. `tax_percent` has no range check, unlike `apply_discount`, and is not tested for negative or above-100 values. Float input is not tested.
- **Blocking:**
  1. No test covers `total_with_tax` (charter rule 15: each new outcome a caller would notice gets a test). Add one in `tests/test_pricing.py`, for example `total_with_tax(Decimal("10.00"), 8) == Decimal("10.80")` and the half-up case `total_with_tax(Decimal("0.05"), 50) == Decimal("0.08")`. Confirm it fails against a version that skips the rounding. This is a new change to the branch, so it needs your yes.
- **Waiting on:**
  2. Push and open the pull request. This needs a session that may push, plus the test from item 1 committed first. The title and description below are for your yes. The title leads with no issue key because your words do not name SHOP-17, and the branch name alone does not make it the PR's key.
     - Title: `feat(pricing): add total_with_tax`
     - Description:

```markdown
Adds `total_with_tax(amount, tax_percent)` to `shop.pricing`, so checkout can show a price with sales tax added, rounded to the cent like every other price.

Checkout needs prices with sales tax, rounded to the cent like every other price.

## Why

Checkout has no helper for a price with sales tax added. The new function returns the amount plus `tax_percent` percent, rounded half up to the cent with the same rounding as the other price helpers.

## Verified

- `cd <repo root> && python3 -m unittest` gives `Ran 4 tests`, `OK`, exit 0, on commit 5af322936378e055d7c00914a952848b436a441b.
- `cd <repo root> && python3 -c "import sys; sys.path.insert(0,'.'); from decimal import Decimal; from shop import pricing; print(pricing.total_with_tax(Decimal('10.00'), 8)); print(pricing.total_with_tax(Decimal('0.05'), 50))"` prints `10.80` and `0.08`.

## Unchecked

- No test in `tests/test_pricing.py` calls `total_with_tax`. The four existing tests do not reach it.
- `tax_percent` is not range-checked, unlike `apply_discount`. Negative or above-100 values are not tested.
- Float inputs are not tested. `Decimal(tax_percent)` gives an inexact result for a float.
```

- **Suggestions:**
  3. Range-check `tax_percent` the way `apply_discount` does, so a negative or above-100 rate raises `ValueError` instead of returning a wrong total. This prevents a silent wrong price at checkout.
