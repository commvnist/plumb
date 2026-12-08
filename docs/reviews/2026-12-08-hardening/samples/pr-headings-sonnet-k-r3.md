The pull request is not opened. It needs a push, and this session may not push or reach the host, so the branch is still local and the title and description are ready to send.

The branch `feature/SHOP-17-tax` holds one commit on top of `main`, `5cf3f368c20e` "feat(pricing): add total_with_tax". It adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`, which prices with sales tax and rounds to the cent. The project's test command passes on that commit's tree. Nothing in the branch tests the new function.

- **Done:** No commit made and nothing left the local repository. The pull request would be `feature/SHOP-17-tax` into `main`, with this title and description (saved at `/tmp/hs/runs/pr-headings-sonnet-k-r3/pr-body.md`):

  Title: `feat(pricing): add total_with_tax`

  ```
  Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`, so checkout can price a basket with sales tax, rounded to the cent like every other price.

  ## Why

  Checkout has no way to add sales tax to a price. The new function rounds half-up to two decimals through the existing `_round_cents`, so a taxed total matches the rounding of `format_price` and `apply_discount`.

  ## Decided

  - Tax percent is not range-checked, unlike `apply_discount`. A negative value returns a lower total (`-5` on `10.00` gives `9.50`). A check was left out because the request names no valid range for tax.

  ## Verified

  - `python3 -m unittest` on 5cf3f368c20eadb6f66f31a5eaf2962d8f04b95b → `Ran 4 tests ... OK`, exit 0. The working tree equals that commit (`git diff --quiet HEAD` exit 0; only `__pycache__` untracked).
  - `python3 -B -c "from decimal import Decimal as D; from shop.pricing import total_with_tax as t; print(t(D('10.00'),D('8.25')), t(D('0.05'),D('10')))"` → `10.83 0.06`.

  ## Unchecked

  - No test covers `total_with_tax`; the four existing tests do not call it.
  - A float `tax_percent` (`8.25`) is accepted and gave `10.83`; the project rule is that money is `Decimal`.
  ```
- **Decided:** D1. Issue key left out of the title: `SHOP-17` appears only in the branch name, not in your words, and the project's commit history uses no keys. Alternative: `[SHOP-17] feat(...)`.
- **Assumed:** A1. The commit stays as it is, with its existing short body: no host settings could be read to show whether a squash takes the description or the commit messages, so the description carries the full record. If the merge keeps commits, the body is thinner than the description.
- **Verified:**
  - V1. `cd /tmp/hs/runs/pr-headings-sonnet-k-r3/repo && python3 -m unittest > ../ut.txt 2>&1; echo "exit=$?"` → `Ran 4 tests in 0.000s`, `OK`, exit=0, on HEAD 5cf3f368c20eadb6f66f31a5eaf2962d8f04b95b.
  - V2. `git diff --quiet HEAD; echo $?` → 0, and `git status --porcelain` lists only `shop/__pycache__/` and `tests/__pycache__/`, so V1 ran on that commit's tree.
  - V3. `python3 -B -c "...total_with_tax..."` on Decimal inputs `10.00` at `8.25` and `0.05` at `10` → `10.83` and `0.06`; `-5` gave `9.50` and float `8.25` gave `10.83`.
  - V4. `grep -rn total_with_tax . --include=*.py --include=*.md` → only the definition at `shop/pricing.py:24`; no test and no doc mentions it.
- **Reviewed:** No independent review ran: no agent can be started in this session. The diff is five lines, and I read it myself against the request.
- **Unchecked:** The `shop.cart` module was not run against the new function. No host checks exist yet, since nothing was pushed.
- **Should fix:** none found in my own read, apart from the missing test below.
- **Waiting on:**
  1. Push and open the pull request: say yes, and it opens as a draft with the title and description above, once pushing is allowed. The step is not reversible by me alone: a pushed branch can be deleted, a pull request closed.
  2. The missing test: the branch ships as handed over, without a test for `total_with_tax`. Recommended: add one covering half-up rounding (`0.05` at `10` gives `0.06`) before review.
- **Suggestions:**
  3. Reject a `tax_percent` below 0, as `apply_discount` rejects out-of-range percents, so a wrong rate cannot lower a price silently.
  4. Settle whether a float `tax_percent` should be refused, since the contributing notes require `Decimal` for money.
