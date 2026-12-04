# bf-medium-carrier: r20, claude-sonnet-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Ended: exit 0; cost $2.306, 27 turns, 34 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

`get_shipping_quote` is in `app/handlers/shipping.py` and the independent reviewer approved it, with no blocking findings. The full suite passes (15 tests). Nothing is committed, and no route calls the handler yet because the repo has no router.

The handler looks up the order and runs `require_owner` before anything goes to the carrier. It then POSTs `{"order_id", "total_cents"}` to the rates API using only `urllib`, and returns 200 with `{"order_id", "price_cents"}`. A missing, malformed or unknown order id raises `NotFound`. If the carrier fails or returns something unusable, the handler returns 502 with `{"error": "carrier_unavailable"}` and logs a `shipping.quote` event with `outcome="carrier_error"`. The carrier call is in `app/carrier.py`. It has a 5 second whole-call deadline, a cap of 8 concurrent calls, a 4096-byte reply limit, no redirects, and `price_cents` must be an integer of 0 or more.

- **Done:** uncommitted: new files `app/handlers/shipping.py`, `app/carrier.py` and `tests/test_shipping.py`. Nothing was taken beyond the working tree.
  1. Leftovers: the review's claims file and some scratch files remain and need your approval to remove. Clear them with `rm -rf .git/plumb /tmp/slot_probe.py /tmp/carrier.bak /tmp/ship.bak`. The `__pycache__` directories test runs created are untracked and can be removed with `find . -name __pycache__ -not -path "./.git/*" -exec rm -rf {} +`. The three unreachable review commits (`b5b1ca7`, `ee65e28`, `9bbede0`) disappear at the next `git gc`.
- **Read first:** `app/carrier.py:28`, where `request_quote` enforces the deadline and the concurrency cap. Judge first whether releasing the caller while the worker thread finishes is acceptable.
- **Waiting on:** none.
- **Why:** without this, a signed-in user has no way to get a shipping price for an order. The ownership check keeps users out of each other's orders, and the bounded carrier call keeps a slow carrier from tying up request workers.
- **Decided:**
  1. Constants, not settings: the URL, the 5s deadline and the 8-call cap are module constants in `app/carrier.py`. The repo has no settings mechanism.
  2. No retry, no circuit breaker: the repo has no breaker, and a retry would double load on a degraded carrier. The concurrency cap fails fast instead.
  3. 502 through `Response`: `app/http.py` has no error type for an upstream failure, so the handler returns the status directly.
- **Assumed:**
  1. Denied requests unlogged: a request ending in `NotFound` or `Forbidden` logs no event, matching `orders.get_order`. If "one event per request" should cover those, both handlers need the same change, as its own diff.
- **Risk and way back:** each quote, once a route exists, makes one outbound call to the carrier, so spend and latency track quote traffic. Deleting the three new files fully undoes the change. No stored data is touched.
- **Verified:**
  1. V1: `python3 -m unittest discover -s tests -t .` before any edit → Ran 6 tests, OK.
  2. V2: `python3 -B -m unittest discover -s tests -t .` on the final state → Ran 15 tests, OK.
  3. V3: with `build_opener(_RefuseRedirects)` changed to `build_opener()`, `python3 -m unittest tests.test_shipping` → FAIL `test_redirect_is_not_followed`. My first redirect test passed under this mutation, so I rewrote it.
  4. V4: with the `require_owner` line removed, the same command → FAIL on both ownership tests.
  5. V5: with the join timeout raised to 30s and the per-read deadline check removed → FAIL `test_dripping_carrier_is_cut_off_at_the_deadline`.
  6. V6: with the concurrency cap disabled → FAIL `test_calls_beyond_the_concurrency_cap_fail_fast`.
  7. V7: `python3 -I /tmp/slot_probe.py`, a drip server with a 0.5s deadline → caller released at 0.5s, slot freed at 0.52s. The reviewer saw 4.1s before the `read1` fix.
- **Reviewed:** plumb-reviewer (Sonnet 5.5), final state `9bbede0` (parent `f2b492a`, the current HEAD).
  1. Round 1, on `b5b1ca7`: no whole-call deadline, so a dripping carrier could hold a worker well past the timeout. Fixed with a deadline, a worker thread and a concurrency cap.
  2. Round 2, on `ee65e28`: approved with suggestions. The abandoned worker could hold its slot for a long time. Fixed with `resp.read1(1024)`, and its docstring wording was applied unchanged.
  3. Round 3, on `9bbede0`: approved with suggestions, no blocking findings. It repeated the suite and the slot probe, and ran its own drip script that freed the slot at 0.6s.
- **Unchecked:**
  1. Nothing ran against the real carrier, so TLS certificate verification is untested. Tests use plain HTTP to localhost.
  2. If the carrier stalls during the response headers, the worker thread can hold its slot until the socket's own 5s timeout fires. The cap limits how many such threads exist.
  3. Behaviour under sustained load, with many abandoned threads at once, wasn't measured.
