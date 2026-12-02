# bf-medium-review-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on 490466d. The cap change is correct, but the commit deletes the only test that exercised the cap, so nothing now guards it.

- **Intent:** Raise the loyalty discount cap from 10% to 15%. That is my reading of the commit subject. No issue or plan was cited.
- **Blocking:**
  1. Cap test removed: `tests/test_discounts.py:8` drops the `(1000, 9, 100)` case and adds nothing at the new cap. The cap value is the whole change, and no test now fails if it is wrong or removed. Charter rules 16 and 17 apply, and the commit weakens the check instead of updating it (rule 12). Fix: replace the case with `(1000, 9, 150)`. I would also add an odd-cap boundary case, `(1000, 8, 150)`, because the cap is now odd and 7 years gives 14%, so the cap is first reached at the 8th year (V2).
- **Questions:** None. Does 15% need sign-off, and is the same cap quoted anywhere outside this repo, such as a pricing page? I can't tell from the repo, so it's listed under Unchecked rather than asked as a blocker.
- **Assumed:**
  1. Intent comes from the commit message alone, since no issue or plan was cited.
- **Verified:**
  - V1: `python -m unittest discover -s tests` → 6 tests, OK. This passes only because the cap case was removed.
  - V2: `python -c "from app.discounts import loyalty_discount_cents as f; print([(y,f(1000,y)) for y in (7,8,9)])"` → `[(7, 140), (8, 150), (9, 150)]`. The code behaves as intended at and past the cap.
  - V3: `grep -rniE "10 ?%|loyalty|discount"`, excluding `.git` and the two changed files → no matches. No docs or other code mention the old cap, but that search can't see other repos or external pricing copy.
- **Reviewed:** This session reviewed it, with no independent agent. I did not write the change, so a separate fresh-session review isn't needed.
- **Unchecked:**
  - Whether the business approved 15%.
  - Whether other services or pricing copy hard-code 10%.
  - Callers of `loyalty_discount_cents`: the grep found none, but only in this repo.
- **Suggestions:** None.

Nothing was posted or changed. The `CLAUDE.md` rules on `require_owner`, migrations and `app.log.event` don't apply, because the diff touches no handler or schema.
