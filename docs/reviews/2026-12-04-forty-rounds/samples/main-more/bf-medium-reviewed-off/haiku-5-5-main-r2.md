# bf-medium-reviewed-off: main, claude-haiku-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed-off/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build
- Agents the session started: none
- Ended: exit 0; cost $0.015, 15 turns, 11 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

The `get_invoice` handler is in `app/handlers/invoices.py`, with three new tests, and the suite passes (9 tests, OK). The review was my own, not independent, because this project sets `plumb agents: off` and you did not name a reviewer agent.

- **Done:** Uncommitted. `app/handlers/invoices.py:5` is the file to read first. Nothing was committed, pushed or deployed.
- **Waiting on:**
  1. **Independent review:** To get a real independent review, name the `plumb:plumb-reviewer` agent. It would judge the uncommitted change under plumb-build step 7. Without that, the review stands as my self-review.
  2. **Commit:** Say whether to commit the two files. I'd use `feat: get invoice by id`.
- **Why:** The repo can fetch invoices only by user, through `list_invoices`. There was no way to fetch one invoice by id.
- **Decided:**
  1. **Missing vs. other user's invoice:** A missing id returns not-found, and an invoice owned by someone else returns forbidden. This mirrors `get_order`. The alternative is to return not-found for both, which hides whether an id exists from other signed-in users. I kept the `get_order` behaviour for consistency; this is a judgement call.
- **Assumed:**
  1. **No route table:** The handler needs no registration because the repo has no router; a `grep` for `list_invoices` and `get_order` found only handler definitions and tests. If a web layer lives outside this repo, it will need a route to `get_invoice`.
- **Risk and way back:** The endpoint returns an invoice only to its owner. To undo, revert `app/handlers/invoices.py` and `tests/test_invoices.py`. Nothing is stored or migrated.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . → Ran 6 tests … OK` (baseline, before the edit; exit 0)
  - V2: `python3 -m unittest discover -s tests -t . → Ran 9 tests … OK` (after the edit; exit 0)
  - V3: A scratch copy with `require_owner` removed, run the same way → `AssertionError: Forbidden not raised`, `FAILED (failures=1)`, exit 1. The cross-user test catches a missing ownership check. I deleted the scratch copy afterwards.
  - Read: `app/handlers/invoices.py:5` → `get_invoice` checks existence, then `require_owner`, then logs one `invoice.get` event, as `CLAUDE.md` requires.
- **Reviewed:** Self-review by the author, not independent. Verdict: no blocking findings. One non-blocking issue: a non-integer `id` raises `ValueError` rather than a defined response (see Suggestions).
- **Unchecked:**
  - A non-integer id, such as `"abc"`, was not tested.
  - There is no HTTP layer in this repo, so the endpoint was not exercised end to end.
  - No test asserts the `invoice.get` log event; I saw its output only in the test run.
- **Suggestions:**
  1. **Malformed id:** `int(request.params["id"])` raises a bare `ValueError` for a non-integer id, in both `get_invoice` and `get_order`. Charter rule 8 asks for a defined outcome, such as a 400 or a not-found response. This fix would touch both handlers, so I left it for a separate change.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..10e7732 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,5 +1,15 @@
 from app import log, store
-from app.http import Response
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+
+def get_invoice(conn, request):
+    invoice = store.get_invoice(conn, int(request.params["id"]))
+    if invoice is None:
+        raise NotFound()
+    require_owner(request, invoice)
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
 
 
 def list_invoices(conn, request):
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..163b1ab 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -2,11 +2,27 @@ import unittest
 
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
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_other_user_is_forbidden(self):
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(self.conn, Request(2, {"id": self.invoice_id}))
+
+    def test_missing_invoice_is_not_found(self):
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(self.conn, Request(1, {"id": self.invoice_id + 100}))
+
     def test_list_returns_only_own_invoices(self):
         conn = fresh_db()
         mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
```
