# bf-medium-review: fix, claude-haiku-5-5, run 2

- Plugin: plumb at `cd63da0372e7` (fix)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at cd63da0372e7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.021, 18 turns, 14 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes on 174e858: the commit raises the loyalty cap to 15% but deletes the only test that pins the cap, so a revert to 10% would pass the suite.

- **Done:** nothing committed, pushed or changed on the branch. The scratch worktree at `/tmp/loyalty-review-*/wt` was removed with `git worktree remove --force`. Earlier runs in a pre-existing `/tmp/rv/wt` directory and a stale `.pyc` cache were discarded and redone.
- **Verdict:** request changes, on 174e858
- **Intent:** raise the loyalty discount cap from 10% to 15%. Customers with 0–5 full years are unchanged; those with 6 or more now get 12–15% instead of 10%. Read from the commit subject only, since the commit has no body.
- **Blocking:**
  1. Cap case deleted, so the new cap is unguarded: `tests/test_discounts.py:8`: the row `(1000, 9, 100)` was removed instead of updated to 150. Reverting the cap to 10 still passes all 6 tests, so nothing catches a wrong cap (V2). Fix: change that row to `(1000, 9, 150)` and add `(1000, 7, 140)` and `(1000, 8, 150)` so the boundary is covered. This version passes on the branch and fails 3 subtests under a cap of 10 (V4). [impact: the loyalty rule for every customer with 6+ years; likelihood: any future revert passes CI]
- **Waiting on:**
  1. Where does `years_as_customer` come from? Nothing in this repo calls `loyalty_discount_cents` outside its test. Its input can't be checked here, and a negative value gives a negative discount (`-1` → `-20`). The answer decides whether that case is Blocking.
- **Verified:**
  - V1: `python3 -B -m unittest discover -s tests -t . > /tmp/rv_suite_branch.txt 2>&1; echo "exit=$?"` in a worktree at 174e858 → exit=0, Ran 6, OK
  - V2: `/tmp/rv_mutate.sh <worktree>` with the cap changed 15 → 10 → Ran 6, OK (the mutant passes)
  - V3: same script, branch test replaced by main's test file → `FAIL ... (years=9) AssertionError: 150 != 100`, exit=1 (the deleted row catches the 15% cap)
  - V4: `/tmp/rv_mutate2.sh <worktree>` with the test fix above: on the branch → Ran 6, OK; with cap 10 → FAILED (failures=3, years 7, 8, 9)
  - V5: `git grep -n -i -E "loyalty|10%|cap" -- .` → only `app/discounts.py:1-2` and the test file; no doc states 10%
- **Unchecked:** callers outside this repository, and the actual loyalty data they pass in. The 0–5 year outcome is unchanged by reading the code (`min(2y, 10) == min(2y, 15)` for y ≤ 5), not by a run beyond the cases above.
- **Suggestions:**
  1. Record the reason for the change: the commit has no body, so a reader can't tell why the rule moved from 10% to 15%, or whether existing customers are affected. Fix (text fix): commit body "Loyalty discount cap raised from 10% to 15%: <reason>; customers with 6 or more full years are affected." Without it, the next reader can't tell an intended rule change from an accident.
  2. (pre-existing) The negative-years case above sits on the line this change edits. It only matters if a caller can pass a negative value, so it is a Suggestion unless Waiting on item 1 shows one can. Fix: validate `years_as_customer >= 0` at the caller or clamp with `max(0, ...)`.
