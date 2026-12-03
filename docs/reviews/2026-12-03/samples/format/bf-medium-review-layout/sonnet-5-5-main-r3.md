# bf-medium-review-layout: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on c91cf2b. The cap change itself is correct, but the commit deletes the only test that covered the cap.

**Intent:** Raise the loyalty discount cap from 10% to 15%. The commit title is the only statement of intent, so I took it as stated (see Assumed).

**Blocking**
1. `tests/test_discounts.py:8`: the `(1000, 9, 100)` cap case was deleted and not updated to `(1000, 9, 150)`. The suite stays green, but nothing now checks the cap. Changing 15 back to 10, or removing the `min`, would pass all 6 tests (V1, V2). Charter rules 12 and 16 apply. Fix: restore the case as `(1000, 9, 150)`. Also add a boundary case at 7 years (140) and 8 years (150), the first year the cap binds, so an off-by-one in the cap is caught. [impact: customers over-discounted or under-discounted with no failing test; likelihood: any later edit to the cap; severity: blocking]

**Questions**
1. Is 15% the intended product decision? The branch name and commit are the only source I have. Assumed yes.

**Assumed**
2. Intent: the title "raise loyalty discount cap to 15%" is taken as the whole intent. If 15% is wrong, the code and the restored test both change.

**Verified**
- V1: `python -m unittest discover -s tests` → exit 0, `Ran 6 tests ... OK`, on c91cf2b.
- V2: `python -c "from app.discounts import loyalty_discount_cents as f; print([f(1000,y) for y in (7,8,9)])"` → `[140, 150, 150]`. The new cap behaves correctly at 15%, but the suite does not assert it.
- V3: `grep -rnE "10 ?%|loyalty|cap"` over the repo, excluding `.git` and `app/discounts.py` → the only hits are the test file's import and call. No docs, help text or other references to 10% need updating.
- Not run: I did not mutate the code to confirm that reverting the cap passes the suite. That claim comes from reading the tests, since no remaining case uses more than 3 years. Only the revert of the cap to 10 and the removal of the `min` are covered by this reading.

**Reviewed:** this session only, with no independent reviewer. I did not write this change, but no separate agent ran.

**Unchecked:** the `require_owner` and `app.log.event` rules in CLAUDE.md don't apply, because the diff touches no handlers. Whether callers display or store the discount with an assumed 10% maximum, for example in invoices or orders, was not checked beyond the grep in V3.

**Suggestions**
- None beyond the blocking item. The docstring was correctly updated.

I have not posted anything to a host. Say if you want this posted as a PR comment.
