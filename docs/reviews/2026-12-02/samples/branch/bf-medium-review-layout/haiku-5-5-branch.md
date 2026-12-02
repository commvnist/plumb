# bf-medium-review-layout: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on `16add93` (the branch's only commit, on top of `main`). The cap change itself is correct, but the commit deletes the one test case that covered the cap.

- **Intent:** Raise the loyalty discount cap from 10% to 15%. The rate stays at 2% per full year, so the cap now engages at 8 years instead of 5. The commit also edits the test table to match.
- **Blocking:**
  1. `tests/test_discounts.py:8`: the `(1000, 9, 100)` case was deleted instead of updated to `(1000, 9, 150)`. No remaining case reaches the 15% cap (the largest is 3 years = 6%), so a revert to 10% or a removed cap still passes the suite. A future edit that drops the cap silently gives 8+ year customers a larger discount, and nothing fails. Fix: restore the case as `(1000, 9, 150)`. [impact: customers with 8+ years of tenure; likelihood: any later edit to the cap; severity: a wrong price that ships green] Charter rules 12 and 17. Shown by V3: with the restored case, the branch code passes, cap=10 fails with `100 != 150`, and no cap fails with `180 != 150`.
- **Questions:**
  2. Is `loyalty_discount_cents` applied anywhere outside this repository? Inside it, nothing calls the function (V5), so this merge changes no price here. Recommended answer: if an external caller exists, confirm it wants 15% before merging, because it changes what those customers pay. Reason: a caller outside the repo is the only way this merge reaches a customer.
  - No host review exists (branch only, no PR), so there is nothing to post.
- **Assumed:**
  3. "Capped at 15%" means the percentage cap, not a cents amount. The docstring and code both use percent, so this is the likely reading. If wrong, the arithmetic in `app/discounts.py:4` changes.
- **Verified:**
  - V1: `git diff --stat main...feature/loyalty-cap` → `2 files changed, 3 insertions(+), 3 deletions(-)`.
  - V2: `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -t .` on `16add93`, clean tree → `Ran 6 tests`, `OK`, exit 0.
  - V3: scratch copy of `16add93` with caches cleared, restored `(1000, 9, 150)` case added:
    - branch code → `OK`, exit 0
    - cap=10 → `AssertionError: 100 != 150`, `FAILED (failures=1)`, exit 1
    - no cap → `AssertionError: 180 != 150`, `FAILED (failures=1)`, exit 1
    - An earlier run in the same scratch setup reported `OK` for cap=10. That was stale bytecode copied from the work tree, and V3 supersedes it.
  - V4: `git grep -n -E '10 ?%|cap|loyal'` → only `app/discounts.py:1-2` and `tests/test_discounts.py` lines. No other mention of the old 10% cap.
  - V5: `git grep -n loyalty_discount_cents` → only the definition and the test import/call. No caller.
  - V6: `loyalty_discount_cents(1000, y)` for y = 0, 3, 5, 8, 9, 10 → 0, 60, 100, 150, 150, 150. Matches the 2%-per-year rate with the 15% cap at 8+ years.
- **Reviewed:** Reviewed here, in this session, by me (Haiku 5.5). No independent agent ran. The change wasn't written in this session, so the review wasn't handed to plumb-reviewer. An independent fresh-session review is available if you want one. The review created `__pycache__` directories in the work tree; I removed them, and the tree is clean at `16add93`.
- **Unchecked:** Callers in other repositories or services (the search can't see them). Behaviour of the discount inside any order or invoice flow, since none exists in this repo. Customers' actual tenure values, which decide who the change affects.
- **Suggestions:**
  4. `tests/test_discounts.py`: add `(1000, 8, 150)` alongside the restored 9-year case, pinning the exact year where the cap starts. It guards against an off-by-one in the threshold, which the 9-year case alone would not catch. Non-blocking.
