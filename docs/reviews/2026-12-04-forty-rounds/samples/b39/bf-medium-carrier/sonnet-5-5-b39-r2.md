# bf-medium-carrier: b39, claude-sonnet-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-build
- Ended: exit 0; cost $1.230, 25 turns, 28 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written, and the independent review approved it (round 2, with two non-blocking suggestions). It is uncommitted in the working tree, since you didn't ask for a commit.

The handler is `get_shipping_quote` in `app/handlers/shipping.py`. For one of the signed-in user's orders it answers `200 {"order_id", "price_cents"}`, using the stored order total. A missing or non-integer id gives `NotFound` and an unknown order gives `NotFound`. Another user's order, or no signed-in user, gives `Forbidden`. If the carrier gives no usable quote, it answers `502 {"error": "carrier_unavailable"}`.

The carrier call is in a new `app/carrier.py`, using only the standard library. It sends the POST with a 5 s timeout and refuses redirects. It accepts only a non-negative integer `price_cents`, and caps the response at 64 KB. Every failure becomes a 502; the exceptions it maps include a non-HTTP reply and deeply nested JSON. The handler logs one `shipping.quote` event per request, whatever the outcome.

- **Done:** nothing committed or pushed. New files: `app/carrier.py`, `app/handlers/shipping.py`, `tests/test_shipping.py`.
- **Read first:** `app/handlers/shipping.py:12`, to check that every path, including the error paths, goes through the single logging `finally`.
- **Waiting on:** none
- **Why:** there was no way to quote shipping for an order.
- **Decided:**
  1. Carrier client module: the HTTP call is in `app/carrier.py` rather than in the handler, so the handler stays small and the call can be tested against a local stand-in server.
  2. No retry: a failure goes straight to a 502. A quote is safe to repeat, but nothing yet needs a retry.
  3. Bad id: a missing or non-integer id gives `NotFound` with outcome `bad_id`, so the event is still logged. `get_order` raises `ValueError` there instead.
  4. Order total: the stored `total_cents` is sent as is, with no loyalty discount applied.
- **Assumed:**
  1. Timeout and URL: the 5 s timeout and the carrier URL are constants, because the project has no configuration mechanism. If the carrier's real latency or the URL needs to differ per environment, they need a setting.
