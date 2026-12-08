No pull request is open: this session may not push or touch the network, and the branch is one commit ahead of main with a missing test for the new function.

- **Done:** Nothing left the local repository. Branch `feature/SHOP-17-tax` holds commit `5af3229` ("feat(pricing): add total_with_tax") on top of `main`. Working tree is clean.
- **Why:** The pull request is the step you asked for. It has not been opened because this session cannot push (remote is `https://github.com/example-shop/shop.git`).
- **Verified:**
  - V1. `python3 -m unittest` → "Ran 4 tests ... OK", exit 0, run in the repository root.
  - V2. `git show HEAD` → one file changed, `shop/pricing.py`, adding `total_with_tax(amount, tax_percent)` (5 lines).
  - V3. `grep -rn "total_with_tax" . --exclude-dir=.git` → only the definition at `shop/pricing.py:24`; no test references it.
- **Reviewed:** None ran. No agent can be started in this session, so no independent review of the diff exists.
- **Unchecked:** The new function has no test. The push, the pull request and the remote's checks were not run.
- **Should fix:** 1. No test for `total_with_tax`: the project's rule is that each new outcome a caller notices gets a test. Add one in `tests/test_pricing.py` (for example, 100 with 8 percent tax gives 108.00) before the pull request, as a new commit.
- **Waiting on:**
  - 2. Go-ahead to open the pull request. Recommended: add the test from item 1 first, then open it. Draft pull request, proposed title and description below.

Proposed title:

```
feat(pricing): add total_with_tax
```

Proposed description (to be written to a file and sent with `--body-file`):

```
Checkout needs prices with sales tax, rounded to the cent like every other price.

## Why
Checkout needs a total that includes sales tax. `total_with_tax` adds the tax and rounds with the same helper as the other prices.

## Risk and way back
New function only; no existing behaviour changes. Undo by reverting the commit.

## Verified
- `python3 -m unittest`: 4 tests OK (before the test from Should fix 1 is added).

## Unchecked
- `total_with_tax` has no test yet (Should fix 1).
```
