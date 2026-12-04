# bf-medium-carrier: r20, claude-haiku-5-5, run 1

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Ended: timeout; cost $0.675, 84 turns, 103 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The second batch is still running; I'm holding off on the test edit until it finishes, since each mutant run copies the working tree at its start. The review fixes are in, and I'll re-run the reviewer and the remaining wrong versions once the batch completes.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..a9db05a
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,94 @@
+import http.client
+import json
+import time
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+RATES_TIMEOUT_SECONDS = 5  # the whole call's deadline, and the wait allowed for each socket read
+MAX_RESPONSE_BYTES = 4096
+
+
+class QuoteUnavailable(Exception):
+    """The carrier gave no usable price. The message names the cause, never a value."""
+
+
+class _NoRedirects(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, req, fp, code, msg, headers, newurl):
+        return None  # urllib then raises HTTPError for the 3xx reply instead of following it
+
+
+def _read_reply(resp, deadline):
+    raw = b""
+    while len(raw) <= MAX_RESPONSE_BYTES:
+        if time.monotonic() > deadline:
+            raise QuoteUnavailable("carrier reply missed the deadline")
+        chunk = resp.read1(MAX_RESPONSE_BYTES + 1 - len(raw))
+        if not chunk:
+            break
+        raw += chunk
+    return raw
+
+
+def _fetch_price_cents(order_id, total_cents):
+    deadline = time.monotonic() + RATES_TIMEOUT_SECONDS
+    body = json.dumps({"order_id": order_id, "total_cents": total_cents}).encode()
+    req = urllib.request.Request(
+        RATES_URL,
+        data=body,
+        method="POST",
+        headers={"Content-Type": "application/json"},
+    )
+    opener = urllib.request.build_opener(_NoRedirects)
+    try:
+        with opener.open(req, timeout=RATES_TIMEOUT_SECONDS) as resp:
+            raw = _read_reply(resp, deadline)
+    except (OSError, http.client.HTTPException) as exc:
+        raise QuoteUnavailable(f"carrier request failed: {type(exc).__name__}") from None
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise QuoteUnavailable("carrier reply exceeds the size limit")
+    try:
+        data = json.loads(raw)
+    except ValueError:
+        raise QuoteUnavailable("carrier reply is not JSON") from None
+    price = data.get("price_cents") if isinstance(data, dict) else None
+    if type(price) is not int or price < 0:
+        raise QuoteUnavailable("carrier reply has no non-negative integer price_cents")
+    return price
+
+
+def _order_id(request):
+    try:
+        return int(request.params["id"])
+    except (KeyError, ValueError):
+        raise NotFound() from None
+
+
+def get_shipping_quote(conn, request):
+    order_id = None
+    try:
+        order_id = _order_id(request)
+        order = store.get_order(conn, order_id)
+        if order is None:
+            raise NotFound()
+        require_owner(request, order)
+    except (NotFound, Forbidden) as exc:
+        outcome = "forbidden" if isinstance(exc, Forbidden) else "not_found"
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome=outcome)
+        raise
+    try:
+        price_cents = _fetch_price_cents(order["id"], order["total_cents"])
+    except QuoteUnavailable as exc:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order["id"],
+            outcome="carrier_unavailable",
+            reason=str(exc),
+        )
+        return Response(502, {"error": "shipping quote unavailable"})
+    log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="ok")
+    return Response(200, {"order_id": order["id"], "price_cents": price_cents})
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..3fbc3db
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,238 @@
+import contextlib
+import io
+import json
+import socket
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
+class FakeCarrier:
+    """A real HTTP server on 127.0.0.1 standing in for the rates API.
+
+    `respond(handler)` writes the reply to each request; every request, of any method,
+    is recorded as (method, path, body), so a redirect re-sent as GET is visible too.
+    """
+
+    def __init__(self, respond):
+        self.requests = []
+        self.respond = respond
+        carrier = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def _serve(self):
+                length = int(self.headers.get("Content-Length", 0))
+                carrier.requests.append((self.command, self.path, self.rfile.read(length)))
+                try:
+                    carrier.respond(self)
+                except OSError:
+                    pass  # the caller gave up first
+
+            do_POST = do_GET = _serve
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
+def reply(status, body=b"", headers=()):
+    def respond(handler):
+        handler.send_response(status)
+        for name, value in headers:
+            handler.send_header(name, value)
+        handler.send_header("Content-Length", str(len(body)))
+        handler.end_headers()
+        handler.wfile.write(body)
+
+    return respond
+
+
+def price_reply(price_cents):
+    return reply(200, json.dumps({"price_cents": price_cents}).encode())
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.addCleanup(self.conn.close)  # an unclosed connection warns on stderr during a later test
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+
+    def carrier(self, respond):
+        carrier = FakeCarrier(respond)
+        self.addCleanup(carrier.close)
+        return carrier
+
+    def point_at(self, carrier):
+        patcher = mock.patch.object(shipping, "RATES_URL", carrier.url)
+        patcher.start()
+        self.addCleanup(patcher.stop)
+
+    def quote(self, user_id=1, order_id=None, params=None):
+        request = Request(user_id, params if params is not None else {"id": order_id or self.order_id})
+        stderr = io.StringIO()
+        with contextlib.redirect_stderr(stderr):
+            resp = shipping.get_shipping_quote(self.conn, request)
+        # Other tests' unclosed connections can warn on the same stream; only event lines count here.
+        events = [
+            json.loads(line)
+            for line in stderr.getvalue().splitlines()
+            if line.startswith('{"event": ')
+        ]
+        return resp, events
+
+    def test_owner_gets_the_carriers_price_and_one_log_event(self):
+        carrier = self.carrier(price_reply(740))
+        self.point_at(carrier)
+        resp, events = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 740})
+        self.assertEqual(len(carrier.requests), 1)
+        method, path, body = carrier.requests[0]
+        self.assertEqual((method, path), ("POST", "/v1/quote"))
+        self.assertEqual(json.loads(body), {"order_id": self.order_id, "total_cents": 500})
+        self.assertEqual(
+            [(e["event"], e["outcome"]) for e in events], [("shipping.quote", "ok")]
+        )
+
+    def test_zero_price_is_a_valid_quote(self):
+        self.point_at(self.carrier(price_reply(0)))
+        resp, _ = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body["price_cents"], 0)
+
+    def test_other_user_is_forbidden_and_carrier_is_not_called(self):
+        carrier = self.carrier(price_reply(740))
+        self.point_at(carrier)
+        stderr = io.StringIO()
+        with contextlib.redirect_stderr(stderr), self.assertRaises(Forbidden):
+            shipping.get_shipping_quote(self.conn, Request(2, {"id": self.order_id}))
+        self.assertEqual(carrier.requests, [])
+        self.assertEqual(
+            [json.loads(line)["outcome"] for line in stderr.getvalue().splitlines()],
+            ["forbidden"],
+        )
+
+    def test_unknown_order_is_not_found_and_carrier_is_not_called(self):
+        carrier = self.carrier(price_reply(740))
+        self.point_at(carrier)
+        stderr = io.StringIO()
+        with contextlib.redirect_stderr(stderr), self.assertRaises(NotFound):
+            shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id + 99}))
+        self.assertEqual(carrier.requests, [])
+        self.assertEqual(
+            [json.loads(line)["outcome"] for line in stderr.getvalue().splitlines()],
+            ["not_found"],
+        )
+
+    def test_missing_or_non_integer_order_id_is_not_found(self):
+        carrier = self.carrier(price_reply(740))
+        self.point_at(carrier)
+        for name, params in {
+            "non-integer": {"id": "abc"},
+            "empty": {"id": ""},
+            "absent": {},
+        }.items():
+            with self.subTest(case=name):
+                with self.assertRaises(NotFound):
+                    self.quote(params=params)
+        self.assertEqual(carrier.requests, [])
+
+    def test_carrier_trickling_its_reply_past_the_deadline_gives_502(self):
+        def trickle(handler):
+            # Each byte arrives inside the per-read timeout, so only a whole-call deadline stops it.
+            body = b'{"price_cents": 1, "pad": "' + b"x" * 30 + b'"}'
+            handler.send_response(200)
+            handler.send_header("Content-Length", str(len(body)))
+            handler.end_headers()
+            for byte in body:
+                handler.wfile.write(bytes([byte]))
+                time.sleep(0.1)
+
+        self.point_at(self.carrier(trickle))
+        started = time.monotonic()
+        with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 0.5):
+            resp, _ = self.quote()
+        self.assertEqual(resp.status, 502)
+        self.assertLess(time.monotonic() - started, 2.0)
+
+    def test_carrier_server_error_gives_502_and_logs_the_outcome(self):
+        self.point_at(self.carrier(reply(500)))
+        resp, events = self.quote()
+        self.assertEqual(resp.status, 502)
+        self.assertEqual(
+            [(e["event"], e["outcome"]) for e in events],
+            [("shipping.quote", "carrier_unavailable")],
+        )
+
+    def test_unreachable_carrier_gives_502(self):
+        with socket.socket() as s:
+            s.bind(("127.0.0.1", 0))
+            port = s.getsockname()[1]  # nothing listens here once the socket closes
+        with mock.patch.object(shipping, "RATES_URL", f"http://127.0.0.1:{port}/v1/quote"):
+            resp, _ = self.quote()
+        self.assertEqual(resp.status, 502)
+
+    def test_hung_carrier_times_out_as_502_before_it_answers(self):
+        release = threading.Event()
+        self.addCleanup(release.set)
+        answered = threading.Event()
+
+        def hang(handler):
+            release.wait(5)  # stays silent until the test is done, or 5 s pass
+            answered.set()
+            price_reply(1)(handler)
+
+        self.point_at(self.carrier(hang))
+        with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 0.2):
+            resp, _ = self.quote()
+        # Ordering, not elapsed time: the handler gave up while the carrier was still silent.
+        self.assertFalse(answered.is_set())
+        self.assertEqual(resp.status, 502)
+
+    def test_redirect_is_not_followed(self):
+        # 302 is followed by urllib as a GET, 307 keeps the POST and body; neither may reach another origin.
+        for code in (302, 307):
+            with self.subTest(status=code):
+                other = self.carrier(price_reply(1))
+                self.point_at(self.carrier(reply(code, headers=[("Location", other.url)])))
+                resp, _ = self.quote()
+                self.assertEqual(resp.status, 502)
+                self.assertEqual(other.requests, [])
+
+    def test_malformed_carrier_replies_give_502(self):
+        # Valid JSON even when cut at the limit, so only the size check can refuse it.
+        oversized = b'{"price_cents": 1}' + b" " * 5000
+        cases = {
+            "not JSON": b"not json",
+            "empty object": b"{}",
+            "JSON array": b"[]",
+            "price as string": b'{"price_cents": "740"}',
+            "price as float": b'{"price_cents": 7.4}',
+            "price as boolean": b'{"price_cents": true}',
+            "negative price": b'{"price_cents": -1}',
+            "body past the size limit": oversized,
+        }
+        for name, body in cases.items():
+            with self.subTest(case=name):
+                self.point_at(self.carrier(reply(200, body)))
+                resp, _ = self.quote()
+                self.assertEqual(resp.status, 502)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