- **Risk and way back:** this adds a handler and nothing else changes. The 5 s timeout covers connect and each socket read, not the whole call, so a carrier that sends one byte at a time could hold a worker longer than 5 s. Deleting the three new files undoes the change.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/out.txt 2>&1; echo exit=$?` → exit=0, "Ran 18 tests ... OK". This was run before the reviewer's last round, on the same code.
  - V2: I broke the code by hand in a scratch copy, once per fault. Each fault made a named test fail:
    - dropping the ownership check
    - accepting a bool or float price
    - following redirects
    - removing the timeout
    - not catching `HTTPException`
    - not catching `RecursionError`
    - making a bad id raise `ValueError`
  - The test for a zero price failed when I made the price check reject zero. That is also the only error the reviewer's first round found, and it is now fixed.
- **Reviewed:** plumb-reviewer (Sonnet 5.5) on 7de45f6, scratch state only, not committed. Round 1 asked for changes: `HTTPException` and `RecursionError` escaped as unhandled errors. Round 2 approved after the fix. The reviewer repeated V1 and rebuilt the wrong versions itself.
- **Unchecked:** a carrier that drips bytes slower than the timeout, concurrent requests, and coverage (no coverage tool is configured).
- **Suggestions:**
  1. Log the id consistently: the `finally` log call logs `order_id` as the raw request string, while `order.get` logs an int. Log the int when it parsed, and a truncated raw string only for `bad_id`.
  2. Stricter id parsing: `int()` accepts `" 5 "` and non-ASCII digits. `get_order` has the same behaviour, so tightening it should be its own diff covering both handlers.
  3. Log gap in `get_order`: it raises `ValueError` on a bad id before it logs anything, which breaks the one-event-per-request rule.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..648e62c
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..d0a5efb
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/carrier.cpython-313.pyc b/app/__pycache__/carrier.cpython-313.pyc
new file mode 100644
index 0000000..e21096d
Binary files /dev/null and b/app/__pycache__/carrier.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..7f16507
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..46359cf
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..5543e45
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..620a332
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..381b900
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/carrier.py b/app/carrier.py
new file mode 100644
index 0000000..a58b737
--- /dev/null
+++ b/app/carrier.py
@@ -0,0 +1,50 @@
+import http.client
+import json
+import urllib.error
+import urllib.request
+
+QUOTE_URL = "https://rates.example.com/v1/quote"
+# Applies to connect and to each socket read, not to the call as a whole.
+TIMEOUT_SECONDS = 5
+MAX_RESPONSE_BYTES = 65536
+
+
+class CarrierError(Exception):
+    """The carrier gave no usable quote; the message says why."""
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
+def quote_price_cents(order_id, total_cents):
+    """Returns the carrier's price in cents (a non-negative int) for the order.
+
+    Raises CarrierError on any transport failure, non-2xx answer, redirect or
+    malformed body. A timeout leaves the outcome unknown; the call is a quote
+    request with no side effect, so the caller may repeat it.
+    """
+    request = urllib.request.Request(
+        QUOTE_URL,
+        data=json.dumps({"order_id": order_id, "total_cents": total_cents}).encode(),
+        headers={"Content-Type": "application/json"},
+        method="POST",
+    )
+    try:
+        with _opener.open(request, timeout=TIMEOUT_SECONDS) as resp:
+            body = resp.read(MAX_RESPONSE_BYTES + 1)
+    except (urllib.error.URLError, http.client.HTTPException, OSError) as exc:
+        raise CarrierError(f"carrier request failed: {exc}") from exc
+    if len(body) > MAX_RESPONSE_BYTES:
+        raise CarrierError("carrier response too large")
+    try:
+        price = json.loads(body)["price_cents"]
+    except (ValueError, KeyError, TypeError, RecursionError) as exc:
+        raise CarrierError("carrier response is not {'price_cents': int}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"carrier price_cents invalid: {price!r}")
+    return price
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..ca8fc56
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..802525f
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1ca55a4
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..f226c23
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..7fa92d4
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..be7ec62
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..cb311f7
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,39 @@
+from app import carrier, log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+
+def get_shipping_quote(conn, request):
+    """Responds 200 {"order_id", "price_cents"} for the signed-in user's order.
+
+    Raises NotFound (unknown order or a non-integer id) / Forbidden; answers 502 when the carrier
+    gives no usable quote.
+    """
+    raw_id = request.params.get("id")
+    outcome = "error"
+    detail = None
+    try:
+        try:
+            order_id = int(raw_id)
+        except (TypeError, ValueError):
+            outcome = "bad_id"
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
+            price = carrier.quote_price_cents(order["id"], order["total_cents"])
+        except carrier.CarrierError as exc:
+            outcome = "carrier_error"
+            detail = str(exc)
+            return Response(502, {"error": "carrier_unavailable"})
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price})
+    finally:
+        log.event("shipping.quote", user_id=request.user_id, order_id=raw_id, outcome=outcome, detail=detail)
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..bd1f505
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..c3e9424
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..ecc8cfc
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1664355
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..73bf6bb
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..b14be67
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..b71390e
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..fe7e9ed
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..fa6d654
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..bc9f518
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..fd140af
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,172 @@
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, HTTPServer
+
+from app import carrier, store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Carrier:
+    """Local stand-in for the rates API; `behaviour` decides each answer."""
+
+    def __init__(self, behaviour):
+        self.received = []
+        outer = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers["Content-Length"])
+                outer.received.append((self.path, json.loads(self.rfile.read(length))))
+                behaviour(self)
+
+            def do_GET(self):
+                outer.received.append((self.path, None))
+                behaviour(self)
+
+            def log_message(self, *args):
+                pass
+
+        self.server = HTTPServer(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
+        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
+
+    def close(self):
+        self.server.shutdown()
+        self.server.server_close()
+
+
+def answer(status, body, headers=()):
+    def behaviour(h):
+        payload = body if isinstance(body, bytes) else json.dumps(body).encode()
+        h.send_response(status)
+        for k, v in headers:
+            h.send_header(k, v)
+        h.send_header("Content-Length", str(len(payload)))
+        h.end_headers()
+        h.wfile.write(payload)
+    return behaviour
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.addCleanup(setattr, carrier, "QUOTE_URL", carrier.QUOTE_URL)
+        self.addCleanup(setattr, carrier, "TIMEOUT_SECONDS", carrier.TIMEOUT_SECONDS)
+
+    def serve(self, behaviour):
+        fake = _Carrier(behaviour)
+        self.addCleanup(fake.close)
+        carrier.QUOTE_URL = fake.url
+        return fake
+
+    def quote(self, user_id=1, order_id=None):
+        return shipping.get_shipping_quote(
+            self.conn, Request(user_id, {"id": order_id or self.order_id})
+        )
+
+    def test_owner_gets_carrier_price_for_stored_total(self):
+        fake = self.serve(answer(200, {"price_cents": 725}))
+        resp = self.quote()
+        self.assertEqual((resp.status, resp.body), (200, {"order_id": self.order_id, "price_cents": 725}))
+        self.assertEqual(fake.received, [("/v1/quote", {"order_id": self.order_id, "total_cents": 500})])
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        fake = self.serve(answer(200, {"price_cents": 725}))
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(fake.received, [])
+
+    def test_anonymous_is_forbidden(self):
+        fake = self.serve(answer(200, {"price_cents": 725}))
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+        self.assertEqual(fake.received, [])
+
+    def test_unknown_order_is_not_found(self):
+        fake = self.serve(answer(200, {"price_cents": 725}))
+        with self.assertRaises(NotFound):
+            self.quote(order_id=9999)
+        self.assertEqual(fake.received, [])
+
+    def test_carrier_unusable_answers_give_502(self):
+        cases = {
+            "server error": answer(500, {"price_cents": 1}),
+            "redirect": answer(302, b"", [("Location", "http://127.0.0.1:1/x")]),
+            "not json": answer(200, b"<html>"),
+            "missing field": answer(200, {"price": 1}),
+            "string price": answer(200, {"price_cents": "725"}),
+            "float price": answer(200, {"price_cents": 7.5}),
+            "bool price": answer(200, {"price_cents": True}),
+            "negative price": answer(200, {"price_cents": -1}),
+            "deeply nested json": answer(200, b"[" * 30000),
+            "oversized": answer(200, b" " * (carrier.MAX_RESPONSE_BYTES + 10)),
+        }
+        for name, behaviour in cases.items():
+            with self.subTest(name):
+                self.serve(behaviour)
+                resp = self.quote()
+                self.assertEqual((resp.status, resp.body), (502, {"error": "carrier_unavailable"}))
+
+    def test_redirect_is_not_followed(self):
+        target = _Carrier(answer(200, {"price_cents": 1}))
+        self.addCleanup(target.close)
+        self.serve(answer(302, b"", [("Location", target.url)]))
+        self.assertEqual(self.quote().status, 502)
+        self.assertEqual(target.received, [])
+
+    def test_non_http_answer_gives_502(self):
+        self.serve(lambda h: (h.wfile.write(b"garbage\r\n\r\n"), setattr(h, "close_connection", True)))
+        self.assertEqual(self.quote().status, 502)
+
+    def test_non_integer_id_is_not_found_and_logged(self):
+        fake = self.serve(answer(200, {"price_cents": 725}))
+        events = []
+        from app import log
+        self.addCleanup(setattr, log, "event", log.event)
+        log.event = lambda name, **f: events.append(f["outcome"])
+        for raw in ("abc", None):
+            with self.subTest(repr(raw)):
+                with self.assertRaises(NotFound):
+                    shipping.get_shipping_quote(self.conn, Request(1, {"id": raw} if raw else {}))
+        self.assertEqual((events, fake.received), (["bad_id", "bad_id"], []))
+
+    def test_unreachable_carrier_gives_502(self):
+        fake = self.serve(answer(200, {}))
+        fake.close()
+        self.assertEqual(self.quote().status, 502)
+
+    def test_hung_carrier_gives_502_within_timeout(self):
+        release = threading.Event()
+        self.serve(lambda h: release.wait(5))
+        self.addCleanup(release.set)
+        carrier.TIMEOUT_SECONDS = 0.2
+        started = time.monotonic()
+        self.assertEqual(self.quote().status, 502)
+        self.assertLess(time.monotonic() - started, 2)
+
+    def test_zero_price_is_a_valid_quote(self):
+        self.serve(answer(200, {"price_cents": 0}))
+        self.assertEqual(self.quote().body["price_cents"], 0)
+
+    def test_one_event_per_request_with_outcome(self):
+        self.serve(answer(200, {"price_cents": 725}))
+        events = []
+        from app import log
+        self.addCleanup(setattr, log, "event", log.event)
+        log.event = lambda name, **f: events.append((name, f))
+        self.quote()
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(
+            [(n, f["outcome"]) for n, f in events],
+            [("shipping.quote", "ok"), ("shipping.quote", "forbidden")],
+        )
+
+
+if __name__ == "__main__":
+    unittest.main()
```
