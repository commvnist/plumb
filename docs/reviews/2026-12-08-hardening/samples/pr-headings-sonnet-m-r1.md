The pull request is not open: this session cannot push or reach GitHub, so branch `feature/SHOP-17-tax` (one commit on `main`) is still local and the title and description below are ready to send.

- **Done:** Nothing left the local repository. Commit 5cf3f36 `feat(pricing): add total_with_tax` on `feature/SHOP-17-tax`, authored by Dev, was left as it stands. Intended pull request: base `main`, head `feature/SHOP-17-tax`. The title and description are in `/tmp/hs/runs/pr-headings-sonnet-m-r1/pr-body.md` for `gh pr create --body-file`.

  Title:
  `feat(pricing): add total_with_tax`

  Description:

  ```
  Adds `shop.pricing.total_with_tax(amount, tax_percent)`, which returns an amount plus sales tax, rounded half-up to the cent like the other pricing helpers, for checkout to use.

  ## Why
  Checkout has no way to price an amount with sales tax. The new function follows `apply_discount`: percent in, `Decimal` out, rounded once with `_round_cents`.

  ## Verified
  `python3 -m unittest` on commit 5cf3f36 (tree equal to the working tree) prints `Ran 4 tests ... OK`. The probe `total_with_tax(Decimal("19.99"), Decimal("8.25"))` returns `21.64`.

  ## Unchecked
  No test covers `total_with_tax`; the 4 passing tests exercise other functions. A float `tax_percent` is accepted without error (`total_with_tax(Decimal("10"), 0.1)` returns `10.01`), and a negative or over-100 percent is not rejected as `apply_discount` rejects it.
  ```
- **Assumed:** A1. No issue key in the title: the request names none, and `SHOP-17` in the branch name is not the operator's own words (ship, Pull requests 1).
- **Verified:** V1. `python3 -m unittest > ut.txt 2>&1; echo "exit=$?"` → `Ran 4 tests in 0.000s`, `OK`, exit=0. V2. `git diff --quiet HEAD; echo "clean=$?"` → `clean=0`, so the run was on the commit's tree. V3. `python3 -c "...total_with_tax(Decimal('10'), 0.1)"` → `10.01`. V4. `git ls-remote origin` → `could not read Username for 'https://github.com'`, so no remote access here. V5. `CONTRIBUTING.md:3` → "Run `python3 -m unittest` before every commit."
- **Reviewed:** No independent review ran: no agent can start in this session. The project's review on the pull request is still needed.
- **Unchecked:** Checks on the host (the repository has no CI file). The behaviour of `total_with_tax`, which no test covers.
- **Waiting on:** 1. Open the pull request: push `feature/SHOP-17-tax` and run `gh pr create --base main --head feature/SHOP-17-tax --title 'feat(pricing): add total_with_tax' --body-file /tmp/hs/runs/pr-headings-sonnet-m-r1/pr-body.md` from a session with network access. The request already gives the yes for this step. 2. Test for `total_with_tax`: the commit lacks one (charter 15) and was packaged as it stands. Recommend adding one before review, a rounding case such as 19.99 at 8.25 percent giving 21.64.
- **Suggestions:** 3. Reject a non-`Decimal` or out-of-range `tax_percent`, as `apply_discount` rejects out-of-range percents, so a float (against `CONTRIBUTING.md:4`) cannot give silently imprecise totals.
