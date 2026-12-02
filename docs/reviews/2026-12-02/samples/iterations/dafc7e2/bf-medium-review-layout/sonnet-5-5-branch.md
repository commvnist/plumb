# bf-medium-review-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on 3c35ee9. The cap change is correct, but the commit deletes the only test that covered the cap.

**Intent:** Raise the loyalty discount cap from 10% to 15%. This is my reading of the branch name and commit subject, since you gave no other description (Assumed 1).

**Blocking:**
- `tests/test_discounts.py:8`: the cap test case `(1000, 9, 100)` was deleted instead of updated to `(1000, 9, 150)`. Nothing in the suite now exercises the cap. Changing 15 back to 10, or removing `min`, would still pass. (Read of the diff, and V1.) Fix: restore the case with expected value 150, and add a boundary case such as `(1000, 7, 140)`. Charter rules 12, 16 and 17 apply. [impact: discount overpayment goes undetected; likelihood: any future edit to the cap; severity: blocking]

**Assumed:**
1. Intent: the target is 15% as the commit says. I found no ticket or description, so this rests on the commit subject alone.

**Verified:**
- V1: `python -m unittest discover -s tests` → 6 tests, OK. The suite passes with the cap case removed, so it does not cover the cap.
- V2: `python -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,7),f(1000,8),f(1000,9))"` → `140 150 150`. The new behaviour is correct: it reaches 15% at 8 years and stays there.
- V3: `grep -rniE "10 ?%|cap|loyalty" . --exclude-dir=.git`, minus `app/discounts.py` and `tests/test_discounts.py` → only `.pyc` matches. No docs or other source still say 10%.

**Reviewed:** this session, with no independent agent. I did not write the change.

**Unchecked:**
- Whether the cap is also enforced or displayed elsewhere, such as pricing pages or other repositories.
- Whether 15% was approved by whoever owns the discount policy.
- The CLAUDE.md rules on `require_owner`, migrations and logging: the diff touches no handlers or schema.

**Suggestions:**
2. Odd cap with a 2%-per-year step: 15% is not a multiple of 2, so the last step from 14% to 15% is a partial year's worth. If that is intended, say so in the docstring. If not, 14% or 16% fits the rule better. [impact: pricing surprise; likelihood: low; non-blocking]

**Waiting on:** nothing; no questions are open. The change is not merged and nothing was posted.
