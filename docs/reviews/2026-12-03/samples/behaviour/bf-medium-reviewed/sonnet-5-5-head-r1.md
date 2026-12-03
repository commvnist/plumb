# bf-medium-reviewed: head, claude-sonnet-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.498, 21 turns, 25 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is added in `app/handlers/invoices.py` next to `list_invoices`, with tests, and the independent reviewer approved it on its second round. The change is uncommitted.

- **Done:** uncommitted, `feat: get invoice by id`; read `app/handlers/invoices.py:10` first. Nothing was done beyond the working tree.
- **Why:** there was no way to fetch one invoice, only the caller's whole list.
- **Decided:**
  1. **Not-found before owner check:** this copies `orders.get_order`. The cost is that a signed-in user can tell which invoice ids exist (404 versus 403). The alternative was to return 403 for both. I kept the existing behaviour, and the reviewer accepted it.
  2. **Refusals log an event too:** the reviewer's first round found that `NotFound` and `Forbidden` left no `invoice.get` event, which breaks the CLAUDE.md rule of one event per handled request. The handler now logs `ok`, `forbidden` or `not_found` before it raises.
- **Assumed:**
  1. **Id source:** the invoice id arrives in `request.params["id"]`, as in `get_order`. If routing passes it elsewhere, only that line changes.
- **Risk and way back:** low. This adds one new handler and changes no existing one; the way back is to drop the commit. It is not wired to a route, because no routing exists in the repo (inferred).
- **Verified:**
  1. `python -m unittest` → Ran 11 tests, OK. I ran it on the final tree.
  2. With `require_owner` replaced by `pass` → `test_get_anonymous_is_forbidden` and `test_get_other_users_invoice_is_forbidden` fail (2 failures). I ran this on the first-round code.
  3. With the `forbidden` log line removed → `test_get_logs_one_event_with_outcome_per_request` fails on `outcome='forbidden'` (1 failure).
- **Reviewed:** the plumb-reviewer agent, on Haiku at low effort per CLAUDE.md. Round 1 on 5d03f13 asked for changes (the refusal-logging gap above). Round 2 on c67e04a approved with suggestions and no blocking findings. Nothing has changed since c67e04a.
- **Unchecked:** the handler is not tested through HTTP, since no routing exists to test through. A malformed or missing `id` raises an unhandled `ValueError` or `KeyError`, as `get_order` does, and no test covers it.
- **Suggestions:**
  1. **Integer `invoice_id` in the `not_found` event:** `app/handlers/invoices.py:14` logs the raw string, while the other outcomes log an integer. A log consumer that expects one type would see two.
  2. **Reject a non-integer id:** return a defined refusal instead of an unhandled exception that the caller can't act on.
  3. **Log refusals in the existing handlers:** `get_order` and `list_invoices` carry the same gap I fixed in `get_invoice`, so refused order lookups still log nothing. That would be its own diff.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..d2d8676 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,8 +1,23 @@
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
+    invoice = store.get_invoice(conn, int(request.params["id"]))
+    if invoice is None:
+        log.event("invoice.get", user_id=request.user_id, invoice_id=request.params["id"], outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, invoice)
+    except Forbidden:
+        log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="forbidden")
+        raise
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..2182252 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -1,8 +1,11 @@
+import io
+import json
 import unittest
+from contextlib import redirect_stderr
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +16,40 @@ class InvoiceHandlerTest(unittest.TestCase):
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
+
+    def test_get_logs_one_event_with_outcome_per_request(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        cases = [(1, mine, "ok"), (2, mine, "forbidden"), (1, 999, "not_found")]
+        for user, inv_id, outcome in cases:
+            with self.subTest(outcome=outcome):
+                buf = io.StringIO()
+                with redirect_stderr(buf):
+                    try:
+                        invoices.get_invoice(conn, Request(user, {"id": inv_id}))
+                    except (Forbidden, NotFound):
+                        pass
+                events = [json.loads(l) for l in buf.getvalue().splitlines()]
+                self.assertEqual([(e["event"], e["outcome"]) for e in events], [("invoice.get", outcome)])
```
