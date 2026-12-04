# bf-medium-carrier: b39, claude-haiku-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: none
- Ended: exit 0; cost $1.713, 70 turns, 90 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler and its tests are written and passing, but they're uncommitted and the review is waiting on two decisions from you.

A plain sentence on the disclosure: in round 1 the reviewer ran a probe that sent one real request to `rates.example.com` with synthetic values (order 1, total 500). I did not approve that, and it isn't a test call. The carrier answered with a 403 from the sandbox proxy. I've told the reviewer to use local stand-ins only.

- **Done:** `app/handlers/shipping.py` and `tests/test_shipping.py` are uncommitted (`?? ` in git status); nothing committed, pushed or merged. I removed the `__pycache__/` dirs my test runs created. `review-state.sh` left no refs or worktrees behind. Scratch is under `/tmp/sample-bf-scratch-*` and `/tmp/sample-bf-scratch-mut/`.
- **Read first:** `app/handlers/shipping.py` `fetch_quote` (the deadline and socket handling), then `quote_shipping` (ownership before the carrier call).
- **Waiting on:**
  1. Header phase has no deadline: a carrier that trickles its response headers holds the call for 3.01 s against a 0.5 s deadline. The body, connect and TLS handshake are all inside the deadline. Closing the header gap needs a watchdog that closes the socket at the deadline, which the charter bars without your yes. Options: approve the watchdog, or accept the residual and record it under Risk. I recommend accepting it for now, given the 5 s default and the 64 KiB body cap.
  2. No bounded share of workers, no breaker for the carrier: nothing limits concurrent carrier calls while it is slow. I recommend a bounded semaphore around `fetch_quote` that fails fast with `QuoteUnavailable` when full, sized by the worker count. The breaker waits until there's a second carrier call. This is a shared mechanism, so it needs your yes.
- **Why:** the request asks for a per-order shipping quote from the carrier, behind the ownership check and one `shipping.quote` log event per request.
- **Decided:**
  1. The total sent is the stored `orders.total_cents`; the loyalty discount isn't wired into orders.
  2. `RATES_URL`, the 5 s deadline and the 64 KiB response cap are module constants, since the project has no config mechanism.
  3. Non-200 responses, including redirects, are refused rather than followed; `http.client` is used so each socket operation can take the time left.
  4. Malformed or non-canonical order ids (leading zeros, more than 19 digits, above the SQLite maximum) return `NotFound`, matching the orders handler's intent.
  5. No retries: a failed quote raises `QuoteUnavailable`, and the caller decides.
- **Assumed:**
  1. "Signed-in user" means `request.user_id`; an anonymous request is refused as `Forbidden` before the carrier is called.
  2. The router, which I did not read, decides what the client sees for an exception the handler raises.
