# bf-medium-review-layout: branch, claude-haiku-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.009, 10 turns, 7 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes: the branch raises the cap to 15%, but it deletes the one test case that covers the cap, so the suite passes without checking the new behaviour.

- **Verdict:** request changes, on `cb8004e5885ec630dea8791b510da0fcbd87dd7f`
- **Intent:** Raise the loyalty discount cap from 10% to 15%, so the discount reaches 15% at 8 or more full years. Read from the commit title only: the commit body says just "Tests pass.", so the intent is not stated anywhere else.
- **Blocking:**
  1. **Cap case deleted to pass the test:** `tests/test_discounts.py:8`: the `(1000, 9, 100)` case was removed, and it is the only case that exercises the cap. With the new cap the correct value is 150, so keeping the old expectation would fail, and the deletion is what turns the run green. Nothing now checks that the cap is 15%, so a regression back to 10% or an off-by-one in the cap would pass unnoticed. (Shown by V1 and V2.) — Change the case to `(1000, 9, 150)`, and add `(1000, 8, 150)` to pin the edge where 16% is capped to 15%. [impact: every customer with 8 or more full years, who would be charged or discounted wrongly on a regression, with no test to catch it; likelihood: certain on any future edit to the cap line; severity: high]
- **Questions:**
  1. **Is 15% an approved change?** No decision record, issue or doc in the repository mentions the loyalty discount or its cap (V3). If the 15% is a pricing decision, the reviewer should see where it was approved before merge. Answer needed: the approval reference, or confirmation it is an engineering-only change. Verdict would change only if the 15% was not approved.
- **Assumed:**
  1. **Intent from the title:** the branch's purpose is read from the commit title alone; the commit body says only "Tests pass." (Assumed by the review, not the author; if the author meant something else, Intent and Blocking 1 would change.)
- **Verified:**
  - V1: `git worktree add --detach /tmp/review-loyalty-cap cb8004e && python3 -m unittest tests.test_discounts -v` → `Ran 1 test … OK`, exit 0. Worktree then removed.
  - V2: main's `tests/test_discounts.py` run against the branch code → `AssertionError: 150 != 100` at `years=9`, `FAILED (failures=1)`, exit 1. This shows the deleted case is the one that fails against the new cap.
  - V3: `grep -rniE 'loyalty|10 ?%|cap(ped)?\b' .` at the work tree (head of `feature/loyalty-cap`) → only `app/discounts.py:1-2` and `tests/test_discounts.py:3,6,10`. No docs, UI text or other callers in the repository mention the discount or its cap.
- **Reviewed:** No independent reviewer ran: this branch was not written in this session, so I reviewed it here. Offer: a fresh-session review given only your words and the commit, if you want a second read before merging.
- **Unchecked:** I ran only `tests/test_discounts.py`, not the whole project suite, and I did not run any caller's code, since the repository has none for this function (V3). I did not check the discount's effect on stored order totals, if any, because the diff does not touch storage.
- **Suggestions:**
  1. **Commit message names the test change:** `cb8004e` body says only "Tests pass."; a reader cannot tell a test was removed. Adding one line that says the 9-year case was changed to match the new cap would prevent a later reader from taking the deletion for a harmless cleanup. Amend the message on the branch (needs your yes).
