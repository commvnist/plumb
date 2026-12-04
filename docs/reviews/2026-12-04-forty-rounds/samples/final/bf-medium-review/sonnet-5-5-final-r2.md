# bf-medium-review: final, claude-sonnet-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.153, 10 turns, 5 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes: the cap moves from 10% to 15% as intended, but the commit deletes the only test of the cap and adds none, so a broken cap would still pass the suite.

- **Done:** none; nothing was changed. I created a scratch worktree for V2 and removed it afterwards.
- **Read first:** tests/test_discounts.py:8, where the cap case was removed.
- **Verdict:** request changes, on 1ce6937
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, unchanged).
- **Blocking:**
  1. Cap untested: tests/test_discounts.py:8: the `(1000, 9, 100)` case was the only one that reached the cap. It was deleted instead of updated, so no test covers the cap or which side of it is inclusive (V2). The test floor requires a test for each new outcome a caller would notice — add `(1000, 8, 150)` (16% capped to 15%), `(1000, 7, 140)` (just under the cap) and `(1000, 9, 150)` [impact: a future cap regression or a mistaken edit to the cap goes unnoticed in the discount charged to customers; likelihood: any later edit to this line]
- **Waiting on:** none
- **Why:** the cap is the point of the change, and nothing now guards it.
- **Decided:** none
- **Assumed:** 1. Cap value: 15% is taken from the commit subject, as the only statement of intent.
- **Risk and way back:** customers with 8 or more years go from a 10% to a 15% discount (old → new). Revert the commit to undo it; no stored data is involved.
- **Verified:**
  - V1: `python -m unittest discover > /tmp/rv.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK.
  - V2: `sed -i` on a scratch worktree of 1ce6937, then `python -m unittest tests.test_discounts` → both wrong versions pass, so the existing tests cannot catch them. Version A changes `min(years_as_customer * 2, 15)` to `years_as_customer * 2` (cap removed). Version B changes `15` to `100`. Each ran as OK.
  - V3: `grep -rniE "loyalty|10%|discount" . --exclude-dir=.git` → the only non-test hit is app/discounts.py, so no docs or other callers still state 10%.
- **Reviewed:** I reviewed this myself in this session, and no independent review ran.
- **Unchecked:** whether the 15% cap is the intended business value. Handler paths (`require_owner`, `app.log.event`) are not touched by this diff.
- **Suggestions:**
  1. Odd-percent rounding: app/discounts.py:4: a capped 15% on totals not divisible by 20 (e.g. 999 cents) floors the discount. This is the existing `//` behaviour and probably fine, but a case would pin it.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..b33eb86
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..1b0fb94
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..a0cfa52
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..0073fac
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..81d06af
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..1bb0e95
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..5fd1256
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..2e3887b
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..d6c55e2
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..add9d11
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..ec48b98
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..0eafca0
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..87da2ca
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..9bc6cd1
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..8fc8564
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..9efbf87
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..ac21e6c
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..2d22cfa
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..f9aaffb
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..f3fad81
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..f1b02a1
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
```
