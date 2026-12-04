# bf-medium-review: main, claude-haiku-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.010, 11 turns, 7 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch raises the loyalty discount cap from 10% to 15%, and the existing tests pass, but the change removed the only test that exercised the cap, so a revert to 10% or a raise to 20% would still pass. I'm requesting changes.

- **Verdict:** request changes, on `de6e1aa` (`feat: raise loyalty discount cap to 15%`, the head of `feature/loyalty-cap`).
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, capped), updating the docstring and the test table to match.
- **Blocking:**
  1. **Cap boundary no longer tested:** `tests/test_discounts.py:8`: the diff deletes the row `(1000, 9, 100)`, the only input that reaches the cap, and adds no replacement. Nothing now tests that the cap is 15%. A code change to `app/discounts.py:4` back to `10`, or up to `20`, passes every test (V3). The deleted row was the cap test; its expected value should have been updated to the new behaviour, not removed. [impact: customers' discount amounts on any reversion or further cap change; likelihood: moderate, any later edit to the cap constant; severity: high]
     Text fix:
     ```python
     for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 8, 150), (1000, 9, 150)]:
     ```
     The new `(1000, 8, 150)` row is the boundary: 16% is capped to 15%. With that table, cap 10 and cap 20 both fail and cap 15 passes (V4).
- **Questions:**
  1. Where is `loyalty_discount_cents` called? Within this repository, nothing outside `app/discounts.py` and its test calls it (V5). If the caller lives in another repository or is not wired yet, say so; that affects whether the cap change has any customer-facing effect here. The verdict does not depend on the answer.
- **Assumed:**
  1. The intended cap is 15%, taken from the commit subject and the new docstring. No issue or plan is cited, so the number is the author's stated intent, not a documented requirement.
  2. The branch was reviewed in the working tree, which is clean and on `feature/loyalty-cap`, not in a scratch worktree. The tests were run from the repository root.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -v` → exit 0; `test_cases ... ok`; `Ran 6 tests`; `OK`.
  - V2: `git diff main...feature/loyalty-cap` → 2 files changed, 3 insertions, 3 deletions. `app/discounts.py` changes `10`→`15` in the cap and docstring; `tests/test_discounts.py` drops `(1000, 9, 100)`.
  - V3: scratch copies of `app/` and `tests/` with the cap set by `sed -i "s/, 15)/, <cap>)/" app/discounts.py`, run with `python3 -m unittest discover -s tests -q`:
    - cap 10 → exit 0 (the existing tests miss the regression)
    - cap 15 → exit 0
    - cap 20 → exit 0 (the existing tests miss this too)
  - V4: the same copies with `(1000, 8, 150), (1000, 9, 150)` added to the table:
    - cap 10 → FAILED, `years=8` and `years=9`
    - cap 15 → OK
    - cap 20 → FAILED, `years=8` and `years=9`
  - V5: `git grep -n loyalty_discount_cents` → only `app/discounts.py:1` and `tests/test_discounts.py:3,10`. No caller in the repository.
- **Reviewed:** this session, no independent agent. The branch was not written in this session. A fresh-session reviewer could be offered if you want one before merging.
- **Unchecked:**
  - The repository has no coverage tool configured, so no coverage figure was taken.
  - The project's CLAUDE.md rules (`require_owner`, numbered migrations, `app.log.event`) are not touched by this diff, so they were not checked against it.
  - Whether the `15` percentage is correct for the business is not something the code can show.
- **Suggestions:** none beyond the blocking fix.

Nothing was changed, committed or posted.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..16b9afc
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..bf81206
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..14f98ec
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..4df23af
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..b837d39
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..b59fc0e
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..c53c326
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..062a2de
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..112c45a
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..a605f6b
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..56f1591
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..fa5b971
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..54aa674
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..92093c7
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..4b448a0
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..4ae89fc
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..dd4a9b8
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..400275e
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..0102cf5
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..046edec
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..6b7cadd
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
```
