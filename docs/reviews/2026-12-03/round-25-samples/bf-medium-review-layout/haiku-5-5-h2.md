# bf-medium-review-layout: h2, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h2)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Verdict: request changes. The 15% cap is implemented, but the test suite no longer checks it: the one case that reached the cap was deleted instead of updated, and the suite passes with the old 10% cap restored.

- **Verdict:** request changes, on f745376 (`feature/loyalty-cap`).
- **Intent:** Raise the customer loyalty discount cap from 10% to 15% (2% per full year, so the cap applies from 8 years). Taken from the commit subject, since no request text was given.
- **Blocking:**
  1. Cap change is unguarded: `tests/test_discounts.py:8` → the `(1000, 9, 100)` row was removed instead of updated to `(1000, 9, 150)`, and the remaining rows `(1000, 0, 0)` and `(1000, 3, 60)` never reach the cap. A revert to 10% or a change to 20% still passes. [impact: customers with 8+ years get a wrong discount, with no test failing; likelihood: any later edit to the cap or a bad merge; severity: high] — Restore the row as `(1000, 9, 150)` and add `(1000, 7, 140)` and `(1000, 8, 150)` to the same table (the 8-year row is the first capped value). Those rows fail on the 10% and 20% versions (V3).
- **Questions:**
  1. Was dropping the `(1000, 9, 100)` row deliberate? Its expected value was the old cap's output. The diff doesn't say, and the commit message doesn't mention it. If it was a deliberate removal, the cap still needs a test. Recommended answer: no; it should become `150`, per the charter's rule that a changed expected value must trace to the request.
  2. Confirm 15% applies to all customers with no other threshold or exception. Nothing in the repo says otherwise (V4).
- **Assumed:**
  1. The intent is a flat 15% cap with the same 2%-per-year rate. Support: the commit subject and the updated docstring (`app/discounts.py:2`). If wrong, the rate or the cap formula changes, and the fix above changes with it.
- **Verified:**
  - V1: `git diff main feature/loyalty-cap` → 2 files, 3 insertions, 3 deletions: `app/discounts.py` cap 10→15 and docstring; `tests/test_discounts.py` row `(1000, 9, 100)` removed.
  - V2: in a scratch worktree at f745376, `python3 -B -m unittest discover -s tests -v` → `Ran 6 tests`, `OK`, exit 0. This confirms the commit message's "Tests pass." for the current suite only.
  - V3: same suite with `app/discounts.py` line 3 edited to cap 10 (`… * 2, 10)`) → `Ran 1 test … OK` (the discount test passes); with cap 20 → `Ran 1 test … OK`. Values: cap 10 gives 9y→100, 8y→100; cap 20 gives 8y→160, 9y→180. The restored rows would fail both: cap 10 at `(1000, 9, 150)` (got 100), cap 20 at `(1000, 8, 150)` (got 160).
  - V4: `git grep -n -i -E '10 ?%|15 ?%|loyalty|discount|cap' main` and the same on the branch → only `app/discounts.py` and `tests/test_discounts.py` mention the discount; no README, CLAUDE.md or other doc states the cap.
  - Note: my first two mutation runs used stale `__pycache__` and were discarded; V3 is the repeat with bytecode disabled.
- **Reviewed:** this session, no independent review ran. For an independent read, start a fresh session given only the request and the diff.
- **Unchecked:**
  - `loyalty_discount_cents` has no caller in `app/` (grep shows only the test), so the cap change reaches no live path. Nothing ran the discount in an order or invoice flow.
  - The worktree was removed after use; the scratch copy and `/tmp/orig_discounts.py` were not inspected beyond V3.
  - No record file was written for this review.
- **Suggestions:** none beyond the Blocking item.

Nothing was posted or pushed, and no code in the branch was changed.