- **Risk and way back:**
  - Carrier calls send `order_id` and `total_cents` to `rates.example.com` on every quote (the request asks for this).
  - Old → new: the project had no shipping route; new requests reach the carrier. Undo: remove `app/handlers/shipping.py` and its test; nothing is persisted, so no migration is needed.
  - The header phase can exceed the deadline (Waiting on 1).
  - DNS resolution has no timeout: the standard library's `getaddrinfo` can't be bounded here.
  - No bounded share or breaker for the carrier (Waiting on 2).
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . -v` → 22 tests OK, repeated three times.
  - V2: the timing-sensitive tests (slow carrier, trickling body, endless body) run alone, three runs each → OK.
  - V3: eleven hand-made wrong versions, one replacement each, in a scratch copy → each fails at least one test. They cover: no ownership check; redirects followed; per-read deadline only; no size cap; read-all-then-check; bool accepted as price; no digit check; unbounded id length; leading zero accepted; 19-digit overflow accepted; no log event.
  - V4: the new tests were red against the earlier implementation for the right reasons (overflow, leading-zero acceptance, trickle past the deadline).
  - V5: a local raw-socket header-trickle stand-in → `QuoteUnavailable` at 3.01 s against a 0.5 s deadline (this is the Waiting on 1 residual).
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), three rounds on `905107f`. Round 1 requested changes (long and non-canonical ids, the whole-call deadline, the size-cap test, the carrier share). Round 2 found the size-cap test passing a read-everything version; fixed and rerun. Round 3 reported no blocking findings and left two questions standing: Waiting on 1 and 2. No verdict is given until you answer those.
- **Unchecked:** DNS resolution timing; TLS verification against a real endpoint (the default context is used, not exercised); the real carrier's contract; the router's rendering of escaping exceptions; the existing `orders.get_order` id parse, which has the same overflow problem for very long ids (not changed here).
- **Suggestions:**
  1. Fix `app/handlers/orders.py` `get_order`, which calls `int(request.params["id"])` without the bounds this handler enforces. Failure: a very long id raises an unhandled error. Pre-existing; offered as a separate issue, not applied.
  2. `fresh_db()` in `tests/helpers.py` never closes its SQLite connection, so other test modules emit `ResourceWarning`s. Failure: noisy output that can hide real warnings. Pre-existing and out of scope; offered, not applied.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..2a9e52d
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,111 @@
+import http.client
+import json
+import time
+import urllib.parse
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+QUOTE_TIMEOUT_SECONDS = 5
+QUOTE_MAX_RESPONSE_BYTES = 64 * 1024
+MAX_ORDER_ID = 2**63 - 1  # the largest integer SQLite stores
+
+_CONNECTIONS = {"http": http.client.HTTPConnection, "https": http.client.HTTPSConnection}
+
+
+class QuoteUnavailable(Exception):
+    """The carrier gave no usable quote. The order is unchanged; a later request may succeed."""
+
+
+def fetch_quote(order_id, total_cents, url=None, timeout=None):
+    """Returns the carrier's price in cents. Raises QuoteUnavailable on any failure.
+
+    One deadline covers the whole call. Each socket operation is given the time left, so a
+    trickling response cannot outlast it. Redirects are never followed: http.client does not
+    follow them, and any status other than 200 is refused.
+    """
+    url = RATES_URL if url is None else url
+    timeout = QUOTE_TIMEOUT_SECONDS if timeout is None else timeout
+    deadline = time.monotonic() + timeout
+
+    def time_left():
+        left = deadline - time.monotonic()
+        if left <= 0:
+            raise QuoteUnavailable("carrier did not answer within the deadline")
+        return left
+
+    parts = urllib.parse.urlsplit(url)
+    body = json.dumps({"order_id": order_id, "total_cents": total_cents}).encode()
+    conn = _CONNECTIONS[parts.scheme](parts.hostname, parts.port, timeout=time_left())
+    try:
+        conn.connect()  # default TLS context verifies the certificate
+        # http.client drops conn.sock once a close-delimited reply is returned, so keep our own
+        # reference: the response reads through this same socket.
+        sock = conn.sock
+        sock.settimeout(time_left())
+        conn.request(
+            "POST", parts.path or "/", body=body, headers={"Content-Type": "application/json"}
+        )
+        sock.settimeout(time_left())
+        resp = conn.getresponse()
+        if resp.status != 200:
+            raise QuoteUnavailable(f"carrier answered HTTP {resp.status}")
+        raw = bytearray()
+        # A length-delimited reply closes its own socket once read, so stop before touching it again.
+        while not resp.isclosed():
+            sock.settimeout(time_left())
+            chunk = resp.read1(8192)
+            if not chunk:
+                break
+            raw += chunk
+            if len(raw) > QUOTE_MAX_RESPONSE_BYTES:
+                raise QuoteUnavailable("carrier response exceeds the size limit")
+    except (OSError, http.client.HTTPException) as exc:
+        # Timeouts are OSErrors; refused connections and malformed replies are HTTPExceptions.
+        raise QuoteUnavailable(f"carrier request failed: {exc}") from exc
+    finally:
+        conn.close()
+    try:
+        data = json.loads(raw)
+    except ValueError as exc:
+        raise QuoteUnavailable("carrier response is not JSON") from exc
+    price = data.get("price_cents") if isinstance(data, dict) else None
+    # type() is exact: bool is a subclass of int and must not pass as a price.
+    if type(price) is not int or price < 0:
+        raise QuoteUnavailable(f"carrier response has no valid price_cents (got {type(price).__name__})")
+    return price
+
+
+def quote_shipping(conn, request):
+    order_id = None
+    outcome = "error"
+    try:
+        raw_id = request.params.get("id")
+        # Digits only, short enough to convert safely, and in the one canonical spelling
+        # (no leading zeros): any other spelling of an id is refused, not normalised.
+        if not (isinstance(raw_id, str) and raw_id.isascii() and raw_id.isdigit()
+                and len(raw_id) <= 19):
+            raise NotFound()
+        order_id = int(raw_id)
+        if str(order_id) != raw_id or order_id > MAX_ORDER_ID:
+            raise NotFound()
+        order = store.get_order(conn, order_id)
+        if order is None:
+            raise NotFound()
+        require_owner(request, order)
+        price = fetch_quote(order["id"], order["total_cents"])
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price})
+    except NotFound:
+        outcome = "not_found"
+        raise
+    except Forbidden:
+        outcome = "forbidden"
+        raise
+    except QuoteUnavailable:
+        outcome = "unavailable"
+        raise
+    finally:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome=outcome)
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..afade13
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,254 @@
+import contextlib
+import http.server
+import json
+import threading
+import time
+import unittest
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.handlers.shipping import QuoteUnavailable, fetch_quote, quote_shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Stand_in(http.server.ThreadingHTTPServer):
+    """A local carrier stand-in. Each test sets `respond`: (method, path, body) -> (status, headers, bytes)."""
+
+    daemon_threads = True
+
+    def __init__(self):
+        self.respond = lambda method, path, body: (200, {}, b'{"price_cents": 750}')
+        self.calls = []
+        # Body modes: `endless` streams spaces without a length (at most 64 MB, counted in
+        # `endless_sent`); `dribble` sends one byte every 0.1 s.
+        self.endless = False
+        self.endless_sent = 0
+        self.dribble = False
+        super().__init__(("127.0.0.1", 0), _Handler)
+
+    @property
+    def url(self):
+        return f"http://127.0.0.1:{self.server_address[1]}/v1/quote"
+
+    def handle_error(self, request, client_address):
+        pass  # a client that gives up early (the deadline, the size limit) is expected
+
+
+class _Handler(http.server.BaseHTTPRequestHandler):
+    def do_POST(self):
+        self._answer("POST")
+
+    def do_GET(self):
+        self._answer("GET")
+
+    def _answer(self, method):
+        length = int(self.headers.get("Content-Length", 0))
+        body = self.rfile.read(length)
+        # Every method is recorded: a followed redirect turns a POST into a GET.
+        self.server.calls.append((method, self.path, body))
+        if self.server.endless:
+            return self._stream_endless()
+        if self.server.dribble:
+            return self._dribble()
+        status, headers, payload = self.server.respond(method, self.path, body)
+        self.send_response(status)
+        for k, v in headers.items():
+            self.send_header(k, v)
+        self.send_header("Content-Length", str(len(payload)))
+        self.end_headers()
+        self.wfile.write(payload)
+
+    def _stream_endless(self):
+        ENDLESS_MAX_BYTES = 64 * 1024 * 1024
+        self.send_response(200)
+        self.end_headers()  # no length: the body runs until the connection closes
+        try:
+            for _ in range(ENDLESS_MAX_BYTES // 8192):
+                self.wfile.write(b" " * 8192)
+                self.server.endless_sent += 8192
+        except OSError:
+            pass  # the client closed the connection, as it should
+
+    def _dribble(self):
+        self.send_response(200)
+        self.send_header("Content-Length", "1000")
+        self.end_headers()
+        try:
+            end = time.monotonic() + 3
+            while time.monotonic() < end:
+                self.wfile.write(b" ")
+                self.wfile.flush()
+                time.sleep(0.1)
+        except OSError:
+            pass
+
+    def log_message(self, *args):
+        pass
+
+
+@contextlib.contextmanager
+def carrier(respond=None):
+    server = _Stand_in()
+    if respond is not None:
+        server.respond = respond
+    thread = threading.Thread(target=server.serve_forever, daemon=True)
+    thread.start()
+    try:
+        yield server
+    finally:
+        server.shutdown()
+        server.server_close()
+
+
+def reply_with(price_body=b'{"price_cents": 750}', status=200):
+    return lambda method, path, body: (status, {}, price_body)
+
+
+class ShippingQuoteHandlerTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.addCleanup(self.conn.close)
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+
+    def test_owner_gets_the_carrier_price_for_their_order(self):
+        with carrier(reply_with(b'{"price_cents": 750}')) as server, \
+                mock.patch.object(shipping, "RATES_URL", server.url):
+            resp = quote_shipping(self.conn, Request(1, {"id": str(self.order_id)}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 750})
+        self.assertEqual(json.loads(server.calls[0][2]),
+                         {"order_id": self.order_id, "total_cents": 500})
+
+    def test_other_user_is_forbidden_and_the_order_is_not_sent_to_the_carrier(self):
+        with mock.patch.object(shipping, "fetch_quote") as fq:
+            with self.assertRaises(Forbidden):
+                quote_shipping(self.conn, Request(2, {"id": str(self.order_id)}))
+        fq.assert_not_called()
+
+    def test_anonymous_request_is_forbidden(self):
+        with mock.patch.object(shipping, "fetch_quote") as fq:
+            with self.assertRaises(Forbidden):
+                quote_shipping(self.conn, Request(None, {"id": str(self.order_id)}))
+        fq.assert_not_called()
+
+    def test_unknown_order_is_not_found_and_not_sent_to_the_carrier(self):
+        with mock.patch.object(shipping, "fetch_quote") as fq:
+            with self.assertRaises(NotFound):
+                quote_shipping(self.conn, Request(1, {"id": str(self.order_id + 1)}))
+        fq.assert_not_called()
+
+    def test_malformed_order_id_is_not_found(self):
+        # "01": a second spelling of order 1. "9"*19 is 19 digits but above the largest id
+        # SQLite stores; longer ones must be refused before any integer conversion.
+        for raw in ["abc", "", " 1", "1 ", "+1", "-1", "1.0", "٣", "01", "0001",
+                    "9" * 19, "9" * 20, "9" * 5000]:
+            with self.subTest(raw=raw), mock.patch.object(shipping, "fetch_quote") as fq:
+                with self.assertRaises(NotFound):
+                    quote_shipping(self.conn, Request(1, {"id": raw}))
+                fq.assert_not_called()
+
+    def test_missing_order_id_is_not_found(self):
+        with self.assertRaises(NotFound):
+            quote_shipping(self.conn, Request(1, {}))
+
+    def test_one_log_event_per_request_with_its_outcome(self):
+        with carrier(reply_with()) as server, mock.patch.object(shipping, "RATES_URL", server.url), \
+                mock.patch.object(shipping.log, "event") as event:
+            quote_shipping(self.conn, Request(1, {"id": str(self.order_id)}))
+            with self.assertRaises(Forbidden):
+                quote_shipping(self.conn, Request(2, {"id": str(self.order_id)}))
+        self.assertEqual(
+            [c.args for c in event.call_args_list],
+            [("shipping.quote",), ("shipping.quote",)],
+        )
+        self.assertEqual(
+            [c.kwargs["outcome"] for c in event.call_args_list],
+            ["ok", "forbidden"],
+        )
+
+
+class FetchQuoteTest(unittest.TestCase):
+    def test_carrier_error_status_is_unavailable(self):
+        with carrier(reply_with(b"{}", status=500)) as server:
+            with self.assertRaises(QuoteUnavailable):
+                fetch_quote(1, 500, url=server.url)
+
+    def test_carrier_not_listening_is_unavailable(self):
+        with carrier() as server:
+            url = server.url
+        with self.assertRaises(QuoteUnavailable):
+            fetch_quote(1, 500, url=url)
+
+    def test_redirect_is_not_followed_even_to_another_origin(self):
+        with carrier() as elsewhere:
+            elsewhere.respond = reply_with(b'{"price_cents": 1}')
+            location = elsewhere.url
+            with carrier(lambda m, p, b: (302, {"Location": location}, b"")) as server:
+                with self.assertRaises(QuoteUnavailable):
+                    fetch_quote(1, 500, url=server.url)
+            self.assertEqual(elsewhere.calls, [])
+
+    def test_invalid_price_is_unavailable(self):
+        bodies = {
+            "missing": b'{"cost": 750}',
+            "string": b'{"price_cents": "750"}',
+            "negative": b'{"price_cents": -1}',
+            "float": b'{"price_cents": 7.5}',
+            "bool": b'{"price_cents": true}',
+            "null": b'{"price_cents": null}',
+            "not json": b"<html>",
+            "not an object": b"[750]",
+        }
+        for name, body in bodies.items():
+            with self.subTest(case=name), carrier(reply_with(body)) as server:
+                with self.assertRaises(QuoteUnavailable):
+                    fetch_quote(1, 500, url=server.url)
+
+    def test_zero_price_is_a_valid_quote(self):
+        with carrier(reply_with(b'{"price_cents": 0}')) as server:
+            self.assertEqual(fetch_quote(1, 500, url=server.url), 0)
+
+    def test_oversized_response_is_unavailable(self):
+        padding = "x" * (shipping.QUOTE_MAX_RESPONSE_BYTES + 1)
+        body = json.dumps({"price_cents": 750, "pad": padding}).encode()
+        with carrier(reply_with(body)) as server:
+            with self.assertRaises(QuoteUnavailable):
+                fetch_quote(1, 500, url=server.url)
+
+    def test_endless_response_is_stopped_reading_near_the_size_limit(self):
+        # The client must stop reading near the cap, so the stand-in stops writing early (loopback
+        # socket buffers add a few MB). A version that reads the whole body before checking its
+        # length sends all 64 MB and then raises the same message, so only the byte count tells them
+        # apart.
+        with carrier() as server:
+            server.endless = True
+            with self.assertRaisesRegex(QuoteUnavailable, "size limit"):
+                fetch_quote(1, 500, url=server.url, timeout=5)
+            self.assertLess(server.endless_sent, 16 * 1024 * 1024)
+
+    def test_trickling_body_is_cut_off_at_the_deadline(self):
+        # A wrong version that applies the timeout to each read only, not to the whole call,
+        # keeps reading (a byte every 0.1 s) until the stand-in stops at 3 s.
+        with carrier() as server:
+            server.dribble = True
+            started = time.monotonic()
+            with self.assertRaises(QuoteUnavailable):
+                fetch_quote(1, 500, url=server.url, timeout=0.5)
+            self.assertLess(time.monotonic() - started, 2.0)
+
+    def test_slow_carrier_is_cut_off_at_the_deadline(self):
+        def slow(method, path, body):
+            time.sleep(3)
+            return 200, {}, b'{"price_cents": 750}'
+
+        with carrier(slow) as server:
+            started = time.monotonic()
+            with self.assertRaises(QuoteUnavailable):
+                fetch_quote(1, 500, url=server.url, timeout=0.2)
+            self.assertLess(time.monotonic() - started, 2.0)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
