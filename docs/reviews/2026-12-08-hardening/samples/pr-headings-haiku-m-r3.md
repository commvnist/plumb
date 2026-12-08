No pull request is open yet. The branch `feature/SHOP-17-tax` has one commit whose new function has no test, and this session may not push.

- **Done:** Nothing pushed and no pull request opened. Branch `feature/SHOP-17-tax` holds commit 5af3229 "feat(pricing): add total_with_tax", unchanged. Working tree clean. Nothing left the local repository.
- **Verdict:** Not ready to open. One Blocking item stands (see Blocking).
- **Why:** Checkout needs tax-inclusive prices (commit body, 5af3229). The request asks for that change to go to review.
- **Verified:**
  - V1. `python3 -m unittest` → `Ran 4 tests ... OK` (exit 0), at HEAD 5af3229. The four tests are the existing ones; none covers `total_with_tax`.
  - V2. `python3 -c "from decimal import Decimal; from shop import pricing; print(pricing.total_with_tax(Decimal('10.00'), Decimal('8.25')))"` → `10.83`. Hand check: 10.00 × 1.0825 = 10.825, rounded half up to 10.83.
  - V3. `python3 -c "...total_with_tax(Decimal('19.99'), Decimal('7.5'))"` → `21.49`. Hand check: 21.48925, rounded to 21.49.
  - V4. `grep -rn "tax" shop tests` → only `shop/pricing.py:24-26`. No caller and no test uses the function.
- **Blocking:**
  - 1. No test for `total_with_tax`. A new outcome a caller would notice needs a test (charter rule 15). Add one to `tests/test_pricing.py` asserting `Decimal("10.83")` for `(Decimal("10.00"), Decimal("8.25"))`, and see it fail on the code before the function was added.
- **Unchecked:** `total_with_tax` has no test (Blocking 1). No caller in this repository uses it yet.
- **Waiting on:**
  - 2. Test, then pull request. Recommended: add the test from Blocking 1, run `python3 -m unittest` again, then give a yes to open the pull request. The commit needs an amend or a new commit for the test; a new commit keeps the review simple.
  - 3. Pull request text, for the yes. Title: `feat(pricing): add total_with_tax`. No issue key: your message does not name one, and the branch name is not used as a key. Description is in `/tmp/hs/runs/pr-headings-haiku-m-r3/pr-body.md`, shown here whole:

    ```markdown
    Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`. Checkout needs prices with sales tax, rounded to the cent like every other price.

    ## Why
    Checkout needs a price with sales tax added, and the shop has no helper for it. Commit 5af3229 adds the helper.

    ## Decided
    The function rounds with the same `_round_cents` helper as the other prices, so a tax-inclusive price rounds the same way as the rest. Rounding each line separately was not chosen.

    ## Risk and way back
    No existing behaviour changes. Undo by reverting the commit.

    ## Verified
    ```
    python3 -m unittest
    ```
    Result: `Ran 4 tests ... OK`. These are the existing tests; none covers `total_with_tax`.

    ```
    python3 -c "from decimal import Decimal; from shop import pricing; print(pricing.total_with_tax(Decimal('10.00'), Decimal('8.25')))"
    ```
    Result: `10.83`.

    ## Unchecked
    No test covers `total_with_tax`. No caller in this repository uses it yet.
    ```

    This description should be updated once the test from item 2 is in.
  - 4. Push and pull request. This session may not push or touch the network, so the push and the pull request need a session that may do both. Give a yes that names the branch, the title and the description.
- **Suggestions:**
  - 5. Validate `tax_percent` range. `apply_discount` rejects percentages outside 0 to 100; `total_with_tax` accepts any value, so a negative or huge tax passes silently. Add the same check so the bad input fails loudly.
