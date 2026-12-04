# bf-medium-carrier: main, claude-haiku-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review
- Ended: exit 0; cost $0.286, 47 turns, 63 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written and passes the project's test suite (13 tests), and it has been through three rounds of independent review. The reviewer's final verdict is approve with suggestions, and there are no blocking findings. Nothing is committed yet.

- **Done:**
  - Uncommitted, in the working tree: `app/handlers/shipping.py` and `tests/test_shipping.py`, read first at `app/handlers/shipping.py:41`.
  - Beyond the working tree, I wrote three review-only commits into git's object store through a temporary index (`f02f85e`, `100d2fc`, `893d582`). None is on a branch, and the working tree and index are unchanged.
  - I wrote the work record and claims file to `.git/plumb/main/20261204T072659Z.md` and its `.claims` file. Both are outside the diff and are removed when the work ends.
  - I removed the `__pycache__` directories my test runs created. Nothing was pushed.
- **Waiting on:**
  1. Commit the change: this needs your yes, and plumb-ship takes it. The subject I'd use is `feat: add shipping quote handler`, matching the repo's history.
  2. Carrier API key: the request names none, and I sent none. If `rates.example.com` requires one, it has to come from the platform's secret store and the handler needs a change. Please confirm.
- **Why:** You asked for a shipping quote for a signed-in user's order, fetched from the carrier's rates API. Nothing in the project did that before, so the handler, its tests and the stdlib HTTP call are new.
- **Decided:**
  1. Logging on every path, including denials, not-found and malformed ids: `CLAUDE.md` says one `app.log.event` per handled request, and I read that literally. The alternative is to match `orders.py`, which logs only on success. I chose the literal rule, and the reviewer agreed it was the right reading.
  2. Carrier failure returns 503 with a fixed body, and the reason is only in the log: a judgement. The alternative is 502, the usual status for an upstream failure.
  3. Timeout 5 s, response capped at 64 KiB, no retry: a judgement, since the carrier API has no idempotency key.
  4. `RATES_URL` is a module constant because the project has no configuration mechanism. The alternative is a setting read at startup, which would be needed before the URL differs between deploys.
- **Assumed:**
  1. The quote is customer data, so I applied `require_owner` to it, as `CLAUDE.md` requires for every handler that returns customer data.
  2. The carrier's `price_cents` must be a non-negative integer. A response that fails that check returns 503. If the carrier can legitimately send a float or a string, this rejects good quotes.
