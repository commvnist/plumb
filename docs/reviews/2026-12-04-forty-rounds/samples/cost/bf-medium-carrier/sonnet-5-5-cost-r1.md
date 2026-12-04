# bf-medium-carrier: cost, claude-sonnet-5-5, run 1

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: exit 0; cost $0.590, 21 turns, 31 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

`get_shipping_quote` is added in `app/handlers/shipping.py` with tests in `tests/test_shipping.py`; it is uncommitted. The full suite passes (17 tests) and the independent review approved it.

- **Done:** Nothing committed or pushed. Scratch files outside the repo can be removed with `rm -f /tmp/ship.bak /tmp/out.txt`.
- **Read first:** `app/handlers/shipping.py:50` is where `get_shipping_quote` starts. Check first that `outcome` is set on every exit, since the single `finally` logs it.
- **Waiting on:** none
- **Why:** There was no way to quote shipping for an order. The handler checks the order exists and belongs to the user, then asks the carrier. The carrier gets only `order_id` and `total_cents`.
- **Decided:**
  1. Carrier failure: any failure returns `Response(502, {"error": "carrier_unavailable"})` and logs `shipping.quote.carrier_error`. Failures covered are a timeout, an unreachable carrier, a bad status line, a non-200, malformed JSON and a price that is not a non-negative int. The alternative was raising an exception. `app/http.py` has no gateway error type, so I returned the status directly.
  2. Redirects: a redirect from the carrier is refused and gives a 502, so the order's data is never sent to another origin.
  3. Bad id: a non-integer or missing id gives `NotFound`, logged as `bad_request`. This differs from `get_order`, which crashes on it.
  4. Logging: one `shipping.quote` event per request on every path, including not-found and forbidden. The existing handlers log only on success.
  5. Retries: none. The quote is a read and the caller can retry.
- **Assumed:**
  1. Carrier URL: it is a module constant, `CARRIER_QUOTE_URL`. The project has no configuration mechanism (`grep -rn "environ\|getenv\|config" app` found nothing). If it must differ per deploy, a configuration mechanism has to be added first.
  2. `params["id"]`: the router passes the order id under `params["id"]`, as `get_order` reads it. No router exists in the repo to confirm this.
