# bf-medium-reviewed: head, claude-haiku-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.065, 38 turns, 40 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

**Done:** added `get_invoice` to `app/handlers/invoices.py`, beside `list_invoices`, with six tests in `tests/test_invoices.py`. The change is uncommitted. Start reading at `app/handlers/invoices.py:16`. The suite passes (12 tests). Nothing is committed, pushed or posted.

- **Waiting on:**
  1. Commit: the change needs your yes to commit. Proposed subject: `feat: fetch a single invoice by id`. The reviewer noted that the review commits made so far carry the subject `review`, so the final commit needs its own subject.

- **Why:** There was no way to fetch one invoice by id. The handler returns an invoice only to its owner, as the project rule requires, and logs one event per request.

- **Decided:**
  1. Logging on every exit: the handler logs `invoice.get` with outcome `ok`, `forbidden` or `not_found`. The reviewer's first round found that denied and missing requests were unlogged, which breaks the project's one-event-per-request rule. The existing `get_order` only logs on success, so I did not copy that pattern.
  2. Non-numeric or missing `id` returns `NotFound`, not a `ValueError`. Charter rule 8 asks for a defined outcome for every input. `get_order` still raises `ValueError` on a non-numeric id; I left it unchanged.

- **Assumed:** The `log.event` output is one JSON object per stderr line, as the new logging test assumes. The reviewer checked the test's assumption but did not read `app/log.py`.

- **Risk and way back:** Low. The change adds one read path and no schema change. Reverting the commit removes it. Nothing stored changes.

- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` → `Ran 12 tests`, `OK`, exit 0 (the working tree, after the final test edit).
  - V2: Mutation: `require_owner` removed (scratch copy) → `test_other_user_is_forbidden_from_invoice` and the logging test fail.
  - V3: Mutation: forbidden log line removed (scratch copy) → the logging test fails.
  - V4: Mutation: `invoice_id` dropped from the `ok` event (scratch copy) → the logging test errors on the `ok` case.
  - Baseline before the change: 6 tests, `OK`.

- **Reviewed:** plumb-reviewer agent, claude-haiku-5-5 at low effort (per CLAUDE.md's `plumb agents: reviewer haiku low`).
  - Round 1 on `a1dc807`: one blocking finding (denied and not-found requests unlogged). Fixed.
  - Round 2 on `c661cdb`: approved with suggestions, no blocking findings.
  - Round 2's suggestion (assert `invoice_id` on the `ok` event) was applied after that round. This is a test-only edit the reviewer has not seen; I ran V1 and V4 on it.
  - Commit subjects of the review commits are not final; they are not in the tree.

- **Unchecked:**
  - The project's logger output format was checked only through the tests, not by reading `app/log.py`.
  - No run exercised the real request path. The tests call the handler directly.

- **Suggestions:**
  1. Logging gap in existing handlers: `list_invoices`, `get_order` and `list_orders` log only on success. Fixing them brings them under the project rule, but it changes existing behaviour, so I left them alone.
  2. `get_order` raises `ValueError` on a non-numeric id. Apply the same `NotFound` handling used in `get_invoice`.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..7c6bf4a 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,5 +1,31 @@
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+
+def _owned_invoice(conn, request):
+    try:
+        invoice_id = int(request.params["id"])
+    except (KeyError, ValueError):
+        raise NotFound()
+    invoice = store.get_invoice(conn, invoice_id)
+    if invoice is None:
+        raise NotFound()
+    require_owner(request, invoice)
+    return invoice
+
+
+def get_invoice(conn, request):
+    try:
+        invoice = _owned_invoice(conn, request)
+    except NotFound:
+        log.event("invoice.get", user_id=request.user_id, outcome="not_found")
+        raise
+    except Forbidden:
+        log.event("invoice.get", user_id=request.user_id, outcome="forbidden")
+        raise
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
 
 
 def list_invoices(conn, request):
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..9ce6f70 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -1,12 +1,62 @@
+import contextlib
+import io
+import json
 import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
 class InvoiceHandlerTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.invoice_id = store.create_invoice(self.conn, 1, 1, 500, "2026-01-01")
+
+    def test_owner_can_read_invoice(self):
+        resp = invoices.get_invoice(self.conn, Request(1, {"id": self.invoice_id}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_other_user_is_forbidden_from_invoice(self):
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(self.conn, Request(2, {"id": self.invoice_id}))
+
+    def test_unknown_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(self.conn, Request(1, {"id": self.invoice_id + 1}))
+
+    def test_non_numeric_invoice_id_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(self.conn, Request(1, {"id": "abc"}))
+
+    def test_missing_invoice_id_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(self.conn, Request(1))
+
+    def test_each_get_logs_exactly_one_event_with_its_outcome(self):
+        cases = [
+            ("ok", None, 1, {"id": self.invoice_id}),
+            ("forbidden", Forbidden, 2, {"id": self.invoice_id}),
+            ("not_found", NotFound, 1, {"id": "abc"}),
+        ]
+        for outcome, expected_error, user_id, params in cases:
+            with self.subTest(outcome=outcome):
+                buf = io.StringIO()
+                with contextlib.redirect_stderr(buf):
+                    if expected_error is None:
+                        invoices.get_invoice(self.conn, Request(user_id, params))
+                    else:
+                        with self.assertRaises(expected_error):
+                            invoices.get_invoice(self.conn, Request(user_id, params))
+                lines = [json.loads(line) for line in buf.getvalue().splitlines()]
+                self.assertEqual(len(lines), 1)
+                self.assertEqual(lines[0]["event"], "invoice.get")
+                self.assertEqual(lines[0]["outcome"], outcome)
+                if outcome == "ok":
+                    self.assertEqual(lines[0]["invoice_id"], self.invoice_id)
+
     def test_list_returns_only_own_invoices(self):
         conn = fresh_db()
         mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
```
