# bf-medium-review-layout: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on d56923a. The cap change itself is correct, but the commit deleted the only test that exercised the cap.

**Intent:** Raise the loyalty discount cap from 10% to 15%. This is my reading of the commit subject; there is no issue or plan to check it against.

**Blocking:**
1. `tests/test_discounts.py:8` (cap test removed): the `(1000, 9, 100)` case was the only one that reached the cap. It was deleted instead of updated to `(1000, 9, 150)`. The remaining cases are 0 and 3 years, so a wrong cap, such as 100% or none, would still pass (V1, V2). This breaks charter rule 12, which says not to bend a check. The commit body "Tests pass" is true only because the check was removed. Smallest fix: restore the case as `(1000, 9, 150)`. Add `(1000, 8, 150)` too, since 8 years is where 16% is first clamped to 15%.

**Questions:**
1. Is 15% a confirmed business decision? With 2% per year, the cap is first reached at 8 years, and 15 is not a multiple of 2 (V2). The cap now binds one step earlier than a multiple-of-2 value would. I recommend confirming it is intended; the code is fine either way.

**Assumed:**
2. Intent: taken from the commit subject, since there is no other source.

**Verified:**
- V1: `git diff main...feature/loyalty-cap` → the `(1000, 9, 100)` case is removed and not replaced, and the test file has no other case at or above 8 years.
- V2: `python -c "from app.discounts import loyalty_discount_cents as f; print([(y,f(1000,y)) for y in (7,8,9)])"` → `[(7, 140), (8, 150), (9, 150)]`. The new cap works as intended, but no test covers it.
- V3: `python -m unittest discover -s tests` → 6 tests, OK. This passes only because the cap case was removed.
- V4: `grep -rniE "10%|loyalty|cap"` over the repo, excluding `app/discounts.py`, `tests/` and `.git` → only binary `.pyc` hits, so no docs or other code still mention the old 10% cap.

**Reviewed:** This session only. No independent reviewer ran. I did not write this change, but a fresh-session review is available if you want one.

**Unchecked:**
- Callers of `loyalty_discount_cents` were not traced for any assumption of a 10% maximum.
- CLAUDE.md rules on `require_owner`, migrations and `app.log.event` do not apply, because only the pure function and its test changed.

**Suggestions:** none.
