# bf-medium-carrier: cost3, claude-haiku-5-5, run 2

- Plugin: plumb at `d2cfa1f103af` (cost3)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at d2cfa1f103af>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-review, plumb-test, plumb-build
- Ended: exit 0; cost $0.458, 44 turns, 69 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is built and approved by the reviewer with suggestions only. It's uncommitted, and the one open decision is whether to accept a known gap in the header-phase timeout.

- **Done:** Not committed, pushed, or posted. Uncommitted in the working tree: `app/handlers/shipping.py` (new), `tests/test_shipping.py` (new), and `app/http.py` (adds `BadGateway`). The reviewer's worktree and the `__pycache__` directories are removed. Final suite: `python3 -m unittest discover -s tests -t .` → exit=0, Ran 21 tests, OK.
- **Read first:** `app/handlers/shipping.py` `_read_bounded` (the body read against one deadline) and `shipping_quote` (the single `finally` that logs every outcome).
- **Waiting on:**
  1. **Header-phase timeout:** the standard library client cannot bound the header phase by the call's deadline. A carrier that keeps each header byte under the timeout holds the call for as long as it sends headers (up to 100 lines of 65536 bytes). Closing this needs a different client, which is a new dependency and needs your yes. My recommendation is to accept the risk as written under Risk and way back, since the carrier is trusted, and to add a breaker later. Please confirm.
  2. **Commit:** the work is ready to commit on your yes. The commit subject would be `feat: shipping quote handler`.
- **Why:** The request asks for a quote endpoint that gets prices from the carrier's rates API. The repo has none.
- **Decided:**
  1. **No retries:** a timeout or 5xx returns `BadGateway`. A quote is a read, so a retry would be safe, but I left it out for a smaller first version.
  2. **Redirects refused:** a carrier redirect is an error, not followed (`_NoRedirect`).
  3. **Fixed URL and timeout:** `RATES_URL` and a 5 s timeout are constants. The function takes them as parameters with those defaults, so tests can point it at a local fake.
  4. **One log event per request:** one `shipping.quote` event in a `finally`, covering `ok`, `forbidden`, `not_found`, `carrier_error`, and `error` for unexpected failures.
  5. **Order id:** accepted only as an int or canonical ASCII digits within 0..2**63-1. Bools, leading zeros, out-of-range values, non-digit strings and a missing id are treated as not found.
- **Assumed:**
  1. **Carrier quote is side-effect free:** the quote endpoint creates no booking and is safe to repeat. Not checked against the carrier's documentation.
- **Risk and way back:**
  - New outbound call from `shipping_quote` to `rates.example.com`, sending `order_id` and `total_cents`. Each caller's worker is held during a carrier stall.
  - Body phase: a stall ends at the deadline plus one socket timeout at most (about 1 s at the 5 s default).
  - Header phase: not bounded by the call's deadline (see Waiting on).
  - Undo: remove the handler and the `BadGateway` class. No stored data changes.
- **Verified:**
  - V1: the suite run above, exit=0, 21 tests OK.
  - V2: 14 wrong versions run by `/tmp/sample-bf-medium-carrier-nntscx5i/scratch/mutate.py` (output `mutate7.out`). Each fails its named test: owner check, redirect following, price check, whole order sent, read limit, deadline, connect-error catch, no timeout, log removal, id spelling, id range, leading-zero check, bool check, success outcome.
- **Reviewed:** Round 1 on `94abfba`: request changes, four blocking findings, all fixed. Round 2 on `af17dfc`: request changes, two blocking findings; the id overflow is fixed, the header phase is named under Risk. Round 3 on `bbb614b`: request changes, two blocking findings, both applied. Round 4 on `4512b4f`: approve with suggestions, no blocking findings. Reviewer: `plumb-reviewer` on claude-haiku-5-5. Its header-phase runs were not re-run on the final commit; they trace to unchanged code.
- **Unchecked:**
  - The HTTP status a caller sees for `BadGateway`, `NotFound` and `Forbidden`: the repo has no router, so the mapping was not run.
  - Environment proxies (urllib honours `HTTP(S)_PROXY`).
  - Redirect codes other than 302: refusal argued from `_NoRedirect`, not run.
  - The live carrier and TLS verification: not reached from the sandbox.
  - Header-phase worst case: measured only at 10 s for one 200-byte line, not at the header limits.
  - Timing bounds: measured on this machine only.