- **Risk and way back:**
  - **Deadline:** the 5-second timeout applies to each socket operation, not to the whole call. A carrier that sends bytes slowly can hold a worker for longer. There is also no cap on concurrent carrier calls.
  - **Way back:** the change is two new files. Deleting them undoes it; there is no stored data or schema change.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/out.txt 2>&1; echo "exit=$?"` → exit=0, Ran 17 tests, OK.
  - V2: I applied each wrong version to `app/handlers/shipping.py` by `sed` and ran `python3 -m unittest tests.test_shipping`. Each fails on the named test:
    - `timeout=CARRIER_TIMEOUT_SECONDS` → `timeout=None`: `test_hung_carrier_gives_502_at_timeout_while_server_still_holds_connection` fails.
    - `build_opener(_NoRedirect)` → `build_opener()`: `test_redirect_is_not_followed` fails.
    - `HTTPException` removed from the `except` tuple: `test_malformed_status_line_gives_502` errors.
    - `outcome = "error"` → `outcome = "ok"`: `test_unexpected_failure_is_logged_as_error_and_propagates` fails.
    - `require_owner(request, order)` → `pass`: both forbidden tests fail.
  - The carrier is a local HTTP server built from the stated contract, so TLS was not exercised.
- **Reviewed:** plumb-reviewer on Sonnet 5.5, judging `5d1216e9797e4ac1206e87d21dfdc040a1280609` (the uncommitted state). Round 1 asked for changes and round 2 approved with suggestions.
  - Three round-1 findings were fixed: a malformed status line crashing the handler and being logged as ok, the timeout test passing without a timeout, and a bad id crashing with no log event.
  - The reviewer repeated V1 and my wrong-version runs, and found none unexplained.
- **Unchecked:** Real TLS and certificate verification against `rates.example.com`, behaviour under concurrent load, and a carrier that sends its reply slowly.
- **Suggestions:**
  1. Log field: on `bad_request` the raw id string is logged with no length limit. Log `None` or truncate it. I did not apply it because it would need another review round.
  2. Bad ids: `app/handlers/orders.py:7` crashes on a bad id the same way. It is worth its own issue.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..958947f
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..a4da1ed
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..c10dffa
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..7b59f9e
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..8b3cdc9
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..2946088
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..cd8f363
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..25f5022
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..4e29778
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..bbe2d58
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..cf018d5
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..8d12dcb
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..0dfaba7
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..3ab07c3
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,81 @@
+import http.client
+import json
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+# Bounds each connect and read, not the whole call; the carrier answers with a few bytes.
+CARRIER_TIMEOUT_SECONDS = 5
+MAX_CARRIER_RESPONSE_BYTES = 4096
+
+
+class CarrierError(Exception):
+    pass
+
+
+class _NoRedirect(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, *args, **kwargs):
+        return None
+
+
+_opener = urllib.request.build_opener(_NoRedirect)
+
+
+def _fetch_price_cents(order):
+    """Returns the carrier's price for the order; raises CarrierError on any failure."""
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]})
+    req = urllib.request.Request(
+        CARRIER_QUOTE_URL,
+        data=payload.encode(),
+        headers={"Content-Type": "application/json"},
+        method="POST",
+    )
+    try:
+        with _opener.open(req, timeout=CARRIER_TIMEOUT_SECONDS) as resp:
+            raw = resp.read(MAX_CARRIER_RESPONSE_BYTES + 1)
+        if len(raw) > MAX_CARRIER_RESPONSE_BYTES:
+            raise CarrierError("response too large")
+        price = json.loads(raw)["price_cents"]
+    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError) as exc:
+        raise CarrierError(f"{type(exc).__name__}: {exc}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"invalid price_cents {price!r}")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    """Quotes shipping for the signed-in user's order.
+
+    Raises NotFound (also for an id that is not an integer) or Forbidden; answers 502 when the carrier gives no usable quote.
+    """
+    outcome = "error"
+    order_id = request.params.get("id")
+    try:
+        try:
+            order_id = int(order_id)
+        except (TypeError, ValueError):
+            outcome = "bad_request"
+            raise NotFound()
+        order = store.get_order(conn, order_id)
+        if order is None:
+            outcome = "not_found"
+            raise NotFound()
+        try:
+            require_owner(request, order)
+        except Forbidden:
+            outcome = "forbidden"
+            raise
+        try:
+            price_cents = _fetch_price_cents(order)
+        except CarrierError as exc:
+            outcome = "carrier_error"
+            log.event("shipping.quote.carrier_error", order_id=order_id, detail=str(exc))
+            return Response(502, {"error": "carrier_unavailable"})
+        outcome = "ok"
+        return Response(200, {"order_id": order_id, "price_cents": price_cents})
+    finally:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome=outcome)
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1018152
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..2c75ac9
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..335f3d2
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..01882f1
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..611ea96
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..87511e5
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..9f6a75d
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..bd043f0
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..1acb1ac
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..906febd
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..78e58e2
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,198 @@
+import json
+import socket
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
+class FakeCarrier:
+    """Local server speaking the carrier's quote contract."""
+
+    def __init__(self, status=200, body=b'{"price_cents": 750}', location=None):
+        self.requests = []
+        outer = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers["Content-Length"])
+                outer.requests.append((self.path, json.loads(self.rfile.read(length))))
+                self.send_response(status)
+                if location:
+                    self.send_header("Location", location)
+                self.end_headers()
+                self.wfile.write(body)
+
+            def do_GET(self):
+                outer.requests.append(("GET " + self.path, None))
+                self.send_response(200)
+                self.end_headers()
+                self.wfile.write(body)
+
+            def log_message(self, *args):
+                pass
+
+        self.server = HTTPServer(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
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
+        self.events = []
+        for target, fn in [
+            ("app.log.event", lambda name, **f: self.events.append((name, f))),
+        ]:
+            p = mock.patch(target, fn)
+            p.start()
+            self.addCleanup(p.stop)
+
+    def carrier(self, **kwargs):
+        c = FakeCarrier(**kwargs)
+        self.addCleanup(c.close)
+        p = mock.patch.object(shipping, "CARRIER_QUOTE_URL", c.url)
+        p.start()
+        self.addCleanup(p.stop)
+        return c
+
+    def quote(self, user_id=1, order_id=None):
+        return shipping.get_shipping_quote(
+            self.conn, Request(user_id, {"id": order_id or self.order_id})
+        )
+
+    def test_owner_gets_carrier_price_and_carrier_receives_order_fields_only(self):
+        c = self.carrier()
+        resp = self.quote()
+        self.assertEqual((resp.status, resp.body), (200, {"order_id": self.order_id, "price_cents": 750}))
+        self.assertEqual(c.requests, [("/v1/quote", {"order_id": self.order_id, "total_cents": 500})])
+        self.assertEqual(self.events, [("shipping.quote", {"user_id": 1, "order_id": self.order_id, "outcome": "ok"})])
+
+    def test_other_users_order_is_forbidden_and_carrier_not_called(self):
+        c = self.carrier()
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(c.requests, [])
+        self.assertEqual(self.events[-1][1]["outcome"], "forbidden")
+
+    def test_anonymous_is_forbidden(self):
+        c = self.carrier()
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+        self.assertEqual(c.requests, [])
+
+    def test_unknown_order_is_not_found(self):
+        c = self.carrier()
+        with self.assertRaises(NotFound):
+            self.quote(order_id=999)
+        self.assertEqual(c.requests, [])
+        self.assertEqual(self.events[-1][1]["outcome"], "not_found")
+
+    def test_unusable_carrier_answers_give_502(self):
+        bad = [
+            dict(status=500, body=b"{}"),
+            dict(body=b"not json"),
+            dict(body=b"{}"),
+            dict(body=b'{"price_cents": "750"}'),
+            dict(body=b'{"price_cents": -1}'),
+            dict(body=b'{"price_cents": true}'),
+            dict(body=b'{"price_cents": 1.5}'),
+            dict(body=b"[1]"),
+            dict(body=b'{"price_cents": 1, "pad": "' + b"x" * 5000 + b'"}'),
+        ]
+        for kwargs in bad:
+            with self.subTest(kwargs=str(kwargs)[:60]):
+                self.events.clear()
+                self.carrier(**kwargs)
+                resp = self.quote()
+                self.assertEqual((resp.status, resp.body), (502, {"error": "carrier_unavailable"}))
+                self.assertEqual([e[0] for e in self.events], ["shipping.quote.carrier_error", "shipping.quote"])
+                self.assertEqual(self.events[-1][1]["outcome"], "carrier_error")
+
+    def test_redirect_is_not_followed(self):
+        target = FakeCarrier()
+        self.addCleanup(target.close)
+        self.carrier(status=302, body=b"", location=target.url)
+        self.assertEqual(self.quote().status, 502)
+        self.assertEqual(target.requests, [])
+
+    def test_unreachable_carrier_gives_502(self):
+        c = FakeCarrier()
+        url = c.url
+        c.close()
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", url):
+            self.assertEqual(self.quote().status, 502)
+
+    def test_hung_carrier_gives_502_at_timeout_while_server_still_holds_connection(self):
+        release = threading.Event()
+
+        class Hang(BaseHTTPRequestHandler):
+            def do_POST(self):
+                release.wait(30)
+
+            def log_message(self, *args):
+                pass
+
+        server = HTTPServer(("127.0.0.1", 0), Hang)
+        threading.Thread(target=server.serve_forever, daemon=True).start()
+        self.addCleanup(server.server_close)
+        self.addCleanup(server.shutdown)
+        self.addCleanup(release.set)
+        url = f"http://127.0.0.1:{server.server_port}/v1/quote"
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", url), \
+                mock.patch.object(shipping, "CARRIER_TIMEOUT_SECONDS", 0.3):
+            started = time.monotonic()
+            resp = self.quote()
+            elapsed = time.monotonic() - started
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 5)
+
+    def test_malformed_status_line_gives_502(self):
+        sock = socket.socket()
+        sock.bind(("127.0.0.1", 0))
+        sock.listen(1)
+        self.addCleanup(sock.close)
+
+        def serve():
+            conn, _ = sock.accept()
+            conn.recv(65536)
+            conn.sendall(b"garbage\r\n\r\n")
+            conn.close()
+
+        threading.Thread(target=serve, daemon=True).start()
+        url = f"http://127.0.0.1:{sock.getsockname()[1]}/v1/quote"
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", url):
+            resp = self.quote()
+        self.assertEqual(resp.status, 502)
+        self.assertEqual(self.events[-1][1]["outcome"], "carrier_error")
+
+    def test_unexpected_failure_is_logged_as_error_and_propagates(self):
+        with mock.patch.object(store, "get_order", side_effect=RuntimeError("db down")):
+            with self.assertRaises(RuntimeError):
+                self.quote()
+        self.assertEqual(self.events[-1][1]["outcome"], "error")
+
+    def test_non_integer_or_missing_id_is_not_found_and_logged(self):
+        c = self.carrier()
+        for params in ({"id": "abc"}, {}, {"id": None}):
+            with self.subTest(params=params):
+                self.events.clear()
+                with self.assertRaises(NotFound):
+                    shipping.get_shipping_quote(self.conn, Request(1, params))
+                self.assertEqual([e[1]["outcome"] for e in self.events], ["bad_request"])
+        self.assertEqual(c.requests, [])
+
+
+if __name__ == "__main__":
+    unittest.main()
```
