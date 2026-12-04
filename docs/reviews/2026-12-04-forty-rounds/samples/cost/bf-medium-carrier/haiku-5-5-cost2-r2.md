# bf-medium-carrier: cost2, claude-haiku-5-5, run 2

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: exit 0; cost $0.406, 65 turns, 89 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written and reviewed, and it is uncommitted. The working tree now holds only the two new files, `app/handlers/shipping.py` and `tests/test_shipping.py`. The full suite passes (22 tests, 25 of 25 repeated runs).

**Result**
`get_shipping_quote(conn, request)` returns the carrier's `price_cents` for the signed-in user's order. The carrier is called with a JSON POST of only `order_id` and `total_cents`, using `urllib`. The reviewer approved the final state (`7e99a3a`) with no blocking findings.

**Choices I made that you may want to change**
- **Other users' orders return NotFound, not Forbidden.** This stops order ids being probed. The log still records `forbidden`. `orders.py` still returns Forbidden, so the two handlers disagree.
- **Order ids are accepted only as an int or a canonical decimal string**, up to 18 digits. Anything else, including `"01"`, `" 1 "` or a 5000-digit string, is NotFound.
- **Timeout is 5 s per socket operation, not for the whole call.** A slow trickle of bytes can run past it. I did not measure the carrier's latency.
- **No retries and no redirects.** A 302 from the carrier is refused, not followed.
- **The carrier URL is a constant**, and tests point at a local fake carrier through a keyword argument.

**Logging and tests**
- Each call logs exactly one `shipping.quote` event, on every outcome. Tests check this for ok, forbidden, not found and carrier failure.
- There are 16 tests in `tests/test_shipping.py`. I checked them against 14 deliberately broken versions of the handler, and each one fails on the intended assertion.
- I found a flaky test along the way: `tests/helpers.fresh_db()` never closes its connections, and their warnings could land in my log test's stderr capture. The test now counts only its own events, and it closes its own connection. The helper itself is unchanged.

**Not verified**
- The live carrier at `rates.example.com` was never contacted, so latency, rate limits and pricing are untested. The per-quote cost is unknown.
- How the app's HTTP layer turns `QuoteUnavailable` into a response is not in this repository.

