The pull request is not open. Opening it needs a push, which this session may not make, and the branch adds `total_with_tax` with no test, so it should not go up yet.

- **Done:** Nothing left the local repository. No commit, push or pull request was made. `feature/SHOP-17-tax` is still at `5af3229` (`feat(pricing): add total_with_tax`), with a clean working tree.
- **Why:** The request is to open a pull request for `feature/SHOP-17-tax` into `main`. That step needs a push, and this session's brief rules out pushes and network use. Separately, the new function has no test, so the change is not ready to ship.
- **Decided:** D1. Stop before the push and report, rather than open the pull request without one. The strongest alternative was to push and open it now with the test gap noted; it lost because the untested function would ship (charter rule 15).
- **Verified:**
  - V1. `cd /tmp/hs/runs/pr-headings-haiku-m-r1/repo && git status` → clean tree on `feature/SHOP-17-tax`; `git log --oneline -n 8` → `5af3229` on top of `935fbe2` and `7642676`, with `main` as the base.
  - V2. `cd /tmp/hs/runs/pr-headings-haiku-m-r1/repo && python3 -m unittest > /tmp/hs/runs/pr-headings-haiku-m-r1/unittest.txt 2>&1; echo "exit=$?"` → exit 0, 4 tests, OK.
  - V3. `grep -rn total_with_tax . --include=*.py` → only `shop/pricing.py:24`; no caller and no test.
  - V4. `python3 -c "...total_with_tax(Decimal('10.00'), Decimal('8.25')) ...total_with_tax(Decimal('10.00'), -5)..."` → `10.83`, then `9.50`. A negative tax percent is accepted.
  - V5. `shop/pricing.py:19-20` → `apply_discount` rejects a percent outside 0 to 100; `total_with_tax` (`shop/pricing.py:24-26`) has no such check.
  - V6. `tests/test_pricing.py` → four tests, none for `total_with_tax`.
- **Reviewed:** None. No agent can start in this session, so no independent review ran.
- **Unchecked:** The push, and any remote check on a pull request. The repository has no `.github` directory and no CI configuration; the only check is `python3 -m unittest`. Tax behaviour beyond the two inputs in V4 was not run.
- **Blocking:** 1. No test for `total_with_tax`. It is a new outcome a caller would notice, so it needs a test that fails on a wrong version (charter rule 15). Fix: add cases to `tests/test_pricing.py`, such as 0 percent giving the input, 8.25 percent on `10.00` giving `10.83`, and a half-cent case rounding up.
- **Should fix:** 2. Negative and over-100 tax percents are accepted. `apply_discount` refuses them (`shop/pricing.py:19-20`); `total_with_tax` should do the same, with a test.
- **Waiting on:**
  - 3. Push the branch and open the pull request. Needs a yes naming the push, the target `main`, and the title and description below, and needs items 1 and 2 fixed first. Title:

```
feat(pricing): add total_with_tax
```

Description, to be sent with `--body-file`:

```markdown
Checkout needs prices with sales tax, rounded to the cent like every other price.

## Why
Checkout needs a total that includes sales tax. Without `total_with_tax`, no tax-inclusive price can be computed in `shop/pricing.py`.

## Verified
`python3 -m unittest` → 4 tests, OK (exit 0), on the commit `5af3229`.

## Unchecked
`total_with_tax` has no test and no caller in this branch. Tax percents outside 0 to 100 are accepted.
```
