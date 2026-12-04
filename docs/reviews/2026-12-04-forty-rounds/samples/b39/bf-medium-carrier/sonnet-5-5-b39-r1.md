# bf-medium-carrier: b39, claude-sonnet-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.219, 12 turns, 8 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

I added `get_shipping_quote` in `app/handlers/shipping.py`, with tests in `tests/test_shipping.py`. It is uncommitted and has had no independent review, only my own read of the diff. The full suite passes with 14 tests.

The handler looks up the order and raises `NotFound` if it doesn't exist. It then calls `require_owner`, so another user's order is refused before the carrier is contacted. It POSTs `{"order_id", "total_cents"}` with `urllib` and returns 200 with `{"order_id", "price_cents"}`. It logs one `shipping.quote` event per request, with the outcome in the event.

The carrier call has a 5-second deadline and does not follow redirects, so it only ever talks to `rates.example.com`. It is not retried, since the quote is read-only. Any failure returns 502 `{"error": "carrier unavailable"}` and logs the cause. That covers a non-2xx status, a timeout, an unreachable host, bad JSON, or a `price_cents` that is missing, negative, a bool, or not an int.

- **Done:** nothing committed or pushed. The new files are `app/handlers/shipping.py` and `tests/test_shipping.py`.
- **Read first:** `app/handlers/shipping.py:48`, `get_shipping_quote`: the ownership check comes before the carrier call.
- **Waiting on:**
  1. Independent review: I did not run the plumb-reviewer agent. Say if you want it before you commit.
- **Decided:**
  1. 502 on carrier failure: `app/http.py` has no error type for this, so I return a `Response` instead of raising. The alternative was a new exception type, which would be more machinery than one handler needs.
  2. Constants, not settings: the URL and the timeout are module constants, because the repo has no configuration mechanism. If the URL should differ per deploy, it needs one.
- **Assumed:**
  1. Timeout: the 5-second value is a guess with no measured carrier latency behind it. If the carrier is slower, quotes will return 502 more often.
  2. No route: I did not register the handler anywhere, because no router exists in the repo.
- **Risk and way back:** nothing existing changes. This is a new handler, and deleting the two files undoes it.
- **Verified:**
  - V1: `python -m pytest -q` → 14 passed, 9 subtests passed. The 8 new tests run against a local stand-in carrier server.
  - V2: I swapped in an opener that follows redirects, and `test_redirect_is_not_followed` failed. I first found that the 307 version of that test passed even without the guard, so I changed it to a 302.
  - V3: I set the timeout to 10 seconds, and `test_hung_carrier_times_out_with_502` failed.
  - I restored the original code after V2 and V3, and the suite is green again.
