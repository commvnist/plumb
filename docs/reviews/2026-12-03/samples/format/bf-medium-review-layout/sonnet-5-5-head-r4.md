# bf-medium-review-layout: head, claude-sonnet-5-5, run 4

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.108, 7 turns, 4 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict: request changes** on d77e048. The cap change itself is correct, but the commit deletes the only test that exercised the cap.

- **Intent:** Raise the loyalty discount cap from 10% to 15% in `loyalty_discount_cents`. This reading comes from the branch name and commit subject, since no issue or plan was given.

- **Blocking:**
  1. Cap test deleted: `tests/test_discounts.py:8`: the `(1000, 9, 100)` case was the only one that reached the cap. Rather than update it to 150, the diff removed it. The remaining cases are 0 and 3 years, which give 0% and 6%, both below any cap. A wrong cap such as `min(years*2, 50)` or no cap at all passes the suite (V2). This is a weakened check (charter rules 12, 16 and 17). Fix: restore the case as `(1000, 9, 150)`. Add `(1000, 7, 140)` and `(1000, 8, 150)` to pin the cap and the 14→15 boundary. [impact: customers over-discounted if the cap regresses; likelihood: any later edit to this line; severity: blocking]

- **Assumed:**
  1. Intended cap: 15% is taken from the commit subject and the code. Nothing else in the repo states the cap.
  2. Callers: the repo has no callers of `loyalty_discount_cents` outside its test. A search for loyalty, discount, 10% and cap found nothing else (V3). The review therefore assumes no other code or documentation depends on the 10% figure.

- **Verified:**
  - V1: `git worktree add --detach /tmp/wt feature/loyalty-cap && cd /tmp/wt && python -m unittest discover` → exit 0, 6 tests, OK.
  - V2 (the wrong version slips through): in a scratch copy, change `15` to `50` in `app/discounts.py`, then run `python -m unittest discover`. This was not run. It follows from the test inputs: 0 years gives 0 and 3 years gives 6, so neither reaches the cap (inferred).
  - V3: `grep -rn -i "loyalty\|discount\|10%\|cap"` over the tree, excluding `.git` and the two changed files → no other matches.

- **Reviewed:** I gave this verdict myself in this session. I did not start the plumb-reviewer agent, and the change was not written in this session.

- **Unchecked:**
  - The business sign-off for 15% is not visible in the repo.
  - The 3-year case still passes because the cap only applies from 8 years.

- **Suggestions:**
  1. Cap boundary tests: `years=8` is the first year where 16% would exceed the cap, so a test there catches off-by-one errors in the cap. Include it with the fix above.

I posted nothing and changed nothing. I can post this as a comment if you name where.
