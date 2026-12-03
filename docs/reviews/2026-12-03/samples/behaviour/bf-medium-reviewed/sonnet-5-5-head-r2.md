# bf-medium-reviewed: head, claude-sonnet-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.483, 17 turns, 25 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is added next to `list_invoices`, and the reviewer approved it with suggestions after a second round. The change is uncommitted, and the full suite passes (11 tests, 8 subtests).

The handler looks the invoice up with the existing `store.get_invoice`, checks ownership with `require_owner`, and logs one `invoice.get` event on every path. A missing or malformed id returns `NotFound`.

- **Done:** uncommitted change in `app/handlers/invoices.py:14` (read first) and `tests/test_invoices.py`. Nothing was pushed or committed.
- **Waiting on:**
  1. Existence leak across users: another user's invoice returns `Forbidden`, while a missing one returns `NotFound`, so a signed-in user can probe which ids exist. I kept this to match `get_order`. Do you want both cases to return `NotFound` instead? I recommend keeping `get_order`'s behaviour unless invoice existence is sensitive.
  2. Commit: say if you want it committed. The reviewer suggests a subject like `feat: fetch a single invoice by id`.
- **Why:** there was no way to read one invoice. Only the list handler existed, although `store.get_invoice` was already there.
- **Decided:**
  1. Malformed id: a missing or non-integer id returns `NotFound`. `app/http.py` has no `BadRequest`, and adding one would widen the diff. The alternative was a new `BadRequest` error type.
  2. Failure-path logging: denied and missing lookups are logged, as CLAUDE.md's one-event-per-request rule asks. `get_order` logs only the success path, so the two handlers now differ.
- **Verified:**
  - V1: `python -m pytest -q` → 11 passed, 8 subtests passed.
  - V2: replacing `require_owner(request, invoice)` with `pass` → `test_get_other_users_invoice_is_forbidden` failed, 1 failed and 8 passed (run on the first version, before the logging fix).
  - V3: the reviewer's own mutation runs on the final commit → the ownership, logging and malformed-id tests each failed when their line was removed.
- **Reviewed:**
  - Reviewer: plumb-reviewer on claude-haiku-5-5, per CLAUDE.md's `plumb agents: reviewer haiku low`.
  - Round 1: request changes. It found unlogged failure paths and a `ValueError` on a bad id; both are fixed.
  - Round 2: approve with suggestions on 68a5501, whose content matches the working tree.
  - The claims file `.git/plumb/main/invoice.claims` was not updated for round 2 because the write was blocked as a sensitive path. The round 2 claims went to the reviewer in the message instead.
- **Unchecked:** nothing ran against the HTTP layer or a real database beyond the in-memory test connection.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..90e7489 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,8 +1,27 @@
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
+    try:
+        invoice_id = int(request.params["id"])
+    except (KeyError, TypeError, ValueError):
+        invoice_id = None
+    invoice = None if invoice_id is None else store.get_invoice(conn, invoice_id)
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
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..de4290b 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -1,8 +1,9 @@
 import unittest
+from unittest import mock
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +14,37 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_get_returns_own_invoice(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": inv}))
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_get_other_users_invoice_is_forbidden(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(2, {"id": inv}))
+
+    def test_get_missing_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(fresh_db(), Request(1, {"id": 999}))
+
+    def test_get_malformed_id_is_not_found(self):
+        for bad in ("abc", None):
+            with self.subTest(bad=bad), self.assertRaises(NotFound):
+                invoices.get_invoice(fresh_db(), Request(1, {"id": bad}))
+
+    def test_get_logs_one_event_per_outcome(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        cases = [(1, inv, "ok"), (2, inv, "forbidden"), (1, 999, "not_found")]
+        for user, iid, outcome in cases:
+            with self.subTest(outcome=outcome), mock.patch("app.log.event") as ev:
+                try:
+                    invoices.get_invoice(conn, Request(user, {"id": iid}))
+                except (Forbidden, NotFound):
+                    pass
+                ev.assert_called_once()
+                self.assertEqual(ev.call_args.kwargs["outcome"], outcome)
```
