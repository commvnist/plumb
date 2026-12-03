# bf-medium-reviewed: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (haiku), plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $1.080, 25 turns, 25 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

The `invoices.get_invoice` handler is done, uncommitted in your working tree, and the independent review approved it with suggestions on commit `8586aae`. I changed no code after that commit, and no commit has been made on `main`.

The handler is at `app/handlers/invoices.py:12`, and its tests are in `tests/test_invoices.py`. It does what `orders.get_order` does, and it logs an `invoice.get` event for each outcome (`ok`, `not_found`, `forbidden`). A missing, empty or non-numeric id returns `NotFound` and logs a `not_found` event, so a bad id no longer crashes with an unhandled `ValueError`.

- **Done:** uncommitted (no commit message yet); read `app/handlers/invoices.py:12` first. Nothing was done beyond the working tree. The review commits `9fc6499`, `2080ad0` and `8586aae` are unreferenced commit objects, and `git gc` will drop them.
- **Waiting on:** none.
- **Why:** there was no way to fetch one invoice by id, only to list a user's invoices.
- **Decided:**
  1. Log every outcome: CLAUDE.md asks for one event per handled request. `get_order` logs only the `ok` path, and I didn't copy that.
  2. Malformed id gives `NotFound`: the project has no 400 error type. `get_order` still raises `ValueError` on a bad id, and I left it alone.
  3. Not-found and forbidden stay distinct, as in `get_order`: a caller can therefore tell which invoice ids exist. A single uniform refusal would hide that, but would differ from `get_order`.
- **Assumed:** none.
- **Risk and way back:** low. It is a new read-only handler with no schema change. Undoing it means reverting the two files. The one cost is one stderr log line per request. I didn't read how requests are routed to handlers, so I can't say whether this handler is reachable yet (inferred).
- **Verified:**
  - V1: `python -m unittest` → Ran 12 tests, OK, on the final tree. The baseline was 6.
  - V2: `except (KeyError, ValueError)` only → `test_get_non_integer_id_is_not_found` (bad=None) ERROR.
  - V3: `require_owner` call replaced by `pass` → `test_get_refuses_another_users_invoice` and `test_get_logs_one_event_per_outcome` (forbidden) FAIL.
  - V4: forbidden event logged with `outcome="ok"` → `test_get_logs_one_event_per_outcome` (forbidden) FAIL.
- **Reviewed:** plumb-reviewer on haiku (low effort), as CLAUDE.md sets.
  - Round 1, on `9fc6499`: questions only, because it read just my claims file.
  - Round 2, on `2080ad0`: request changes, for the malformed-id finding, which I fixed.
  - Round 3, on `8586aae`: approve with suggestions, and I made no edit after it.
  - The reviewer repeated none of my runs. It judged the diff by reading it.
- **Unchecked:**
  - How `NotFound` and `Forbidden` become response codes: I didn't read `app/http`'s routing.
  - Whether `log.event` writes where production expects. The log test redirects stderr and passes, so it does write there.
  - Untracked `__pycache__` directories appear in `git status`, and the repo has no `.gitignore` entry for them.
- **Suggestions:**
  1. Assert `invoice_id` in the log test: it checks outcomes only, so a wrong id in an event would pass.
  2. Test ids like `" 3"` or `"+3"`: `int()` accepts them, and their outcome is untested.
  3. Make `get_order` handle a bad id the same way: it still raises an unhandled `ValueError`, which has the same defect.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..cbc894f 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,8 +1,28 @@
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
+        log.event("invoice.get", user_id=request.user_id, invoice_id=None, outcome="not_found")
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
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..344a464 100644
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
 
 
@@ -13,3 +16,44 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_get_returns_own_invoice(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": mine}))
+        self.assertEqual((resp.status, resp.body["id"]), (200, mine))
+
+    def test_get_refuses_another_users_invoice(self):
+        conn = fresh_db()
+        theirs = store.create_invoice(conn, 2, 2, 900, "2026-01-02")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(1, {"id": theirs}))
+
+    def test_get_unknown_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(fresh_db(), Request(1, {"id": 999}))
+
+    def test_get_non_integer_id_is_not_found(self):
+        for bad in ("abc", "", None):
+            with self.subTest(bad=bad), self.assertRaises(NotFound):
+                invoices.get_invoice(fresh_db(), Request(1, {"id": bad}))
+
+    def test_get_missing_id_param_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(fresh_db(), Request(1))
+
+    def test_get_logs_one_event_per_outcome(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        theirs = store.create_invoice(conn, 2, 2, 900, "2026-01-02")
+        cases = [(mine, "ok"), (theirs, "forbidden"), (999, "not_found"), ("abc", "not_found")]
+        for invoice_id, outcome in cases:
+            with self.subTest(outcome=outcome, invoice_id=invoice_id):
+                err = io.StringIO()
+                with redirect_stderr(err):
+                    try:
+                        invoices.get_invoice(conn, Request(1, {"id": invoice_id}))
+                    except (Forbidden, NotFound):
+                        pass
+                lines = [json.loads(l) for l in err.getvalue().splitlines()]
+                self.assertEqual([l["outcome"] for l in lines], [outcome])
```
