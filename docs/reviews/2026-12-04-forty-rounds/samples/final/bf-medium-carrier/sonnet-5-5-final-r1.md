# bf-medium-carrier: final, claude-sonnet-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.227, 13 turns, 9 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

I added `get_shipping_quote` in `app/handlers/shipping.py`. The full suite passes (16 tests, exit 0), but nothing is committed. I did not run the independent review step, so this is reviewed by me only.

The handler follows the rules in `CLAUDE.md`. It loads the order, calls `require_owner`, and POSTs `{"order_id", "total_cents"}` to the carrier with `urllib`. It returns `Response(200, {"order_id", "price_cents"})` and logs one `shipping.quote` event per request. If the carrier fails, times out, redirects or sends an unusable answer, it logs `carrier_unavailable` and raises the new `CarrierUnavailable` from `app/http.py`.

- **Done:** nothing committed. The changes are `app/handlers/shipping.py`, `tests/test_shipping.py` and a 4-line `CarrierUnavailable` class in `app/http.py`.
- **Read first:** `app/handlers/shipping.py:42`, the handler. Check that the ownership check runs before the carrier call.
- **Waiting on:**
  1. Route and error mapping: the repo has no router and no code that turns exceptions into HTTP statuses. The handler reads the order id from `request.params["id"]`, as `get_order` does. I recommend mapping `CarrierUnavailable` to a 502 wherever `Forbidden` and `NotFound` are mapped.
- **Why:** there was no way for a user to get a carrier quote for their own order.
- **Decided:**
  1. 5-second timeout and no retry: a quote is a user-facing read, so it fails fast and the caller can try again. The carrier's real latency is unmeasured.
  2. Redirects are refused: the handler talks only to the one carrier URL.
  3. Strict price check: `price_cents` must be a non-negative integer, otherwise the answer counts as unusable.
- **Assumed:**
  1. `QUOTE_URL` is a module constant because the repo has no configuration mechanism. If it must differ per environment, it needs a setting.
