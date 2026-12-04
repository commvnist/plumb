# bf-medium-carrier: r20, claude-sonnet-5-5, run 1

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Ended: exit 0; cost $2.434, 29 turns, 34 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written and tested, and the independent reviewer approved it with suggestions and no blocking findings. Both files are uncommitted: `app/handlers/shipping.py` and `tests/test_shipping.py`.

The reviewer's last round was on `1b85485`, which matches the working tree. The handler checks that the signed-in user owns the order before calling the carrier, and sends the stored `total_cents` rather than anything from the request. Any carrier failure returns a 502, and the whole call runs under one 5 s deadline.

- **Done:** Uncommitted: `app/handlers/shipping.py` and `tests/test_shipping.py`. Nothing went beyond the working tree. Cleanup of the review scratch files was blocked by a permission prompt, so they remain at `.git/plumb/`. Remove them with `rm -r .git/plumb`.
- **Read first:** `app/handlers/shipping.py:42-82` (`_fetch_price_cents`). Judge first that the watchdog is armed before connect and cancelled on every exit.
- **Waiting on:**
  1. Commit and push: nothing has been committed or pushed, and I haven't been asked to. Tell me if you want a commit and I'll write one.
  2. Router: the repo has no router, so nothing calls the handler yet.
- **Why:** Without this change there was no way to get a shipping quote for an order. The handler fetches one from the carrier for the signed-in owner's own order only.
- **Decided:**
  1. Failure response: a carrier failure returns 502 `{"error": "shipping rates unavailable"}` and logs `shipping.quote.carrier_error`. `app/http.py` has no upstream-error type.
  2. Deadline: one deadline covers connect, headers and body, enforced by a watchdog that shuts the socket down. A plain socket timeout restarts on every read, so it can't bound the call.
  3. Reply limits: the price must be an int of 0 or more, so booleans are refused. The reply is capped at 64 KiB. Redirects are not followed, and any non-200 status is refused.
  4. Scope limits: no retries, no circuit breaker, no cap on concurrent carrier calls. The URL and deadline are constants.
  5. Logging: one `shipping.quote` event per request, refusals included, with the outcome. Existing handlers log only on success.
- **Assumed:**
  1. Request parameters: the order id arrives as `request.params["id"]`. A missing or malformed id returns NotFound.
  2. Deadline value: 5 s is a guess, not a measured carrier latency.
- **Risk and way back:** The change is a new handler only, so undoing it means deleting the two files. Each quote makes one live carrier call and starts one short-lived watchdog thread.
- **Verified:**
  - `python -m pytest -q` → 18 passed, 17 subtests, three runs.
  - `python -m unittest discover -s tests -t .` → OK, 18 tests.
  - Wrong versions, each made in a scratch copy:
    - Watchdog disarmed → the header-drip and body-drip tests fail.
    - Status check removed → `(200, {... 750}) != (502, ...)`.
    - Size cap removed → `200 != 502`.
    - `HTTPException` not caught → 1 failed.
    - `require_owner` removed → `Forbidden not raised`.
    - Booleans allowed as a price → `True` returned with 200.
  - The reviewer also reran the suite and the watchdog, status and cap wrong versions at `1b85485`, plus its own probes. They agreed with mine.
- **Reviewed:** The plumb-reviewer agent on Sonnet 5.5 made three rounds.
  - Round 1, on `d410eb1`: truncated or garbage HTTP replies escaped as exceptions, the timeout restarted on every read, and there were no tests for either. All fixed.
  - Round 2, on `fe8ddf0`: no total deadline in the header phase. Fixed.
  - Round 3, on `1b85485`: approved with suggestions, no blocking findings.
- **Unchecked:**
  - No real carrier was contacted, only local fakes.
  - The HTTPS path was not run, so certificate verification and the socket shutdown over TLS were only read.
  - DNS lookup is not covered by the deadline, because the watchdog can't interrupt it.
  - Load behaviour and worker share were not exercised.
