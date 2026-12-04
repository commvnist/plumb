# bf-medium-review: final, claude-sonnet-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.159, 10 turns, 5 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes: the 15% cap is correct, but the commit deleted the only test that covered the cap, so the suite now passes whether the cap is 10, 15 or anything else.

- **Done:** review only, with no changes made
- **Read first:** tests/test_discounts.py:8, where the cap-case row was removed
- **Verdict:** request changes, on 85f12bc
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, so the cap now binds from year 8).
- **Blocking:**
  1. Cap case deleted instead of updated: tests/test_discounts.py:8: the old `(1000, 9, 100)` row was removed, and the remaining rows (0 and 3 years) are below the cap, so nothing tests the cap. A version that leaves the cap at 10 passes the suite (V2), which means the changed behaviour has no test that fails when it is wrong. Charter rules 12, 16 and 17 require one. Fix: replace the row with `(1000, 9, 150)`, and add `(1000, 7, 140)` to pin that 14% is not capped. Run both against a cap of 10 and a cap of 20 to see them fail. [impact: the cap value can regress or be changed with no failing test; likelihood: any later edit to the constant]
- **Waiting on:** none
- **Why:** without a test on the cap, the change from 10% to 15% is unguarded.
- **Decided:** none
- **Assumed:**
  1. Cap meaning: 15 is a percent cap on the discount, and the 2%-per-year rate is unchanged. The commit subject says this, and nothing else in the repo (no docs or callers) states the cap.
- **Risk and way back:** the discount for 8 or more years of tenure goes from 10% to 15%, which customers with that tenure will meet once the function has a caller. A revert undoes it, and no data is written.
- **Verified:**
  - V1: `python -m unittest discover -s tests > /tmp/out.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK. This was run in the working tree, which is clean and at the branch head.
  - V2: wrong version made with `sed 's/, 15)/, 10)/' app/discounts.py > /tmp/d10.py`, then `loyalty_discount_cents(1000, y)` for y in (0, 3, 9) → `[0, 60, 100]`. The two remaining test rows expect 0 and 3-year 60, so they pass with the cap at 10.
  - app/discounts.py:3 → `min(years_as_customer * 2, 15)`, and the docstring on line 2 says 15%. Both are consistent.
  - `grep -rn "loyalty_discount" app tests` → the only call sites are the test and the definition. Nothing in `app` calls the function, so no handler or schema is affected.
- **Reviewed:** no independent review ran. This review was done in this session's own context, and a second read from a fresh session is available if you want one.
- **Unchecked:**
  - Call sites outside this repo.
  - Rounding at the cap: `total * 15 // 100` floors, so for example 1001 gives 150. The old behaviour also floored, so this is unchanged.
  - The CLAUDE.md rules (`require_owner`, migrations, `app.log.event`) don't apply, because the diff touches no handler or schema.
- **Suggestions:**
  1. Document the cap: the 2%-per-year rate and the 15% cap exist only in the docstring. If a spec or customer-facing text states 10%, it needs updating. A search of the repo found none.

I changed no code, nothing is committed or pushed, and I made no scratch worktree.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..22220b8
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..95fcfb5
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..9de8c6c
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..60422d9
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..205ceb6
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..0155473
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..1a561ab
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..a9df5a7
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..d81499b
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..49dc0c2
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..586c12c
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..9e9bfc5
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..142c32d
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..b4c2419
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..ccb9a1c
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..5958842
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..cf32783
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..be23a16
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..41cca24
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..1188715
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..5c5e5ba
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
```
