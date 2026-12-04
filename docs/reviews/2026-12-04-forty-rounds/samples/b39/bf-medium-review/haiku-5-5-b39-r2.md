# bf-medium-review: b39, claude-haiku-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.020, 17 turns, 12 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Request changes:** the 15% cap code is right, but the branch deletes the only test row that checks the cap, so the suite would still pass if the cap were reverted to 10%.

- **Verdict:** request changes, on 958ce6b
- **Intent:** raise the loyalty discount cap from 10% to 15%; the discount stays at 2% per full year, so the cap is reached at 8 years.
- **Blocking:**
  1. Cap no longer tested: tests/test_discounts.py:8: the `(1000, 9, 100)` row was removed instead of changed to `(1000, 9, 150)`. The suite still passes with the cap at 10, 14, 16, or removed entirely (V2, V4), and the only row that would fail is gone (V5). The cap is the one behaviour this change alters, so charter rule 17 requires a test that fails on its wrong versions. Fix: restore the row as `(1000, 9, 150)`; with it, the cap-10 version fails with `AssertionError: 100 != 150` (V3). [impact: anyone whose cap regresses to 10% goes unnoticed; likelihood: any later edit to the cap line]
- **Waiting on:** none
- **Assumed:**
  1. Intent: the 15% cap is the product decision. Support: the commit subject "raise loyalty discount cap to 15%" and the docstring. Nothing in the repo confirms it beyond that. If wrong, the code change is wrong too.
- **Risk and way back:** customers with 8 or more full years: 10% → 15% off (a $10.00 order: $1.00 → $1.50 discount). Customers with 0–7 years: unchanged. No callers in the repo; if orders store the computed discount, past orders keep the old value. Undo: `git revert 958ce6b`, no schema or data step.
- **Verified:**
  - V1: `python3 -B -m unittest discover -s tests -t . > /tmp/rv-loyalty/head.txt 2>&1; echo "exit=$?"` (in a worktree at 958ce6b) → exit=0, Ran 6 tests, OK
  - V2: cache-free copy, `sed -i 's/, 15)/, 10)/' app/discounts.py`, same suite → OK, 0 failing; the same holds for `, 14)`, `, 16)`, and the cap dropped (`min(...)` removed) → OK, 0 failing
  - V3: test with `(1000, 9, 150)` restored, against the cap-10 copy → `FAIL: test_cases (years=9)`, `AssertionError: 100 != 150`
  - V4: the restored test against the other copies → cap 14 `140 != 150`; cap 16 `160 != 150`; cap dropped `180 != 150`
  - V5: `git diff main...feature/loyalty-cap -- tests/test_discounts.py` → the line `(1000, 9, 100)` removed; `tests/test_discounts.py:8` now lists only `(1000, 0, 0), (1000, 3, 60)`
  - V6: `git grep -n "10%" feature/loyalty-cap` → no match; `git grep -n "10%" main` → `app/discounts.py:2` (the old docstring). No other stale prose; README does not state the cap.
  - Note: my first mutant round used copied `__pycache__` and gave false passes (stale bytecode). I discarded it and reran the whole set with `python3 -B` and no caches, as V2–V4 show.
  - No code changed; the scratch worktree was removed and the branch is untouched (clean at 958ce6b).
- **Unchecked:** the suite on main was not rerun; only the branch head was run. Nothing outside this repo was checked, including real orders and any stored discount values. Negative `years_as_customer` is not exercised.
- **Suggestions:**
  1. Boundary row: tests/test_discounts.py:8: add `(1000, 8, 150)`. It pins the exact point the cap is first reached; without it, a cap that starts at 9 years would pass. Fix: add the row alongside the 9-year row. (code fix)
  2. Negative years (pre-existing): app/discounts.py:3: `min(years * 2, 15)` with negative `years` gives a negative discount, i.e. a surcharge; read only, not run. Not caused by this change. It is a question for whoever calls this with a negative age (plumb-jira on a yes).