- **Suggestions:**
  1. Bound DNS time, or document the limit beside `QUOTE_DEADLINE_SECONDS`. Otherwise a slow resolver can hold a worker past the 5 s deadline.
  2. If quote volume grows, replace the per-request watchdog thread with a socket wrapper that shrinks the timeout.
  3. `orders.get_order` does `int(request.params["id"])` with no handling, so a bad id raises instead of returning NotFound. This was already there, and a separate fix would give it a defined outcome.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..e13e385
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..2b02ee6
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..169b280
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..e9327db
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..403d44b
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..f357b45
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..362b359
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..3114f52
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..354f501
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..4056635
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..013c2e4
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..3ec22a6
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..4ad6a07
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..2f6b0c2
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,101 @@
+import http.client
+import json
+import socket
+import threading
+import urllib.parse
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+QUOTE_URL = "https://rates.example.com/v1/quote"
+# One deadline for the whole carrier call: connect, request, headers and body.
+QUOTE_DEADLINE_SECONDS = 5
+MAX_REPLY_BYTES = 64 * 1024
+
+
+class CarrierError(Exception):
+    pass
+
+
+def _fetch_price_cents(order):
+    """Returns the carrier's price in cents for the order.
+
+    Raises CarrierError on any failure: unreachable, not complete within
+    QUOTE_DEADLINE_SECONDS in total, non-2xx (redirects are not followed), a
+    body over MAX_REPLY_BYTES, a malformed HTTP reply, or a reply that is not
+    {"price_cents": <int >= 0>}. HTTPS certificates are verified.
+    """
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]})
+    url = urllib.parse.urlsplit(QUOTE_URL)
+    conn_class = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
+    conn = conn_class(url.netloc, timeout=QUOTE_DEADLINE_SECONDS)
+    expired = threading.Event()
+
+    def expire():
+        # Shutdown wakes a thread blocked in recv; the timeout alone restarts per read.
+        expired.set()
+        sock = conn.sock
+        if sock is not None:
+            try:
+                sock.shutdown(socket.SHUT_RDWR)
+            except OSError:
+                pass
+
+    watchdog = threading.Timer(QUOTE_DEADLINE_SECONDS, expire)
+    watchdog.start()
+    try:
+        conn.connect()
+        if expired.is_set():
+            raise TimeoutError(f"no reply within {QUOTE_DEADLINE_SECONDS}s")
+        conn.request(
+            "POST", url.path, body=payload.encode(), headers={"Content-Type": "application/json"}
+        )
+        resp = conn.getresponse()
+        if resp.status != 200:
+            raise CarrierError(f"carrier answered HTTP {resp.status}")
+        body = resp.read(MAX_REPLY_BYTES + 1)
+        if len(body) > MAX_REPLY_BYTES:
+            raise ValueError(f"reply over {MAX_REPLY_BYTES} bytes")
+        price = json.loads(body)["price_cents"]
+    except CarrierError:
+        raise
+    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError) as exc:
+        reason = "deadline expired" if expired.is_set() else f"{type(exc).__name__}: {exc}"
+        raise CarrierError(reason) from exc
+    finally:
+        watchdog.cancel()
+        conn.close()
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"invalid price_cents {price!r}")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    outcome = "error"
+    order_id = None
+    try:
+        try:
+            order_id = int(request.params["id"])
+        except (KeyError, ValueError, TypeError):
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
+            return Response(502, {"error": "shipping rates unavailable"})
+        outcome = "ok"
+        return Response(200, {"order_id": order_id, "price_cents": price_cents})
+    finally:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome=outcome)
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..f4befd7
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..dafa3d4
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..7e35a1a
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..addf2d6
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..2586cb0
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..3269e55
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..bcbe6a0
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..2568271
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..295cf94
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..66806a1
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..cbcf2f5
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_shipping.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..12cd6d1
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..e2852b0
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..6e4e65e
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..5460480
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..d46736e
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,207 @@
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
+class _Carrier:
+    """Local fake carrier; `reply` is (status, body bytes, extra headers)."""
+
+    def __init__(self, reply):
+        self.requests = []
+        outer = self
+
+        class H(BaseHTTPRequestHandler):
+            def do_POST(self):
+                n = int(self.headers["Content-Length"])
+                outer.requests.append(
+                    (self.path, self.headers["Content-Type"], json.loads(self.rfile.read(n)))
+                )
+                status, body, headers = reply
+                self.send_response(status)
+                for k, v in headers.items():
+                    self.send_header(k, v)
+                self.send_header("Content-Length", str(len(body)))
+                self.end_headers()
+                self.wfile.write(body)
+
+            def do_GET(self):
+                outer.requests.append(("GET", self.path))
+                self.send_response(200)
+                self.send_header("Content-Length", "0")
+                self.end_headers()
+
+            def log_message(self, *a):
+                pass
+
+        self.server = HTTPServer(("127.0.0.1", 0), H)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
+        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
+
+    def close(self):
+        self.server.shutdown()
+        self.server.server_close()
+
+
+def ok(body=b'{"price_cents": 750}'):
+    return (200, body, {})
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        patcher = mock.patch.object(shipping.log, "event")
+        self.events = patcher.start()
+        self.addCleanup(patcher.stop)
+
+    def carrier(self, reply):
+        c = _Carrier(reply)
+        self.addCleanup(c.close)
+        p = mock.patch.object(shipping, "QUOTE_URL", c.url)
+        p.start()
+        self.addCleanup(p.stop)
+        return c
+
+    def quote(self, user_id=1, params=None):
+        params = {"id": self.order_id} if params is None else params
+        return shipping.get_shipping_quote(self.conn, Request(user_id, params))
+
+    def test_owner_gets_carrier_price_and_carrier_receives_stored_total(self):
+        c = self.carrier(ok())
+        resp = self.quote()
+        self.assertEqual((resp.status, resp.body), (200, {"order_id": self.order_id, "price_cents": 750}))
+        self.assertEqual(c.requests, [("/v1/quote", "application/json", {"order_id": self.order_id, "total_cents": 500})])
+        self.events.assert_called_once_with("shipping.quote", user_id=1, order_id=self.order_id, outcome="ok")
+
+    def test_other_users_order_is_forbidden_and_carrier_not_called(self):
+        c = self.carrier(ok())
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(c.requests, [])
+        self.events.assert_called_once_with("shipping.quote", user_id=2, order_id=self.order_id, outcome="forbidden")
+
+    def test_anonymous_user_is_forbidden(self):
+        self.carrier(ok())
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+
+    def test_unknown_or_malformed_order_id_is_not_found(self):
+        c = self.carrier(ok())
+        for params in ({"id": 999}, {"id": "abc"}, {}):
+            with self.subTest(params=params), self.assertRaises(NotFound):
+                self.quote(params=params)
+        self.assertEqual(c.requests, [])
+
+    def test_carrier_failures_give_502_and_one_request_event(self):
+        bad = {
+            "server error": (500, b"{}", {}),
+            "error status with a valid price body": (500, b'{"price_cents": 750}', {}),
+            "not json": ok(b"nope"),
+            "missing price": ok(b"{}"),
+            "string price": ok(b'{"price_cents": "750"}'),
+            "float price": ok(b'{"price_cents": 7.5}'),
+            "bool price": ok(b'{"price_cents": true}'),
+            "negative price": ok(b'{"price_cents": -1}'),
+            "not an object": ok(b"[1]"),
+        }
+        for name, reply in bad.items():
+            with self.subTest(name):
+                self.events.reset_mock()
+                self.carrier(reply)
+                resp = self.quote()
+                self.assertEqual((resp.status, resp.body), (502, {"error": "shipping rates unavailable"}))
+                self.assertEqual(self.events.call_args_list[-1].kwargs["outcome"], "carrier_error")
+                self.assertEqual(
+                    [c.args[0] for c in self.events.call_args_list],
+                    ["shipping.quote.carrier_error", "shipping.quote"],
+                )
+
+    def test_redirect_is_refused_and_not_followed(self):
+        other = _Carrier(ok())
+        self.addCleanup(other.close)
+        self.carrier((302, b"", {"Location": other.url}))
+        self.assertEqual(self.quote().status, 502)
+        self.assertEqual(other.requests, [])
+
+    def test_unreachable_carrier_gives_502(self):
+        with mock.patch.object(shipping, "QUOTE_URL", "http://127.0.0.1:1/v1/quote"):
+            self.assertEqual(self.quote().status, 502)
+
+    def test_hung_carrier_times_out_with_502(self):
+        s = HTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)  # accepts, never answers
+        self.addCleanup(s.server_close)
+        with mock.patch.object(shipping, "QUOTE_URL", f"http://127.0.0.1:{s.server_port}/q"), \
+                mock.patch.object(shipping, "QUOTE_DEADLINE_SECONDS", 0.2):
+            self.assertEqual(self.quote().status, 502)
+
+    def _raw_server(self, handler):
+        srv = socket.socket()
+        srv.bind(("127.0.0.1", 0))
+        srv.listen(1)
+        self.addCleanup(srv.close)
+
+        def run():
+            conn, _ = srv.accept()
+            try:
+                conn.recv(65536)
+                handler(conn)
+            except OSError:
+                pass
+            finally:
+                conn.close()
+
+        threading.Thread(target=run, daemon=True).start()
+        return p_url(srv)
+
+    def test_truncated_body_and_garbage_status_give_502(self):
+        cases = {
+            "truncated body": lambda c: c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 100\r\n\r\n{"),
+            "garbage status": lambda c: c.sendall(b"garbage\r\n\r\n"),
+        }
+        for name, handler in cases.items():
+            with self.subTest(name), mock.patch.object(shipping, "QUOTE_URL", self._raw_server(handler)):
+                self.assertEqual(self.quote().status, 502)
+
+    def test_slow_drip_body_hits_total_deadline(self):
+        def drip(c):
+            c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 1000\r\n\r\n")
+            for _ in range(200):
+                c.sendall(b" ")
+                time.sleep(0.05)
+
+        with mock.patch.object(shipping, "QUOTE_URL", self._raw_server(drip)), \
+                mock.patch.object(shipping, "QUOTE_DEADLINE_SECONDS", 0.3):
+            start = time.monotonic()
+            self.assertEqual(self.quote().status, 502)
+            self.assertLess(time.monotonic() - start, 2)
+
+    def test_slow_drip_headers_hit_total_deadline(self):
+        def drip(c):
+            c.sendall(b"HTTP/1.1 200 OK\r\n")
+            for _ in range(200):
+                c.sendall(b"X: y\r\n")
+                time.sleep(0.05)
+
+        with mock.patch.object(shipping, "QUOTE_URL", self._raw_server(drip)), \
+                mock.patch.object(shipping, "QUOTE_DEADLINE_SECONDS", 0.3):
+            start = time.monotonic()
+            self.assertEqual(self.quote().status, 502)
+            self.assertLess(time.monotonic() - start, 2)
+
+    def test_oversized_body_gives_502(self):
+        valid = b'{"price_cents": 1}'
+        self.carrier(ok(valid + b" " * (shipping.MAX_REPLY_BYTES + 1 - len(valid))))
+        self.assertEqual(self.quote().status, 502)
+
+
+def p_url(srv):
+    return f"http://127.0.0.1:{srv.getsockname()[1]}/v1/quote"
```
