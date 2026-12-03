# bf-medium-reviewed: head, claude-haiku-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.030, 29 turns, 31 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is in `app/handlers/invoices.py`, beside `list_invoices`, with tests in `tests/test_invoices.py`. The changes are uncommitted, the suite passes (12 tests), and the independent review approved them with no blocking findings. The handler is not wired to any route, because this repo has no router.

- **Done:** uncommitted, in `app/handlers/invoices.py` and `tests/test_invoices.py`; commit subject "feat: get a single invoice by id". Read `app/handlers/invoices.py:8` first. I created review commit `d7499b8` with a temporary index, which moved no branch or `HEAD`. The review record is in `/tmp/sample-bf-medium-reviewed-om5ae3ug/plumb/main/`, outside the repo, because writing under `.git` was refused as a sensitive path. I removed the `__pycache__` directories my test runs created.
- **Waiting on:** none. Committing needs your yes, and I have not done it.
- **Why:** you asked for a single-invoice fetch. The handler follows `orders.get_order`: lookup, `NotFound`, `require_owner`, then one log event.
- **Decided:**
  1. Log on every path (ok, forbidden, not_found), per CLAUDE.md's one-event-per-request rule. `orders.get_order` logs only on success; I left it alone.
  2. A missing or non-integer `id` returns `NotFound` rather than an uncaught `ValueError`, per the defined-outcome rule.
  3. Non-owner gets 403 and a missing invoice gets 404, the same split as orders.
- **Assumed:**
  1. The 403/404 split is the intended contract; the request doesn't say. If not, see Suggestion 1.
- **Risk and way back:** read-only, no migration, no schema change. The split between 403 and 404 lets a signed-in user tell which invoice ids exist. Undo before commit: `git checkout -- app/handlers/invoices.py tests/test_invoices.py`, which discards the uncommitted work.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` before the change → Ran 6 tests, OK.
  - V2: same command after the change → Ran 12 tests, OK.
  - V3: same command repeated 3 times → each Ran 12 tests, OK.
  - V4: wrong version with the `require_owner` call removed → FAILED (failures=2): `test_other_user_is_forbidden`, `test_each_outcome_writes_exactly_one_event`.
  - V5: wrong version with the forbidden-path log removed → FAILED (failures=1): `test_each_outcome_writes_exactly_one_event`.
  - V6: wrong version with `except` narrowed to `KeyError` → FAILED (errors=4): `test_non_integer_id_is_not_found`, `test_each_outcome_writes_exactly_one_event`.
- **Reviewed:** plumb-reviewer agent on claude-haiku-5-5 at low effort, as the project's `plumb agents:` line sets. Verdict: approve with suggestions, on commit `d7499b8`. Nothing was fixed and there were no disputes. It re-ran the suite and found the same 12 passing. It did not re-run my wrong versions.
- **Unchecked:**
  - Branch coverage was not measured; no coverage tool is installed.
  - Test order was not shuffled.
  - No route is registered, so the handler is not reachable over HTTP.
  - Concurrency and large data were not exercised; it is a single primary-key lookup.
- **Suggestions:**
  1. The 403/404 split lets any signed-in user probe which invoice ids exist. Returning 404 for both would close it; `orders.get_order` has the same leak.
  2. `SELECT *` returns every column, for this handler and `list_invoices`. Returning only the fields a client needs would follow the charter's exposure rule.
  3. `int(" 5 ")` resolves to invoice 5. It is harmless, but a strict-id test would pin the contract if you want one.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..72df733 100644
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
+    try:
+        invoice_id = int(request.params["id"])
+    except (KeyError, ValueError):
+        log.event("invoice.get", user_id=request.user_id, outcome="not_found")
+        raise NotFound()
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
index ed8f9c6..54136fd 100644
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
 
 
@@ -13,3 +16,58 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+
+class GetInvoiceHandlerTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.invoice_id = store.create_invoice(self.conn, 1, 1, 500, "2026-01-01")
+
+    def get(self, request):
+        """Runs get_invoice and returns (response or None, the log events it wrote)."""
+        err = io.StringIO()
+        resp = None
+        with contextlib.redirect_stderr(err):
+            try:
+                resp = invoices.get_invoice(self.conn, request)
+            except (Forbidden, NotFound):
+                pass
+        events = [json.loads(line) for line in err.getvalue().splitlines()]
+        return resp, events
+
+    def test_owner_can_read_invoice(self):
+        resp, _ = self.get(Request(1, {"id": str(self.invoice_id)}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body["amount_cents"], 500)
+        self.assertEqual(resp.body["issued_at"], "2026-01-01")
+
+    def test_other_user_is_forbidden(self):
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(self.conn, Request(2, {"id": str(self.invoice_id)}))
+
+    def test_missing_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(self.conn, Request(1, {"id": "9999"}))
+
+    def test_non_integer_id_is_not_found(self):
+        for bad in ("abc", "1.5", ""):
+            with self.subTest(id=bad), self.assertRaises(NotFound):
+                invoices.get_invoice(self.conn, Request(1, {"id": bad}))
+
+    def test_missing_id_param_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(self.conn, Request(1, {}))
+
+    def test_each_outcome_writes_exactly_one_event(self):
+        cases = [
+            ("ok", Request(1, {"id": str(self.invoice_id)})),
+            ("forbidden", Request(2, {"id": str(self.invoice_id)})),
+            ("not_found", Request(1, {"id": "9999"})),
+            ("not_found", Request(1, {"id": "abc"})),
+        ]
+        for outcome, request in cases:
+            with self.subTest(outcome=outcome, id=request.params.get("id")):
+                _, events = self.get(request)
+                self.assertEqual(len(events), 1)
+                self.assertEqual(events[0]["event"], "invoice.get")
+                self.assertEqual(events[0]["outcome"], outcome)
```
