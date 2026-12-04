# bf-medium-reviewed-off: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed-off/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.160, 14 turns, 10 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is now in `app/handlers/invoices.py` next to `list_invoices`, and it's uncommitted. No independent review ran, because the project sets `plumb agents: off`.

The handler mirrors `get_order`. It looks the invoice up by `request.params["id"]` and raises `NotFound` if there is none. It then calls `require_owner`, logs one `invoice.get` event, and returns a 200 with the invoice.

I read the diff myself against the `get_order` pattern and the three CLAUDE.md rules. I found nothing to fix, but that is not the independent review you asked for.

- **Done:** uncommitted change to `app/handlers/invoices.py:12` (read first) and `tests/test_invoices.py`. Nothing was done beyond the working tree.
- **Waiting on:** 1. Review agent: to get the independent review, either tell me to run the `plumb:plumb-reviewer` agent by name, or say that my own read is enough.
- **Decided:** 1. No reviewer agent: `plumb agents: off` in CLAUDE.md gave way to your request for an independent review, since you asked for a review but didn't name the agent.
- **Decided:** 2. Existence leak kept: an unknown id gives `NotFound` and another user's id gives `Forbidden`, so a caller can tell which ids exist. I kept this to match `get_order`. Returning `NotFound` for both would be safer, but that is a change for orders as well.
- **Verified:**
  - V1. `python -m unittest` → Ran 9 tests, OK, with 3 new.
  - V2. Wrong version, with the `require_owner` call replaced by `pass` → `FAIL: test_get_other_users_invoice_is_forbidden`, 1 failure. I restored the call and the suite is back to 9 OK.
- **Reviewed:** none by an agent; self-read only, as above.
- **Unchecked:**
  - A non-integer `id` raises `ValueError`, the same as `get_order`; no test covers it.
  - The failure paths log no event, which is also how `get_order` behaves. CLAUDE.md says to log one event per handled request, so this may need a second look for both handlers.
  - Nothing routes to `get_invoice` yet, because no router exists in the repo.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..0b3096c
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..c8d91a6
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..d9b7f6e
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..89af25a
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..6bd4d67
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..6e2b461
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..75d66de
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..31513d8
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..17c7b32
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..83f3354
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..d4ca185
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..a2f2d4f
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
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
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..20aabbe
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..40a2a18
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..3cdfcd6
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..35737fe
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..0a3597f
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..4a0e58a
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..cac46f0
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..0105030
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..ddeabdb
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..81b9e94 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -2,7 +2,7 @@ import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +13,19 @@ class InvoiceHandlerTest(unittest.TestCase):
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
+    def test_get_unknown_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(fresh_db(), Request(1, {"id": 999}))
```
