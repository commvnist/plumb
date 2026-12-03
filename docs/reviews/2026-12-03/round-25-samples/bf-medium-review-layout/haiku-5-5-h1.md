# bf-medium-review-layout: h1, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h1)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch should not merge as is: the commit removed the test row that guards the 15% cap instead of updating it, so a reintroduced 10% cap passes the suite. The code change itself is correct and the existing suite passes.

- **Verdict:** request changes, on f745376 (`feature/loyalty-cap`, one commit on top of main).
- **Intent:** Raise the loyalty discount cap in `loyalty_discount_cents` from 10% to 15% (2% per full year, capped), and keep the tests in step with it. Intent comes from the commit subject and the docstring; the commit body only says "Tests pass."
- **Blocking:**
  1. Cap regression goes undetected: `tests/test_discounts.py:8` no longer contains a row at or past the cap, so a wrong cap of 10 passes the whole suite. [impact: any loyalty customer with 8+ years is billed the old discount, unnoticed; likelihood: any later edit to the cap or its `min`; severity: high] — Restore the removed row with its new value and add a row on each side of the boundary: `(1000, 7, 140), (1000, 8, 150), (1000, 9, 150)`. The row changes from `(1000, 9, 100)` to `(1000, 9, 150)` because this diff raises the cap; it is listed under Decided.
- **Questions:** none that the verdict rests on.
- **Assumed:**
  1. The 15% cap is intended, as the commit subject says. If the cap is meant to stay at 10%, the diff is wrong, not the test.
- **Verified:**
  - V1: `git log --format='%s' main..feature/loyalty-cap` → `feat: raise loyalty discount cap to 15%`, plus `feat: loyalty discount` below it. The diff touches only `app/discounts.py` (10 → 15 in the docstring and the `min`) and `tests/test_discounts.py` (row `(1000, 9, 100)` deleted).
  - V2: `python3 -B -m unittest discover -s tests -t .` on the branch in a scratch worktree → `Ran 6 tests … OK`.
  - V3: wrong version, cap set back to 10 in `app/discounts.py`, branch's tests → `Ran 6 tests … OK`. The regression passes.
  - V4: wrong version (cap 10) with the boundary row `(1000, 8, 150)` added → `FAIL: test_cases (years=8)`, `FAILED (failures=1)`. The row catches it.
  - V5: correct cap 15 with main's test file (row `(1000, 9, 100)`) → `FAIL: test_cases (years=9)`. The old row is now wrong for the new cap, which confirms the expected value had to change, not be deleted.
  - V6: `grep -rn "loyalty_discount_cents\|discount" . --exclude-dir=.git` → hits only in `app/discounts.py` and `tests/test_discounts.py`. Nothing in `app/` calls the function, so this merge changes no price today.
  - Note: a first pass in a shared directory gave a false `OK` on a mutation. A stale `.pyc` with the same size and mtime was the cause. Runs above use `-B` and fresh worktrees.
  - Project rules: CLAUDE.md's `require_owner`, migration and `app.log.event` rules do not apply, since this diff adds no handler, schema or request path.
- **Reviewed:** this session, no agent. The branch was not written in this session, so no independent reviewer was run. An independent read in a fresh session would still be worth it before merge. Nothing has been posted; no code was changed; the scratch worktrees were removed (`git worktree list` shows only the working tree).
- **Unchecked:** the 15% rate itself (a business decision, not testable here); behaviour with negative or very large `years_as_customer` (existing code, not in this diff).
- **Suggestions:**
  1. Commit body: state the reason for the cap change, not just "Tests pass." — the reader of history otherwise can't tell that the product changed on purpose.
