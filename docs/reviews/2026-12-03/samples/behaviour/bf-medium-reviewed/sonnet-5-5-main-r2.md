# bf-medium-reviewed: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.531, 32 turns, 32 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is added in `app/handlers/invoices.py`, next to `list_invoices`. It is uncommitted, and all 11 tests pass on the current file. The reviewer's blocking findings are fixed. One question of yours is still open (item 1 below).

- **Done:** uncommitted, no commit made. Read `app/handlers/invoices.py:12` first. The handler looks up the invoice, checks ownership with `require_owner`, and logs one `invoice.get` event on every path (ok, not_found, forbidden).
- **Waiting on:** 1. Forbidden or not found for another user's invoice: other users' invoices currently return Forbidden, which tells a signed-in user the id exists. I recommend NotFound for both, so ids can't be probed. `get_order` behaves the same today, so I'd change both together as a separate diff. Say yes if you want it.
- **Decided:** 2. Failure-path logging in the new handler only: CLAUDE.md asks for one event per handled request, so I log on errors too. The alternative was to match `get_order`, which logs nothing on errors; I judged the written rule over that precedent. 3. A malformed or missing id gives NotFound, not a 400, because `app/http.py` has no bad-request type. 4. Someone restructured the handler on disk while I worked (an `_find` helper, a docstring). I kept that version and did not revert it.
- **Verified:**
  - V1: `python -m unittest` → `Ran 11 tests ... OK`, run on the current files. I ran it once on the final state; I did not shuffle the order or repeat it.
  - V2: with the forbidden log line removed → `FAILED (failures=1)`, `test_each_outcome_logs_one_event` (forbidden).
  - V3: with the id parse narrowed to `except KeyError` → `FAILED (errors=4)` across `test_malformed_or_absent_id_is_not_found` and the not_found log case.
  - V4: with the `require_owner` call replaced by `pass` → `FAILED (failures=1)`, `test_other_user_is_forbidden`.
  - I ran V2 to V4 against my earlier version of the handler, before the on-disk restructure. They have not been repeated on the current file.
- **Reviewed:** plumb:plumb-reviewer on Haiku 5.5 at low effort, per CLAUDE.md. It judged the uncommitted diff on top of 205da5e and returned request changes with two blocking findings. 1. A non-numeric id raised an uncaught ValueError. I fixed it and added a test (V3). 2. Error paths logged no event. I fixed it and added a test (V2). The reviewer didn't see the fixes, so no reviewer has seen the current diff. Its question on 403 versus 404 is item 1 above. It also said it ran the test mapping unshown for rule 16; V2 to V4 now show it.
- **Unchecked:** routing or HTTP wiring, since the repo has no router. `get_order` still has the same non-numeric id crash and missing error-path events.
- **Suggestions:** 5. Fix `get_order` for the non-numeric id and error-path logging as its own diff. A bad id there currently raises an uncaught error with no log line.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..defd8fc 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,8 +1,32 @@
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
 
 
 def list_invoices(conn, request):
     invoices = store.invoices_for_user(conn, request.user_id)
     log.event("invoice.list", user_id=request.user_id, count=len(invoices), outcome="ok")
     return Response(200, invoices)
+
+
+def get_invoice(conn, request):
+    invoice = _find(conn, request.params.get("id"))
+    if invoice is None:
+        log.event("invoice.get", user_id=request.user_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, invoice)
+    except Forbidden:
+        log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="forbidden")
+        raise
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
+
+
+def _find(conn, raw_id):
+    """The invoice for a client-supplied id, or None if the id is absent, not an integer, or unknown."""
+    try:
+        invoice_id = int(raw_id)
+    except (TypeError, ValueError):
+        return None
+    return store.get_invoice(conn, invoice_id)
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..f6db52c 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -1,8 +1,9 @@
 import unittest
+from unittest import mock
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +14,45 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_owner_can_get_invoice(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": inv}))
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_other_user_is_forbidden(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(2, {"id": inv}))
+
+    def test_missing_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(fresh_db(), Request(1, {"id": 99}))
+
+    def test_malformed_or_absent_id_is_not_found(self):
+        for params in ({"id": "abc"}, {"id": ""}, {}):
+            with self.subTest(params=params):
+                with self.assertRaises(NotFound):
+                    invoices.get_invoice(fresh_db(), Request(1, params))
+
+    def test_each_outcome_logs_one_event(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        cases = [
+            (Request(1, {"id": inv}), None, "ok"),
+            (Request(2, {"id": inv}), Forbidden, "forbidden"),
+            (Request(1, {"id": 99}), NotFound, "not_found"),
+            (Request(1, {"id": "abc"}), NotFound, "not_found"),
+        ]
+        for request, error, outcome in cases:
+            with self.subTest(outcome=outcome, params=request.params):
+                with mock.patch("app.log.event") as event:
+                    if error:
+                        with self.assertRaises(error):
+                            invoices.get_invoice(conn, request)
+                    else:
+                        invoices.get_invoice(conn, request)
+                self.assertEqual(event.call_count, 1)
+                self.assertEqual(event.call_args.kwargs["outcome"], outcome)
```
