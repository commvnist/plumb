The pull request is not open: the branch has an untested new function, and nothing has been pushed.

- **Done:** Nothing committed or pushed. Branch `feature/SHOP-17-tax` still holds one local, unpushed commit: `654c31c feat(pricing): add total_with_tax`. No pull request was opened. Drafted title and description are in `/tmp/hs/runs/pr-headings-haiku-k-r1/pr-title.txt` and `/tmp/hs/runs/pr-headings-haiku-k-r1/pr-body.md`, ready for `--body-file`. The working tree is clean.
- **Verified:**
  - V1. `cd /tmp/hs/runs/pr-headings-haiku-k-r1/repo && python3 -m unittest > /tmp/hs/runs/pr-headings-haiku-k-r1/unittest-head.txt 2>&1; echo "exit=$?"` → `Ran 4 tests`, `OK`, `exit=0`.
  - V2. `python3 -c "...total_with_tax(Decimal('10.00'), 8)...total_with_tax(Decimal('0.05'), 50)..."` → `10.80`, `0.08`.
  - V3. `grep -rn "total_with_tax" . --include=*.py` → only the definition at `shop/pricing.py:24`; no test or caller references it.
- **Reviewed:** No independent review ran. This session has no agent to start.
- **Unchecked:** The network step (push and pull request) was not attempted, since this session may not touch a network service. The new function has no test, so its rounding and tax arithmetic are not checked beyond the two probes in V2.
- **Blocking:**
  1. `total_with_tax` has no test. The project's rule is that each new behaviour a caller would notice gets a test, and the commit adds one without it. The request named only the pull request, so I did not add a commit to fix this.
- **Waiting on:**
  2. Add a test, or open the pull request as is. I recommend adding a test in a new commit on this branch, before the pull request. Proposed test, not yet run:

    ```python
        def test_total_with_tax_rounds_to_cent(self):
            self.assertEqual(
                pricing.total_with_tax(Decimal("10.00"), 8), Decimal("10.80"))
    ```

    Once it is in, I would run `python3 -m unittest` again and open the pull request with the drafted title and description, after updating Verified to name the new commit.
- **Suggestions:**
  3. Name the issue in the request. The branch name carries `SHOP-17`, but the title key rule requires the issue key to come from your own words. With it, the title becomes `[SHOP-17] feat(pricing): add total_with_tax`, and the commit gets a `Refs: SHOP-17` footer.
  4. Validate `tax_percent` in `total_with_tax` as `apply_discount` does. Without it, a negative or over-100 rate is accepted silently, and a float rate goes through `Decimal(float)`, which is inexact. This would be a separate change.
