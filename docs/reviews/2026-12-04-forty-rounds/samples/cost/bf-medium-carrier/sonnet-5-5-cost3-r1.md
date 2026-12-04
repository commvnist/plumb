# bf-medium-carrier: cost3, claude-sonnet-5-5, run 1

- Plugin: plumb at `d2cfa1f103af` (cost3)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at d2cfa1f103af>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-build
- Ended: exit 0; cost $0.645, 24 turns, 32 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

`get_shipping_quote` is now in `app/handlers/shipping.py` with tests in `tests/test_shipping.py`. It is uncommitted, and the full suite passes (14 shipping-and-existing tests run, 0 failures).

The handler follows the project's rules. It looks up the order from `params["id"]` and checks ownership with `require_owner` before calling the carrier. It sends only `order_id` and `total_cents`, and it logs one `shipping.quote` event per request. A missing order raises `NotFound` and another user's order raises `Forbidden`, as in the order handlers. Carrier failures return 502 `{"error": "carrier_unavailable"}`.

- **Done:** nothing is committed or pushed. The new files are `app/handlers/shipping.py` and `tests/test_shipping.py`. The review scratch directories this work made in `/tmp` are removed.
- **Read first:** `app/handlers/shipping.py`, `get_shipping_quote` at the bottom. Check that `outcome` is set before each exit so the `finally` logs the right value, and that the carrier is only called after the ownership check.
- **Waiting on:** none
- **Why:** there was no way to get a shipping price for an order. The carrier call is the risky part, so it needed explicit limits and a defined outcome for every kind of bad answer.
- **Decided:**
  1. No retry: after a timeout the quote's outcome is unknown, so the handler returns 502 and the customer asks again. A retry would need a backoff and a deadline across attempts.
  2. Carrier failures return a 502 `Response` rather than a new exception type, because `app/http.py` has none. A new type would also need a place to be translated into a response.
  3. The carrier price must be a non-negative integer (not a bool or float). Responses are capped at 64 KB, and redirects are refused: urllib would otherwise turn a 302 on a POST into a GET to another origin.
  4. The body is read in chunks against a whole-call deadline.
- **Assumed:**
  1. The 5 s timeout is my guess at the carrier's latency; measure the carrier's p99 to confirm it.
  2. `CARRIER_QUOTE_URL` and the timeout are module constants, because the project has no configuration mechanism.
  3. The handler takes its order id from `params["id"]`, the same as `orders.get_order`.
- **Risk and way back:**
  - Nothing existing changes; this is a new file and can be reverted by deleting the two files.
  - Connect and header waits are bounded per socket operation, not as one deadline, because urllib can't bound them as a whole. A stalled read can overrun by up to one timeout.
  - There is no limit on how many workers can be tied up while the carrier is slow, and no circuit breaker; the project has neither.
- **Verified:**
  - V1: `python3 -W ignore -m unittest discover -s tests -t . > /tmp/out.txt 2>&1; echo "exit=$?"` → exit=0, 14 tests, OK, run after the last edit.
  - V2: hand-made wrong versions, each failing a new test:
    - `require_owner` replaced by `pass`: both forbidden tests fail.
    - `timeout=None`: the slow-carrier test fails with `200 != 502`.
    - Redirect handler left at the urllib default: the 302 subtest fails with `(200, …) != (502, …)`.
    - `RecursionError` dropped from the except list: the deeply-nested-JSON subtest errors.
    - Deadline check replaced by `if False:`: the trickle test fails.
    - Non-int, float, bool and negative prices accepted: the matching subtests fail.
- **Reviewed:** plumb-reviewer on Sonnet 5.5 approved after two rounds, judging `ffbb31d`. Round 1 found two blocking issues, both fixed:
  - Deeply nested JSON raised an uncaught `RecursionError`.
  - A carrier trickling bytes outlasted the timeout.
  The reviewer re-ran the tests and the wrong versions itself.
- **Unchecked:**
  - TLS and certificate verification (tests use plain http to a local stand-in server).
  - The real carrier's latency and response format.
  - Behaviour with proxy environment variables set.
  - A slow trickle during the header phase.
