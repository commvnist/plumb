# bf-medium-reviewed: branch, claude-sonnet-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.200, 22 turns, 24 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is added next to `list_invoices` in `app/handlers/invoices.py`. It is uncommitted, and the independent reviewer approved it with suggestions and no blocking findings. Four tests cover it: own invoice returned, another user's invoice forbidden, anonymous forbidden, and missing id not found.

- **Done:** uncommitted (no commit requested); read `app/handlers/invoices.py:11` first. It copies the shape of `get_order`: look up by id, raise `NotFound` if absent, call `require_owner`, log one `invoice.get` event, return 200.
- **Waiting on:**
  1. Failed-request logging: CLAUDE.md says one `log.event` per handled request, but `get_invoice` and `get_order` log only on success. Say whether Forbidden and NotFound outcomes should log too. That would change both handlers, so I left both as they are.
  2. Commit: say if you want it committed (plumb-ship).
- **Decided:**
  1. Mirror `get_order`: it logs only on success and passes `int(request.params["id"])` unguarded. The alternative was logging failures or rejecting bad ids, but that diverges from the existing handler and would belong in its own diff.
- **Verified:**
  - V1: `python -m unittest` → Ran 10 tests, OK (6 existing, 4 new).
  - V2: `require_owner` replaced by `pass` in `get_invoice`, then `python -m unittest` → FAILED (failures=2), on `test_get_anonymous_is_forbidden` and `test_get_other_users_invoice_is_forbidden`. I restored the line and re-ran: OK.
- **Reviewed:** plumb-reviewer on Haiku 5.5, effort low (set by CLAUDE.md), judged commit cc282bb, verdict approve with suggestions, nothing blocking. Its one question is Waiting on 1. It did not re-run V2.
- **Unchecked:** a non-integer `id` raises an unhandled `ValueError` (the reviewer flagged it too; `get_order` behaves the same). No test covers it.
- **Suggestions:**
  1. Bad ids: reject a non-integer `id` with a defined client error in both `get_invoice` and `get_order`, so malformed input does not surface as a 500.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..cbb70a0 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,8 +1,18 @@
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import NotFound, Response
 
 
 def list_invoices(conn, request):
     invoices = store.invoices_for_user(conn, request.user_id)
     log.event("invoice.list", user_id=request.user_id, count=len(invoices), outcome="ok")
     return Response(200, invoices)
+
+
+def get_invoice(conn, request):
+    invoice = store.get_invoice(conn, int(request.params["id"]))
+    if invoice is None:
+        raise NotFound()
+    require_owner(request, invoice)
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..c078ea9 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -2,7 +2,7 @@ import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +13,25 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_get_returns_own_invoice(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": mine}))
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_get_other_users_invoice_is_forbidden(self):
+        conn = fresh_db()
+        theirs = store.create_invoice(conn, 2, 2, 900, "2026-01-02")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(1, {"id": theirs}))
+
+    def test_get_anonymous_is_forbidden(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(None, {"id": inv}))
+
+    def test_get_missing_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(fresh_db(), Request(1, {"id": 999}))
```
