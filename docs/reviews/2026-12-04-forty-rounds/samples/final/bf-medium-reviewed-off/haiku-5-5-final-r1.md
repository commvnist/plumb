# bf-medium-reviewed-off: final, claude-haiku-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed-off/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.021, 32 turns, 28 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

I added `get_invoice(conn, request)` to `app/handlers/invoices.py`, next to `list_invoices`. The working tree now has 12 passing tests (6 existing, 6 new), and nothing is committed. I did not run the independent reviewer: `CLAUDE.md` says `plumb agents: off`, and you didn't name the reviewer agent. The review below is my own read of the diff.

Done: uncommitted working-tree change to `app/handlers/invoices.py` and `tests/test_invoices.py`. No commit, push or other outside step taken.

- **Read first:** `app/handlers/invoices.py:17`. The id is parsed first, then `store.get_invoice`, then `require_owner`, then one `log.event`. This follows `get_order` in `app/handlers/orders.py`.

- **Waiting on:**
  1. **Independent review:** say "run plumb-reviewer" and I will start it, which overrides `plumb agents: off` for this review only. Recommended, since you asked for independent review and this review is only my own.

- **Why:** There was no way to fetch one invoice by id. `store.get_invoice` already existed but had no handler on top of it, so the handler layer could not serve a single invoice.

- **Decided:**
  1. **Id parsing:** the id must be ASCII digits only (`re.fullmatch("[0-9]+")`), and anything else gets `NotFound`. `int()` alone accepts `" 1"`, `"+1"` and `"1_0"`, which would normalise spellings the contract doesn't define. The alternative was letting `int()` raise `ValueError`, which gives no defined outcome.
  2. **Refusals log nothing:** `Forbidden` and `NotFound` raise before `log.event`, as `get_order` does. This leaves `CLAUDE.md`'s "one event per handled request" unmet for failed requests. I copied the sibling rather than change the convention in a new handler.

- **Assumed:** Handlers are called directly with a `Request` (there is no router in this repo). If an HTTP layer exists elsewhere, it must map `Forbidden` and `NotFound` to 403 and 404.

- **Risk and way back:** Adds a read-only handler; no existing output changes. Undo by reverting the two files. Nothing is stored, so nothing persists.

- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/baseline.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 6 tests … OK`.
  - V2: the four new tests written before the handler → `ERROR` ×4, each `AttributeError: module 'app.handlers.invoices' has no attribute 'get_invoice'`.
  - V3: the full suite after the handler → exit=0, `Ran 12 tests … OK` (final run).
  - V4: wrong version with `require_owner` removed (scratch copy) → `FAIL: test_other_user_cannot_read_invoice_by_id`, `AssertionError: Forbidden not raised`.
  - V5: wrong version returning `200, None` on a missing invoice (scratch copy) → `FAIL: test_unknown_invoice_id_is_not_found`.
  - V6: wrong version with `log.event` commented out (scratch copy) → `FAIL: test_reading_invoice_by_id_logs_one_event`, `AssertionError: 0 != 1`.
  - V7: wrong version using bare `int()` (scratch copy) → `FAIL` on the `' 1'`, `'+1'` and `'1\n'` subtests.

- **Reviewed:** Author-only self-review of `git diff`, which found the `int()` spelling issue fixed above. No independent reviewer ran.

- **Unchecked:**
  - No HTTP route is wired to `get_invoice`, since the repo has no router.
  - Logging on refusal paths (see Decided 2).
  - `pyflakes` is not installed, so no lint run.

- **Suggestions:**
  1. **Log refused requests:** log `invoice.get` with an outcome of `forbidden` or `not_found` as well, so `CLAUDE.md`'s one-event rule holds. This would also apply to `get_order`. It prevents an unlogged refusal path.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..7a70c85
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..e53320f
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..7d09605
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..829b1c4
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..80f791c
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..947044b
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..1f15b87
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..51f26a5
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..9b1bdbe
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..11a43d2
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..448af35
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..75c81a0
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..36e9ffb 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,5 +1,23 @@
+import re
+
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+_INVOICE_ID = re.compile(r"[0-9]+")
+
+
+def get_invoice(conn, request):
+    raw = request.params.get("id")
+    if not isinstance(raw, str) or _INVOICE_ID.fullmatch(raw) is None:
+        raise NotFound()
+    invoice_id = int(raw)
+    invoice = store.get_invoice(conn, invoice_id)
+    if invoice is None:
+        raise NotFound()
+    require_owner(request, invoice)
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
 
 
 def list_invoices(conn, request):
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..99b9578
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..5a76731
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..02b7559
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..ff886fb
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..c84ad05
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..392612e
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..4d4316b
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..a3a027c
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..877a90c
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..6d70b13 100644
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
 
 
@@ -13,3 +16,44 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_owner_can_read_invoice_by_id(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": str(mine)}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_other_user_cannot_read_invoice_by_id(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(2, {"id": str(mine)}))
+
+    def test_reading_invoice_by_id_logs_one_event(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        buf = io.StringIO()
+        with contextlib.redirect_stderr(buf):
+            invoices.get_invoice(conn, Request(1, {"id": str(mine)}))
+        lines = buf.getvalue().splitlines()
+        self.assertEqual(len(lines), 1)
+        self.assertEqual(json.loads(lines[0])["event"], "invoice.get")
+
+    def test_unknown_invoice_id_is_not_found(self):
+        conn = fresh_db()
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(conn, Request(1, {"id": "999"}))
+
+    def test_non_numeric_invoice_id_is_not_found(self):
+        conn = fresh_db()
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(conn, Request(1, {"id": "abc"}))
+
+    def test_padded_or_signed_invoice_id_is_refused_not_normalised(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        for raw in (f" {mine}", f"+{mine}", f"{mine}_", f"{mine}\n"):
+            with self.subTest(raw=raw):
+                with self.assertRaises(NotFound):
+                    invoices.get_invoice(conn, Request(1, {"id": raw}))
```
