# bf-medium-review-layout: main, claude-sonnet-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Verdict: request changes on f7d64e7. The cap change is correct, but the commit deletes the only test that exercised the cap.

- **Intent:** Raise the loyalty discount cap from 10% to 15%. The other commits, `b29ce47` (loyalty discount) and `05a337e` (list invoices), are already on the branch base and aren't part of this diff.
- **Blocking:**
  1. `tests/test_discounts.py:8`: the `(1000, 9, 100)` case was removed instead of being updated to 150, so no test reaches the cap. A regression such as `min(..., 10)` or removing the cap entirely would still pass the suite. Shown by the run below: the cap is only reached at 8 or more years, and the remaining cases use 0 and 3 years. Fix: restore the case as `(1000, 9, 150)` and add `(1000, 7, 140)` to cover the last uncapped value.
- **Verified:**
  - `python -m unittest discover` → 6 tests OK. This passes because the cap case was removed.
  - `loyalty_discount_cents(1000, y)` for y = 7, 8, 9 → 140, 150, 150, so the new cap works.
  - `grep -rniE "10 ?%|cap|loyalty|discount"` over the repo, excluding `app/discounts.py` and `tests/test_discounts.py` → no other doc or code references the old cap, so nothing else is made stale.
- **Reviewed:** I reviewed this myself in this session, not through the plumb-reviewer agent. The branch wasn't written in this session, so the skill reviews it directly. No independent review ran.
- **Unchecked:** Whether the 15% cap is the intended business value (the commit message is the only record of it). Callers of `loyalty_discount_cents` outside the repo.
- **Suggestions:**
  2. `app/discounts.py:3`: 2% per year with a 15% cap means the cap is reached at 7.5 years, so the last step is a partial one (7 years gives 14%, 8 years gives 15%). If that is intended, it's fine. If a clean 2% step to the cap was intended, the cap should be 14 or 16.
