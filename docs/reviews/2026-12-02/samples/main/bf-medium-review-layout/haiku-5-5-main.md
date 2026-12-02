# bf-medium-review-layout: main, claude-haiku-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on `d78155b` (feature/loyalty-cap, the only commit not already on main), because the change deletes the test case that covered the cap instead of updating it.

**Intent:** Raise the loyalty discount cap from 10% to 15% (2% per full year, so the cap now binds at 8 years instead of 5).

**Blocking:**
- `tests/test_discounts.py:8` → the `(1000, 9, 100)` case was removed rather than changed to `(1000, 9, 150)`. The cap is now untested. Mutant `app/discounts.py:3` with `15` changed to `99` still passes the suite. Why: a regression that drops or raises the cap would ship unnoticed. Fix: restore the boundary cases with the new value, `[(1000, 0, 0), (1000, 3, 60), (1000, 8, 150), (1000, 9, 150)]`.

**Questions:** none.

**Verified:**
- `python3 -m unittest discover -s tests -t . -v` on the branch → 6 tests OK, including `test_cases`.
- Scratch copy of the branch with the cap mutated to 99 → `python3 -m unittest tests.test_discounts` → OK (the mutant survives).
- Scratch copy with the proposed test restored (cap still 15) → OK.
- Same scratch copy with the cap mutated to 99 → FAIL at `years=8` and `years=9`, so the restored test catches the break.
- `grep -rn -i "discount|percent|10%|15%"` over README.md, CLAUDE.md, app, tests → no other copies of the 10% value; the only references are the docstring and code changed in the diff.

**Reviewed:** No independent review ran. This review was done here, not by the plumb-reviewer agent, because the branch was not written in this session. A fresh-session review is available if you want one.

**Unchecked:**
- Whether 15% is the approved business value. The commit message states it, but I have no source to confirm it.
- Any caller that depends on the cap value outside this repo.
- Behaviour at non-integer or negative `years_as_customer`. The code does not handle these; the diff doesn't touch that.

**Suggestions:**
- The change touches a discount, so its record belongs in the commit or changelog. The commit subject is fine; the body could state the cap now binds at 8 years.
- My test runs left `__pycache__` directories in the working tree. I removed them, and the tree is clean on `feature/loyalty-cap` again. Nothing was committed or pushed, and no branch was changed.