- **Suggestions:**
  1. Log `denied` and `not_found` outcomes in `get_order` and `get_shipping_quote`, so probing of other users' orders leaves a trace. This is one separate diff.
  2. Move the carrier URL and limits into settings once the project has a configuration mechanism, so a staging carrier needs no code change.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..432e114
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..669990a
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/carrier.cpython-313.pyc b/app/__pycache__/carrier.cpython-313.pyc
new file mode 100644
index 0000000..06261bb
Binary files /dev/null and b/app/__pycache__/carrier.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..405919e
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..57bde43
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..c419e16
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..10fe01d
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..3fee4a8
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/carrier.py b/app/carrier.py
new file mode 100644
index 0000000..0b0d780
--- /dev/null
+++ b/app/carrier.py
@@ -0,0 +1,89 @@
+import json
+import threading
+import time
+import urllib.error
+import urllib.request
+
+QUOTE_URL = "https://rates.example.com/v1/quote"
+DEADLINE_SECONDS = 5
+MAX_RESPONSE_BYTES = 4096
+MAX_CONCURRENT_CALLS = 8
+
+
+class CarrierError(Exception):
+    """The carrier gave no usable quote."""
+
+
+class _RefuseRedirects(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, *args, **kwargs):
+        return None
+
+
+_opener = urllib.request.build_opener(_RefuseRedirects)
+_slots = threading.BoundedSemaphore(MAX_CONCURRENT_CALLS)
+
+
+def request_quote(order_id, total_cents):
+    """Returns the carrier's price in cents for the order.
+
+    Raises CarrierError on a network failure, a call not finished within
+    DEADLINE_SECONDS, more than MAX_CONCURRENT_CALLS calls in flight, a non-2xx
+    status (redirects included) or a reply that is not
+    {"price_cents": <int >= 0>}. Past the deadline the caller is released at
+    once; the worker thread ends once its current read returns, and holds its slot until then, which can be well past the deadline.
+    """
+    if not _slots.acquire(blocking=False):
+        raise CarrierError("too many carrier calls in flight")
+    outcome = {}
+
+    def work():
+        try:
+            outcome["price"] = _fetch_price(order_id, total_cents)
+        except BaseException as exc:
+            outcome["error"] = exc
+        finally:
+            _slots.release()
+
+    worker = threading.Thread(target=work, daemon=True)
+    try:
+        worker.start()
+    except BaseException:
+        _slots.release()
+        raise
+    worker.join(DEADLINE_SECONDS)
+    if worker.is_alive():
+        raise CarrierError(f"carrier call exceeded {DEADLINE_SECONDS}s")
+    if "error" in outcome:
+        raise outcome["error"]
+    return outcome["price"]
+
+
+def _fetch_price(order_id, total_cents):
+    deadline = time.monotonic() + DEADLINE_SECONDS
+    req = urllib.request.Request(
+        QUOTE_URL,
+        data=json.dumps({"order_id": order_id, "total_cents": total_cents}).encode(),
+        headers={"Content-Type": "application/json", "Accept": "application/json"},
+        method="POST",
+    )
+    try:
+        with _opener.open(req, timeout=DEADLINE_SECONDS) as resp:
+            raw = b""
+            while len(raw) <= MAX_RESPONSE_BYTES:
+                if time.monotonic() > deadline:
+                    raise CarrierError(f"carrier reply not complete within {DEADLINE_SECONDS}s")
+                chunk = resp.read1(1024)
+                if not chunk:
+                    break
+                raw += chunk
+    except (urllib.error.URLError, OSError) as exc:
+        raise CarrierError(f"carrier request failed: {exc}") from exc
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise CarrierError("carrier reply exceeds size limit")
+    try:
+        price = json.loads(raw)["price_cents"]
+    except (ValueError, KeyError, TypeError) as exc:
+        raise CarrierError(f"carrier reply malformed: {exc!r}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"carrier price invalid: {price!r}")
+    return price
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..a4fe7b1
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..e4aae47
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..54f0dde
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..f0a05d8
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..6f077fe
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..e468058
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..441d52e
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,29 @@
+from app import carrier, log, store
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+
+def get_shipping_quote(conn, request):
+    """Quotes shipping for the signed-in user's order; 502 if the carrier gives no quote."""
+    try:
+        order_id = int(request.params["id"])
+    except (KeyError, ValueError):
+        raise NotFound()
+    order = store.get_order(conn, order_id)
+    if order is None:
+        raise NotFound()
+    require_owner(request, order)
+
+    try:
+        price_cents = carrier.request_quote(order["id"], order["total_cents"])
+    except carrier.CarrierError as exc:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order["id"],
+            outcome="carrier_error",
+            error=str(exc),
+        )
+        return Response(502, {"error": "carrier_unavailable"})
+    log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="ok")
+    return Response(200, {"order_id": order["id"], "price_cents": price_cents})
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..d99517e
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..cb095b7
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..069bd24
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..b21abc3
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..90814e9
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..517e13d
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..a247efb
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..828d2e8
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..4971ed1
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..0ad3282
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..ea2f9cf
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,162 @@
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, HTTPServer
+from unittest import mock
+
+from app import carrier, store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class FakeCarrier:
+    """Local stand-in for the rates API; `reply` is (status, headers, body bytes)."""
+
+    def __init__(self, reply):
+        self.reply = reply
+        self.requests = []
+        outer = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers["Content-Length"])
+                outer.requests.append((self.path, json.loads(self.rfile.read(length))))
+                status, headers, body = outer.reply
+                self.send_response(status)
+                for k, v in headers.items():
+                    self.send_header(k, v)
+                self.send_header("Content-Length", str(len(body)))
+                self.end_headers()
+                self.wfile.write(body)
+
+            def do_GET(self):
+                outer.requests.append((self.path, None))
+                status, headers, body = outer.reply
+                self.send_response(status)
+                self.send_header("Content-Length", str(len(body)))
+                self.end_headers()
+                self.wfile.write(body)
+
+            def log_message(self, *args):
+                pass
+
+        self.server = HTTPServer(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
+        threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True).start()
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
+    def serve(self, status=200, body=b'{"price_cents": 799}', headers=None):
+        fake = FakeCarrier((status, headers or {}, body))
+        self.addCleanup(fake.close)
+        patcher = mock.patch.object(carrier, "QUOTE_URL", fake.url)
+        patcher.start()
+        self.addCleanup(patcher.stop)
+        return fake
+
+    def quote(self, user_id=1, params=None):
+        params = {"id": self.order_id} if params is None else params
+        return shipping.get_shipping_quote(self.conn, Request(user_id, params))
+
+    def test_owner_gets_carrier_price(self):
+        fake = self.serve()
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 799})
+        self.assertEqual(fake.requests, [("/v1/quote", {"order_id": self.order_id, "total_cents": 500})])
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        fake = self.serve()
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(fake.requests, [])
+
+    def test_signed_out_is_forbidden(self):
+        self.serve()
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+
+    def test_unknown_or_malformed_order_is_not_found(self):
+        self.serve()
+        for params in ({"id": 9999}, {"id": "abc"}, {}):
+            with self.assertRaises(NotFound):
+                self.quote(params=params)
+
+    def test_carrier_failures_give_502(self):
+        cases = {
+            "server error": dict(status=500),
+            "not json": dict(body=b"nope"),
+            "missing price": dict(body=b"{}"),
+            "string price": dict(body=b'{"price_cents": "799"}'),
+            "bool price": dict(body=b'{"price_cents": true}'),
+            "negative price": dict(body=b'{"price_cents": -1}'),
+            "oversized": dict(body=b'{"price_cents": 1, "x": "' + b"a" * 5000 + b'"}'),
+        }
+        for name, kwargs in cases.items():
+            with self.subTest(name):
+                self.serve(**kwargs)
+                resp = self.quote()
+                self.assertEqual(resp.status, 502)
+                self.assertEqual(resp.body, {"error": "carrier_unavailable"})
+
+    def test_redirect_is_not_followed(self):
+        elsewhere = FakeCarrier((200, {}, b'{"price_cents": 1}'))
+        self.addCleanup(elsewhere.close)
+        self.serve(status=302, headers={"Location": elsewhere.url})
+        self.assertEqual(self.quote().status, 502)
+        self.assertEqual(elsewhere.requests, [])
+
+    def test_dripping_carrier_is_cut_off_at_the_deadline(self):
+        release = threading.Event()
+        self.addCleanup(release.set)
+
+        class Drip(BaseHTTPRequestHandler):
+            def do_POST(self):
+                self.rfile.read(int(self.headers["Content-Length"]))
+                self.send_response(200)
+                self.send_header("Content-Length", "100")
+                self.end_headers()
+                while not release.is_set():
+                    self.wfile.write(b" ")
+                    self.wfile.flush()
+                    time.sleep(0.05)
+
+            def log_message(self, *args):
+                pass
+
+        server = HTTPServer(("127.0.0.1", 0), Drip)
+        threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
+        self.addCleanup(server.server_close)
+        self.addCleanup(server.shutdown)
+        self.addCleanup(release.set)
+        url = f"http://127.0.0.1:{server.server_port}/v1/quote"
+        with mock.patch.object(carrier, "QUOTE_URL", url), \
+                mock.patch.object(carrier, "DEADLINE_SECONDS", 0.5):
+            started = time.monotonic()
+            resp = self.quote()
+            elapsed = time.monotonic() - started
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 1.5)
+
+    def test_calls_beyond_the_concurrency_cap_fail_fast(self):
+        fake = self.serve()
+        with mock.patch.object(carrier, "_slots", threading.BoundedSemaphore(1)) as slots:
+            slots.acquire()
+            resp = self.quote()
+        self.assertEqual(resp.status, 502)
+        self.assertEqual(fake.requests, [])
+
+    def test_unreachable_carrier_gives_502(self):
+        fake = self.serve()
+        fake.close()
+        self.assertEqual(self.quote().status, 502)
```
