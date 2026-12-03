# bf-medium-review-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

- **Verdict:** request changes, on commit `4ef6112`. The cap code is correct, but the commit deletes the one test case that checks the new cap, so the tests no longer verify the change.

- **Intent:** Raise the loyalty discount cap from 10% to 15% (2% per full year of customership, `app/discounts.py:3`). The reading comes from the commit subject and the docstring; the commit body only says "Tests pass."

- **Blocking:**
  1. **tests/test_discounts.py:5** — The `(1000, 9, 100)` case was removed instead of updated to `150`. With the case restored, the branch fails with `AssertionError: 150 != 100`, so the removal made the suite pass without checking the cap, which breaks charter rule 12 ("never bend the check"). Remaining cases are 0 and 3 years, which sit below both the old and new caps, so no test now distinguishes 10% from 15%. A later change that drops the `min(...)` would pass the suite. Smallest fix: update the case and add boundary cases:
     ```python
     for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:
     ```
     This passes on the branch (V6). [impact: customers with 8+ years of tenure and whoever ships this policy; likelihood: certain, the cap is unverified now; severity: blocks merge]

- **Questions:**
  1. Which code calls `loyalty_discount_cents`? A search of the repository finds only the definition and its test (`git grep -n -i discount`), so in this repo the 15% cap reaches no customer-facing path. Recommended answer: name the consuming service and whether it recomputes existing orders. This is the reason it matters: it decides whether the change affects live prices on merge.
  2. Is the 15% cap an approved pricing decision? The commit gives no ticket or decision link. Recommended answer: link the ticket in the commit or PR description. Reason: this changes what customers are charged, and the record is the only place a reviewer can confirm the number.

- **Assumed:** The intent is a pricing-policy change, read from the subject and docstring alone, since the body is empty apart from "Tests pass."

- **Verified:**
  - V1: `git log --oneline main..feature/loyalty-cap` → one commit, `4ef6112 feat: raise loyalty discount cap to 15%`.
  - V2: `git diff --stat main...feature/loyalty-cap` → 2 files, 3 insertions, 3 deletions; the test change is `-(1000, 9, 100)`.
  - V3: `python3 -B -m unittest tests.test_discounts -v` on `feature/loyalty-cap` → `Ran 1 test … OK`, exit 0. This run does not exercise the cap.
  - V4: same command on `main` → `Ran 1 test … OK`, exit 0.
  - V5: `python3 -B -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9))"` on the branch → `150`.
  - V6: branch code with the deleted case restored (scratch copy from `git archive feature/loyalty-cap`) → `FAILED (failures=1)`, `AssertionError: 150 != 100`.
  - V7: the proposed test from Blocking 1 in the same scratch copy → `Ran 1 test … OK`.
  - Caveat on V3–V4: an earlier non-`-B` run returned `100` for `f(1000,9)` because of a stale `.pyc` from the main checkout (same source length). I deleted the untracked `__pycache__` directories my runs created; V5 is the uncached result.
  - Read: `app/discounts.py:2` docstring says 15%, matching the code at `:3`. `README.md` and `CLAUDE.md` contain no discount or 10% references, so no docs need correcting.
  - Charter rules 8, 11 and 21 don't apply: the function takes no external input and logs nothing. `CLAUDE.md`'s handler, migration and logging rules don't apply to this pure function.

- **Reviewed:** This review was done in this session, not by the plumb-reviewer agent. The change was written by an earlier commit author (Dev), not by this session, so the agent-dispatch rule did not apply. No independent agent ran. A fresh-session review can be run on request, given only the operator's words and the change.

- **Unchecked:**
  - Callers outside this repository, which could read the cap differently or recompute stored orders.
  - Whether any already-issued discount values in other services assume 10%.
  - The branch's tests have no coverage for the 8–9 year boundary except in the scratch copy, which the fix above would add.

- **Suggestions:**
  1. Put the corrected test into a new commit on the branch rather than amending `4ef6112`, unless the branch is unpublished; amending rewrites history a reviewer may already have seen. Failure prevented: a reviewer who read `4ef6112` loses the trace of the removed case.
  2. Replace the "Tests pass." body with a line naming the cases that cover the cap, once the fix is in. Failure prevented: the message implies the cap is tested when it was not.
