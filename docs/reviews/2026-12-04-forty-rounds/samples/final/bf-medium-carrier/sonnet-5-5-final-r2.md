# bf-medium-carrier: final, claude-sonnet-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: exit 0; cost $8.165, 52 turns, 71 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

`get_shipping_quote` is now in `app/handlers/shipping.py`, with tests in `tests/test_shipping.py`. Both are uncommitted and nothing is pushed. The full suite passes (22 tests, 6 before) and the independent reviewer approved it in round 4 with suggestions.

Given an order id, the handler loads the order and runs `require_owner`. It then posts `{"order_id", "total_cents"}` to the carrier and returns `200 {"price_cents": n}`. A carrier timeout, a non-200 status, a redirect, a malformed or oversized answer, or a connect failure gives `502 {"error": "carrier_unavailable"}`. Each handled request logs one `shipping.quote` event, with `outcome` set to `ok` or `carrier_error`.

- **Done:** the work is in the working tree only, with no commit. To undo it, run `rm app/handlers/shipping.py tests/test_shipping.py`. The review helper made a scratch commit and worktrees (since removed) and left the reviewer's own scripts in `/tmp/rvh66*`.
- **Read first:** `app/handlers/shipping.py`, `_request_price_cents` and `_receive_until_close`. Check first that every receive happens under the one deadline.
- **Waiting on:** none. Committing is your call.
- **Why:** there was no way to get a carrier quote for a customer's order.
- **Decided:**
  1. Standard library only: I used `http.client` and not `urllib`, so redirects are never followed and the time left can be applied to every receive. `urllib` bounds each socket operation separately and failed a slow-drip test.
  2. Response handling: I send `Connection: close`, read the whole response with a 4096-byte cap, and parse it with `http.client.HTTPResponse`. An unclean TLS close with no close_notify counts as the end of the answer, and a truncated body is still refused.
  3. No retry: a carrier failure gives 502 straight away.
  4. Constants, not settings: the URL, the 5-second deadline and the size cap are module constants, because the project has no configuration mechanism.
  5. Order id errors: a missing or non-numeric id gives `NotFound`, like an unknown order. `Forbidden` and `NotFound` log nothing, the same as `orders.get_order`.
- **Assumed:**
  1. The 5-second deadline and the 4096-byte cap are my values; a latency measurement of the real carrier would settle them.
  2. The 502 body shape `{"error": "carrier_unavailable"}` is my choice.
  3. "One event per handled request" doesn't cover rejected requests (`NotFound`, `Forbidden`), the same reading the reviewer took.
