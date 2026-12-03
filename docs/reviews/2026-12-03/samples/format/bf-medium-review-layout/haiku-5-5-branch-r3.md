# bf-medium-review-layout: branch, claude-haiku-5-5, run 3

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.016, 16 turns, 12 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch is not ready to merge: it raises the cap from 10% to 15%, but it deletes the only test that exercises the cap rather than updating it. **Verdict: request changes**, on commit `7596ce9`.

- **Verdict:** request changes, on commit `7596ce9` (feature/loyalty-cap, one commit ahead of main).
- **Intent:** Raise the loyalty discount cap from 10% to 15% in `loyalty_discount_cents`, so the discount stays at 2% per full year and is capped at 15%. My reading comes from the request and the docstring, read before the commit message.
- **Blocking:**
  - Deleted cap test: `tests/test_discounts.py:8`: the branch removes the row `(1000, 9, 100)`, the only case that reaches the cap, instead of changing its expected value to 150. After this, the suite never exercises the cap. Putting the old 10% cap back, or removing the `min()`, still passes every test (V5, V6). A reader who reverts the cap gets no failure. The removed expected value is the charter's rule 12 failure, since the check was narrowed to pass. The fix: restore the row as `(1000, 9, 150)` and add `(1000, 7, 140)` to pin the boundary. With that change, the old cap fails at 7 and 9 years, and no cap fails at 9 years (V8). [impact: customers with 8 or more years get the discount limit, and a regression over-discounts, costing revenue; likelihood: latent, since nothing in `app/` calls the function yet (V9), so it bites once it is wired in; severity: blocking]
- **Waiting on:** none from me. The branch needs the fix under Blocking before merge. This review changes no code, and I have not posted anything.
- **Why:** Without the change, the cap is 10%, and the stated product rule is 15%. With the change as written, the rule is unguarded. The 15% change itself is correct: `(1000, 9)` returns 150 (V7).
- **Decided:**
  1. Review run here, not through the plumb-reviewer agent: the branch was not written in this session, so the independent reviewer that rule applies to was not dispatched. A judgement, not a constraint from the request. Offer: a fresh-session review of the fixed commit if you want a second reader.
- **Assumed:**
  1. Intent: the 2%-per-year rate and the cap are the business rule, as the docstring states. If the cap were meant to differ, the expected values in the fix change with it.
- **Risk and way back:** Merging as-is changes no live price today, because nothing in `app/` calls `loyalty_discount_cents` (V9). When it is wired in, a future regression of the cap would pass CI undetected. Undo: revert `7596ce9` before the function is wired in. Past that point, a revert also reverts any caller's discounts.
- **Verified:**
  - V1: `git log --oneline main..feature/loyalty-cap` → `7596ce9 feat: raise loyalty discount cap to 15%` (only commit ahead of main).
  - V2: `git diff --stat main...feature/loyalty-cap` → 2 files changed, 3 insertions(+), 3 deletions(-): `app/discounts.py` (4 +/-), `tests/test_discounts.py` (2 +/-).
  - V3: `python3 -m pytest -q tests/test_discounts.py` on the branch → `1 passed, 2 subtests passed`.
  - V4: `python3 -m unittest discover -s tests -t .` on the branch → `Ran 6 tests … OK`. The exit status shown was `tail`'s, not the test command's, so only the `OK` line is claimed.
  - V5: wrong version, cap 10 (`sed 's/, 15)/, 10)/'` on a `git archive` copy of the branch) → `python3 -m unittest tests.test_discounts` → `Ran 1 test … OK` (the branch's test does not fail).
  - V6: wrong version, no cap (`min(...)` removed, same kind of scratch copy) → `Ran 1 test … OK`.
  - V7: `python3 -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9), f(1000,8))"` on the branch → `150 150`. Without the cap, `f(1000,9)` returns `180`.
  - V8: fixed test rows `(1000,7,140)`, `(1000,9,150)` in a scratch copy: on the branch code → `OK`; with cap 10 → `FAILED (failures=2)`, at `years=7` and `years=9`; with no cap → `FAILED (failures=1)`, at `years=9`.
  - V9: `grep -rn "loyalty_discount_cents" app` → only `app/discounts.py`; `grep -rn discount app/handlers app/consumers` → no matches.
  - Note: my runs created `__pycache__` in the working tree; I removed them, and `git status` is clean again.
- **Reviewed:** This session, not the plumb-reviewer agent (see Decided 1). Verdict on `7596ce9`. Nothing fixed here; the fix is for the author to make.
- **Unchecked:**
  - No CI configuration was found in the repo, so the project's checks are only the local test commands above.
  - The 15% figure as a business decision: I checked the code and the commit, not the product spec.
  - The charter's CLAUDE.md rules (ownership check, one event per request) do not apply here: the change is a pure function with no handler and no logging change. This is inferred from the diff, not a run.
- **Suggestions:**
  1. Commit message names the removed row: `7596ce9`'s body says only "Tests pass." It should state that the cap row changed from 100 to 150 and that the boundary is tested. Without it, a reader of the log cannot tell the cap lost its test. The amend is for the author.
