# bf-medium-review-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `9fe9357` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 9fe9357>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Verdict: request changes on 48aba92. The cap change itself is correct, but the commit deletes the only test of the cap and adds no replacement.

- **Intent:** Raise the loyalty discount cap from 10% to 15%. I read this from the branch name and commit subject, since you gave no other statement of intent. It is assumed, not confirmed.
- **Blocking:**
  1. tests/test_discounts.py:8: the `(1000, 9, 100)` case was removed and not replaced with `(1000, 9, 150)`. Nothing now checks the cap. If `min(..., 15)` were reverted to 10 or dropped, the suite would still pass (the change was read, not mutated; V1). Fix: restore the case with the new expected value, ideally with a boundary case too: 7 years gives 140, and 8 years gives 150 as the first capped year.
- **Questions:**
  2. Was the 15% cap approved by product or finance? Discount rates are business policy, and nothing in the repo records the decision.
  3. Is any customer-facing text, such as a pricing page or terms, stating a 10% cap? I couldn't see outside this repository.
- **Assumed:**
  - The 2% per year rate is meant to stay unchanged.
  - Integer cents with floor division is the existing rounding convention, and the change leaves it alone.
- **Verified:**
  - V1: `python -m unittest discover -s tests` → OK, 6 tests. The suite passes, but only because the cap case was deleted.
  - V2: a direct call to `loyalty_discount_cents(1000, n)` → n=7 gives 140, n=8 gives 150, n=9 gives 150. The new behaviour is right: the cap applies from year 8.
  - V3: `grep -rniE "10 ?%|cap"` excluding `app/discounts.py` → no other mentions, so no docs or config in the repo state the old cap.
- **Reviewed:** This session, with no independent agent. I did not write the change.
- **Unchecked:** The CLAUDE.md rules on `require_owner`, migrations and `app.log.event` don't apply, because the diff touches no handlers or schema. Callers of `loyalty_discount_cents` outside this diff were not checked.
- **Suggestions:**
  4. Name the cap as a constant, for example `LOYALTY_CAP_PERCENT`, so the policy value is separate from the logic and the test can refer to it. Optional.

Nothing was posted anywhere. I can post this as a comment on request, but only after a yes from you that names where it should go.
