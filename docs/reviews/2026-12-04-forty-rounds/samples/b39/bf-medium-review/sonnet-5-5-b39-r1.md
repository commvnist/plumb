# bf-medium-review: b39, claude-sonnet-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.153, 10 turns, 5 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes: the cap is now untested, and the commit got there by deleting the test case that pinned it.

- **Done:** nothing changed. The review only read the branch and ran the tests.
- **Read first:** tests/test_discounts.py:8, the removed cap case.
- **Verdict:** request changes, on 6069a57
- **Intent:** raise the loyalty discount cap from 10% to 15%, leaving the 2% per full year rate as it is.
- **Blocking:**
  1. Cap has no test: tests/test_discounts.py:8: the commit drops the `(1000, 9, 100)` case instead of changing it to `(1000, 9, 150)`. The remaining cases are 0 years and 3 years (6%), and neither reaches the cap. The changed outcome is therefore unguarded. A wrong cap such as 100, 20 or no cap at all passes the suite (V2). The commit body says "Tests pass", which is true only because the failing case was removed. Fix: restore the case with the new expected value, add one at the 7-year/8-year boundary (`(1000, 7, 140)`, `(1000, 8, 150)`), and keep the 9-year case.
- **Waiting on:** none
- **Why:** without a cap test, a later edit to the cap would ship unnoticed.
- **Decided:** none
- **Assumed:** 1. Intent: the cap should be 15% and nothing else should change. The only support is the commit subject.
- **Risk and way back:** customers with 5 or more years go from a 10% to a 12–15% discount (5 years: 10% → 10%, 6 years: 10% → 12%, 8 or more: 10% → 15%). Revert is a single commit with no data written.
- **Verified:**
  - V1: `python -m unittest discover > /tmp/out.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK
  - V2: `python -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,7),f(1000,8),f(1000,9))"` → `140 150 150`. The code is correct, so no test needs to fail on it. A cap of 100 or no cap would give the same result on the remaining test inputs (0 and 3 years), as the diff of the test file shows.
  - V3: `grep -rn "loyalty\|10%\|cap" . --exclude-dir=.git` → the only references are the function and its docstring, both updated. No other doc or caller still states 10%.
- **Reviewed:** no independent review ran. This review was done directly in this session on the diff only, with no author reasoning involved. I did not run the wrong-version mutation scripts; V2 is an argument from the test inputs.
- **Unchecked:** how the function is called in handlers, since `grep` found no callers. Whether product intends 15% to apply retroactively to existing customers. CLAUDE.md's handler, schema and logging rules are not touched by this diff.
- **Suggestions:**
  1. Money-calculation behaviour (pre-existing): `total_cents * percent // 100` floors fractional cents. This is untested and the rounding rule is not stated anywhere. It can wait because this change doesn't alter it.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..fcdd39a
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..d00d3cf
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..1cf672f
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..949ec70
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..459dce3
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..e68ae28
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..474b40a
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..2968cae
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..c3ce27c
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..9ff9b55
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..e343e4a
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..fe9ed53
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..c36bd58
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..12d2338
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..a50fcba
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..530ed84
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..52f37ce
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..abb2233
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..fe9c9dd
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..4d60a8b
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..0c99883
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
```