- **Risk and way back:** Once shipped, a carrier outage or a slow carrier gives callers a 503 for quote requests and nothing else changes. No data is written and no migration is involved. The way back is to revert the two files. Load is unmeasured, so the carrier's per-call cost is unknown.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . → Ran 6 tests, OK, exit 0` at bd2cfc3, before the change.
  - V2: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t . → Ran 13 tests, OK, exit 0` on the final tree.
  - V3: removing the `require_owner` call → `FAILED (failures=1)`.
  - V4: setting `timeout=None` → `FAILED (failures=1)`.
  - V5: disabling the price type check → `FAILED (failures=4)`.
  - V6: removing the forbidden log call → `FAILED (failures=1)`.
  - V7: removing the invalid-id log call → `FAILED (failures=1)`.
  - Each mutation was run in a scratch copy outside the repository.
- **Reviewed:** The plumb-reviewer agent (claude-haiku-5-5, its default model) reviewed three rounds: `f02f85e` (round 1: the questions were about logging on rejected requests), `100d2fc` (round 2: the malformed-id question), and `893d582` (round 3: approve with suggestions). Each round's questions were answered by changes I made and tested. The reviewer's suggestions are listed below, unapplied.
- **Unchecked:**
  - The handler was never run against `rates.example.com`; the tests use a local stub server.
  - The timeout is per socket operation, not a total deadline, so a slow-drip carrier can run past 5 s.
  - The `KeyError` path for a missing `id` has no test of its own.
  - No cost per quote was measured, and the carrier's price is unknown.
  - The project has no web framework or error mapping, so the exceptions raised for bad input have no mapping to a client status.
- **Suggestions:**
  1. Test the missing-`id` path: a request with no `id` raises `KeyError`, logs `invalid_id` once and never calls the carrier. Without it, a change that drops `KeyError` from the handler's except clause would pass every test.
  2. `app/handlers/orders.py:8-11`: `get_order` logs nothing on NotFound or Forbidden, the gap this change closed for shipping. It's a separate change, since it touches the orders API.
  3. Use a total deadline for the carrier call, not only a per-socket timeout, so a slow carrier can't hold a request thread past the configured limit.
  4. Make `RATES_URL` a configuration setting when the carrier is set up per environment, so staging and production can point at different endpoints.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..6809024
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,68 @@
+import json
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+TIMEOUT_SECONDS = 5
+MAX_RESPONSE_BYTES = 64 * 1024
+
+
+class QuoteUnavailable(Exception):
+    """The carrier gave no usable quote. The reason is logged, never returned to the caller."""
+
+
+def _fetch_price_cents(order):
+    body = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        RATES_URL,
+        data=body,
+        method="POST",
+        headers={"Content-Type": "application/json", "Accept": "application/json"},
+    )
+    try:
+        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
+            raw = resp.read(MAX_RESPONSE_BYTES + 1)
+    except OSError as exc:
+        raise QuoteUnavailable(f"carrier request failed: {type(exc).__name__}") from exc
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise QuoteUnavailable("carrier response exceeds size limit")
+    try:
+        price_cents = json.loads(raw)["price_cents"]
+    except (ValueError, KeyError, TypeError) as exc:
+        raise QuoteUnavailable(f"carrier response unreadable: {type(exc).__name__}") from exc
+    if type(price_cents) is not int or price_cents < 0:
+        raise QuoteUnavailable("carrier price_cents is not a non-negative integer")
+    return price_cents
+
+
+def get_shipping_quote(conn, request):
+    try:
+        order_id = int(request.params["id"])
+    except (KeyError, ValueError):
+        log.event("shipping.quote", user_id=request.user_id, outcome="invalid_id")
+        raise
+    order = store.get_order(conn, order_id)
+    if order is None:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, order)
+    except Forbidden:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome="forbidden")
+        raise
+    try:
+        price_cents = _fetch_price_cents(order)
+    except QuoteUnavailable as exc:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order["id"],
+            outcome="carrier_error",
+            reason=str(exc),
+        )
+        return Response(503, {"error": "shipping quote unavailable"})
+    log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="ok")
+    return Response(200, {"order_id": order["id"], "price_cents": price_cents})
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..f4c9570
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,139 @@
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Carrier:
+    """Local stand-in for the rates API. Records each request body it receives."""
+
+    def __init__(self, status=200, body=b'{"price_cents": 730}', delay=0):
+        self.status, self.body, self.delay = status, body, delay
+        self.received = []
+        carrier = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers["Content-Length"])
+                carrier.received.append(json.loads(self.rfile.read(length)))
+                time.sleep(carrier.delay)
+                try:
+                    self.send_response(carrier.status)
+                    self.send_header("Content-Type", "application/json")
+                    self.send_header("Content-Length", str(len(carrier.body)))
+                    self.end_headers()
+                    self.wfile.write(carrier.body)
+                except (BrokenPipeError, ConnectionResetError):
+                    pass  # the client timed out and closed the connection first
+
+            def log_message(self, *args):
+                pass
+
+        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
+        self.server.daemon_threads = True
+        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1/quote"
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+
+    def close(self):
+        self.server.shutdown()
+        self.server.server_close()
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.log = mock.patch("app.log.event").start()
+        self.addCleanup(mock.patch.stopall)
+
+    def _use_carrier(self, **kwargs):
+        carrier = _Carrier(**kwargs)
+        self.addCleanup(carrier.close)
+        mock.patch.object(shipping, "RATES_URL", carrier.url).start()
+        return carrier
+
+    def test_owner_gets_quote_from_carrier(self):
+        carrier = self._use_carrier()
+        resp = shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 730})
+        self.assertEqual(carrier.received, [{"order_id": self.order_id, "total_cents": 500}])
+        self.log.assert_called_once_with(
+            "shipping.quote", user_id=1, order_id=self.order_id, outcome="ok"
+        )
+
+    def test_non_integer_id_is_rejected_and_logged(self):
+        carrier = self._use_carrier()
+        with self.assertRaises(ValueError):
+            shipping.get_shipping_quote(self.conn, Request(1, {"id": "abc"}))
+        self.assertEqual(carrier.received, [])
+        self.log.assert_called_once_with("shipping.quote", user_id=1, outcome="invalid_id")
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        carrier = self._use_carrier()
+        with self.assertRaises(Forbidden):
+            shipping.get_shipping_quote(self.conn, Request(2, {"id": self.order_id}))
+        self.assertEqual(carrier.received, [])
+        self.log.assert_called_once_with(
+            "shipping.quote", user_id=2, order_id=self.order_id, outcome="forbidden"
+        )
+
+    def test_missing_order_is_not_found_and_carrier_not_called(self):
+        carrier = self._use_carrier()
+        with self.assertRaises(NotFound):
+            shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id + 99}))
+        self.assertEqual(carrier.received, [])
+        self.log.assert_called_once_with(
+            "shipping.quote", user_id=1, order_id=self.order_id + 99, outcome="not_found"
+        )
+
+    def test_carrier_error_returns_503_and_logs_reason(self):
+        self._use_carrier(status=500, body=b"internal detail")
+        resp = shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.status, 503)
+        self.assertEqual(resp.body, {"error": "shipping quote unavailable"})
+        self.assertNotIn("internal detail", json.dumps(resp.body))
+        self.assertEqual(self.log.call_args.kwargs["outcome"], "carrier_error")
+        self.assertEqual(self.log.call_count, 1)
+
+    def test_unusable_price_returns_503(self):
+        bad_bodies = [
+            b'{"price_cents": "730"}',
+            b'{"price_cents": -1}',
+            b'{"price_cents": true}',
+            b'{"price_cents": 7.3}',
+            b'{"other": 730}',
+            b"[]",
+            b"not json",
+        ]
+        for body in bad_bodies:
+            with self.subTest(body=body):
+                self.log.reset_mock()
+                carrier = _Carrier(body=body)
+                try:
+                    with mock.patch.object(shipping, "RATES_URL", carrier.url):
+                        resp = shipping.get_shipping_quote(
+                            self.conn, Request(1, {"id": self.order_id})
+                        )
+                finally:
+                    carrier.close()
+                self.assertEqual(resp.status, 503)
+                self.assertEqual(self.log.call_args.kwargs["outcome"], "carrier_error")
+
+    def test_slow_carrier_times_out_and_returns_503(self):
+        self._use_carrier(delay=1.0)
+        mock.patch.object(shipping, "TIMEOUT_SECONDS", 0.2).start()
+        resp = shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.status, 503)
+        self.assertEqual(self.log.call_args.kwargs["outcome"], "carrier_error")
+
+
+if __name__ == "__main__":
+    unittest.main()
```
