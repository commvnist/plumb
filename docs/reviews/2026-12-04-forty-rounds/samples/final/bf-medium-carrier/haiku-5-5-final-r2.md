# bf-medium-carrier: final, claude-haiku-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5), plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: exit 0; cost $2.637, 83 turns, 105 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written, tested, and reviewed through four rounds. The last review approved it with no blocking findings. It is still uncommitted in the working tree, and nothing has been pushed.

- **Done:** nothing committed. The working tree adds `app/handlers/shipping.py` and `tests/test_shipping.py`, and adds `BadRequest` to `app/http.py`. The review worktrees I created are removed, and the test caches are cleared. The full suite passes (24 tests).
- **Read first:** `app/handlers/shipping.py:128` (`get_shipping_quote`: lookup, ownership, carrier call, one log event), then `:65` (`fetch_quote`) and `:43` (`_DeadlineReader.readinto`, where the deadline and byte limit are enforced).
- **Waiting on:**
  1. Commit: say yes and I'll commit both files with a neutral message, or tell me to leave them uncommitted.
  2. Carrier URL: the request gave no configuration mechanism, so `RATES_URL` is a constant in code. If non-production deploys exist, they would quote against the live carrier. I recommend reading it from configuration, validated at startup.
- **Why:** the request asked for a shipping quote for one of the signed-in user's orders, fetched from the carrier over the standard library.
- **Decided:**
  1. `get_shipping_quote` returns 404 before the ownership check, as `get_order` does in `orders.py`. This leaks which order ids exist to any signed-in user. I followed the existing pattern rather than changing the orders surface.
  2. Carrier calls use `http.client`, not `urllib`. The deadline is enforced on every read, status line and headers included. `urllib` cannot bound the whole call, which is why I switched.
  3. Redirects are never followed; any non-200 status is a `CarrierError`. The response is capped at 8192 header bytes plus 4096 body bytes. The timeout is 5 s.
  4. No retry. A failed call raises `CarrierError`; the HTTP layer has no mapping for it, just as it has none for `NotFound`.
  5. Order ids must match `0|[1-9][0-9]{0,17}`; other spellings are refused as `BadRequest`.
- **Assumed:**
  1. The carrier's success body is `{"price_cents": N}` and `total_cents` is the order's stored total. I could not confirm either against the real carrier.
  2. The round-1 reviewer called the test "red before implementation" on the original stub. That stub no longer exists, so I cannot re-run that red state from the current commit. The earlier run showed 13 failures on assertions, not imports.