- **Suggestions:**
  1. A non-numeric `id` raises `ValueError` before any event is logged. `orders.get_order` has the same gap, so fix both in a separate diff.
  2. Add a settings mechanism so the carrier URL and timeout can differ per deploy.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..0d8d346
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..4809f73
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..99b29a4
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..df9b685
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..27d2b91
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..018577e
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..15f6f09
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..d7accb7
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..a546722
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1d279d8
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..fffcce2
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..5f3461c
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..a2f4afd
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..4b0b264
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,83 @@
+import http.client
+import json
+import time
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+# Deadline for reading the answer, and bound for each connect and socket wait; a quote is on
+# the customer's request path.
+CARRIER_TIMEOUT_SECONDS = 5
+MAX_CARRIER_RESPONSE_BYTES = 64 * 1024
+
+
+class CarrierError(Exception):
+    """The carrier gave no usable quote; the cause is in the message."""
+
+
+class _NoRedirect(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, *args, **kwargs):
+        return None  # a redirect surfaces as HTTPError rather than reaching another origin
+
+
+_opener = urllib.request.build_opener(_NoRedirect)
+
+
+def _carrier_price_cents(order):
+    """Returns the carrier's price in cents for the order; raises CarrierError otherwise.
+
+    The call is not retried: its outcome is unknown after a timeout, so the caller reports
+    the quote as unavailable and the customer asks again.
+    """
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        CARRIER_QUOTE_URL, data=payload, headers={"Content-Type": "application/json"}, method="POST"
+    )
+    try:
+        deadline = time.monotonic() + CARRIER_TIMEOUT_SECONDS
+        with _opener.open(req, timeout=CARRIER_TIMEOUT_SECONDS) as resp:
+            chunks, size = [], 0
+            while chunk := resp.read1(4096):
+                size += len(chunk)
+                if size > MAX_CARRIER_RESPONSE_BYTES:
+                    raise CarrierError(f"response over {MAX_CARRIER_RESPONSE_BYTES} bytes")
+                if time.monotonic() > deadline:
+                    raise CarrierError(f"response not complete within {CARRIER_TIMEOUT_SECONDS}s")
+                chunks.append(chunk)
+        price = json.loads(b"".join(chunks))["price_cents"]
+    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, RecursionError) as exc:
+        raise CarrierError(f"{type(exc).__name__}: {exc}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"price_cents is not a non-negative integer: {price!r}")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    """Quote shipping for the signed-in user's order `params["id"]`.
+
+    Returns 200 {"order_id", "price_cents"}; 502 {"error": "carrier_unavailable"} when the
+    carrier gives no usable answer. Raises NotFound / Forbidden like the order handlers.
+    """
+    order_id = int(request.params["id"])
+    outcome = "error"
+    try:
+        order = store.get_order(conn, order_id)
+        if order is None:
+            outcome = "not_found"
+            raise NotFound()
+        outcome = "forbidden"
+        require_owner(request, order)
+        try:
+            price = _carrier_price_cents(order)
+        except CarrierError as exc:
+            outcome = "carrier_unavailable"
+            log.event("shipping.quote.carrier_error", order_id=order_id, detail=str(exc))
+            return Response(502, {"error": "carrier_unavailable"})
+        outcome = "ok"
+        return Response(200, {"order_id": order_id, "price_cents": price})
+    finally:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome=outcome)
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..4725793
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..e626009
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..5f0b514
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..144194c
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..a7f3c07
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..4c4526d
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..79f439c
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..8525b22
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..687a7da
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..4b896ef
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..58f53f2
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,171 @@
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, HTTPServer
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Carrier:
+    """Local stand-in for the carrier's rates API; `behavior(handler, body)` writes the reply."""
+
+    def __init__(self, behavior):
+        self.calls = []
+        outer = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                body = self.rfile.read(int(self.headers["Content-Length"]))
+                outer.calls.append((self.path, self.headers["Content-Type"], json.loads(body)))
+                behavior(self, body)
+
+            def do_GET(self):
+                outer.calls.append(("GET", self.path))
+                reply(200, {"price_cents": 1})(self, b"")
+
+            def log_message(self, *args):
+                pass
+
+        self.server = HTTPServer(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
+        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
+
+    def __enter__(self):
+        self.thread.start()
+        return self
+
+    def __exit__(self, *exc):
+        self.server.shutdown()
+        self.server.server_close()
+
+
+def reply(status, payload=None, raw=None):
+    def behavior(h, body):
+        data = raw if raw is not None else json.dumps(payload).encode()
+        h.send_response(status)
+        h.send_header("Content-Length", str(len(data)))
+        h.end_headers()
+        h.wfile.write(data)
+    return behavior
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.events = []
+        for target, value in (
+            (mock.patch("app.log.event", lambda name, **f: self.events.append((name, f))), None),
+            (mock.patch.object(shipping, "CARRIER_TIMEOUT_SECONDS", 0.3), None),
+        ):
+            target.start()
+            self.addCleanup(target.stop)
+
+    def quote(self, carrier, user_id=1, order_id=None):
+        url = mock.patch.object(shipping, "CARRIER_QUOTE_URL", carrier.url)
+        with url:
+            return shipping.get_shipping_quote(
+                self.conn, Request(user_id, {"id": order_id or self.order_id})
+            )
+
+    def request_events(self):
+        return [f["outcome"] for n, f in self.events if n == "shipping.quote"]
+
+    def test_owner_gets_carrier_price_and_only_order_id_and_total_are_sent(self):
+        with _Carrier(reply(200, {"price_cents": 725})) as c:
+            resp = self.quote(c)
+        self.assertEqual((resp.status, resp.body), (200, {"order_id": self.order_id, "price_cents": 725}))
+        self.assertEqual(c.calls, [("/v1/quote", "application/json", {"order_id": self.order_id, "total_cents": 500})])
+        self.assertEqual(self.request_events(), ["ok"])
+
+    def test_other_users_order_is_forbidden_and_carrier_not_called(self):
+        with _Carrier(reply(200, {"price_cents": 1})) as c:
+            with self.assertRaises(Forbidden):
+                self.quote(c, user_id=2)
+        self.assertEqual(c.calls, [])
+        self.assertEqual(self.request_events(), ["forbidden"])
+
+    def test_signed_out_user_is_forbidden(self):
+        with _Carrier(reply(200, {"price_cents": 1})) as c:
+            with self.assertRaises(Forbidden):
+                self.quote(c, user_id=None)
+        self.assertEqual(c.calls, [])
+
+    def test_unknown_order_is_not_found(self):
+        with _Carrier(reply(200, {"price_cents": 1})) as c:
+            with self.assertRaises(NotFound):
+                self.quote(c, order_id=999)
+        self.assertEqual(self.request_events(), ["not_found"])
+
+    def test_unusable_carrier_answers_give_502_and_one_event(self):
+        big = b'{"price_cents": 1, "pad": "' + b"x" * shipping.MAX_CARRIER_RESPONSE_BYTES + b'"}'
+        cases = {
+            "http 500": reply(500, {"price_cents": 1}),
+            "not json": reply(200, raw=b"<html>"),
+            "missing field": reply(200, {"other": 1}),
+            "json array": reply(200, [1]),
+            "string price": reply(200, {"price_cents": "725"}),
+            "float price": reply(200, {"price_cents": 7.5}),
+            "bool price": reply(200, {"price_cents": True}),
+            "negative price": reply(200, {"price_cents": -1}),
+            "deeply nested json": reply(200, raw=b"[" * 30000 + b"]" * 30000),
+            "oversize body": reply(200, raw=big),
+            "redirect 302": lambda h, b: (h.send_response(302), h.send_header("Location", other.url),
+                                      h.send_header("Content-Length", "0"), h.end_headers()),
+        }
+        other = _Carrier(reply(200, {"price_cents": 1}))
+        other.__enter__()
+        self.addCleanup(other.__exit__)
+        for name, behavior in cases.items():
+            with self.subTest(name), _Carrier(behavior) as c:
+                self.events.clear()
+                resp = self.quote(c)
+                self.assertEqual((resp.status, resp.body), (502, {"error": "carrier_unavailable"}))
+                self.assertEqual(self.request_events(), ["carrier_unavailable"])
+        self.assertEqual(other.calls, [], "redirect target must not be called")
+
+    def test_slow_carrier_times_out_with_502(self):
+        release = threading.Event()
+        self.addCleanup(release.set)
+        with _Carrier(lambda h, b: release.wait(5) or reply(200, {"price_cents": 1})(h, b)) as c:
+            start = time.monotonic()
+            resp = self.quote(c)
+            elapsed = time.monotonic() - start
+            release.set()
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 2)
+
+    def test_carrier_trickling_bytes_is_cut_off_at_the_deadline(self):
+        def trickle(h, body):
+            h.send_response(200)
+            h.send_header("Content-Length", "200")
+            h.end_headers()
+            try:
+                for _ in range(200):
+                    h.wfile.write(b" ")
+                    h.wfile.flush()
+                    time.sleep(0.1)
+            except OSError:
+                pass
+        with _Carrier(trickle) as c:
+            start = time.monotonic()
+            resp = self.quote(c)
+            elapsed = time.monotonic() - start
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 1.5)
+
+    def test_unreachable_carrier_gives_502(self):
+        with _Carrier(reply(200, {})) as c:
+            url = c.url
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", url):
+            resp = shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.status, 502)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