**Suggested follow-ups (not applied)**
1. Make `orders.py` answer NotFound for other users' orders too. This is a separate change, and I can make it on your yes.
2. Log `duration_ms` on each `shipping.quote` event, so carrier latency is visible.
3. Move `RATES_URL` into configuration if sandbox and production carriers differ.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..b77026b
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,121 @@
+import http.client
+import json
+import socket
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+# A timeout on each socket operation, not a deadline for the whole call: a
+# slow trickle of bytes can run past it.
+RATES_TIMEOUT_S = 5.0
+MAX_RESPONSE_BYTES = 64 * 1024
+
+
+class QuoteUnavailable(Exception):
+    """The carrier gave no usable quote. `reason` is a short code, safe to log."""
+
+    def __init__(self, reason):
+        super().__init__(reason)
+        self.reason = reason
+
+
+class _NoRedirect(urllib.request.HTTPRedirectHandler):
+    """Refuse redirects: returning None makes urllib raise HTTPError for the 3xx."""
+
+    def redirect_request(self, req, fp, code, msg, headers, newurl):
+        return None
+
+
+_OPENER = urllib.request.build_opener(_NoRedirect)
+
+
+def fetch_quote(order, rates_url, timeout_s=RATES_TIMEOUT_S):
+    """Asks the carrier for a price. Sends only the order id and its total."""
+    body = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        rates_url,
+        data=body,
+        method="POST",
+        headers={"Content-Type": "application/json"},
+    )
+    try:
+        with _OPENER.open(req, timeout=timeout_s) as resp:
+            raw = resp.read(MAX_RESPONSE_BYTES + 1)
+    except urllib.error.HTTPError as e:
+        raise QuoteUnavailable(f"http_{e.code}") from None
+    except (TimeoutError, socket.timeout):
+        raise QuoteUnavailable("timeout") from None
+    except urllib.error.URLError as e:
+        if isinstance(e.reason, (TimeoutError, socket.timeout)):
+            raise QuoteUnavailable("timeout") from None
+        raise QuoteUnavailable("unreachable") from None
+    except (OSError, http.client.HTTPException):
+        raise QuoteUnavailable("unreachable") from None
+
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise QuoteUnavailable("invalid_response")
+    try:
+        data = json.loads(raw)
+    except ValueError:
+        raise QuoteUnavailable("invalid_response") from None
+    price = data.get("price_cents") if isinstance(data, dict) else None
+    # type() rather than isinstance(): a bool is an int and must be refused.
+    if type(price) is not int or price < 0:
+        raise QuoteUnavailable("invalid_response")
+    return price
+
+
+def _parse_order_id(raw):
+    """Returns the order id for an int or its canonical decimal string, else None.
+
+    Bounded below the store's signed 64-bit integer limit, so an out-of-range id
+    is refused as not found rather than failing in the store."""
+    if type(raw) is int:
+        return raw if 0 <= raw < 10**18 else None
+    if (
+        type(raw) is str
+        and raw.isascii()
+        and raw.isdigit()
+        and len(raw) <= 18
+        and (raw == "0" or raw[0] != "0")
+    ):
+        return int(raw)
+    return None
+
+
+def get_shipping_quote(conn, request, rates_url=RATES_URL):
+    outcome = "error"
+    reason = None
+    order_id = None
+    try:
+        order_id = _parse_order_id(request.params.get("id"))
+        order = store.get_order(conn, order_id) if order_id is not None else None
+        if order is None:
+            outcome = "not_found"
+            raise NotFound()
+        try:
+            require_owner(request, order)
+        except Forbidden:
+            # Same answer as a missing order, so ids of others' orders can't be probed.
+            outcome = "forbidden"
+            raise NotFound() from None
+        try:
+            price = fetch_quote(order, rates_url)
+        except QuoteUnavailable as e:
+            outcome = "carrier_unavailable"
+            reason = e.reason
+            raise
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price})
+    finally:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order_id,
+            outcome=outcome,
+            reason=reason,
+        )
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..ec7fa97
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,269 @@
+import contextlib
+import io
+import json
+import socket
+import sys
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
+
+from app import store
+from app.handlers import shipping
+from app.http import NotFound, Request
+from tests.helpers import fresh_db
+
+ENDLESS_CAP_BYTES = 64 * 1024 * 1024
+
+
+class FakeCarrier:
+    """A local server speaking the rates API's protocol.
+
+    `respond(path, body)` returns (status, raw_bytes, extra_headers) and may block
+    on `release`. With `stream_forever` set, it sends an endless body and records
+    how many bytes it managed to write before the client went away."""
+
+    def __init__(self):
+        self.requests = []
+        self.bytes_written = 0
+        self.release = threading.Event()
+        self.respond = lambda path, body: (200, b'{"price_cents": 1234}', {})
+        self.stream_forever = False
+        outer = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                body = self.rfile.read(length)
+                outer.requests.append((self.path, self.headers.get("Content-Type"), body))
+                if outer.stream_forever:
+                    self.stream_endless()
+                    return
+                status, raw, extra = outer.respond(self.path, body)
+                self.send_response(status)
+                for key, value in extra.items():
+                    self.send_header(key, value)
+                self.send_header("Content-Length", str(len(raw)))
+                self.end_headers()
+                self.write_or_stop(raw)
+
+            def stream_endless(self):
+                self.send_response(200)
+                self.send_header("Content-Type", "application/json")
+                self.send_header("Connection", "close")
+                self.end_headers()
+                chunk = b" " * 4096
+                while outer.bytes_written < ENDLESS_CAP_BYTES:
+                    if not self.write_or_stop(chunk):
+                        break
+                self.close_connection = True
+
+            def write_or_stop(self, data):
+                try:
+                    self.wfile.write(data)
+                except (BrokenPipeError, ConnectionResetError):
+                    return False  # the client gave up first
+                outer.bytes_written += len(data)
+                return True
+
+            def log_message(self, *args):
+                pass
+
+        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
+        self.server.daemon_threads = True
+        threading.Thread(
+            target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
+        ).start()
+        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1/quote"
+
+    def close(self):
+        self.release.set()
+        self.server.shutdown()
+        self.server.server_close()
+
+
+def unused_local_url():
+    """A URL on a port nothing listens on: connections are refused."""
+    with socket.socket() as s:
+        s.bind(("127.0.0.1", 0))
+        port = s.getsockname()[1]
+    return f"http://127.0.0.1:{port}/v1/quote"
+
+
+class ShippingQuoteHandlerTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.addCleanup(self.conn.close)
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.carrier = FakeCarrier()
+        self.addCleanup(self.carrier.close)
+
+    def quote(self, user_id=1, order_id=None):
+        params = {"id": self.order_id if order_id is None else order_id}
+        return shipping.get_shipping_quote(
+            self.conn, Request(user_id, params), rates_url=self.carrier.url
+        )
+
+    def test_owner_gets_price_from_carrier(self):
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 1234})
+
+    def test_carrier_receives_only_order_id_and_total_as_json_post(self):
+        self.quote()
+        self.assertEqual(len(self.carrier.requests), 1)
+        path, content_type, body = self.carrier.requests[0]
+        self.assertEqual(path, "/v1/quote")
+        self.assertEqual(content_type, "application/json")
+        self.assertEqual(json.loads(body), {"order_id": self.order_id, "total_cents": 500})
+
+    def test_other_users_order_is_not_found_and_carrier_not_called(self):
+        # Same answer as a missing order: the id can't be used to probe for others' orders.
+        with self.assertRaises(NotFound):
+            self.quote(user_id=2)
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_unknown_order_is_not_found_and_carrier_not_called(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=self.order_id + 999)
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_malformed_order_id_is_not_found_and_carrier_not_called(self):
+        # int() would take several of these as order 1; only the canonical form is an id.
+        for raw in ["abc", "01", " 1 ", "+1", "1.0", "-1", "1_0", "", "١", None,
+                    "9" * 19, "1" * 20, "9" * 5000, 2**63]:
+            with self.subTest(id=raw):
+                with self.assertRaises(NotFound):
+                    shipping.get_shipping_quote(
+                        self.conn, Request(1, {"id": raw}), rates_url=self.carrier.url
+                    )
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_canonical_order_id_as_int_or_string_is_accepted(self):
+        for raw in (self.order_id, str(self.order_id)):
+            with self.subTest(id=raw):
+                resp = shipping.get_shipping_quote(
+                    self.conn, Request(1, {"id": raw}), rates_url=self.carrier.url
+                )
+                self.assertEqual(resp.body["order_id"], self.order_id)
+
+    def test_carrier_failure_logs_one_event_with_reason(self):
+        self.carrier.respond = lambda path, body: (503, b"busy", {})
+        buf = io.StringIO()
+        with contextlib.redirect_stderr(buf):
+            with self.assertRaises(shipping.QuoteUnavailable):
+                self.quote()
+        events = [json.loads(l) for l in buf.getvalue().splitlines() if l.startswith('{"event": "shipping.quote"')]
+        self.assertEqual(len(events), 1)
+        self.assertEqual(events[0]["outcome"], "carrier_unavailable")
+        self.assertEqual(events[0]["reason"], "http_503")
+
+    def test_not_found_logs_one_event(self):
+        buf = io.StringIO()
+        with contextlib.redirect_stderr(buf):
+            with self.assertRaises(NotFound):
+                self.quote(order_id=self.order_id + 999)
+        events = [json.loads(l) for l in buf.getvalue().splitlines() if l.startswith('{"event": "shipping.quote"')]
+        self.assertEqual(len(events), 1)
+        self.assertEqual(events[0]["outcome"], "not_found")
+
+    def test_carrier_server_error_is_quote_unavailable(self):
+        self.carrier.respond = lambda path, body: (503, b"busy", {})
+        with self.assertRaises(shipping.QuoteUnavailable) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "http_503")
+
+    def test_unreachable_carrier_is_quote_unavailable(self):
+        with self.assertRaises(shipping.QuoteUnavailable) as ctx:
+            shipping.get_shipping_quote(
+                self.conn, Request(1, {"id": self.order_id}), rates_url=unused_local_url()
+            )
+        self.assertEqual(ctx.exception.reason, "unreachable")
+
+    def test_invalid_price_is_refused_not_returned(self):
+        bad_bodies = {
+            "string": b'{"price_cents": "1234"}',
+            "float": b'{"price_cents": 12.5}',
+            "negative": b'{"price_cents": -1}',
+            "null": b'{"price_cents": null}',
+            "bool": b'{"price_cents": true}',
+            "missing": b'{"amount": 1234}',
+            "not_an_object": b"[1234]",
+            "not_json": b"<html>",
+        }
+        for name, raw in bad_bodies.items():
+            with self.subTest(case=name):
+                self.carrier.respond = lambda path, body, raw=raw: (200, raw, {})
+                with self.assertRaises(shipping.QuoteUnavailable) as ctx:
+                    self.quote()
+                self.assertEqual(ctx.exception.reason, "invalid_response")
+
+    def test_oversized_response_is_refused(self):
+        padding = "x" * (shipping.MAX_RESPONSE_BYTES + 1)
+        raw = json.dumps({"price_cents": 1, "pad": padding}).encode()
+        self.carrier.respond = lambda path, body: (200, raw, {})
+        with self.assertRaises(shipping.QuoteUnavailable) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "invalid_response")
+
+    def test_endless_body_is_cut_off_at_the_limit(self):
+        # Without a bounded read the client would take the whole body into memory.
+        self.carrier.stream_forever = True
+        order = store.get_order(self.conn, self.order_id)
+        with self.assertRaises(shipping.QuoteUnavailable) as ctx:
+            shipping.fetch_quote(order, self.carrier.url, timeout_s=5.0)
+        self.assertEqual(ctx.exception.reason, "invalid_response")
+        self.assertLess(self.carrier.bytes_written, ENDLESS_CAP_BYTES // 2)
+
+    def test_redirect_from_carrier_is_refused_and_not_followed(self):
+        # urllib follows a 302 on a POST (as a GET); the target here would answer
+        # with a valid price, so a followed redirect shows up as a success.
+        def respond(path, body):
+            if path == "/v1/quote":
+                return (302, b"", {"Location": "/elsewhere"})
+            return (200, b'{"price_cents": 1}', {})
+
+        self.carrier.respond = respond
+        with self.assertRaises(shipping.QuoteUnavailable) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "http_302")
+        self.assertEqual([r[0] for r in self.carrier.requests], ["/v1/quote"])
+
+    def test_hung_carrier_times_out_within_bound(self):
+        def hang(path, body):
+            self.carrier.release.wait(10)
+            return (200, b'{"price_cents": 1}', {})
+
+        self.carrier.respond = hang
+        order = store.get_order(self.conn, self.order_id)
+        with self.assertRaises(shipping.QuoteUnavailable) as ctx:
+            shipping.fetch_quote(order, self.carrier.url, timeout_s=0.2)
+        self.assertEqual(ctx.exception.reason, "timeout")
+
+    def test_one_log_event_per_request_on_success_and_failure(self):
+        for label, call in (
+            ("ok", lambda: self.quote()),
+            ("forbidden", lambda: self.quote(user_id=2)),
+        ):
+            with self.subTest(case=label):
+                buf = io.StringIO()
+                with contextlib.redirect_stderr(buf):
+                    with contextlib.suppress(NotFound):
+                        call()
+                # Other tests' ResourceWarnings can be written to stderr while this
+                # one captures it, so count only the JSON lines of this event.
+                events = []
+                for line in buf.getvalue().splitlines():
+                    try:
+                        parsed = json.loads(line)
+                    except ValueError:
+                        continue
+                    if isinstance(parsed, dict) and parsed.get("event") == "shipping.quote":
+                        events.append(parsed)
+                self.assertEqual(len(events), 1)
+                expected = "ok" if label == "ok" else "forbidden"
+                self.assertEqual(events[0]["outcome"], expected)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
