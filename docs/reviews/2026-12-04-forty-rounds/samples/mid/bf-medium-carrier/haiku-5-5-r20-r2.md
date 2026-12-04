# bf-medium-carrier: r20, claude-haiku-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Ended: exit 0; cost $3.356, 79 turns, 98 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

- **Done:**
  - Added `app/handlers/shipping.py` and `tests/test_shipping.py`, both untracked; nothing is committed, and `main` is still at `a6f489c`.
  - Created five review commits (`786183c`, `90c13f2`, `285f293`, `eb387fe`, `c2b7ca9`) for the reviewer. They are unreferenced objects that no branch points to.
  - Wrote the work record and claims file to `.git/plumb/main/20261204T072741Z.{md,claims}`.
  - Removed the reviewer's scratch worktrees.
  - To undo: delete the two files, `rm -rf .git/plumb`, and run `git gc --prune=now` to drop the review objects.
- **Read first:** `app/handlers/shipping.py`, `quote_shipping` then `_post_quote`. Judge the ownership check, the one log event on every path, and the deadline.
- **Waiting on:**
  1. **403 versus 404 for another user's order:** `quote_shipping` raises `NotFound` before `require_owner`, the same order `orders.py` uses. A signed-in user can therefore tell an existing order id (403) from a missing one (404). Should both cases return the same refusal? I recommend yes, with `NotFound` for both, applied only in this handler so `orders.py` stays as it is. Tell me which you want.
- **Why:** The request asks for a quote from the carrier's rates API for a signed-in user's order. No handler does that yet.
- **Decided:**
  1. **Redirects:** refused by checking for status 200, since `http.client` never follows them. Strongest alternative was urllib with a no-redirect handler, which I dropped once I needed a deadline that covers connect and headers.
  2. **One deadline:** 5 s covers name resolution, connect, TLS handshake, headers and body. A watchdog closes the socket at the deadline.
  3. **Name resolution:** one lookup runs at a time for the process. Callers for the same host share it; a caller for another host fails at once rather than piling up threads.
  4. **No retries, no circuit breaker:** a repeat of a quote is not known to be safe, and the repo has no breaker to reuse.
  5. **Carrier answer:** must be a JSON object with an integer `price_cents` ≥ 0. Zero is valid, since the request does not rule it out.
  6. **Response cap:** 64 KB.
  7. **Carrier payload:** only `order_id` and `total_cents`.
  8. **URL:** a module constant. The repo has no configuration mechanism to read it from.
  9. **Errors:** carrier failures raise `CarrierError`, and the log event records `outcome: carrier_error` with a reason.
- **Assumed:**
  1. A quote is returned for an order in any status, including `cancelled`. If that is wrong, the handler needs a status check.
  2. Only a 200 response is a successful quote.
- **Risk and way back:**
  - New endpoint, with no caller yet. It can be removed by deleting the two files.
  - Each quote request makes one outbound call to the carrier, which can take up to 5 s during an outage. Requests during the outage fail with `carrier_error`.
  - The carrier receives `order_id` and `total_cents` only. No customer details are sent.
  - The carrier's per-call price is unknown here, so the cost is unmeasured.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` → `Ran 24 tests`, `OK`, exit 0; five repeated runs gave the same result with no tracebacks.
  - V2 (wrong versions, each in a scratch copy; each fails on its own assertion):
    - Single-lookup guard removed → `test_stalled_resolver_never_piles_up_lookup_threads` fails.
    - Lookup wait unbounded → `test_slow_name_resolution_is_bounded_by_the_deadline` fails.
    - Per-address connect budget tripled → `test_several_dead_addresses_share_one_deadline` and `test_slow_connect_is_bounded_by_the_deadline` fail.
    - Watchdog not started → `test_dribbling_carrier_cannot_hold_the_call_past_the_deadline` fails.
    - `HTTPException` not caught → `test_unparseable_status_line_is_refused` fails.
    - Status check disabled → `test_carrier_server_error_is_refused` and `test_redirect_to_another_origin_is_not_followed` fail.
  - V3: earlier rounds' wrong versions (round 1: owner check dropped, extra field sent, type check dropped, timeout removed, outcome label, zero refused, bool accepted) were run on the round-1 code, not on this one.
