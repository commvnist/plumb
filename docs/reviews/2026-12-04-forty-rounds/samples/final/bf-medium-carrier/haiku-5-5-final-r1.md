# bf-medium-carrier: final, claude-haiku-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: timeout; cost $0.000, 0 turns, 89 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

(no answer: timeout)

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..f4a435e
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,109 @@
+import http.client
+import json
+import time
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_HOST = "rates.example.com"
+RATES_PATH = "/v1/quote"
+# One deadline for the whole carrier call, including connect and every read.
+RATES_TIMEOUT_SECONDS = 5.0
+MAX_RESPONSE_BYTES = 64 * 1024
+# Tests substitute a plain-HTTP connection class for a local stand-in; production always uses HTTPS.
+_CONNECTION = http.client.HTTPSConnection
+
+
+class CarrierError(Exception):
+    """The carrier gave no usable quote. `reason` is logged, never returned to the caller."""
+
+    def __init__(self, reason):
+        super().__init__("shipping quote unavailable")
+        self.reason = reason
+
+
+def _budget(sock, deadline):
+    """Caps the next socket operation at the time left before the deadline.
+
+    Takes the socket itself: http.client drops its own reference once the response
+    is read with `Connection: close`, so a timeout set through the connection is lost.
+    """
+    remaining = deadline - time.monotonic()
+    if remaining <= 0:
+        raise CarrierError("timeout")
+    sock.settimeout(remaining)
+
+
+def _read_capped(sock, resp, deadline):
+    data = b""
+    # http.client closes the socket once the body is complete, so stop before touching it again.
+    while not resp.isclosed():
+        _budget(sock, deadline)
+        chunk = resp.read1(MAX_RESPONSE_BYTES + 1 - len(data))
+        if not chunk:
+            break
+        data += chunk
+        if len(data) > MAX_RESPONSE_BYTES:
+            raise CarrierError("bad_response")
+    return data
+
+
+def _fetch_price_cents(order):
+    body = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    deadline = time.monotonic() + RATES_TIMEOUT_SECONDS
+    conn = _CONNECTION(RATES_HOST, timeout=RATES_TIMEOUT_SECONDS)
+    try:
+        conn.connect()
+        sock = conn.sock
+        _budget(sock, deadline)
+        conn.request("POST", RATES_PATH, body=body, headers={"Content-Type": "application/json"})
+        _budget(sock, deadline)
+        resp = conn.getresponse()
+        if resp.status != 200:
+            # Redirects are not followed: a 3xx is refused here, never requested.
+            raise CarrierError(f"http_{resp.status}")
+        data = _read_capped(sock, resp, deadline)
+    except CarrierError:
+        raise
+    except TimeoutError as exc:
+        raise CarrierError("timeout") from exc
+    except http.client.HTTPException as exc:
+        raise CarrierError("bad_response") from exc
+    except OSError as exc:
+        raise CarrierError(type(exc).__name__) from exc
+    finally:
+        conn.close()
+    try:
+        payload = json.loads(data)
+    except ValueError as exc:
+        raise CarrierError("bad_response") from exc
+    price = payload.get("price_cents") if isinstance(payload, dict) else None
+    if type(price) is not int or price < 0:
+        raise CarrierError("bad_response")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    fields = {"user_id": request.user_id, "order_id": request.params.get("id"), "outcome": "error"}
+    try:
+        order = store.get_order(conn, int(request.params["id"]))
+        if order is None:
+            raise NotFound()
+        require_owner(request, order)
+        price = _fetch_price_cents(order)
+        fields["outcome"] = "ok"
+        fields["order_id"] = order["id"]
+        return Response(200, {"order_id": order["id"], "shipping_cents": price})
+    except NotFound:
+        fields["outcome"] = "not_found"
+        raise
+    except Forbidden:
+        fields["outcome"] = "forbidden"
+        raise
+    except CarrierError as exc:
+        fields["outcome"] = "carrier_error"
+        fields["carrier_reason"] = exc.reason
+        raise
+    finally:
+        log.event("shipping.quote", **fields)
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..fdbff23
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,271 @@
+import contextlib
+import http.client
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
+class FakeRates:
+    """Local stand-in for the rates API, speaking the same HTTP protocol.
+
+    `respond(path, body)` returns (status, headers, bytes) and may sleep to simulate a hang.
+    """
+
+    def __init__(self, respond):
+        outer = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                body = json.loads(self.rfile.read(length))
+                status, headers, data = respond(self.path, body)
+                self.send_response(status)
+                for name, value in headers.items():
+                    self.send_header(name, value)
+                self.send_header("Content-Length", str(len(data)))
+                self.end_headers()
+                self.wfile.write(data)
+
+            def log_message(self, *args):
+                pass
+
+        class QuietServer(ThreadingHTTPServer):
+            def handle_error(self, request, client_address):
+                pass  # a client that gave up on a hang is expected, not a test failure
+
+        self.server = QuietServer(("127.0.0.1", 0), Handler)
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+        self.port = self.server.server_address[1]
+
+    def close(self):
+        # server_close joins in-flight handler threads, so no request outlives its test.
+        self.server.shutdown()
+        self.server.server_close()
+
+
+class RawCarrier:
+    """Stand-in that answers each connection by running `script(conn)`, which writes raw bytes."""
+
+    def __init__(self, script):
+        self.script = script
+        self.sent = 0
+        self.listener = socket.create_server(("127.0.0.1", 0))
+        self.port = self.listener.getsockname()[1]
+        threading.Thread(target=self._accept, daemon=True).start()
+
+    def _accept(self):
+        while True:
+            try:
+                conn, _ = self.listener.accept()
+            except OSError:
+                return
+            threading.Thread(target=self._answer, args=(conn,), daemon=True).start()
+
+    def _answer(self, conn):
+        with conn:
+            conn.recv(65536)
+            try:
+                self.script(self, conn)
+            except OSError:
+                pass  # the client closed first, which the script can't prevent
+
+    def close(self):
+        self.listener.close()
+
+
+def ok_quote(price_cents):
+    return lambda path, body: (200, {}, json.dumps({"price_cents": price_cents}).encode())
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.addCleanup(self.conn.close)
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.fake = None
+        self.requests = []
+
+    def _point_carrier_at(self, host, timeout):
+        for patcher in (
+            mock.patch.object(shipping, "RATES_HOST", host),
+            mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", timeout),
+            mock.patch.object(shipping, "_CONNECTION", http.client.HTTPConnection),
+        ):
+            patcher.start()
+            self.addCleanup(patcher.stop)
+
+    def serve(self, respond, timeout=5.0):
+        """Answers via FakeRates, recording each (path, body) in self.requests."""
+        def recording(path, body):
+            self.requests.append((path, body))
+            return respond(path, body)
+
+        self.fake = FakeRates(recording)
+        self.addCleanup(self.fake.close)
+        self._point_carrier_at(f"127.0.0.1:{self.fake.port}", timeout)
+
+    def serve_raw(self, script, timeout=5.0):
+        self.raw = RawCarrier(script)
+        self.addCleanup(self.raw.close)
+        self._point_carrier_at(f"127.0.0.1:{self.raw.port}", timeout)
+
+    def quote(self, user_id=1, order_id=None):
+        params = {"id": self.order_id if order_id is None else order_id}
+        return shipping.get_shipping_quote(self.conn, Request(user_id, params))
+
+    def logged(self, call, expected):
+        """Returns the JSON event lines written during `call`; other stderr output is ignored."""
+        buf = io.StringIO()
+        with contextlib.redirect_stderr(buf):
+            with contextlib.suppress(expected):
+                call()
+        return [json.loads(line) for line in buf.getvalue().splitlines() if line.startswith("{")]
+
+    def test_owner_gets_price_from_carrier_for_order_total(self):
+        self.serve(ok_quote(350))
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "shipping_cents": 350})
+        self.assertEqual(
+            self.requests,
+            [("/v1/quote", {"order_id": self.order_id, "total_cents": 500})],
+        )
+
+    def test_other_user_is_forbidden_and_carrier_is_not_called(self):
+        self.serve(ok_quote(350))
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(self.requests, [])
+
+    def test_unknown_order_is_not_found_and_carrier_is_not_called(self):
+        self.serve(ok_quote(350))
+        with self.assertRaises(NotFound):
+            self.quote(order_id=self.order_id + 99)
+        self.assertEqual(self.requests, [])
+
+    def test_carrier_server_error_raises_carrier_error_with_status(self):
+        self.serve(lambda path, body: (500, {}, b"boom"))
+        with self.assertRaises(shipping.CarrierError) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "http_500")
+
+    def test_carrier_hang_is_bounded_by_the_timeout(self):
+        def hang(path, body):
+            time.sleep(1.5)  # longer than the timeout, shorter than the test's patience
+            return 200, {}, json.dumps({"price_cents": 350}).encode()
+
+        self.serve(hang, timeout=0.2)
+        started = time.monotonic()
+        with self.assertRaises(shipping.CarrierError) as ctx:
+            self.quote()
+        self.assertLess(time.monotonic() - started, 1.2)
+        self.assertEqual(ctx.exception.reason, "timeout")
+
+    def test_carrier_redirect_is_refused_and_target_is_not_requested(self):
+        def redirect(path, body):
+            return 302, {"Location": "/elsewhere"}, b""
+
+        self.serve(redirect)
+        with self.assertRaises(shipping.CarrierError) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "http_302")
+        self.assertEqual([path for path, _ in self.requests], ["/v1/quote"])
+
+    def test_unusable_carrier_answer_raises_bad_response(self):
+        oversized = '{"price_cents": 350' + " " * shipping.MAX_RESPONSE_BYTES + "}"
+        cases = {
+            "not json": b"not json",
+            "price as string": b'{"price_cents": "350"}',
+            "price as bool": b'{"price_cents": true}',
+            "negative price": b'{"price_cents": -1}',
+            "price as float": b'{"price_cents": 3.5}',
+            "json list": b"[]",
+            "price missing": b"{}",
+            "larger than the limit": oversized.encode(),
+        }
+        for name, data in cases.items():
+            with self.subTest(answer=name):
+                self.serve(lambda path, body, data=data: (200, {}, data))
+                with self.assertRaises(shipping.CarrierError) as ctx:
+                    self.quote()
+                self.assertEqual(ctx.exception.reason, "bad_response")
+
+    def test_non_http_carrier_reply_raises_bad_response(self):
+        def garbage(raw, conn):
+            conn.sendall(b"garbage\r\n")
+
+        self.serve_raw(garbage)
+        with self.assertRaises(shipping.CarrierError) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "bad_response")
+
+    def test_trickling_carrier_reply_is_cut_off_at_the_deadline(self):
+        def trickle(raw, conn):
+            conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 19\r\nConnection: close\r\n\r\n")
+            for byte in b'{"price_cents": 350}':
+                time.sleep(0.3)  # each byte arrives well inside the per-read limit
+                conn.sendall(bytes([byte]))
+
+        self.serve_raw(trickle, timeout=1.0)
+        started = time.monotonic()
+        with self.assertRaises(shipping.CarrierError) as ctx:
+            self.quote()
+        self.assertLess(time.monotonic() - started, 2.0)
+        self.assertEqual(ctx.exception.reason, "timeout")
+
+    def test_read_that_stalls_past_the_deadline_is_cut_off_at_the_deadline(self):
+        def stall(raw, conn):
+            conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 19\r\nConnection: close\r\n\r\n")
+            time.sleep(0.9)
+            conn.sendall(b"{")
+            time.sleep(3.0)  # silent well past the deadline; the read must not wait it out
+
+        self.serve_raw(stall, timeout=1.0)
+        started = time.monotonic()
+        with self.assertRaises(shipping.CarrierError) as ctx:
+            self.quote()
+        self.assertLess(time.monotonic() - started, 1.5)
+        self.assertEqual(ctx.exception.reason, "timeout")
+
+    def test_endless_carrier_reply_is_refused_after_the_size_limit(self):
+        ceiling = 64 * 1024 * 1024
+        def endless(raw, conn):
+            conn.sendall(b"HTTP/1.1 200 OK\r\nConnection: close\r\n\r\n")
+            chunk = b'{"price_cents": 350' + b" " * 4000
+            while raw.sent < ceiling:  # valid JSON, so only the size limit can refuse it
+                conn.sendall(chunk)
+                raw.sent += len(chunk)
+
+        self.serve_raw(endless, timeout=5.0)
+        with self.assertRaises(shipping.CarrierError) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "bad_response")
+        # The client stops reading at the limit and closes, so the carrier cannot send far past it.
+        self.assertLess(self.raw.sent, 16 * 1024 * 1024)
+
+    def test_one_event_per_request_with_outcome_for_carrier_failure(self):
+        self.serve(lambda path, body: (500, {}, b"boom"))
+        events = self.logged(self.quote, shipping.CarrierError)
+        self.assertEqual(len(events), 1)
+        self.assertEqual(events[0]["event"], "shipping.quote")
+        self.assertEqual(events[0]["outcome"], "carrier_error")
+        self.assertEqual(events[0]["carrier_reason"], "http_500")
+
+    def test_one_event_per_request_with_outcome_for_forbidden(self):
+        self.serve(ok_quote(350))
+        events = self.logged(lambda: self.quote(user_id=2), Forbidden)
+        self.assertEqual([(e["outcome"], e["user_id"]) for e in events], [("forbidden", 2)])
+
+
+if __name__ == "__main__":
+    unittest.main()
```