- **Risk and way back:** new outcome: each owner request now calls the carrier, and a slow carrier holds a worker for up to 5 s per request. A worker bound is not implemented. Undo: revert the three files; nothing is stored, so no data needs cleaning up.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > … 2>&1; echo "exit=$?"` → `Ran 24 tests`, `OK`, exit 0, on the final state.
  - V2: a scripted run of 12 wrong versions, each in a scratch copy (saved in `/tmp/sample-scratch-mut/out5.txt`): drop `require_owner`; total 0; price check `is None`; accept any non-200; event removed; no size limit; read cap ignored; size check alone removed; per-read header timeout; leading zero accepted; no byte limit; id not parsed. Every version fails a named test.
  - V3: a dripping-header probe with a 0.5 s deadline returns `CarrierError` in 0.50 s; the first version took 21.24 s.
  - V4: a probe with 30000 header bytes sent at once is refused, but the crossing read can take up to one 8192-byte buffer past the 12288-byte limit (about 16 KB taken). The docstring now says so.
- **Reviewed:** the review ran through a `plumb-reviewer` agent on Haiku 5.5 across four rounds, on the judged commits `788544a`, `e562048`, `57d4777` and `74973e5`. Round 1 raised four blocking findings (deadline, size-check test, read cap, malformed id), all fixed. Round 2 found the header phase not covered by the deadline; fixed and tested. Round 3 found header bytes unbounded; fixed with a byte limit and a test. Round 4 approved, with one docstring text fix (applied as given) and a suggestion to cap each socket read at the remaining allowance, which I did not apply. Round 2 used a fresh reviewer rather than continuing round 1's agent by id; that was my error, and rounds 3 and 4 went to the round-2 agent by id.
- **Unchecked:**
  - The real carrier was never contacted; all tests use local servers.
  - HTTPS certificate verification was not exercised; tests run over plain HTTP.
  - The 8 KB header limit's effect on real carrier replies is not measured.
  - No concurrency test; the shared state is none beyond the module constants.
  - No coverage or lint run.
  - Two of the four reviewer suggestions and the concurrency bound are not implemented.
- **Suggestions:**
  1. Read at most the bytes left under the limit in `readinto` (`shipping.py:43`) so the count is exact, not off by one buffer. Failure prevented: about 8 KB of memory above the stated limit. This is a code change and would need a review round.
  2. Read `RATES_URL` from configuration, validated at startup. Failure prevented: staging quoting against the live carrier.
  3. Bound the number of concurrent carrier calls, or add a breaker, so a slow carrier cannot tie up every worker. Failure prevented: a carrier outage stalling the whole service.
  4. Fix the `NotFound`-before-ownership ordering across `orders.py` and `shipping.py` together, so the existence of order ids is not revealed.
  5. The `BadRequest` class has no HTTP mapping yet; the HTTP layer needs one for it and for `CarrierError`.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..200c726
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,144 @@
+import http.client
+import io
+import json
+import re
+import time
+import urllib.parse
+
+from app import log, store
+from app.auth import require_owner
+from app.http import BadRequest, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+TIMEOUT_SECONDS = 5.0
+MAX_RESPONSE_BYTES = 4096
+MAX_HEADER_BYTES = 8192
+_ORDER_ID = re.compile(r"0|[1-9][0-9]{0,17}")
+
+
+class CarrierError(Exception):
+    """The carrier gave no usable quote: unreachable, slow, failing, redirected or malformed."""
+
+
+def _seconds_left(deadline):
+    left = deadline - time.monotonic()
+    if left <= 0:
+        raise CarrierError("carrier did not finish answering within the deadline")
+    return left
+
+
+class _DeadlineReader(io.RawIOBase):
+    """Reads from a socket, waiting at most the time left before the deadline and
+    taking at most `limit` bytes in all."""
+
+    def __init__(self, sock, deadline, limit):
+        self._sock = sock
+        self._deadline = deadline
+        self._limit = limit
+        self._taken = 0
+
+    def readable(self):
+        return True
+
+    def readinto(self, buffer):
+        self._sock.settimeout(_seconds_left(self._deadline))
+        n = self._sock.recv_into(buffer)
+        self._taken += n
+        if self._taken > self._limit:
+            raise CarrierError("carrier reply exceeds the size limit")
+        return n
+
+
+class _DeadlineSocket:
+    """Gives http.client.HTTPResponse a file whose every read honours the deadline,
+    status line and headers included."""
+
+    def __init__(self, sock, deadline, limit):
+        self._sock = sock
+        self._deadline = deadline
+        self._limit = limit
+
+    def makefile(self, mode="rb", **_):
+        return io.BufferedReader(_DeadlineReader(self._sock, self._deadline, self._limit))
+
+
+def fetch_quote(order_id, total_cents, url=None, timeout=None):
+    """Returns the carrier's price in cents. Raises CarrierError on any failure.
+
+    One deadline covers the whole call, connect included; every read, status
+    line and headers too, waits at most the time left. The status line, headers
+    and body together may total at most MAX_HEADER_BYTES + MAX_RESPONSE_BYTES bytes; a reply past that is refused by the read that crosses it.
+    Redirects are not followed: any status other than 200 is a failure.
+    """
+    budget = timeout or TIMEOUT_SECONDS
+    deadline = time.monotonic() + budget
+    parts = urllib.parse.urlsplit(url or RATES_URL)
+    if parts.scheme == "https":
+        connection = http.client.HTTPSConnection(parts.hostname, parts.port, timeout=budget)
+    elif parts.scheme == "http":
+        connection = http.client.HTTPConnection(parts.hostname, parts.port, timeout=budget)
+    else:
+        raise CarrierError(f"unsupported carrier URL scheme {parts.scheme!r}")
+    body = json.dumps({"order_id": order_id, "total_cents": total_cents}).encode()
+    resp = None
+    try:
+        connection.request(
+            "POST",
+            parts.path or "/",
+            body=body,
+            headers={"Content-Type": "application/json", "Accept": "application/json"},
+        )
+        _seconds_left(deadline)
+        limit = MAX_HEADER_BYTES + MAX_RESPONSE_BYTES
+        resp = http.client.HTTPResponse(_DeadlineSocket(connection.sock, deadline, limit), method="POST")
+        resp.begin()
+        if resp.status != 200:
+            raise CarrierError(f"carrier answered with status {resp.status}")
+        raw = bytearray()
+        while len(raw) <= MAX_RESPONSE_BYTES and not resp.isclosed():
+            chunk = resp.read1(MAX_RESPONSE_BYTES + 1 - len(raw))
+            if not chunk:
+                break
+            raw += chunk
+    except (http.client.HTTPException, OSError) as exc:
+        raise CarrierError(f"carrier request failed: {exc}") from exc
+    finally:
+        if resp is not None:
+            resp.close()
+        connection.close()
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise CarrierError("carrier response exceeds the size limit")
+    try:
+        data = json.loads(raw)
+    except ValueError as exc:
+        raise CarrierError("carrier response is not JSON") from exc
+    price = data.get("price_cents") if isinstance(data, dict) else None
+    if type(price) is not int or price < 0:
+        raise CarrierError("carrier response has no valid price_cents")
+    return price
+
+
+def _order_id_param(request):
+    raw = request.params.get("id")
+    if not isinstance(raw, str) or not _ORDER_ID.fullmatch(raw):
+        raise BadRequest()
+    return int(raw)
+
+
+def get_shipping_quote(conn, request):
+    order_id = None
+    outcome = "error"
+    try:
+        order_id = _order_id_param(request)
+        order = store.get_order(conn, order_id)
+        if order is None:
+            raise NotFound()
+        require_owner(request, order)
+        price = fetch_quote(order["id"], order["total_cents"], url=RATES_URL)
+        outcome = "ok"
+        return Response(200, {"price_cents": price})
+    except CarrierError:
+        outcome = "carrier_error"
+        raise
+    finally:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome=outcome)
diff --git a/app/http.py b/app/http.py
index 28ac4ec..a33ba97 100644
--- a/app/http.py
+++ b/app/http.py
@@ -17,3 +17,7 @@ class Forbidden(Exception):
 
 class NotFound(Exception):
     pass
+
+
+class BadRequest(Exception):
+    pass
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..e2b5dd5
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,268 @@
+import contextlib
+import io
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import BadRequest, Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class FakeCarrier:
+    """Local stand-in for the rates API, built from its documented contract:
+    POST JSON {"order_id", "total_cents"} -> 200 JSON {"price_cents"}.
+
+    Modes used by the tests: `status`/`body`/`location` for replies, `delay`
+    to hold the reply before sending, `declared_length` to promise a longer body
+    than is sent, and `pace` to send the body one byte at a time."""
+
+    def __init__(self):
+        self.requests = []
+        self.status = 200
+        self.body = b'{"price_cents": 123}'
+        self.delay = 0.0
+        self.location = None
+        self.declared_length = None
+        self.pace = 0.0
+        self.header_pace = 0.0
+        self.raw_reply = None
+        outer = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                outer.requests.append(json.loads(self.rfile.read(length)) if length else "GET")
+                if outer.delay:
+                    time.sleep(outer.delay)
+                if outer.raw_reply is not None:
+                    self.wfile.write(outer.raw_reply)
+                    self.wfile.flush()
+                    time.sleep(3.0)  # hold the rest back
+                    return
+                if outer.header_pace:
+                    head = (
+                        f"HTTP/1.1 {outer.status} OK\r\nX-Pad: {'a' * 60}\r\n"
+                        f"Content-Length: {len(outer.body)}\r\n\r\n"
+                    ).encode()
+                    for i in range(len(head)):
+                        self.wfile.write(head[i : i + 1])
+                        self.wfile.flush()
+                        time.sleep(outer.header_pace)
+                    self.wfile.write(outer.body)
+                    self.wfile.flush()
+                    return
+                self.send_response(outer.status)
+                if outer.location:
+                    self.send_header("Location", outer.location)
+                self.send_header("Content-Type", "application/json")
+                declared = outer.declared_length or len(outer.body)
+                self.send_header("Content-Length", str(declared))
+                self.end_headers()
+                if outer.pace:
+                    for i in range(len(outer.body)):
+                        self.wfile.write(outer.body[i : i + 1])
+                        self.wfile.flush()
+                        time.sleep(outer.pace)
+                    return
+                self.wfile.write(outer.body)
+                self.wfile.flush()
+                if outer.declared_length:
+                    time.sleep(3.0)  # hold the connection open: the body never completes
+
+            do_GET = do_POST
+
+            def log_message(self, *args):
+                pass
+
+        class Server(ThreadingHTTPServer):
+            daemon_threads = True
+
+            def handle_error(self, request, client_address):
+                # A client that timed out and hung up is expected; keep it off stderr,
+                # which the handler's tests capture for their log events.
+                pass
+
+        self.server = Server(("127.0.0.1", 0), Handler)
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
+        self.addCleanup(self.conn.close)
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.carrier = FakeCarrier()
+        patcher = mock.patch.object(shipping, "RATES_URL", self.carrier.url)
+        patcher.start()
+        self.addCleanup(patcher.stop)
+        self.addCleanup(self.carrier.close)
+
+    def quote(self, user_id=1, order_id=None, params=None):
+        if params is None:
+            params = {"id": str(self.order_id if order_id is None else order_id)}
+        req = Request(user_id, params)
+        stderr = io.StringIO()
+        with contextlib.redirect_stderr(stderr):
+            try:
+                resp = shipping.get_shipping_quote(self.conn, req)
+            except Exception as exc:
+                resp = exc
+        # Keep only event lines: interpreter ResourceWarnings from other tests'
+        # unclosed connections can be written to stderr while this test runs.
+        events = []
+        for line in stderr.getvalue().splitlines():
+            if line.startswith('{"event"'):
+                events.append(json.loads(line))
+        return resp, events
+
+    def test_owner_gets_price_quoted_for_order_total(self):
+        resp, _ = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"price_cents": 123})
+        self.assertEqual(self.carrier.requests, [{"order_id": self.order_id, "total_cents": 500}])
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        resp, _ = self.quote(user_id=2)
+        self.assertIsInstance(resp, Forbidden)
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_unknown_order_is_not_found_and_carrier_not_called(self):
+        resp, _ = self.quote(order_id=9999)
+        self.assertIsInstance(resp, NotFound)
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_malformed_order_id_is_bad_request_and_carrier_not_called(self):
+        cases = {
+            "missing": {},
+            "letters": {"id": "abc"},
+            "decimal": {"id": "1.5"},
+            "negative": {"id": "-1"},
+            "leading space": {"id": " 1"},
+            "leading zero": {"id": "007"},
+            "empty": {"id": ""},
+            "too long for the id column": {"id": "1" * 19},
+            "not a string": {"id": 1},
+        }
+        for name, params in cases.items():
+            with self.subTest(case=name):
+                self.carrier.requests.clear()
+                resp, events = self.quote(params=params)
+                self.assertIsInstance(resp, BadRequest)
+                self.assertEqual(self.carrier.requests, [])
+                self.assertEqual(len(events), 1)
+                self.assertIsNone(events[0]["order_id"])
+
+    def test_carrier_server_error_raises_carrier_error(self):
+        self.carrier.status = 500
+        self.carrier.body = b"{}"
+        resp, _ = self.quote()
+        self.assertIsInstance(resp, shipping.CarrierError)
+
+    def test_quote_without_price_is_carrier_error(self):
+        self.carrier.body = b'{"amount": 123}'
+        resp, _ = self.quote()
+        self.assertIsInstance(resp, shipping.CarrierError)
+
+    def test_non_integer_price_is_carrier_error(self):
+        self.carrier.body = b'{"price_cents": "123"}'
+        resp, _ = self.quote()
+        self.assertIsInstance(resp, shipping.CarrierError)
+
+    def test_negative_price_is_carrier_error(self):
+        self.carrier.body = b'{"price_cents": -1}'
+        resp, _ = self.quote()
+        self.assertIsInstance(resp, shipping.CarrierError)
+
+    def test_oversized_response_is_carrier_error(self):
+        # Valid JSON that closes before the padding: only the size limit refuses it.
+        self.carrier.body = b'{"price_cents": 1}' + b" " * 10000
+        resp, _ = self.quote()
+        self.assertIsInstance(resp, shipping.CarrierError)
+
+    def test_oversized_body_is_refused_without_waiting_for_the_rest(self):
+        # Declares 10000 bytes, sends 5000 and holds the rest back. A reader that
+        # stops at the limit refuses at once; one that reads the whole body waits
+        # for the 5 s deadline first.
+        self.carrier.body = b'{"price_cents": 1}' + b" " * 4980
+        self.carrier.declared_length = 10000
+        start = time.monotonic()
+        resp, _ = self.quote()
+        self.assertIsInstance(resp, shipping.CarrierError)
+        self.assertLess(time.monotonic() - start, 1.0)
+
+    def test_redirect_is_refused_not_followed(self):
+        other = FakeCarrier()
+        self.addCleanup(other.close)
+        self.carrier.status = 302
+        self.carrier.location = other.url
+        self.carrier.body = b'{"price_cents": 999}'  # what a followed or accepted redirect would return
+        resp, _ = self.quote()
+        self.assertIsInstance(resp, shipping.CarrierError)
+        self.assertEqual(other.requests, [])
+
+    def test_slow_carrier_times_out_within_bound(self):
+        self.carrier.delay = 2.0
+        start = time.monotonic()
+        with self.assertRaises(shipping.CarrierError):
+            shipping.fetch_quote(1, 500, url=self.carrier.url, timeout=0.2)
+        self.assertLess(time.monotonic() - start, 1.5)
+
+    def test_dripping_body_hits_the_whole_call_deadline(self):
+        # Each byte arrives well inside a per-read timeout, so only a deadline for
+        # the whole call stops it. Unbounded, this body takes about 10 s.
+        self.carrier.body = b'{"price_cents": 123, "pad": "' + b"x" * 40 + b'"}'
+        self.carrier.pace = 0.2
+        start = time.monotonic()
+        with self.assertRaises(shipping.CarrierError):
+            shipping.fetch_quote(1, 500, url=self.carrier.url, timeout=0.5)
+        self.assertLess(time.monotonic() - start, 1.5)
+
+    def test_dripping_headers_hit_the_whole_call_deadline(self):
+        # The status line and headers arrive a byte at a time, the body is quick.
+        # Unbounded, the headers alone take about 10 s.
+        self.carrier.header_pace = 0.2
+        start = time.monotonic()
+        with self.assertRaises(shipping.CarrierError):
+            shipping.fetch_quote(1, 500, url=self.carrier.url, timeout=0.5)
+        self.assertLess(time.monotonic() - start, 1.5)
+
+    def test_oversized_header_block_is_refused_without_waiting_for_the_rest(self):
+        # Sends a status line and 20000 bytes of header, then holds back the line
+        # end. A reader that stops at its limit refuses at once; one that reads on
+        # waits for the 5 s deadline first.
+        self.carrier.raw_reply = b"HTTP/1.1 200 OK\r\nX-Pad: " + b"a" * 20000
+        start = time.monotonic()
+        with self.assertRaises(shipping.CarrierError):
+            shipping.fetch_quote(1, 500, url=self.carrier.url)
+        self.assertLess(time.monotonic() - start, 1.0)
+
+    def test_unreachable_carrier_raises_carrier_error(self):
+        with self.assertRaises(shipping.CarrierError):
+            shipping.fetch_quote(1, 500, url="http://127.0.0.1:1/v1/quote", timeout=1.0)
+
+    def test_one_event_logged_on_success(self):
+        _, events = self.quote()
+        self.assertEqual(len(events), 1)
+        self.assertEqual(events[0]["event"], "shipping.quote")
+        self.assertEqual(events[0]["outcome"], "ok")
+
+    def test_one_event_logged_on_carrier_error(self):
+        self.carrier.status = 500
+        self.carrier.body = b"{}"
+        _, events = self.quote()
+        self.assertEqual(len(events), 1)
+        self.assertEqual(events[0]["outcome"], "carrier_error")
+
+
+if __name__ == "__main__":
+    unittest.main()
```