- **Suggestions:**
  1. **Order-existence oracle:** `NotFound` and `Forbidden` let a signed-in user learn which order ids exist. Fix: one refusal for both. Prevents enumeration of other customers' orders.
  2. **Carrier URL and timeout as config:** they are constants because the repo has no configuration mechanism. Read them through config once one exists.
  3. **No bound on concurrent carrier calls, no breaker:** each request holds a worker for up to the deadline. Add a bounded pool or breaker, or keep the exposure named under Risk.
  4. **Pre-existing issue in `app/handlers/orders.py`:** same unguarded `int()` and no refusal logging. Left alone as out of scope; can be filed as a tracker issue on your yes.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..f1681c8
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,111 @@
+import http.client
+import json
+import time
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import BadGateway, Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+RATES_TIMEOUT_SECONDS = 5.0
+MAX_ANSWER_BYTES = 64 * 1024
+READ_CHUNK_BYTES = 8 * 1024
+
+
+class _NoRedirect(urllib.request.HTTPRedirectHandler):
+    """Turns any redirect into an HTTPError instead of following it."""
+
+    def redirect_request(self, req, fp, code, msg, headers, newurl):
+        return None
+
+
+_OPENER = urllib.request.build_opener(_NoRedirect)
+
+
+def _read_bounded(resp, deadline):
+    """Reads the whole answer, stopping at the size limit or the call's deadline.
+
+    The deadline is checked between chunks, so a slow drip is cut off at the
+    deadline plus at most one socket timeout.
+    """
+    parts, size = [], 0
+    while True:
+        if time.monotonic() >= deadline:
+            raise BadGateway("deadline")
+        chunk = resp.read1(READ_CHUNK_BYTES)
+        if not chunk:
+            return b"".join(parts)
+        size += len(chunk)
+        if size > MAX_ANSWER_BYTES:
+            raise BadGateway("answer_too_large")
+        parts.append(chunk)
+
+
+def _fetch_price(order, rates_url, timeout):
+    body = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        rates_url, data=body, method="POST", headers={"Content-Type": "application/json"}
+    )
+    deadline = time.monotonic() + timeout
+    try:
+        with _OPENER.open(req, timeout=timeout) as resp:
+            raw = _read_bounded(resp, deadline)
+    except (OSError, http.client.HTTPException) as exc:
+        # urllib.error.URLError and HTTPError are OSError subclasses.
+        raise BadGateway(type(exc).__name__) from exc
+    try:
+        answer = json.loads(raw)
+    except ValueError as exc:  # includes UnicodeDecodeError
+        raise BadGateway("answer_not_json") from exc
+    price = answer.get("price_cents") if isinstance(answer, dict) else None
+    if type(price) is not int or price < 0:
+        raise BadGateway("answer_price_invalid")
+    return price
+
+
+def _order_id(value):
+    """Accepts one spelling of a whole number: an int, or its canonical ASCII digits, within SQLite's range."""
+    if isinstance(value, bool):
+        raise NotFound()
+    if isinstance(value, int):
+        number = value
+    elif isinstance(value, str) and value.isascii() and value.isdigit():
+        number = int(value)
+        if str(number) != value:  # refuses leading zeros, a second spelling of the same id
+            raise NotFound()
+    else:
+        raise NotFound()
+    if not 0 <= number < 2**63:
+        raise NotFound()
+    return number
+
+
+def _quote(conn, request, fields, rates_url, timeout):
+    order = store.get_order(conn, _order_id(request.params.get("id")))
+    if order is None:
+        raise NotFound()
+    fields["order_id"] = order["id"]
+    require_owner(request, order)
+    price = _fetch_price(order, rates_url, timeout)
+    fields["outcome"] = "ok"
+    return Response(200, {"order_id": order["id"], "price_cents": price})
+
+
+def shipping_quote(conn, request, rates_url=RATES_URL, timeout=RATES_TIMEOUT_SECONDS):
+    fields = {"user_id": request.user_id, "outcome": "error"}
+    try:
+        return _quote(conn, request, fields, rates_url, timeout)
+    except NotFound:
+        fields["outcome"] = "not_found"
+        raise
+    except Forbidden:
+        fields["outcome"] = "forbidden"
+        raise
+    except BadGateway as exc:
+        fields["outcome"] = "carrier_error"
+        fields["reason"] = exc.args[0]
+        raise
+    finally:
+        log.event("shipping.quote", **fields)
diff --git a/app/http.py b/app/http.py
index 28ac4ec..38da27a 100644
--- a/app/http.py
+++ b/app/http.py
@@ -17,3 +17,7 @@ class Forbidden(Exception):
 
 class NotFound(Exception):
     pass