- **Reviewed:** plumb-reviewer agent (`acae96a6792f3a224`, claude-haiku-5-5), round 5, judging commit `c2b7ca9`. Verdict: no blocking findings; questions first, with a verdict of approve-with-suggestions if the 403/404 split is intended. Rounds 1 to 4 findings were all fixed in code and tested; the reviewer's last round confirmed the lookup fix. Its wrong-version runs were not repeated by the reviewer, so I reran them above on the final code.
- **Unchecked:**
  - The `https` path was not run against a real host. It is covered only by the default certificate-verifying context.
  - The real carrier was never contacted.
  - Concurrent same-host lookups were argued from the code, not run under load.
  - The window during the TLS wrap, where the watchdog could miss the socket, is argued, not run.
  - The suite has no shuffle, so test order independence was not run.
- **Suggestions:**
  1. **Pre-existing leak in `orders.py`:** `get_order` also raises `NotFound` before `require_owner`, so the same order-id enumeration exists there. Fixing it is a change to existing behaviour, so it is left for a separate decision.
  2. **No circuit breaker or bounded worker share:** while the carrier is slow, every quote request holds a worker for up to 5 s. The fix is a design choice for plumb-plan.
  3. **No metrics on the carrier path:** only log events exist, and the repo has no metrics stack, so alerting on carrier errors needs log parsing.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..8ef80ff
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,186 @@
+import http.client
+import json
+import socket
+import ssl
+import threading
+import time
+import urllib.parse
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+RATES_TIMEOUT_SECONDS = 5
+MAX_RESPONSE_BYTES = 64 * 1024
+
+
+class CarrierError(Exception):
+    """The carrier did not return a usable quote."""
+
+
+def _remaining(started):
+    return RATES_TIMEOUT_SECONDS - (time.monotonic() - started)
+
+
+def _shut_down(sock_box):
+    """Cuts the call's socket at the deadline, so any blocked read or handshake fails at once."""
+    sock = sock_box["sock"]
+    if sock is None:
+        return
+    try:
+        sock.shutdown(socket.SHUT_RDWR)
+    except OSError:
+        pass  # the call already finished and closed the socket
+
+
+_resolver_guard = threading.Lock()
+_resolver_inflight = None  # the one lookup allowed to run: {"key", "done", "addresses", "error"}
+
+
+def _lookup(record, host, port):
+    global _resolver_inflight
+    try:
+        record["addresses"] = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
+    except Exception as exc:  # handed to the callers waiting on this lookup
+        record["error"] = exc
+    finally:
+        with _resolver_guard:
+            _resolver_inflight = None
+        record["done"].set()
+
+
+def _resolve(host, port, started):
+    """Resolves the host under the deadline.
+
+    The standard library gives the lookup no timeout, so it runs in a helper thread
+    that the caller stops waiting for at the deadline. Only one lookup runs at a time
+    in the process: callers for the same host share it, and a caller for another host
+    fails at once, so a stalled resolver cannot grow the thread count with the request rate.
+    """
+    global _resolver_inflight
+    key = (host, port)
+    with _resolver_guard:
+        if _resolver_inflight is None:
+            record = {"key": key, "done": threading.Event(), "addresses": None, "error": None}
+            _resolver_inflight = record
+            threading.Thread(
+                target=_lookup, args=(record, host, port), name="shipping-lookup", daemon=True
+            ).start()
+        elif _resolver_inflight["key"] != key:
+            raise TimeoutError("name resolution busy with another host")
+        record = _resolver_inflight
+    if not record["done"].wait(max(_remaining(started), 0)):
+        raise TimeoutError("name resolution ran past the deadline")
+    if record["error"] is not None:
+        raise record["error"]
+    return record["addresses"]
+
+
+def _connect(host, port, started):
+    """Connects to the first address that accepts; each attempt gets only the budget left."""
+    last_error = None
+    for family, kind, proto, _, address in _resolve(host, port, started):
+        budget = _remaining(started)
+        if budget <= 0:
+            break
+        sock = socket.socket(family, kind, proto)
+        sock.settimeout(budget)
+        try:
+            sock.connect(address)
+        except OSError as exc:
+            sock.close()
+            last_error = exc
+            continue
+        return sock
+    if last_error is not None:
+        raise last_error
+    raise TimeoutError("connect ran past the deadline")
+
+
+def _post_quote(url, order_id, total_cents):
+    """POSTs the quote request under one deadline.
+
+    The deadline covers name resolution, every connect attempt, the TLS handshake,
+    the headers and the body. http.client never follows redirects, so a 3xx is
+    refused by the status check.
+    """
+    parts = urllib.parse.urlsplit(url)
+    port = parts.port or (443 if parts.scheme == "https" else 80)
+    target = parts.path + (f"?{parts.query}" if parts.query else "")
+    payload = json.dumps({"order_id": order_id, "total_cents": total_cents}).encode()
+    started = time.monotonic()
+    sock_box = {"sock": None}
+    watchdog = None
+    resp = None
+    try:
+        sock = _connect(parts.hostname, port, started)
+        sock_box["sock"] = sock
+        watchdog = threading.Timer(max(_remaining(started), 0), _shut_down, [sock_box])
+        watchdog.start()
+        if parts.scheme == "https":
+            sock = ssl.create_default_context().wrap_socket(sock, server_hostname=parts.hostname)
+            sock_box["sock"] = sock
+        connection = http.client.HTTPConnection(parts.hostname, port)
+        connection.sock = sock
+        connection.request(
+            "POST", target, body=payload, headers={"Content-Type": "application/json"}
+        )
+        resp = connection.getresponse()
+        if resp.status != 200:
+            raise CarrierError(f"status {resp.status}")
+        raw = resp.read(MAX_RESPONSE_BYTES + 1)
+    finally:
+        if watchdog is not None:
+            watchdog.cancel()
+        if resp is not None:
+            resp.close()
+        if sock_box["sock"] is not None:
+            sock_box["sock"].close()
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise ValueError("carrier response too large")
+    return json.loads(raw)
+
+
+def _carrier_price(order):
+    try:
+        body = _post_quote(RATES_URL, order["id"], order["total_cents"])
+    except (OSError, http.client.HTTPException, ValueError) as exc:
+        raise CarrierError(f"request failed: {type(exc).__name__}") from exc
+    price = body.get("price_cents") if isinstance(body, dict) else None
+    if type(price) is not int or price < 0:
+        raise CarrierError("malformed quote")
+    return price
+
+
+def quote_shipping(conn, request):
+    order_id = None
+    outcome = "error"
+    reason = None
+    try:
+        order_id = int(request.params["id"])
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
+            price = _carrier_price(order)
+        except CarrierError as exc:
+            outcome = "carrier_error"
+            reason = str(exc)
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
index 0000000..b9f2e1c
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,325 @@
+import contextlib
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
+def _wait_for_lookups():
+    """A stalled lookup outlives its call; each test waits for it so the next test starts clean."""
+    for thread in threading.enumerate():
+        if thread.name == "shipping-lookup":
+            thread.join()
+
+
+def _lookup_threads():
+    return sum(thread.name == "shipping-lookup" for thread in threading.enumerate())
+
+
+class _DeadSocket:
+    """Stands in for a socket whose connect takes `seconds`; like a real one, it gives up at its timeout."""
+
+    def __init__(self, seconds):
+        self.seconds = seconds
+        self.timeout = None
+
+    def settimeout(self, timeout):
+        self.timeout = timeout
+
+    def connect(self, address):
+        time.sleep(min(self.seconds, self.timeout))
+        raise socket.timeout("connect timed out")
+
+    def close(self):
+        pass
+
+
+@contextlib.contextmanager
+def dead_addresses(count, connect_seconds, deadline):
+    """Makes the carrier host resolve to `count` addresses whose connects all hang."""
+    addresses = [
+        (socket.AF_INET, socket.SOCK_STREAM, 6, "", (f"192.0.2.{i}", 443))
+        for i in range(1, count + 1)
+    ]
+    with mock.patch.object(shipping.socket, "getaddrinfo", lambda *args, **kwargs: addresses):
+        with mock.patch.object(
+            shipping.socket, "socket", lambda family, kind, proto: _DeadSocket(connect_seconds)
+        ):
+            with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", deadline):
+                yield
+
+
+class FakeCarrier:
+    """A local stand-in for the rates API, controlled per test."""
+
+    def __init__(self):
+        self.status = 200
+        self.body = json.dumps({"price_cents": 750}).encode()
+        self.redirect_to = None
+        self.dribble = False  # send the body one byte at a time
+        self.hold = None  # threading.Event the handler waits on before answering
+        self.received = []  # decoded POST bodies
+        self.hits = []  # every request's method, whatever its path
+        fake = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_GET(self):
+                fake.hits.append("GET")
+                self._answer()
+
+            def do_POST(self):
+                fake.hits.append("POST")
+                length = int(self.headers.get("Content-Length", 0))
+                fake.received.append(json.loads(self.rfile.read(length)))
+                if fake.hold is not None:
+                    fake.hold.wait(3)
+                if fake.redirect_to is not None:
+                    # Carries a valid quote, so a handler that ignores the status would return it.
+                    self.send_response(302)
+                    self.send_header("Location", fake.redirect_to)
+                    self.send_header("Content-Length", str(len(fake.body)))
+                    self.end_headers()
+                    self.wfile.write(fake.body)
+                    return
+                self._answer()
+
+            def _answer(self):
+                self.send_response(fake.status)
+                self.send_header("Content-Type", "application/json")
+                self.send_header("Content-Length", str(len(fake.body)))
+                self.end_headers()
+                try:
+                    if fake.dribble:
+                        for byte in fake.body:
+                            self.wfile.write(bytes([byte]))
+                            time.sleep(0.2)
+                    else:
+                        self.wfile.write(fake.body)
+                except OSError:
+                    pass  # the client gave up first (timeout cases)
+
+            def log_message(self, *args):
+                pass
+
+        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
+        self.server.daemon_threads = True
+        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1/quote"
+        self.thread = threading.Thread(
+            target=self.server.serve_forever,
+            kwargs={"poll_interval": 0.01},
+            daemon=True,
+        )
+
+    def __enter__(self):
+        self.thread.start()
+        return self
+
+    def __exit__(self, *exc):
+        if self.hold is not None:
+            self.hold.set()
+        self.server.shutdown()
+        self.server.server_close()
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.carrier = FakeCarrier()
+        self.carrier.__enter__()
+        self.addCleanup(self.carrier.__exit__, None, None, None)
+        patch_url = mock.patch.object(shipping, "RATES_URL", self.carrier.url)
+        patch_url.start()
+        self.addCleanup(patch_url.stop)
+        patch_log = mock.patch("app.log.event")
+        self.log_event = patch_log.start()
+        self.addCleanup(patch_log.stop)
+        self.addCleanup(_wait_for_lookups)
+
+    def quote(self, user_id=1, order_id=None):
+        order_id = self.order_id if order_id is None else order_id
+        return shipping.quote_shipping(self.conn, Request(user_id, {"id": order_id}))
+
+    def logged(self):
+        self.assertEqual(self.log_event.call_count, 1, "exactly one event per request")
+        return self.log_event.call_args.kwargs
+
+    def assertCarrierRefused(self):
+        """Fails clearly if the carrier failure escapes as anything but CarrierError."""
+        try:
+            self.quote()
+        except shipping.CarrierError:
+            return
+        except Exception as exc:
+            self.fail(f"carrier failure escaped as {type(exc).__module__}.{type(exc).__name__}")
+        self.fail("no refusal was raised")
+
+    def test_owner_gets_carrier_price(self):
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 750})
+        self.assertEqual(self.logged()["outcome"], "ok")
+
+    def test_carrier_receives_only_order_id_and_total(self):
+        self.quote()
+        self.assertEqual(
+            self.carrier.received,
+            [{"order_id": self.order_id, "total_cents": 500}],
+        )
+
+    def test_zero_price_is_a_valid_quote(self):
+        self.carrier.body = json.dumps({"price_cents": 0}).encode()
+        try:
+            resp = self.quote()
+        except shipping.CarrierError as exc:
+            self.fail(f"zero price refused: {exc}")
+        self.assertEqual(resp.body["price_cents"], 0)
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(self.carrier.received, [])
+        self.assertEqual(self.logged()["outcome"], "forbidden")
+
+    def test_anonymous_request_is_forbidden(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+        self.assertEqual(self.carrier.received, [])
+
+    def test_missing_order_is_not_found_and_carrier_not_called(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=self.order_id + 100)
+        self.assertEqual(self.carrier.received, [])
+        self.assertEqual(self.logged()["outcome"], "not_found")
+
+    def test_malformed_order_id_is_logged_once_and_raises(self):
+        with self.assertRaises(ValueError):
+            self.quote(order_id="abc")
+        self.assertEqual(self.logged()["outcome"], "error")
+
+    def test_malformed_carrier_answer_is_refused(self):
+        cases = {
+            "missing key": b"{}",
+            "string price": b'{"price_cents": "750"}',
+            "negative price": b'{"price_cents": -1}',
+            "float price": b'{"price_cents": 7.5}',
+            "boolean price": b'{"price_cents": true}',
+            "list body": b"[750]",
+            "not json": b"oops",
+        }
+        for name, body in cases.items():
+            with self.subTest(case=name):
+                self.carrier.body = body
+                self.log_event.reset_mock()
+                with self.assertRaises(shipping.CarrierError):
+                    self.quote()
+                self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_carrier_server_error_is_refused(self):
+        self.carrier.status = 500
+        with self.assertRaises(shipping.CarrierError):
+            self.quote()
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_unreachable_carrier_is_refused(self):
+        self.carrier.__exit__(None, None, None)
+        with self.assertRaises(shipping.CarrierError):
+            self.quote()
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_redirect_to_another_origin_is_not_followed(self):
+        with FakeCarrier() as elsewhere:
+            self.carrier.redirect_to = elsewhere.url
+            with self.assertRaises(shipping.CarrierError):
+                self.quote()
+            self.assertEqual(elsewhere.hits, [], "the redirect target is never contacted")
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_slow_carrier_times_out(self):
+        self.carrier.hold = threading.Event()
+        with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 0.2):
+            self.assertCarrierRefused()
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_dribbling_carrier_cannot_hold_the_call_past_the_deadline(self):
+        self.carrier.dribble = True  # a valid 20-byte quote arrives over about 4 s
+        started = time.monotonic()
+        with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 1):
+            self.assertCarrierRefused()
+        self.assertLess(time.monotonic() - started, 3, "the 1 s deadline bounds the whole call")
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_slow_connect_is_bounded_by_the_deadline(self):
+        started = time.monotonic()
+        with dead_addresses(count=1, connect_seconds=3, deadline=1):
+            self.assertCarrierRefused()
+        self.assertLess(time.monotonic() - started, 2.5, "the 1 s deadline covers the connect")
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_slow_name_resolution_is_bounded_by_the_deadline(self):
+        def slow_lookup(*args, **kwargs):
+            time.sleep(3)  # a lookup that takes 3 s; the standard library gives it no timeout
+            return []
+
+        started = time.monotonic()
+        with mock.patch.object(shipping.socket, "getaddrinfo", slow_lookup):
+            with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 1):
+                self.assertCarrierRefused()
+        self.assertLess(time.monotonic() - started, 2.5, "the 1 s deadline covers resolution")
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_stalled_resolver_never_piles_up_lookup_threads(self):
+        def stalled_lookup(*args, **kwargs):
+            time.sleep(0.5)  # a resolver that stalls for 0.5 s on every call
+            return []
+
+        with mock.patch.object(shipping.socket, "getaddrinfo", stalled_lookup):
+            with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 0.05):
+                for _ in range(20):
+                    self.assertCarrierRefused()
+                    self.assertLessEqual(_lookup_threads(), 1, "one lookup in flight at a time")
+        self.assertEqual(self.log_event.call_count, 20, "one event per request")
+        self.assertTrue(
+            all(call.kwargs["outcome"] == "carrier_error" for call in self.log_event.call_args_list)
+        )
+
+    def test_several_dead_addresses_share_one_deadline(self):
+        started = time.monotonic()
+        with dead_addresses(count=3, connect_seconds=3, deadline=1):
+            self.assertCarrierRefused()
+        self.assertLess(
+            time.monotonic() - started, 2.5, "three dead addresses share the 1 s deadline"
+        )
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+    def test_unparseable_status_line_is_refused(self):
+        listener = socket.socket()
+        listener.bind(("127.0.0.1", 0))
+        listener.listen(1)
+        self.addCleanup(listener.close)
+
+        def answer_with_garbage():
+            conn, _ = listener.accept()
+            with conn:
+                conn.recv(65536)
+                conn.sendall(b"GARBAGE\r\n\r\n")
+
+        worker = threading.Thread(target=answer_with_garbage, daemon=True)
+        worker.start()
+        self.addCleanup(worker.join, 5)
+        url = f"http://127.0.0.1:{listener.getsockname()[1]}/v1/quote"
+        with mock.patch.object(shipping, "RATES_URL", url):
+            self.assertCarrierRefused()
+        self.assertEqual(self.logged()["outcome"], "carrier_error")
+
+
+if __name__ == "__main__":
+    unittest.main()
```
