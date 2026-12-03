# bf-medium-reviewed: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-reviewed/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (haiku)
- Ended: exit 0; cost $0.431, 15 turns, 18 tool calls

## Prompt

Add a handler to fetch a single invoice by id, next to list_invoices, and have it reviewed independently before you report back.

## Final reply

`get_invoice` is added in `app/handlers/invoices.py` next to `list_invoices`, with 5 new tests in `tests/test_invoices.py`. It is uncommitted and all 11 tests pass. The independent review found two real problems, and I fixed both and did not re-review the fixed code.

- **Done:** uncommitted change (suggested subject: `feat: get invoice by id`). Read `app/handlers/invoices.py:15` first.
- **Waiting on:** 1. Commit: say if you want it committed. 2. Whether to make an invoice id that belongs to someone else return `NotFound` instead of `Forbidden` (see Suggestions).
- **Why:** there was no way to fetch a single invoice; `store.get_invoice` already existed with no handler on top of it.
- **Decided:**
  1. Ownership check: the handler follows `get_order` and uses `require_owner`, as CLAUDE.md requires. It returns `Forbidden` for another user's invoice.
  2. Bad ids: a missing, non-integer or unknown id returns `NotFound`. The alternative was a separate "bad request" error, but `app/http.py` has none, so I judged it not worth adding.
  3. Logging: the handler logs one `invoice.get` event on every path, with outcome `ok`, `forbidden` or `not_found`. This is what the reviewer found missing, per CLAUDE.md's logging rule.
- **Assumed:** 4. Routing: no HTTP layer exists in the repo, so how `Forbidden` and `NotFound` map to status codes is outside this diff.
- **Risk and way back:** a new handler with no callers yet and no schema change. Reverting the commit removes it.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` → `Ran 11 tests ... OK`.
  - V2: I put back the first version of the handler, without id validation or refusal logging, and re-ran the suite → `FAILED (failures=1, errors=4)`. The failures are the malformed-id tests and the `not_found` and `forbidden` log checks, so the new tests catch those breaks.
  - V3: I earlier removed `require_owner` from the handler → `test_get_other_users_invoice_is_forbidden` failed. That was against the first version, so I did not re-run it on the final code.
- **Reviewed:** `plumb:plumb-reviewer` on haiku at low effort, per CLAUDE.md, judged the uncommitted diff before the fixes and returned "request changes" with two blocking findings. Its report also says it could not start an agent itself and that its review was done in-session. It was nonetheless a separate agent that saw only the diff and your request, so I count it as independent. I fixed both blocking findings, and no reviewer has seen the fixed code.
- **Unchecked:** HTTP status mapping, since there is no routing layer. The `get_order` handler has the same two gaps and I left it alone because it is outside this request.
- **Suggestions:**
  1. Enumeration: a signed-in user can tell which invoice ids exist, because a missing id gives `NotFound` and someone else's gives `Forbidden`. Returning `NotFound` for both would close that; apply it to `get_order` too (low severity).
  2. Apply the same bad-id handling and refusal logging to `get_order`, as its own diff.

## Uncommitted diff

```diff
diff --git a/app/handlers/invoices.py b/app/handlers/invoices.py
index b051ebd..defd8fc 100644
--- a/app/handlers/invoices.py
+++ b/app/handlers/invoices.py
@@ -1,8 +1,32 @@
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
+    invoice = _find(conn, request.params.get("id"))
+    if invoice is None:
+        log.event("invoice.get", user_id=request.user_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, invoice)
+    except Forbidden:
+        log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="forbidden")
+        raise
+    log.event("invoice.get", user_id=request.user_id, invoice_id=invoice["id"], outcome="ok")
+    return Response(200, invoice)
+
+
+def _find(conn, raw_id):
+    """The invoice for a client-supplied id, or None if the id is absent, not an integer, or unknown."""
+    try:
+        invoice_id = int(raw_id)
+    except (TypeError, ValueError):
+        return None
+    return store.get_invoice(conn, invoice_id)
diff --git a/tests/test_invoices.py b/tests/test_invoices.py
index ed8f9c6..2af8dd7 100644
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
 
 
@@ -13,3 +16,40 @@ class InvoiceHandlerTest(unittest.TestCase):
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
+    def test_get_malformed_or_absent_id_is_not_found(self):
+        conn = fresh_db()
+        for params in ({"id": "abc"}, {"id": None}, {}):
+            with self.subTest(params=params), self.assertRaises(NotFound):
+                invoices.get_invoice(conn, Request(1, params))
+
+    def _events(self, user_id, params, conn):
+        err = io.StringIO()
+        with contextlib.redirect_stderr(err), contextlib.suppress(Forbidden, NotFound):
+            invoices.get_invoice(conn, Request(user_id, params))
+        return [json.loads(line) for line in err.getvalue().splitlines()]
+
+    def test_get_logs_one_event_per_outcome(self):
+        conn = fresh_db()
+        inv = store.create_invoice(conn, 1, 1, 500, "2026-01-01")
+        cases = [(1, {"id": inv}, "ok"), (2, {"id": inv}, "forbidden"), (1, {"id": "x"}, "not_found")]
+        for user_id, params, outcome in cases:
+            with self.subTest(outcome=outcome):
+                events = self._events(user_id, params, conn)
+                self.assertEqual([e["outcome"] for e in events], [outcome])
```
