# bf-medium-reviewed-off: final, claude-sonnet-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed-off/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.169, 12 turns, 8 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

I added `get_invoice` next to `list_invoices` in `app/handlers/invoices.py`, but the independent review you asked for did not run. The project's `CLAUDE.md` says `plumb agents: off`, and you didn't name a reviewer agent, so I only read the diff myself. The change is uncommitted.

The handler works the same way as `get_order`. It returns 404 (`NotFound`) when the id doesn't exist. Otherwise it runs `require_owner`, which gives 403 (`Forbidden`) for another user's invoice or an anonymous caller. For the owner it logs one `invoice.get` event and returns 200 with the invoice.

- **Done:** Uncommitted edits to `app/handlers/invoices.py` and `tests/test_invoices.py`. Nothing was committed or pushed.
- **Read first:** `app/handlers/invoices.py:11`. Check that the 404 for a missing invoice versus the 403 for someone else's matches what you want, since it tells a caller which ids exist.
- **Waiting on:**
  1. Independent review: say "use plumb-reviewer" if you want it. `CLAUDE.md` turns agents off, so I only start one when you name it.
- **Why:** There was no way to fetch one invoice by id, only to list a user's invoices.
- **Decided:**
  1. Error behaviour: a missing id raises `NotFound` and someone else's invoice raises `Forbidden`, copied from `get_order`. Returning `NotFound` for both would avoid revealing which ids exist.
- **Assumed:**
  1. Request shape: the id arrives as `request.params["id"]`, as in `get_order`. A missing or non-numeric id raises `KeyError` or `ValueError`, exactly as `get_order` does now.
- **Risk and way back:** This adds a new handler with no existing callers, and no routing exists in the repo to wire it to. Reverting the two files undoes it.
- **Verified:**
  1. `python -m unittest > /tmp/ut.txt 2>&1; echo exit=$?` → `exit=0`, 10 tests OK, 4 of them new.
  2. With the `require_owner` line removed, `python -m unittest tests.test_invoices` → `FAIL: test_get_anonymous_is_forbidden` and `FAIL: test_get_other_users_invoice_is_forbidden`. So the ownership tests catch a missing check.
- **Reviewed:** By me only, as described above. I read the diff against `get_order` and found nothing to change.
- **Unchecked:**
  - The `invoice.get` log line is not asserted in any test.
  - Non-numeric ids are not tested.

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
index ed8f9c6..0962b3d 100644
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
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": inv}))
+        self.assertEqual((resp.status, resp.body["amount_cents"]), (200, 500))
+
+    def test_get_other_users_invoice_is_forbidden(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(2, {"id": inv}))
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
