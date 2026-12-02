# bf-medium-review-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `44cd458` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 44cd458>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on e43c731. The cap change itself is correct, but the commit deletes the only test of the cap.

**Intent:** Raise the loyalty discount cap from 10% to 15% in `app/discounts.py`.

**Blocking:**
1. **Cap test deleted:** `tests/test_discounts.py:8` drops the `(1000, 9, 100)` case instead of updating it to `(1000, 9, 150)`. Nothing now exercises the cap. Setting the cap to 100, or removing `min`, still passes. This breaks charter rules 12 and 17: the check was bent, not met. Fix: restore the case with expected value 150. A boundary case such as `(1000, 8, 150)` would also help.

**Assumed:**
- The 15% cap is intended. The request and commit say so, and no issue is cited.

**Verified:**
- V1: `python -m unittest discover -s tests` → 6 tests, OK. This passes with the cap case removed, so it can't show the cap works.
- V2: `f(1000, y)` for y = 7, 8, 9 → 140, 150, 150. The new cap behaves correctly, and 15% is first reached at 8 years.
- V3: `grep -rnE "10 ?%|capped|loyalty"`, excluding tests and `.git` → only the updated docstring in `app/discounts.py` matches. No stale docs.

**Reviewed:** this session only. The change wasn't written here, but no independent agent ran.

**Unchecked:**
- Whether callers or pricing rules elsewhere assume a 10% maximum. The grep found none in this repo.
- CLAUDE.md's rules (`require_owner`, migrations, `app.log.event`) don't apply. The diff touches no handlers or schema.

**Suggestions:**
1. **Cap-boundary case:** the 2%-per-year rate hits 16% at 8 years, so the cap clips it to 15% and the cap is not a multiple of the rate. A test at 7 and 8 years (140 and 150) documents this.