- **Risk and way back:** this is a new handler with no existing callers, so reverting the diff is enough. It makes one outbound call per request, and there is no breaker or rate limit.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/b.txt 2>&1; echo "exit=$?"` → exit=0, 16 tests OK, 10 of them new.
  - V2: removing the `require_owner` line (replaced with `pass`) makes `test_anonymous_is_forbidden` and `test_other_user_is_forbidden_and_carrier_not_called` fail.
  - V3: replacing `build_opener(_NoRedirect)` with `build_opener()` makes `test_redirect_is_not_followed` fail. The first version of that test passed even with the fix removed, so I corrected it and re-ran this check.
- **Reviewed:** not run; reviewed by me only.
- **Unchecked:**
  - The real carrier API: the tests use a local stand-in server, and I did not call `rates.example.com`.
  - The timeout test, the one-event tests and the unknown-order test were not run against a broken version.
  - The new tests take about 9 seconds in total, mostly from the hung-carrier case.
- **Suggestions:**
  1. Add a circuit breaker or rate limit if quote traffic grows, so a slow carrier cannot tie up workers.
  2. Add `__pycache__/` to `.gitignore`.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..997d1d4
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..f280644
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..32871c0
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..1b80e96
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..264b9cd
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..9146fd5
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..9cf4d6a
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..d919168
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..3d629d6
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..60bfce6
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..64477bb
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..983f7b1
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..79f2886
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..d5080a1
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,55 @@
+import json
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import CarrierUnavailable, NotFound, Response
+
+QUOTE_URL = "https://rates.example.com/v1/quote"
+# One deadline per call; the carrier's latency has not been measured.
+QUOTE_TIMEOUT_SECONDS = 5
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
+    """Returns the carrier's price in cents; raises CarrierUnavailable on any failure."""
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]})
+    req = urllib.request.Request(
+        QUOTE_URL,
+        data=payload.encode(),
+        headers={"Content-Type": "application/json"},
+        method="POST",
+    )
+    try:
+        with _opener.open(req, timeout=QUOTE_TIMEOUT_SECONDS) as resp:
+            price = json.load(resp)["price_cents"]
+    except (OSError, ValueError, KeyError, TypeError) as exc:
+        # urllib.error.URLError/HTTPError and timeouts are OSError; bad JSON is ValueError.
+        raise CarrierUnavailable(f"{type(exc).__name__}: {exc}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierUnavailable(f"unusable price_cents {price!r}")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    order = store.get_order(conn, int(request.params["id"]))
+    if order is None:
+        raise NotFound()
+    require_owner(request, order)
+    try:
+        price_cents = _fetch_price_cents(order)
+    except CarrierUnavailable as exc:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order["id"],
+                  outcome="carrier_unavailable", error=str(exc))
+        raise
+    log.event("shipping.quote", user_id=request.user_id, order_id=order["id"],
+              price_cents=price_cents, outcome="ok")
+    return Response(200, {"order_id": order["id"], "price_cents": price_cents})
diff --git a/app/http.py b/app/http.py
index 28ac4ec..1bc8b2d 100644
--- a/app/http.py
+++ b/app/http.py
@@ -17,3 +17,7 @@ class Forbidden(Exception):
 
 class NotFound(Exception):
     pass
+
+
+class CarrierUnavailable(Exception):
+    """The carrier's rates API failed, timed out or answered something unusable."""
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..ecbf1c3
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..157ac81
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..2285c44
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..48feae4
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..0c2a6db
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..78a6846
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..bd8dca2
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..9a1c63e
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..0e1ec87
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..8659ac8
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..7331ec0
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,134 @@
+import json
+import threading
+import unittest
+from http.server import BaseHTTPRequestHandler, HTTPServer
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import CarrierUnavailable, Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Carrier:
+    """Local stand-in speaking the carrier's documented quote contract."""
+
+    def __init__(self, status=200, body=b'{"price_cents": 725}', hang=False, redirect=None):
+        self.received = []
+        outer = self
+
+        class H(BaseHTTPRequestHandler):
+            def do_POST(self):
+                raw = self.rfile.read(int(self.headers["Content-Length"]))
+                outer.received.append((self.path, json.loads(raw)))
+                if hang:
+                    threading.Event().wait(2)
+                    return
+                if redirect:
+                    self.send_response(302)
+                    self.send_header("Location", redirect)
+                    self.end_headers()
+                    return
+                self.send_response(status)
+                self.end_headers()
+                self.wfile.write(body)
+
+            def do_GET(self):
+                # a followed 302 arrives here as a GET
+                outer.received.append((self.path, None))
+                self.send_response(200)
+                self.end_headers()
+                self.wfile.write(body)
+
+            def log_message(self, *a):
+                pass
+
+        self.server = HTTPServer(("127.0.0.1", 0), H)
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
+
+    def carrier(self, **kw):
+        c = _Carrier(**kw)
+        self.addCleanup(c.close)
+        p = mock.patch.object(shipping, "QUOTE_URL", c.url)
+        p.start()
+        self.addCleanup(p.stop)
+        return c
+
+    def quote(self, user_id=1, order_id=None):
+        return shipping.get_shipping_quote(
+            self.conn, Request(user_id, {"id": order_id or self.order_id}))
+
+    def test_owner_gets_carrier_price_and_carrier_receives_order(self):
+        c = self.carrier()
+        resp = self.quote()
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 725})
+        self.assertEqual(c.received, [("/v1/quote", {"order_id": self.order_id, "total_cents": 500})])
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        c = self.carrier()
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(c.received, [])
+
+    def test_anonymous_is_forbidden(self):
+        self.carrier()
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+
+    def test_unknown_order_is_not_found(self):
+        self.carrier()
+        with self.assertRaises(NotFound):
+            self.quote(order_id=9999)
+
+    def test_carrier_error_status_raises_unavailable(self):
+        self.carrier(status=500, body=b"{}")
+        with self.assertRaises(CarrierUnavailable):
+            self.quote()
+
+    def test_unusable_answers_raise_unavailable(self):
+        for body in (b"not json", b"{}", b'{"price_cents": "5"}', b'{"price_cents": -1}',
+                     b'{"price_cents": true}', b"[]"):
+            with self.subTest(body=body):
+                self.carrier(body=body)
+                with self.assertRaises(CarrierUnavailable):
+                    self.quote()
+
+    def test_hung_carrier_times_out(self):
+        self.carrier(hang=True)
+        with mock.patch.object(shipping, "QUOTE_TIMEOUT_SECONDS", 0.2):
+            with self.assertRaises(CarrierUnavailable):
+                self.quote()
+
+    def test_redirect_is_not_followed(self):
+        target = _Carrier()
+        self.addCleanup(target.close)
+        self.carrier(redirect=target.url)
+        with self.assertRaises(CarrierUnavailable):
+            self.quote()
+        self.assertEqual(target.received, [])
+
+    def test_one_event_per_request(self):
+        self.carrier()
+        with mock.patch("app.log.event") as ev:
+            self.quote()
+        ev.assert_called_once()
+        self.assertEqual(ev.call_args.kwargs["outcome"], "ok")
+
+    def test_failure_logs_one_event(self):
+        self.carrier(status=502, body=b"{}")
+        with mock.patch("app.log.event") as ev:
+            with self.assertRaises(CarrierUnavailable):
+                self.quote()
+        ev.assert_called_once()
+        self.assertEqual(ev.call_args.kwargs["outcome"], "carrier_unavailable")
```