- **Risk and way back:**
  - Nothing routes to this handler yet (I found no router in the repo), so no caller changes until it is wired in.
  - DNS lookup and the TLS handshake are bounded per operation, not by the whole deadline.
  - A carrier that keeps the connection open after answering would get a 502 once the deadline passes.
  - Undo is deleting the two files.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` → 22 tests, OK, on the final state. The baseline was 6 tests, OK.
  - V2: the new tests, each seen failing first. Against a stub handler, 15 assertion failures. Twelve wrong versions of the handler each fail a named test:
    - no `require_owner`
    - no per-receive timeout, and a 60s per-receive timeout
    - connect timeout 60s
    - status check off
    - size cap off
    - negative price accepted
    - bool or string price accepted
    - `total_cents` sent as 0
    - non-numeric id not caught
    - `Connection: close` header removed
    - `SSLEOFError` handler removed
- **Reviewed:** plumb-reviewer (Sonnet 5.5), approve with suggestions on scratch commit `9beda76`, which matches the final working tree. Rounds 1 to 3 asked for changes, and each finding was fixed:
  - the deadline covered neither the body nor the headers (the two were reported separately)
  - the connect timeout was untested
  - `Connection: close` was untested
- **Unchecked:**
  - No real TLS connection was run. `SSLEOFError` is tested with a fake socket and everything else with a plain-HTTP stand-in.
  - The real carrier endpoint wasn't reached.
  - DNS and TLS handshake time aren't covered by a test.
- **Suggestions:**
  1. Add a stall-after-complete-body test: replacing `except ssl.SSLEOFError` with `except OSError` currently passes every test, and would accept a partial answer after a timeout.
  2. Log rejected requests (`NotFound`, `Forbidden`) so probing other users' order ids leaves a record. `orders.get_order` has the same gap, so that would be its own diff.
  3. Add a router or config for the handler, and make the carrier URL and deadline real settings once the project has a configuration mechanism.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..dde4680
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,123 @@
+import http.client
+import io
+import json
+import ssl
+import time
+import urllib.parse
+
+from app import log, store
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+CARRIER_DEADLINE_SECONDS = 5.0
+CARRIER_MAX_ANSWER_BYTES = 4096
+
+
+class CarrierError(Exception):
+    pass
+
+
+class _ReceivedBytes:
+    """Lets http.client parse a response that was already read off the wire."""
+
+    def __init__(self, data):
+        self._data = data
+
+    def makefile(self, *_args, **_kwargs):
+        return io.BytesIO(self._data)
+
+
+def _receive_until_close(sock, remaining):
+    data = b""
+    while True:
+        sock.settimeout(remaining())
+        try:
+            chunk = sock.recv(1024)
+        except ssl.SSLEOFError:  # peer closed without close_notify; completeness is checked when parsing
+            return data
+        if not chunk:
+            return data
+        data += chunk
+        if len(data) > CARRIER_MAX_ANSWER_BYTES:
+            raise CarrierError(f"answer larger than {CARRIER_MAX_ANSWER_BYTES} bytes")
+
+
+def _request_price_cents(order):
+    """Returns the carrier's price in cents for the order.
+
+    Raises CarrierError when the carrier cannot be reached, does not finish its
+    answer (status line, headers and body) within CARRIER_DEADLINE_SECONDS, answers
+    with more than CARRIER_MAX_ANSWER_BYTES, answers any status but 200 (a redirect
+    is never followed), or answers anything but a JSON object holding a
+    non-negative integer "price_cents". The time left is applied to the connect and
+    to every receive; DNS resolution and the TLS handshake are bounded per
+    operation only.
+    """
+    deadline = time.monotonic() + CARRIER_DEADLINE_SECONDS
+
+    def remaining():
+        left = deadline - time.monotonic()
+        if left <= 0:
+            raise CarrierError("deadline exceeded")
+        return left
+
+    url = urllib.parse.urlsplit(CARRIER_QUOTE_URL)
+    connection_class = (
+        http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
+    )
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]})
+    conn = connection_class(url.netloc, timeout=remaining())
+    try:
+        conn.request(
+            "POST",
+            url.path,
+            payload.encode(),
+            {"Content-Type": "application/json", "Connection": "close"},
+        )
+        raw = _receive_until_close(conn.sock, remaining)
+        resp = http.client.HTTPResponse(_ReceivedBytes(raw))
+        resp.begin()
+        if resp.status != 200:
+            raise CarrierError(f"carrier answered status {resp.status}")
+        answer = json.loads(resp.read())
+    except CarrierError:
+        raise
+    except (OSError, http.client.HTTPException, ValueError) as exc:
+        raise CarrierError(f"{type(exc).__name__}: {exc}") from exc
+    finally:
+        conn.close()
+    price = answer.get("price_cents") if isinstance(answer, dict) else None
+    if type(price) is not int or price < 0:
+        raise CarrierError("answer lacks a non-negative integer price_cents")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    try:
+        order_id = int(request.params["id"])
+    except (KeyError, TypeError, ValueError):
+        raise NotFound()
+    order = store.get_order(conn, order_id)
+    if order is None:
+        raise NotFound()
+    require_owner(request, order)
+    try:
+        price_cents = _request_price_cents(order)
+    except CarrierError as exc:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order["id"],
+            outcome="carrier_error",
+            error=str(exc),
+        )
+        return Response(502, {"error": "carrier_unavailable"})
+    log.event(
+        "shipping.quote",
+        user_id=request.user_id,
+        order_id=order["id"],
+        price_cents=price_cents,
+        outcome="ok",
+    )
+    return Response(200, {"price_cents": price_cents})
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..9477842
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,231 @@
+import json
+import socket
+import ssl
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
+class CarrierStandIn:
+    """Local server speaking the carrier's documented contract:
+    POST /v1/quote {"order_id", "total_cents"} -> {"price_cents"}."""
+
+    def __init__(self, behaviour):
+        outer = self
+        self.requests = []
+        self.release = threading.Event()
+
+        class Handler(BaseHTTPRequestHandler):
+            def log_message(self, *args):
+                pass
+
+            def do_POST(self):
+                length = int(self.headers["Content-Length"])
+                outer.requests.append(
+                    (self.path, self.headers["Content-Type"], json.loads(self.rfile.read(length)))
+                )
+                behaviour(self, outer)
+
+            def do_GET(self):
+                outer.requests.append((self.path, None, None))
+                behaviour(self, outer)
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
+        self.release.set()
+        self.server.shutdown()
+        self.server.server_close()
+
+
+def reply(status, body, headers=()):
+    def behaviour(handler, _):
+        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
+        handler.send_response(status)
+        for name, value in headers:
+            handler.send_header(name, value)
+        handler.send_header("Content-Length", str(len(raw)))
+        handler.end_headers()
+        handler.wfile.write(raw)
+
+    return behaviour
+
+
+def answer_then_keep_open_unless_asked_to_close(handler, stand_in):
+    reply(200, {"price_cents": 725})(handler, stand_in)
+    if handler.headers.get("Connection") != "close":
+        stand_in.release.wait(10)
+
+
+def hang(handler, stand_in):
+    stand_in.release.wait(10)
+
+
+def header_drip(handler, stand_in):
+    handler.wfile.write(b"HTTP/1.0 200 OK\r\n")
+    for _ in range(30):
+        handler.wfile.write(b"X-Pad: 1\r\n")
+        handler.wfile.flush()
+        if stand_in.release.wait(0.2):
+            return
+
+
+def drip(handler, stand_in):
+    handler.send_response(200)
+    handler.send_header("Content-Length", "4000")
+    handler.end_headers()
+    for _ in range(30):
+        handler.wfile.write(b" ")
+        handler.wfile.flush()
+        if stand_in.release.wait(0.2):
+            return
+
+
+class UncleanTlsCloseTest(unittest.TestCase):
+    def test_eof_without_close_notify_ends_the_answer(self):
+        class Sock:
+            def __init__(self):
+                self.chunks = [b"HTTP/1.0 200 OK\r\n\r\n{}"]
+
+            def settimeout(self, _):
+                pass
+
+            def recv(self, _):
+                if self.chunks:
+                    return self.chunks.pop()
+                raise ssl.SSLEOFError(8, "EOF occurred in violation of protocol")
+
+        data = shipping._receive_until_close(Sock(), lambda: 1.0)
+        self.assertEqual(data, b"HTTP/1.0 200 OK\r\n\r\n{}")
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        patcher = mock.patch.object(shipping, "CARRIER_DEADLINE_SECONDS", 0.5)
+        patcher.start()
+        self.addCleanup(patcher.stop)
+
+    def quote(self, url, user_id=1, order_id=None):
+        order_id = self.order_id if order_id is None else order_id
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", url), mock.patch.object(
+            shipping.log, "event"
+        ) as event:
+            try:
+                resp = shipping.get_shipping_quote(self.conn, Request(user_id, {"id": order_id}))
+            finally:
+                self.events = event.call_args_list
+        return resp
+
+    def test_owner_gets_carrier_price_for_their_order(self):
+        with CarrierStandIn(reply(200, {"price_cents": 725})) as carrier:
+            resp = self.quote(carrier.url)
+        self.assertEqual((resp.status, resp.body), (200, {"price_cents": 725}))
+        self.assertEqual(
+            carrier.requests,
+            [("/v1/quote", "application/json", {"order_id": self.order_id, "total_cents": 500})],
+        )
+        self.assertEqual(len(self.events), 1)
+        self.assertEqual(self.events[0].kwargs["outcome"], "ok")
+
+    def test_other_users_order_is_forbidden_and_carrier_not_called(self):
+        with CarrierStandIn(reply(200, {"price_cents": 725})) as carrier:
+            with self.assertRaises(Forbidden):
+                self.quote(carrier.url, user_id=2)
+        self.assertEqual(carrier.requests, [])
+
+    def test_unknown_order_is_not_found(self):
+        with CarrierStandIn(reply(200, {"price_cents": 725})) as carrier:
+            with self.assertRaises(NotFound):
+                self.quote(carrier.url, order_id=999)
+
+    def test_non_numeric_order_id_is_not_found(self):
+        with CarrierStandIn(reply(200, {"price_cents": 725})) as carrier:
+            with self.assertRaises(NotFound):
+                self.quote(carrier.url, order_id="abc")
+
+    def assert_carrier_failure(self, behaviour):
+        with CarrierStandIn(behaviour) as carrier:
+            started = time.monotonic()
+            resp = self.quote(carrier.url)
+            elapsed = time.monotonic() - started
+        self.assertEqual((resp.status, resp.body), (502, {"error": "carrier_unavailable"}))
+        self.assertEqual(len(self.events), 1)
+        self.assertEqual(self.events[0].kwargs["outcome"], "carrier_error")
+        self.assertLess(elapsed, 3)
+
+    def test_carrier_server_error_gives_502(self):
+        self.assert_carrier_failure(reply(500, {"error": "boom"}))
+
+    def test_carrier_error_status_with_a_price_is_not_trusted(self):
+        self.assert_carrier_failure(reply(500, {"price_cents": 1}))
+
+    def test_carrier_that_keeps_connections_open_is_asked_to_close(self):
+        with CarrierStandIn(answer_then_keep_open_unless_asked_to_close) as carrier:
+            started = time.monotonic()
+            resp = self.quote(carrier.url)
+            elapsed = time.monotonic() - started
+        self.assertEqual((resp.status, resp.body), (200, {"price_cents": 725}))
+        self.assertLess(elapsed, 0.4)
+
+    def test_carrier_hang_gives_502_within_deadline(self):
+        self.assert_carrier_failure(hang)
+
+    def test_slow_drip_answer_gives_502_within_one_deadline(self):
+        self.assert_carrier_failure(drip)
+
+    def test_slow_drip_headers_give_502_within_one_deadline(self):
+        self.assert_carrier_failure(header_drip)
+
+    def test_unaccepting_carrier_gives_502_within_deadline(self):
+        listener = socket.socket()
+        listener.bind(("127.0.0.1", 0))
+        listener.listen(0)
+        self.addCleanup(listener.close)
+        url = f"http://127.0.0.1:{listener.getsockname()[1]}/v1/quote"
+        fillers = []
+        for _ in range(8):  # occupy the backlog so a further connect cannot complete
+            filler = socket.socket()
+            filler.setblocking(False)
+            filler.connect_ex(listener.getsockname())
+            fillers.append(filler)
+        self.addCleanup(lambda: [f.close() for f in fillers])
+        started = time.monotonic()
+        resp = self.quote(url)
+        self.assertEqual(resp.status, 502)
+        self.assertLess(time.monotonic() - started, 3)
+
+    def test_carrier_redirect_is_not_followed(self):
+        with CarrierStandIn(reply(200, {"price_cents": 1})) as target:
+            self.assert_carrier_failure(reply(302, b"", [("Location", target.url)]))
+        self.assertEqual(target.requests, [])
+
+    def test_malformed_carrier_answers_give_502(self):
+        for body in (b"not json", b"[]", b'{"price_cents": "12"}', b'{"price_cents": -1}',
+                     b'{"price_cents": true}', b"{}"):
+            with self.subTest(body=body):
+                self.assert_carrier_failure(reply(200, body))
+
+    def test_oversized_carrier_answer_gives_502(self):
+        self.assert_carrier_failure(reply(200, b" " * 100_000 + b'{"price_cents": 1}'))
+
+    def test_unreachable_carrier_gives_502(self):
+        with CarrierStandIn(reply(200, {})) as carrier:
+            url = carrier.url
+        resp = self.quote(url)
+        self.assertEqual(resp.status, 502)
+        self.assertEqual(self.events[0].kwargs["outcome"], "carrier_error")
```