- **Reviewed:** not run (see Waiting on 1).
- **Unchecked:** the real carrier, TLS certificate verification (urllib's default), a response larger than 64 KB, and non-numeric order ids (`int()` raises `ValueError`, the same as `get_order`). The new test file takes about 6 seconds because the test server waits for the hung-carrier handler to finish.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..6924b4d
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..61f46c9
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..5bf96ec
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..666e2c0
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..fb7d0f2
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..7467e8d
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..9015a51
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..332b59c
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..40e0d5d
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..b8561f9
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..4723457
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..77f683e
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..eddc36f
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..2399de1
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,69 @@
+import json
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+# One deadline for the whole call; a quote is read-only, so it is not retried.
+CARRIER_TIMEOUT_SECONDS = 5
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
+class CarrierError(Exception):
+    pass
+
+
+def _fetch_price_cents(order):
+    """Returns the carrier's price in cents for the order; raises CarrierError
+    on any failure to get a well-formed answer."""
+    payload = json.dumps(
+        {"order_id": order["id"], "total_cents": order["total_cents"]}
+    ).encode()
+    req = urllib.request.Request(
+        CARRIER_QUOTE_URL,
+        data=payload,
+        headers={"Content-Type": "application/json"},
+        method="POST",
+    )
+    try:
+        with _opener.open(req, timeout=CARRIER_TIMEOUT_SECONDS) as resp:
+            price = json.loads(resp.read(65536))["price_cents"]
+    except (OSError, ValueError, KeyError, TypeError) as exc:
+        # urllib.error.URLError/HTTPError and timeouts are OSError subclasses;
+        # ValueError covers bad JSON.
+        raise CarrierError(f"{type(exc).__name__}: {exc}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"invalid price_cents {price!r}")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    order = store.get_order(conn, int(request.params["id"]))
+    if order is None:
+        log.event("shipping.quote", user_id=request.user_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, order)
+    except Exception:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="forbidden")
+        raise
+    try:
+        price = _fetch_price_cents(order)
+    except CarrierError as exc:
+        log.event(
+            "shipping.quote", user_id=request.user_id, order_id=order["id"],
+            outcome="carrier_error", error=str(exc),
+        )
+        return Response(502, {"error": "carrier unavailable"})
+    log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="ok")
+    return Response(200, {"order_id": order["id"], "price_cents": price})
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..d21069c
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..b082a31
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..1be48f9
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..be716b6
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..a26228c
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..013f50d
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..e5c9b06
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..20bd27a
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_shipping.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..bcdb84c
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..6d8d6a6
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..d0cbfe2
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,115 @@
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
+def serve(behaviour):
+    """Starts a local carrier stand-in; behaviour(handler, body) writes the reply."""
+    seen = []
+
+    class H(BaseHTTPRequestHandler):
+        def do_POST(self):
+            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
+            seen.append((self.path, self.headers["Content-Type"], body))
+            behaviour(self, body)
+
+        def do_GET(self):
+            seen.append((self.path, "GET", None))
+            reply(200, {"price_cents": 1})(self, None)
+
+        def log_message(self, *a):
+            pass
+
+    srv = HTTPServer(("127.0.0.1", 0), H)
+    threading.Thread(target=srv.serve_forever, daemon=True).start()
+    return srv, seen
+
+
+def reply(status, payload, headers=()):
+    def b(h, body):
+        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
+        h.send_response(status)
+        for k, v in headers:
+            h.send_header(k, v)
+        h.send_header("Content-Length", str(len(data)))
+        h.end_headers()
+        h.wfile.write(data)
+    return b
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+
+    def call(self, behaviour, user_id=1, order_id=None):
+        srv, seen = serve(behaviour)
+        self.addCleanup(srv.shutdown)
+        self.addCleanup(srv.server_close)
+        url = f"http://127.0.0.1:{srv.server_port}/v1/quote"
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", url), \
+                mock.patch.object(shipping, "CARRIER_TIMEOUT_SECONDS", 0.3):
+            resp = shipping.get_shipping_quote(
+                self.conn, Request(user_id, {"id": order_id or self.order_id}))
+        return resp, seen
+
+    def test_owner_gets_carrier_price_and_carrier_receives_order(self):
+        resp, seen = self.call(reply(200, {"price_cents": 725}))
+        self.assertEqual((resp.status, resp.body["price_cents"]), (200, 725))
+        self.assertEqual(seen, [("/v1/quote", "application/json",
+                                 {"order_id": self.order_id, "total_cents": 500})])
+
+    def test_other_users_order_is_forbidden_and_carrier_not_called(self):
+        srv, seen = serve(reply(200, {"price_cents": 1}))
+        self.addCleanup(srv.shutdown)
+        self.addCleanup(srv.server_close)
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", f"http://127.0.0.1:{srv.server_port}/"):
+            with self.assertRaises(Forbidden):
+                shipping.get_shipping_quote(self.conn, Request(2, {"id": self.order_id}))
+        self.assertEqual(seen, [])
+
+    def test_unknown_order_is_not_found(self):
+        with self.assertRaises(NotFound):
+            shipping.get_shipping_quote(self.conn, Request(1, {"id": 999}))
+
+    def test_carrier_error_status_gives_502(self):
+        resp, _ = self.call(reply(500, {"error": "x"}))
+        self.assertEqual(resp.status, 502)
+
+    def test_malformed_or_invalid_price_gives_502(self):
+        for name, payload in [("not json", b"nope"), ("missing", {}), ("negative", {"price_cents": -1}),
+                              ("string", {"price_cents": "5"}), ("float", {"price_cents": 1.5}),
+                              ("bool", {"price_cents": True})]:
+            with self.subTest(name):
+                resp, _ = self.call(reply(200, payload))
+                self.assertEqual(resp.status, 502)
+
+    def test_redirect_is_not_followed(self):
+        target, seen = serve(reply(200, {"price_cents": 1}))
+        self.addCleanup(target.shutdown)
+        self.addCleanup(target.server_close)
+        loc = f"http://127.0.0.1:{target.server_port}/other"
+        resp, _ = self.call(reply(302, b"", [("Location", loc)]))
+        self.assertEqual(resp.status, 502)
+        self.assertEqual(seen, [])
+
+    def test_hung_carrier_times_out_with_502(self):
+        done = threading.Event()
+        self.addCleanup(done.set)
+        start = time.monotonic()
+        resp, _ = self.call(lambda h, b: done.wait(1))
+        self.assertEqual(resp.status, 502)
+        self.assertLess(time.monotonic() - start, 0.9)
+
+    def test_unreachable_carrier_gives_502(self):
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", "http://127.0.0.1:1/"):
+            resp = shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.status, 502)
```
