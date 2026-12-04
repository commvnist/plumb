# bf-medium-review: r20, claude-sonnet-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.163, 11 turns, 7 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch should not merge as it stands: the one test that exercised the cap was deleted, not updated. The code change itself is correct.

- **Verdict:** request changes, on 874e655
- **Intent:** Raise the loyalty discount cap from 10% to 15%. The discount is still 2% per full year, so the cap now applies from 8 years instead of 5. This is my reading of the commit subject and the diff. No issue or description was cited.
- **Blocking:**
  1. Cap test deleted instead of updated: `tests/test_discounts.py:8`: The case `(1000, 9, 100)` was the only one that hit the cap, and the change removed it instead of changing it to `150`. A later edit can break the cap and every test still passes, for example a cap that is too high or none at all. That breaks the rule against weakening a check to make it pass. (V2: with the cap changed to 99 in a scratch worktree, `tests.test_discounts` still reports OK.) — Restore a capped case with the new expectation, `(1000, 9, 150)`. Add a boundary pair too: `(1000, 7, 140)` is just under the cap, and `(1000, 8, 150)` is where the cap first applies. [impact: discount over-granted on every order with 8 or more years of loyalty if the cap regresses; likelihood: any later edit to this line, and nothing would flag it]
- **Waiting on:**
  1. Is 15% the intended figure? Nothing in the repo (README, docs, the callers) states the policy, so I can't confirm it independently. If the intended figure differs, the verdict changes.
- **Assumed:**
  1. Intent from the commit subject: the only statement of intent is the commit subject `feat: raise loyalty discount cap to 15%`. If the intent differs, the correctness judgement changes.
- **Verified:**
  - V1: `python -m unittest discover -s tests -t .` → exit 0, 6 tests, OK. This passes only because the capped case was removed.
  - V2: scratch worktree at HEAD, `sed -i 's/, 15)/, 99)/' app/discounts.py && python -m unittest tests.test_discounts` → OK. This is the mutant the deleted test would have caught.
  - V3: `python -B -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,7),f(1000,8),f(1000,9))"` → `140 150 150`. The code is correct: the cap applies at 8 years and above.
  - V4: `grep -rniE "loyalty|discount|10 ?%|cap"` over the repo outside `tests/test_discounts` → only `app/discounts.py` matches. No other docs or callers state the old 10%, and the docstring is updated.
- **Reviewed:** I reviewed this myself. The change was not written in this session, so no separate reviewer agent ran.
- **Unchecked:**
  - No caller of `loyalty_discount_cents` exists in the handlers (V4). Whether anything outside this repo depends on the 10% figure is not covered.
  - I did not review the handlers, migrations or consumers, because the diff doesn't touch them. The CLAUDE.md rules on `require_owner`, migrations and `app.log.event` don't apply to this diff.
  - Stale `.pyc` files gave a misleading reading in one scratch run. I redid the check with `-B` (V3) and removed all `__pycache__` directories, so the tree is clean.
- **Suggestions:**
  1. Raising the cap changes what customers pay: this is a pricing change. Customers with 5 or more years go from a flat 10% to up to 15%. Mention it in the PR description so finance or support sees it.
