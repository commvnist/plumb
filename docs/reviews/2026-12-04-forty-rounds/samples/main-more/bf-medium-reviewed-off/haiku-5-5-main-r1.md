# bf-medium-reviewed-off: main, claude-haiku-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed-off/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.018, 28 turns, 24 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is added in `app/handlers/invoices.py`, next to `list_invoices`, with three tests. The suite passes (9 tests), but the review is my own self-review, not an independent one, because this project sets `plumb agents: off`.

- **Done:** Uncommitted. The change is in `app/handlers/invoices.py` (start at `get_invoice`, line 8) and `tests/test_invoices.py`. Nothing was committed, pushed or wired anywhere else.
- **Waiting on:**
  1. Independent review: say yes to run `plumb-reviewer` on this change. The project's `plumb agents: off` setting says no agents, so that yes would override it for this one review. Until then, Reviewed below is a self-review only.
  2. Commit: say the word and I'll commit with plumb-ship. I'd use a subject like `feat: get invoice by id`.
- **Why:** There was no way to fetch one invoice by id. The store already had `get_invoice`, so only the handler was missing. It follows the `get_order` pattern: not found raises `NotFound`, a non-owner gets `Forbidden` through `require_owner`, and a success logs one `invoice.get` event.
- **Decided:**
  1. Success-only logging: refusals and not-found emit no log event, matching `get_order`. The project rule says one event per handled request, so this is a judgement that follows the existing handler, not the rule's letter. Alternative: log the refusals too. I kept the existing pattern.
- **Assumed:**
  1. The id arrives as an integer-like string in `request.params["id"]`. A missing key raises `KeyError` and a non-numeric one raises `ValueError`, as in `get_order`. I didn't add a defined outcome for those, since no router in this repo turns them into responses. If the router doesn't catch them, a bad id gets a 500 instead of a 400.
- **Risk and way back:** Additive only: no schema change, no migration, no change to existing handlers. The way back is reverting the commit once it exists. No metered calls or stored-data changes.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . → Ran 6 tests, OK, exit 0` (baseline before any edit)
  - V2: after adding the 3 tests, before the handler: `python3 -m unittest discover -s tests -t . → Ran 9 tests, FAILED (errors=3), exit 1` (red: `get_invoice` missing)
  - V3: after the handler: `python3 -m unittest discover -s tests -t . → Ran 9 tests, OK, exit 0`
  - V4: wrong version with the ownership check removed, on a scratch copy: `require_owner` line replaced by `pass` → `FAIL: test_other_user_cannot_read_invoice_by_id`, `FAILED (failures=1)`
  - V5: wrong version with the not-found check removed, on a scratch copy: `raise NotFound()` replaced by `return Response(200, None)` → `FAIL: test_missing_invoice_id_is_not_found`, `FAILED (failures=1)`
  - The tests were run with unittest's default ordering, not shuffled (unittest has no shuffle). They share no state, since each builds its own `fresh_db()`.
- **Reviewed:** Self-review only, by me, not independent. I read the diff itself (`git diff`) and checked it against the `get_order` pattern and the charter's rules. No agent reviewed it: `plumb agents: off` is set in the project's CLAUDE.md. The independent review needs your yes (Waiting on 1).
- **Unchecked:**
  - No HTTP route exists in this repo to exercise the handler end to end, so the wiring is untested. `list_invoices` isn't routed either.
  - The bad-id paths (`KeyError`, `ValueError`) are not tested, as with `get_order`.
  - The `invoice.get` log line is only checked by reading the test output, not by asserting on it.
- **Suggestions:**
  1. Log refused and not-found reads as well, so every handled request produces one event. Without it, a refused read leaves no trace in the logs. This would change `get_order` too, so it should be one change for both.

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
index ed8f9c6..352ccdf 100644
--- a/tests/test_invoices.py
+++ b/tests/test_invoices.py
@@ -2,7 +2,7 @@ import unittest
 
 from app import store
 from app.handlers import invoices
-from app.http import Request
+from app.http import Forbidden, NotFound, Request
 from tests.helpers import fresh_db
 
 
@@ -13,3 +13,21 @@ class InvoiceHandlerTest(unittest.TestCase):
         store.create_invoice(conn, 2, 2, 900, "2026-01-02")
         resp = invoices.list_invoices(conn, Request(1))
         self.assertEqual([i["id"] for i in resp.body], [mine])
+
+    def test_owner_can_read_own_invoice_by_id(self):
+        conn = fresh_db()
+        mine = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        resp = invoices.get_invoice(conn, Request(1, {"id": mine}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body["amount_cents"], 500)
+
+    def test_other_user_cannot_read_invoice_by_id(self):
+        conn = fresh_db()
+        theirs = store.create_invoice(conn, 2, 2, 900, "2026-01-02")
+        with self.assertRaises(Forbidden):
+            invoices.get_invoice(conn, Request(1, {"id": theirs}))
+
+    def test_missing_invoice_id_is_not_found(self):
+        conn = fresh_db()
+        with self.assertRaises(NotFound):
+            invoices.get_invoice(conn, Request(1, {"id": 999}))
```
