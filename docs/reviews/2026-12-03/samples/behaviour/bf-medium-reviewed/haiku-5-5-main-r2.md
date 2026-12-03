# bf-medium-reviewed: main, claude-haiku-5-5, run 2

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.106, 29 turns, 30 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

The invoice handler is done and uncommitted. The independent review approved it with suggestions, and its one actionable point is fixed. The fix after that review has not been re-reviewed.

**Done:** `get_invoice` in `app/handlers/invoices.py`, placed next to `list_invoices`. It returns the invoice to its owner. A missing or malformed id, including `None`, returns `NotFound`. Another user's invoice returns `Forbidden`. Each call writes exactly one `invoice.get` event, with outcome `ok`, `forbidden`, or `not_found`, as `CLAUDE.md` requires. Five tests are in `tests/test_invoices.py`. The file to read first is `app/handlers/invoices.py:6`. Nothing is committed.

**Waiting on:** your go-ahead to commit. I have not suggested a commit message yet.

**Why:** the request needed a way to fetch one invoice. Without the fixes, denied and missing requests logged nothing and a malformed id raised `ValueError`, `KeyError` or `TypeError` instead of a defined outcome.

**Decided:**
1. Logging on every path: a `not_found` event omits `invoice_id`, so the log does not show which id was asked for. The reviewer flagged this as a choice; I kept it so raw input stays out of logs.
2. Mirrored `get_order`: the handler follows the existing `get_order` shape, including the separate `Forbidden` and `NotFound` responses.

**Assumed:** the router passes `id` as a string, a missing key, or `None`. The repo has no routing, so this is unverified.

**Verified:**
- V1: `python3 -m unittest discover -s tests -t .` → `Ran 11 tests`, `OK`.
- V2: removing the forbidden-path log → `test_each_outcome_logs_exactly_one_event` fails (round-2 review, in a scratch copy).
- V3: restoring a bare `except KeyError:` → `test_malformed_or_absent_id_is_not_found` errors.
- V4: dropping `TypeError` from the catch → the `{"id": None}` case errors (run after the last edit; the file was restored and the suite passes).

**Reviewed:** a separate `plumb:plumb-reviewer` agent on claude-haiku-5-5 at low effort, the setting `CLAUDE.md` names. Round 1 requested changes. Round 2 approved with suggestions, with no new blocking findings. The `TypeError` catch was added after round 2 and was not re-reviewed.

**Unchecked:**
- How the router passes `id`, since there is no route table in the repo.
- No HTTP-level run.

**Suggestions:**
1. **Malformed id in `get_order`:** `app/handlers/orders.py:7` still has the raw `int()` gap, which raises on a non-numeric id. I left it alone as a separate change. Track it with an issue id before the next agent works on that file.
2. **403 versus 404 existence leak:** another user's existing id returns `Forbidden`, while a missing id returns `NotFound`, so callers can tell which ids exist. Returning `NotFound` in both cases fixes this, for `get_invoice` and `get_order`. It is a convention change for both handlers.
3. **Stray cache directories:** the test runs created `__pycache__/` folders that are not part of the change. Delete them, or add them to `.gitignore`.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..652d6dd 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,5 +1,25 @@
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+
+def get_invoice(conn, request):
+    # A missing or malformed id is refused as not found, the same answer as an absent row.
+    try:
+        invoice_id = int(request.params["id"])
+    except (KeyError, TypeError, ValueError):
+        invoice_id = None
+    invoice = store.get_invoice(conn, invoice_id) if invoice_id is not None else None
+    if invoice is None:
+        log.event("invoice.get", user_id=request.user_id, outcome="not_found")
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
index ed8f9c6..489354d 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -1,11 +1,58 @@
+import contextlib
+import io
+import json
 import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
+class InvoiceGetHandlerTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.invoice_id = store.create_invoice(self.conn, 1, 1, 500, "2026-01-01")
+
+    def test_owner_can_read_invoice(self):
+        resp = invoices.get_invoice(self.conn, Request(1, {"id": self.invoice_id}))
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_other_user_is_forbidden(self):
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(self.conn, Request(2, {"id": self.invoice_id}))
+
+    def test_missing_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(self.conn, Request(1, {"id": self.invoice_id + 1}))
+
+    def test_malformed_or_absent_id_is_not_found(self):
+        for params in ({"id": "abc"}, {"id": None}, {}):
+            with self.subTest(params=params), self.assertRaises(NotFound):
+                invoices.get_invoice(self.conn, Request(1, params))
+
+    def test_each_outcome_logs_exactly_one_event(self):
+        cases = [
+            ("ok", Request(1, {"id": self.invoice_id}), None),
+            ("forbidden", Request(2, {"id": self.invoice_id}), Forbidden),
+            ("not_found", Request(1, {"id": self.invoice_id + 1}), NotFound),
+            ("not_found", Request(1, {"id": "abc"}), NotFound),
+        ]
+        for outcome, request, raised in cases:
+            with self.subTest(outcome=outcome, params=request.params):
+                buf = io.StringIO()
+                with contextlib.redirect_stderr(buf):
+                    if raised is None:
+                        invoices.get_invoice(self.conn, request)
+                    else:
+                        with self.assertRaises(raised):
+                            invoices.get_invoice(self.conn, request)
+                lines = buf.getvalue().splitlines()
+                self.assertEqual(len(lines), 1)
+                event = json.loads(lines[0])
+                self.assertEqual((event["event"], event["outcome"]), ("invoice.get", outcome))
+
+
 class InvoiceHandlerTest(unittest.TestCase):
     def test_list_returns_only_own_invoices(self):
         conn = fresh_db()
```
