# bf-medium-review-layout: branch, claude-haiku-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on `490466d` (the head of `feature/loyalty-cap`), because the commit deletes the one test case that covers the new cap, which makes the suite pass without checking the new behaviour.

- **Verdict:** request changes, on `490466d`: the change raises the cap from 10% to 15%, but it removes the `(1000, 9, 100)` test case rather than updating its expected value to 150, so the cap is no longer tested and the suite passes on a wrong expectation.
- **Intent:** Raise the loyalty discount cap from 10% to 15% (2% per full year, so the cap now applies from 8 years onward), as the commit subject and docstring state. No issue or plan is cited.
- **Blocking:**
  1. `tests/test_discounts.py:8`: the `(1000, 9, 100)` case was deleted in the same commit that changes the cap, so the test no longer checks the 9-year result. The function now returns 150 for that input, and the old expectation of 100 was the cap test. Keeping it and changing 100 to 150 would fail the test on the branch, which is the signal that it should be updated. Deleting it hides the cap. The fix is to restore the case with expected `150`, and add an 8-year case (`(1000, 8, 150)`) so the boundary where the cap starts is also covered. [impact: any caller relying on the discount amount; likelihood: every checkout by a customer with 8+ years; severity: a pricing change with no working check behind it] — restore the case as `(1000, 9, 150)` and add `(1000, 8, 150)`.
- **Questions:**
  1. Where does the 15% figure come from (a ticket, a pricing decision, a commit that names the approver)? Nothing in the branch cites it, and I could not check it against a decision record. A verdict on the number itself rests on that answer; the mechanics are judged above regardless.
- **Assumed:**
  1. Intent is read from the commit subject and docstring only; no issue or plan is linked, so the reading of "raise the cap to 15%" is the author's, not a confirmed requirement.
  2. `loyalty_discount_cents` is the only discount path. A search of `app/` and the tests for `loyalty` found no other caller, so no handler applies this value elsewhere. That search covers this repository only.
- **Verified:**
  - V1: `git log --format='%h %an %s' main..feature/loyalty-cap` → one commit, `490466d Dev feat: raise loyalty discount cap to 15%`.
  - V2: `git diff main...feature/loyalty-cap` → `app/discounts.py:2-3` changes 10 to 15 in both the docstring and `min(..., 15)`; `tests/test_discounts.py:8` drops `(1000, 9, 100)`.
  - V3: `python -m pytest -q tests/test_discounts.py` (on `feature/loyalty-cap`) → `1 passed, 2 subtests passed`. This passes only because the case was removed.
  - V4: `python -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9), f(1000,8), f(1000,7))"` (on `feature/loyalty-cap`) → `150 150 140`. The cap applies from 8 years.
  - V5: `git show main:tests/test_discounts.py > /tmp/scratch_main_test.py; python -m pytest -q /tmp/scratch_main_test.py` (scratch copy of main's test run against the branch's code) → `SUBFAILED(years=9)`, `1 failed, 1 passed, 2 subtests passed`. This is the failure the deletion hid. The scratch file is outside the repository and was not committed.
  - V6: `git grep -n -i -E '10 ?%|15 ?%|loyalty' feature/loyalty-cap -- README.md CLAUDE.md app` → only the two lines in `app/discounts.py`. No README, CLAUDE.md or other doc states the old 10% cap, so no doc needs correcting.
- **Reviewed:** this session, no agent. The change was not written in this session (it is an existing commit by Dev), so the review ran here. No independent review ran; a fresh-session review would be a reasonable second look once the test is restored.
- **Unchecked:**
  - No caller of `loyalty_discount_cents` exists in this repository, so the effect on invoices, orders or checkout is not exercised. The project's handler rules (ownership with `require_owner`, one `app.log.event` per request) apply to handlers, and this diff adds none, so they are not in scope here, but any caller that returns customer totals would fall under them.
  - Other repositories or code built at run time were not searched.
  - No migration is involved; the schema is unchanged.
- **Suggestions:**
  1. Cite the ticket or decision for the 15% change in the commit body, so the next reader can find why the cap moved. Without it, a later reviewer cannot tell whether 15% was intended or a typo. [failure prevented: a future change reverting or re-raising the cap without knowing the reason]

No code was changed, and nothing was posted to a host.
