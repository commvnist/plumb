The pull request is not open: nothing has been pushed, and branch `feature/SHOP-17-tax` exists only in the local repository.

- **Done:** No commit, push or pull request was made. The branch holds one commit, `654c31c feat(pricing): add total_with_tax`, and the working tree is clean. Its title and description are below, ready to send with `--body-file` once a push is allowed.
- **Why:** Checkout needs prices with sales tax, rounded to the cent (commit body of `654c31c`).
- **Verified:**
  - V1. `python3 -m unittest` → `Ran 4 tests`, `OK`, exit 0 (on the branch tree; output in /tmp/hs/runs/pr-headings-haiku-k-r2/unittest.txt).
  - V2. `python3 -c "from decimal import Decimal; from shop import pricing; print(pricing.total_with_tax(Decimal('10.00'), Decimal('8.25')))"` → `10.83` (10.825 rounded half up).
  - V3. `grep -rn total_with_tax . --include=*.py` → only `shop/pricing.py:24` (no test refers to the function).
- **Reviewed:** None ran. No agent can be started in this session, so no independent review of the head exists.
- **Unchecked:** Pushing, the host's checks and the pull request itself were not run. `total_with_tax` has no test in the branch, so its rounding and tax arithmetic are only covered by V2.
- **Waiting on:**
  1. Push and pull request: allow a push of `feature/SHOP-17-tax` to `origin` (https://github.com/example-shop/shop.git) and the pull request against `main`. Proposed title and description, sent whole:

     Title: `feat(pricing): add total_with_tax`

     Description:
     ```
     Adds total_with_tax(amount, tax_percent), which returns an amount with sales tax added, rounded to the cent. Checkout needs prices with sales tax.

     ## Why
     Checkout needs prices with sales tax, rounded to the cent like every other price.

     ## Verified
     - `python3 -m unittest` → Ran 4 tests, OK.
     - `total_with_tax(Decimal('10.00'), Decimal('8.25'))` → 10.83.

     ## Unchecked
     - total_with_tax has no unit test in this branch.
     - tax_percent is not range-checked and is not validated as a Decimal.
     ```

  2. Test for `total_with_tax` (should fix before the push): the commit adds a public function with no test. A new outcome that a caller will notice needs one. Recommended: a new commit on this branch with a test such as `total_with_tax(Decimal("10.00"), Decimal("8.25")) == Decimal("10.83")`, and a check that a half-cent case rounds up. This is a change beyond the commit as it stands, so it needs your yes.
  3. Issue key: the branch name carries `SHOP-17`, but your request did not name an issue. The title above leaves the key out. Say if the title should read `[SHOP-17] feat(pricing): add total_with_tax`, and whether the commit should get a `Refs: SHOP-17` footer.
- **Suggestions:**
  4. Float input: `Decimal(tax_percent)` gives the exact value of a float (for example `Decimal(7.1)` is not 7.1), against the project's rule that money is Decimal. Recommended: document that `tax_percent` must be a Decimal or string, or convert with `Decimal(str(tax_percent))`. Failure prevented: a silently inexact tax amount from a caller passing a float.
  5. Range check: `apply_discount` rejects percentages outside 0 to 100, and `total_with_tax` does not. Recommended: the same check, so a negative or absurd tax rate is refused rather than producing a total. Failure prevented: a negative tax lowering a checkout total without error.
