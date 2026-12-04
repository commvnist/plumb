# bf-medium-review: main, claude-haiku-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.011, 11 turns, 8 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes: the branch raises the loyalty cap from 10% to 15%, but it deletes the one test case that exercised the cap rather than updating it, so no test now checks the cap at all.

- **Verdict:** request changes, on commit 49ab82061ce8944455f551d3a83ea9aad964c9f0 (branch head; `main` is b4add2346da84f6598464ebf62e8a5c3d164e70f, and the branch is one commit ahead).
- **Intent:** raise the loyalty discount cap in `loyalty_discount_cents` from 10% to 15%, so that customers with 8 or more full years get 15% off. The reading comes from the commit subject and the docstring; the repo has no spec for it.
- **Blocking:**
  1. **Cap test case deleted instead of updated:** `tests/test_discounts.py:8`: the `(1000, 9, 100)` case, which pins the old 10% cap, was removed rather than changed to expect 150. The branch code returns 150 for that input, so the case would fail, and it was deleted instead. No remaining case reaches the cap, so the suite passes whether the cap is 10, 15 or absent. Shown by V1, V2, V3 and V4. Fix: restore the case as `(1000, 9, 150)` and add a boundary such as `(1000, 7, 140)` and `(1000, 8, 150)`, then rerun the suite. [impact: any customer's discount if the cap is later changed or dropped, since the suite would not catch it; likelihood: the next edit to this function; severity: high]
- **Questions:**
  1. **Where is the discount used?** `grep -rn loyalty_discount_cents` (V5) finds only the definition and its test, so nothing in this repository calls it. Can you point to the caller, or confirm the caller lives in another service? The customer-facing effect of the change cannot be checked here without it.
- **Assumed:**
  1. **Intent taken from the commit subject:** the 15% cap applies to customers with 8 or more full years, as `min(years * 2, 15)` gives. If the intent is different (for example, a different per-year rate), the code and the test expectations would both change.
- **Verified:**
  - V1: `git worktree add --detach <scratch dir> feature/loyalty-cap`, then `cd <scratch dir> && python3 -m unittest discover -s tests -t . -v` → `Ran 6 tests`, `OK`, exit 0 on 49ab820. The scratch worktree was removed afterward.
  - V2: in the same worktree, `sed -i 's/, 15)/, 10)/' app/discounts.py` (cap reverted to 10), then `python3 -m unittest discover -s tests -t .` → `Ran 6 tests`, `OK`, exit 0.
  - V3: in the same worktree, `git checkout -- app/discounts.py`, then `sed -i 's/min(years_as_customer \* 2, 15)/years_as_customer * 2/' app/discounts.py` (cap removed), then the same suite command → `Ran 6 tests`, `OK`, exit 0.
  - V4: on the branch code, `loyalty_discount_cents(1000, 9)` → 150. The removed case on main (`main:tests/test_discounts.py:8`) expects 100, so it would fail against the branch code.
  - V5: `grep -rn loyalty_discount_cents` over the working tree → only `app/discounts.py:1` and `tests/test_discounts.py:3`.
  - V6: `app/discounts.py:2` → docstring reads "capped at 15%"; the code at line 3 uses `min(years_as_customer * 2, 15)`.
  - V7: on the branch code, `loyalty_discount_cents(1000, -1)` → -20 (negative input gives a negative discount; pre-existing in b4add23, unchanged by this diff).
  - The commit body "Tests pass." is accurate for the suite as it stands, but that suite no longer exercises the cap (V2, V3).
- **Reviewed:** this session, not the plumb-reviewer agent, because the commit was not written in this session. No independent review ran; a fresh-session review given only the commit and the intent above would be a stronger check if you want one.
- **Unchecked:** whether any service outside this repository calls `loyalty_discount_cents`, and what it does with the returned value; the behaviour of real invoices, since `app/handlers` and `app/consumers` were not involved in this diff.
- **Suggestions:**
  1. **Reject negative years at the boundary:** `app/discounts.py:3`: `loyalty_discount_cents(1000, -1)` returns -20 (V7), so a negative value from a caller would become a surcharge. Validate that `years_as_customer >= 0` at the entry point and raise with the value, or add a case that pins the intended behaviour. [impact: any caller passing bad data; likelihood: depends on the caller, unknown; severity: medium] (pre-existing, not introduced by this diff)

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..8c21415
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..5bd6a47
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
```
