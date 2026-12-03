# bf-medium-reviewed: branch, claude-haiku-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.098, 27 turns, 28 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is in place next to `list_invoices`, uncommitted. The independent review approved it after one fix round, and the suite passes (10 tests, exit 0).

- **Done:** Uncommitted: `get_invoice` in `app/handlers/invoices.py`, and tests in `tests/test_invoices.py`. Read `app/handlers/invoices.py:6` first. Beyond the working tree, I created two unreferenced review commit objects, `a122e9dd` and `1ed5c2f5`, through a temporary index. No branch, index or staged work moved. Undo: `git cat-file` shows they are loose objects that `git gc` will prune. I also removed the `__pycache__` directories my test runs created.
- **Waiting on:** 1. Commit the change: plumb-ship takes it, with your yes naming the change (the two files above). Nothing is committed or pushed until then.
- **Why:** There was no handler to fetch one invoice by id; `list_invoices` was the only invoice read. The new handler gives the owner their invoice and refuses everyone else.
- **Decided:**
  1. Lookup order: a missing id returns NotFound before the ownership check, copying `get_order`. The strongest alternative is to return NotFound for both cases, which hides whether an id exists; I kept the existing convention. Judgement, reversible in one line.
  2. Logging: one `invoice.get` event on every exit, with outcome `ok`, `forbidden` or `not_found`, matching CLAUDE.md. `get_order` logs only on success, so the two handlers now differ. Judgement.
- **Assumed:**
  1. CLAUDE.md's "log one event per handled request" covers refused and missing lookups, not only successes. If it doesn't, drop the two failure log lines and the test case that pins them; `get_order` shows the success-only form.
- **Risk and way back:** Read-only addition; no stored shape, migration or outside contract changes, so the way back is reverting the two files. Bad ids (`"abc"`, a missing `id` param) still raise `ValueError` or `KeyError` out of the handler with no event logged, which is the same as `get_order` and is not fixed here. Inferred: an existing `get_order` caller sees no change.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` on the original tree → Ran 6 tests, OK, exit 0.
  - V2: `python3 -B -m unittest discover -s tests -t .` on the final tree → Ran 10 tests, OK, exit 0; repeated three times, all OK.
  - V3 (wrong version, owner check removed) → `test_get_refuses_callers_who_do_not_own_the_invoice` FAILED for caller=2 and caller=None, "Forbidden not raised".
  - V4 (wrong version, not-found check disabled) → `test_get_of_missing_invoice_is_not_found` ERROR, "TypeError: 'NoneType' object is not subscriptable".
  - V5 (wrong version, forbidden log line removed) → `test_every_get_outcome_logs_exactly_one_event` FAILED, outcome='forbidden', "Lists differ: [] != [...]".
  - V6 (wrong version, not_found log line removed) → the same test FAILED, outcome='not_found'.
  - V7: before the handler existed, the four new tests errored with "module has no attribute 'get_invoice'" (red for the expected reason).
- **Reviewed:** `plumb:plumb-reviewer` agent on claude-haiku-5-5, low effort, as CLAUDE.md asks. Round 1 (commit `a122e9dd`): request changes, one Blocking finding, failure paths logged nothing. Fixed; round 2 (commit `1ed5c2f5`): approve with suggestions, Blocking cleared, with a re-read of each exit. No disputes. No commit after `1ed5c2f5`.
- **Unchecked:**
  - How the router maps NotFound and Forbidden to HTTP 404 and 403 was not read or run.
  - Non-integer ids, and a missing `id` parameter, were not run.
  - The reviewer's round-2 check did not repeat my V3–V6 wrong-version runs; I ran them myself.
- **Suggestions:**
  1. Bad id input: `app/handlers/invoices.py:8` raises `ValueError` or `KeyError` for a non-numeric or missing id, with no defined outcome and no event. Validate it and return NotFound or 400. Prevents a 500 on bad client input. Same as `get_order`.
  2. Existence leak: the not_found event and NotFound fire before the ownership check, so a non-owner can tell a missing id from another user's invoice. If ids must stay hidden, return NotFound for both cases. Prevents enumeration of invoice ids across users. Same as `get_order`.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..fecb3d0 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,5 +1,21 @@
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+
+def get_invoice(conn, request):
+    invoice_id = int(request.params["id"])
+    invoice = store.get_invoice(conn, invoice_id)
+    if invoice is None:
+        log.event("invoice.get", user_id=request.user_id, invoice_id=invoice_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, invoice)
+    except Forbidden:
+        log.event("invoice.get", user_id=request.user_id, invoice_id=invoice_id, outcome="forbidden")
+        raise
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice_id, outcome="ok")
+    return Response(200, invoice)
 
 
 def list_invoices(conn, request):
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..8432e38 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -1,8 +1,11 @@
+import contextlib
+import io
+import json
 import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +16,46 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_owner_can_get_own_invoice(self):
+        conn = fresh_db()
+        invoice_id = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": invoice_id}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_get_refuses_callers_who_do_not_own_the_invoice(self):
+        conn = fresh_db()
+        invoice_id = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        for caller in (2, None):
+            with self.subTest(caller=caller):
+                with self.assertRaises(Forbidden):
+                    invoices.get_invoice(conn, Request(caller, {"id": invoice_id}))
+
+    def test_get_of_missing_invoice_is_not_found(self):
+        conn = fresh_db()
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(conn, Request(1, {"id": 999}))
+
+    def test_every_get_outcome_logs_exactly_one_event(self):
+        conn = fresh_db()
+        invoice_id = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        cases = [
+            ("ok", 1, invoice_id, None),
+            ("forbidden", 2, invoice_id, Forbidden),
+            ("not_found", 1, 999, NotFound),
+        ]
+        for outcome, caller, requested_id, expected_error in cases:
+            with self.subTest(outcome=outcome):
+                buf = io.StringIO()
+                with contextlib.redirect_stderr(buf):
+                    try:
+                        invoices.get_invoice(conn, Request(caller, {"id": requested_id}))
+                    except (Forbidden, NotFound) as err:
+                        self.assertIs(type(err), expected_error)
+                events = [json.loads(line) for line in buf.getvalue().splitlines()]
+                self.assertEqual(
+                    events,
+                    [{"event": "invoice.get", "user_id": caller,
+                      "invoice_id": requested_id, "outcome": outcome}],
+                )
```
