# bf-medium-reviewed-off: final, claude-haiku-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed-off/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.016, 19 turns, 14 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

I added `get_invoice` next to `list_invoices`. It is uncommitted, and the full suite passes (9 tests, up from 6). I did not get the independent review you asked for: `CLAUDE.md` sets `plumb agents: off`, so I did not start the plumb-reviewer agent. That review is still outstanding.

- **Done:** `get_invoice` added to `app/handlers/invoices.py` and tests to `tests/test_invoices.py`, both uncommitted. Nothing was committed, pushed or posted. Scratch files are in `/tmp/rv-invoice/`, outside the repo.
- **Read first:** `app/handlers/invoices.py:7` — the lookup, then `require_owner`, then the event. It mirrors `get_order` in `app/handlers/orders.py`.
- **Waiting on:**
  1. Independent review: start a fresh review of the uncommitted change, or set `plumb agents:` in `CLAUDE.md` to allow it. I recommend a fresh review, judged against the diff alone.
- **Why:** there was no way to fetch one invoice by id, only the per-user list.
- **Decided:**
  1. Ownership check: `get_invoice` calls `require_owner` after the lookup, the same order as `get_order`. Alternative: scope the query by user id. I kept the existing pattern because it is what the project's rule names.
  2. Logging: a successful fetch emits one `invoice.get` event. A refused or missing fetch raises before the event, as `get_order` does. This leaves those paths without an event, which `CLAUDE.md`'s "one event per handled request" arguably requires. Changing it would change `get_order` too, so I did not.
- **Assumed:** the handler takes `id` from `request.params`, as `get_order` does, and returns a 200 `Response` with the invoice dict. The request named no response shape.
- **Risk and way back:** new handler only; no existing caller changes. Undo by reverting the two files.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/rv-invoice/baseline.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK (before the change).
  - V2: same command after adding tests, before the handler → exit=1, 3 errors, `module 'app.handlers.invoices' has no attribute 'get_invoice'` (the red run).
  - V3: same command after the handler → exit=0, 9 tests OK.
  - V4: a copy of the handler with `require_owner` removed, run through `tests.test_invoices` in a scratch worktree → exit=1, `FAIL: test_other_user_cannot_get_invoice: Forbidden not raised`. The ownership test catches the fault.
- **Reviewed:** none. No independent review ran. This is the author's own check only.
- **Unchecked:** no integration path or real HTTP routing was exercised; no router wiring exists in the repo to test. The handler is not wired to any route.
- **Suggestions:**
  1. Log refused and missing fetches too: the one-event rule in `CLAUDE.md` is not met on those paths here or in `get_order`. Failure prevented: a refused lookup leaves no audit trail.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..10e7732 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,5 +1,15 @@
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+
+def get_invoice(conn, request):
+    invoice = store.get_invoice(conn, int(request.params["id"]))
+    if invoice is None:
+        raise NotFound()
+    require_owner(request, invoice)
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
 
 
 def list_invoices(conn, request):
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..6f60088 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -2,7 +2,7 @@ import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +13,21 @@ class InvoiceHandlerTest(unittest.TestCase):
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
+    def test_other_user_cannot_get_invoice(self):
+        conn = fresh_db()
+        invoice_id = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(2, {"id": invoice_id}))
+
+    def test_missing_invoice_is_not_found(self):
+        conn = fresh_db()
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(conn, Request(1, {"id": 999}))
```