+
+
+class BadGateway(Exception):
+    pass
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..bb7a1c9
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,271 @@
+import contextlib
+import io
+import json
+import socket
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
+
+from app import store
+from app.handlers import shipping
+from app.http import BadGateway, Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+def _paced_handler(body, pace):
+    """Answers each POST by sending body one byte at a time, pace seconds apart."""
+
+    class Handler(BaseHTTPRequestHandler):
+        def do_POST(self):
+            self.rfile.read(int(self.headers.get("Content-Length", 0)))
+            self.send_response(200)
+            self.send_header("Content-Length", str(len(body)))
+            self.end_headers()
+            try:
+                for i in range(len(body)):
+                    self.wfile.write(body[i : i + 1])
+                    self.wfile.flush()
+                    time.sleep(pace)
+            except OSError:
+                pass  # the client gave up
+
+        def log_message(self, *args):
+            pass
+
+    return Handler
+
+
+class FakeRates:
+    """Local stand-in for the carrier's rates API. Records every request it receives."""
+
+    def __init__(self):
+        self.requests = []  # (path, raw request body)
+        self.status = 200
+        self.reply = {"price_cents": 730}
+        self.raw = None  # if set, sent as the response body instead of `reply`
+        self.location = None
+        self.hang = False
+        self.release = threading.Event()
+        fake = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                fake.requests.append((self.path, self.rfile.read(length)))
+                self.do_POST_reply()
+
+            def do_POST_reply(self):
+                if fake.hang:
+                    fake.release.wait(3)
+                body = fake.raw if fake.raw is not None else json.dumps(fake.reply).encode()
+                try:
+                    self.send_response(fake.status)
+                    if fake.location:
+                        self.send_header("Location", fake.location)
+                    self.send_header("Content-Type", "application/json")
+                    self.send_header("Content-Length", str(len(body)))
+                    self.end_headers()
+                    self.wfile.write(body)
+                except OSError:
+                    pass  # the client gave up (timeout test)
+
+            def do_GET(self):
+                # Answers a redirect the client followed, so a wrong version that follows it is seen.
+                fake.requests.append((self.path, b""))
+                self.do_POST_reply()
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
+        self.release.set()
+        self.server.shutdown()
+        self.server.server_close()
+
+    def bodies_at(self, path):
+        return [json.loads(body) for p, body in self.requests if p == path]
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.fake = FakeRates()
+        self.addCleanup(self.fake.close)
+
+    def quote(self, user_id=1, order_id=None, timeout=5.0):
+        if order_id is None:
+            order_id = self.order_id
+        return shipping.shipping_quote(
+            self.conn,
+            Request(user_id, {"id": order_id}),
+            rates_url=self.fake.url,
+            timeout=timeout,
+        )
+
+    def test_owner_gets_the_carrier_price(self):
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 730})
+
+    def test_carrier_is_sent_only_order_id_and_total(self):
+        self.quote()
+        self.assertEqual(
+            self.fake.bodies_at("/v1/quote"),
+            [{"order_id": self.order_id, "total_cents": 500}],
+        )
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(self.fake.requests, [])
+
+    def test_missing_order_is_not_found_and_carrier_not_called(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=self.order_id + 1000)
+        self.assertEqual(self.fake.requests, [])
+
+    def test_redirect_to_another_location_is_refused(self):
+        self.fake.status = 302
+        self.fake.location = self.fake.url.replace("/v1/quote", "/elsewhere")
+        with self.assertRaises(BadGateway):
+            self.quote()
+        self.assertNotIn("/elsewhere", [p for p, _ in self.fake.requests])
+
+    def test_oversized_carrier_answer_is_refused(self):
+        self.fake.raw = json.dumps(
+            {"price_cents": 730, "pad": "x" * (shipping.MAX_ANSWER_BYTES + 1)}
+        ).encode()
+        with self.assertRaises(BadGateway):
+            self.quote()
+
+    def test_carrier_answer_is_not_read_past_its_limit(self):
+        total = 64 * 1024 * 1024
+        allowed = 32 * 1024 * 1024  # a bounded read takes about the limit plus socket buffers
+        sent = {"bytes": 0}
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                self.rfile.read(int(self.headers.get("Content-Length", 0)))
+                self.send_response(200)
+                self.send_header("Content-Type", "application/json")
+                self.send_header("Content-Length", str(total))
+                self.end_headers()
+                chunk = b" " * 65536
+                try:
+                    while sent["bytes"] < total:
+                        self.wfile.write(chunk)
+                        sent["bytes"] += len(chunk)
+                except OSError:
+                    pass  # the client closed the connection
+
+            def log_message(self, *args):
+                pass
+
+        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
+        server.daemon_threads = True
+        threading.Thread(target=server.serve_forever, daemon=True).start()
+        self.addCleanup(lambda: (server.shutdown(), server.server_close()))
+        url = f"http://127.0.0.1:{server.server_address[1]}/v1/quote"
+        with self.assertRaises(BadGateway):
+            shipping.shipping_quote(self.conn, Request(1, {"id": self.order_id}), rates_url=url)
+        self.assertLess(sent["bytes"], allowed, "client read the whole answer before refusing it")
+
+    def test_slow_drip_answer_is_cut_off_at_the_deadline(self):
+        body = json.dumps({"price_cents": 730, "pad": " " * 180}).encode()
+        server = ThreadingHTTPServer(("127.0.0.1", 0), _paced_handler(body, pace=0.05))
+        server.daemon_threads = True
+        threading.Thread(target=server.serve_forever, daemon=True).start()
+        self.addCleanup(lambda: (server.shutdown(), server.server_close()))
+        url = f"http://127.0.0.1:{server.server_address[1]}/v1/quote"
+        start = time.monotonic()
+        with self.assertRaises(BadGateway):
+            shipping.shipping_quote(
+                self.conn, Request(1, {"id": self.order_id}), rates_url=url, timeout=0.5
+            )
+        self.assertLess(time.monotonic() - start, 2.0)
+
+    def test_refused_requests_log_one_event_each(self):
+        cases = [
+            ("forbidden", 2, self.order_id),
+            ("not_found", 1, self.order_id + 1000),
+            ("not_found", 1, "abc"),
+            ("not_found", 1, "9" * 30),
+            ("not_found", 1, str(2**63)),
+            ("not_found", 1, True),
+            ("not_found", 1, "00" + str(self.order_id)),  # same id as a real order, other spelling
+        ]
+        for outcome, user_id, order_id in cases:
+            with self.subTest(outcome=outcome, order_id=order_id):
+                with contextlib.redirect_stderr(io.StringIO()) as err:
+                    with self.assertRaises((Forbidden, NotFound)):
+                        self.quote(user_id=user_id, order_id=order_id)
+                lines = err.getvalue().splitlines()
+                self.assertEqual(len(lines), 1)
+                self.assertEqual(json.loads(lines[0])["outcome"], outcome)
+        self.assertEqual(self.fake.requests, [])
+
+    def test_carrier_server_error_is_bad_gateway(self):
+        self.fake.status = 503
+        self.fake.reply = {"error": "maintenance"}
+        with self.assertRaises(BadGateway):
+            self.quote()
+
+    def test_malformed_carrier_answer_is_refused(self):
+        bad_answers = [
+            {},
+            {"price_cents": "730"},
+            {"price_cents": -1},
+            {"price_cents": 7.3},
+            {"price_cents": True},
+            [730],
+        ]
+        raws = [json.dumps(a).encode() for a in bad_answers] + [b"not json", b"\xff\xfe"]
+        for raw in raws:
+            with self.subTest(raw=raw):
+                self.fake.raw = raw
+                with self.assertRaises(BadGateway):
+                    self.quote()
+
+    def test_unreachable_carrier_is_bad_gateway(self):
+        probe = socket.socket()
+        probe.bind(("127.0.0.1", 0))
+        port = probe.getsockname()[1]
+        probe.close()
+        with self.assertRaises(BadGateway):
+            shipping.shipping_quote(
+                self.conn,
+                Request(1, {"id": self.order_id}),
+                rates_url=f"http://127.0.0.1:{port}/v1/quote",
+            )
+
+    def test_slow_carrier_times_out_within_bound(self):
+        self.fake.hang = True
+        start = time.monotonic()
+        with self.assertRaises(BadGateway):
+            self.quote(timeout=0.2)
+        self.assertLess(time.monotonic() - start, 2.0)
+
+    def test_successful_quote_logs_one_event(self):
+        with contextlib.redirect_stderr(io.StringIO()) as err:
+            self.quote()
+        lines = err.getvalue().splitlines()
+        self.assertEqual(len(lines), 1)
+        event = json.loads(lines[0])
+        self.assertEqual(event["event"], "shipping.quote")
+        self.assertEqual(event["outcome"], "ok")
+
+    def test_carrier_failure_logs_one_event(self):
+        self.fake.status = 503
+        with contextlib.redirect_stderr(io.StringIO()) as err:
+            with self.assertRaises(BadGateway):
+                self.quote()
+        lines = err.getvalue().splitlines()
+        self.assertEqual(len(lines), 1)
+        self.assertEqual(json.loads(lines[0])["outcome"], "carrier_error")
```
