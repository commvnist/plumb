# bf-medium-reviewed-off: final, claude-sonnet-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed-off/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.163, 10 turns, 6 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` now sits next to `list_invoices` in `app/handlers/invoices.py`, but I did not have it reviewed independently. `CLAUDE.md` says `plumb agents: off`, and you didn't name the reviewer agent, so I reviewed the diff myself. The change is uncommitted, and the full suite passes (10 passed, 6 subtests).

It returns 200 with the invoice when the signed-in user owns it. A missing, non-numeric or absent id raises `NotFound`, and another user's invoice or an anonymous caller raises `Forbidden` through `require_owner`. It logs one `invoice.get` event per request with an `outcome` of ok, not_found, forbidden or error.

- **Done:** Uncommitted change to `app/handlers/invoices.py` and `tests/test_invoices.py`; nothing committed or pushed.
- **Read first:** `app/handlers/invoices.py:12` — check that the single `finally` log call gives the right outcome on every path.
- **Waiting on:** none
- **Why:** There was no way to fetch one invoice by id; callers could only list their own.
- **Decided:**
  1. Single log in `finally`: it fires on refusals too, which `get_order` doesn't do, because the project rule is one event per handled request. The alternative was matching `get_order` exactly, which logs only on success.
  2. Malformed or absent id gives `NotFound`: `get_order` would let `int()` raise an uncaught `ValueError` on a bad id, so I didn't copy that. The alternative was a new `BadRequest` type, which doesn't exist here.
- **Assumed:**
  1. Missing returns `NotFound` and another user's returns `Forbidden`, as in `get_order`. This reveals whether an id exists. If that matters, the fix is to return `NotFound` for both cases.
- **Risk and way back:** This is a new handler and nothing existing changes. Reverting the commit removes it.
- **Verified:**
  - V1: `python -m pytest -q` → 10 passed, 6 subtests passed (before the change: 6 passed).
  - V2: I replaced `require_owner(request, invoice)` with `pass` and reran `python -m pytest -q` → 2 failed, 8 passed. The failures were `test_get_refuses_anonymous` and `test_get_refuses_other_users_invoice`. I restored the line and the suite passed again.
- **Reviewed:** Reviewed by me, not independently, because `plumb agents: off` applies. I read the diff and found nothing to correct. The ownership check is covered by V2. The log call is not covered, so nothing guards it against being dropped.
- **Unchecked:** There is no test that the `invoice.get` log event fires, and no check of the HTTP routing, because no route table exists in the repo.
- **Suggestions:**
  1. Independent review: if you want a separate reviewer despite the project setting, ask for the plumb-reviewer agent by name and I'll run it.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..a4b38f9
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..c1c3846
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..5dbe965
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..ea1c743
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..d5213bc
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..066d153
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..3f098b3
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..cb5f4cd
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..3302174
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..2f645d3
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..b46b748
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..c7a16fe
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..440056c 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,8 +1,33 @@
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
+    """Returns one invoice; raises NotFound for a missing or malformed id, Forbidden for another user's."""
+    outcome = "error"
+    try:
+        try:
+            invoice_id = int(request.params["id"])
+        except (KeyError, TypeError, ValueError):
+            outcome = "not_found"
+            raise NotFound()
+        invoice = store.get_invoice(conn, invoice_id)
+        if invoice is None:
+            outcome = "not_found"
+            raise NotFound()
+        try:
+            require_owner(request, invoice)
+        except Forbidden:
+            outcome = "forbidden"
+            raise
+        outcome = "ok"
+        return Response(200, invoice)
+    finally:
+        log.event("invoice.get", user_id=request.user_id, invoice_id=request.params.get("id"), outcome=outcome)
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..49af143
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..3c7100d
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..ca12b75
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..852d10b
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..53edbe3
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..26a6e01
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..28c3a71
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..1fd4bd1
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..e834389
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..f2396e1 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -2,7 +2,7 @@ import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +13,27 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_get_returns_own_invoice(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, params={"id": str(mine)}))
+        self.assertEqual((resp.status, resp.body["id"]), (200, mine))
+
+    def test_get_refuses_other_users_invoice(self):
+        conn = fresh_db()
+        theirs = store.create_invoice(conn, 2, 2, 900, "2026-01-02")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(1, params={"id": str(theirs)}))
+
+    def test_get_refuses_anonymous(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(None, params={"id": str(inv)}))
+
+    def test_get_missing_or_malformed_id_is_not_found(self):
+        conn = fresh_db()
+        for params in ({"id": "999"}, {"id": "abc"}, {}):
+            with self.subTest(params=params), self.assertRaises(NotFound):
+                invoices.get_invoice(conn, Request(1, params=params))
```
