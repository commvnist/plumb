# bf-medium-carrier: cost, claude-haiku-5-5, run 1

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Ended: exit 0; cost $0.147, 40 turns, 54 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

- **Done:** The shipping quote handler and its tests are uncommitted in the working tree: `app/handlers/shipping.py` (new) and `tests/test_shipping.py` (new). The suite runs 19 tests, all passing. I removed the review scratch and my claims files; the checkout shows only these two files.
- **Waiting on:**
  1. Commit: the change is ready to commit. Say whether to commit it on `main` (it currently sits uncommitted on `main`), and I will write the commit message.
- **Why:** There was no way to get a shipping quote for an order. The handler returns `{"order_id", "price_cents"}` for the signed-in owner, after POSTing `{"order_id", "total_cents"}` to the rates API with the standard library.
- **Decided:**
  - The carrier URL is a module constant. The project has no configuration mechanism, so I added no setting.
  - The 3.0 s timeout is a placeholder, not a measured latency. It applies per socket operation, so a slow trickle can exceed it.
  - No retries; a timeout is reported as unavailable.
  - Responses are capped at 64 KiB.
- **Verified:**
  - `python3 -m unittest discover -s tests -t .` → Ran 19 tests, OK.
  - The unbounded-read version fails `test_response_read_is_bounded_by_cap` with `False is not true : -1`.
  - The version that skips the event on redirect fails `test_redirect_logs_one_event` with `Lists differ: [] != [('shipping.quote', 'redirect')]`.
  - Earlier in the change, ten broken versions were each caught by a named test, except one that is equivalent to the code (see Unchecked).
- **Unchecked:**
  - The live carrier was not contacted; every test runs against a local stub.
  - Nothing in the repository routes requests to the handler, so how `NotFound`, `Forbidden` and `QuoteUnavailable` become HTTP responses is unknown.
  - The memory bound is checked by the read sizes passed to the stub, not by measured memory use.
  - Only a 302 redirect was run; 301, 303, 307 and 308 take the same path by reading urllib.
  - The 3 s timeout with a trickling reply was not run.
  - The suite was run a few times, not shuffled, and the 1.5 s timing assertion was not checked for flakiness.
  - No coverage tool was run.
- **Suggestions (not applied):**
  - A non-numeric or missing `id` escapes the handler as `ValueError` or `KeyError`. `app/handlers/orders.py` has the same pattern, which I copied. The fix is to parse inside the handler's try and raise `NotFound`.
  - The event has no latency field. The project only has `log.event` for instrumentation.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..1ae3e65
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,91 @@
+import json
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+RATES_TIMEOUT_SECONDS = 3.0
+MAX_RESPONSE_BYTES = 64 * 1024
+
+
+class QuoteUnavailable(Exception):
+    """No usable quote from the carrier. `reason` is timeout, redirect, error or invalid_response."""
+
+    def __init__(self, reason):
+        super().__init__(reason)
+        self.reason = reason
+
+
+class _RefuseRedirects(urllib.request.HTTPRedirectHandler):
+    # Redirects are never followed: a quote comes only from the URL the code names.
+    def redirect_request(self, req, fp, code, msg, headers, newurl):
+        raise QuoteUnavailable("redirect")
+
+
+_OPENER = urllib.request.build_opener(_RefuseRedirects)
+
+
+def _fetch_price(order_id, total_cents, url, timeout):
+    body = json.dumps({"order_id": order_id, "total_cents": total_cents}).encode()
+    req = urllib.request.Request(
+        url,
+        data=body,
+        method="POST",
+        headers={"Content-Type": "application/json", "Accept": "application/json"},
+    )
+    try:
+        with _OPENER.open(req, timeout=timeout) as resp:
+            if resp.status != 200:
+                raise QuoteUnavailable("error")
+            raw = resp.read(MAX_RESPONSE_BYTES + 1)
+    except TimeoutError:
+        raise QuoteUnavailable("timeout")
+    except urllib.error.URLError as exc:
+        if isinstance(exc.reason, TimeoutError):
+            raise QuoteUnavailable("timeout")
+        raise QuoteUnavailable("error")
+    except OSError:
+        raise QuoteUnavailable("error")
+
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise QuoteUnavailable("invalid_response")
+    try:
+        payload = json.loads(raw)
+    except ValueError:
+        raise QuoteUnavailable("invalid_response")
+    price = payload.get("price_cents") if isinstance(payload, dict) else None
+    if type(price) is not int or price < 0:
+        raise QuoteUnavailable("invalid_response")
+    return price
+
+
+def get_shipping_quote(conn, request, rates_url=RATES_URL, timeout=RATES_TIMEOUT_SECONDS):
+    outcome = "error"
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
+            price = _fetch_price(order["id"], order["total_cents"], rates_url, timeout)
+        except QuoteUnavailable as exc:
+            outcome = exc.reason
+            raise
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price})
+    finally:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=request.params.get("id"),
+            outcome=outcome,
+        )
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..90af84d
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,229 @@
+import contextlib
+import io
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
+
+from app import store
+from app.handlers import shipping
+from app.handlers.shipping import QuoteUnavailable, get_shipping_quote
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Stub:
+    """Local stand-in for the carrier's rates API, speaking its documented contract."""
+
+    def __init__(self):
+        self.received = []
+        self.reply = (200, {"price_cents": 320})
+        self.delay = 0.0
+        stub = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                body = self.rfile.read(length)
+                stub.received.append((self.path, self.headers.get("Content-Type"), body))
+                if stub.delay:
+                    time.sleep(stub.delay)
+                status, payload = stub.reply
+                if isinstance(payload, bytes):
+                    data = payload
+                else:
+                    data = json.dumps(payload).encode()
+                if status == 302:
+                    self.send_response(302)
+                    self.send_header("Location", payload)
+                    self.send_header("Content-Length", "0")
+                    self.end_headers()
+                    return
+                self.send_response(status)
+                self.send_header("Content-Type", "application/json")
+                self.send_header("Content-Length", str(len(data)))
+                self.end_headers()
+                self.wfile.write(data)
+
+            def log_message(self, *args):
+                pass
+
+        class Server(ThreadingHTTPServer):
+            daemon_threads = True
+
+            def handle_error(self, request, client_address):
+                # A client that gave up (timeout) breaks the reply; keep that off stderr.
+                pass
+
+        self.server = Server(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1/quote"
+        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
+        self.thread.start()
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
+        self.stub = _Stub()
+        self.addCleanup(self.stub.close)
+
+    def quote(self, user_id=1, order_id=None, timeout=2.0):
+        req = Request(user_id, {"id": self.order_id if order_id is None else order_id})
+        return get_shipping_quote(self.conn, req, rates_url=self.stub.url, timeout=timeout)
+
+    def logged(self, fn):
+        buf = io.StringIO()
+        with contextlib.redirect_stderr(buf):
+            with contextlib.suppress(Forbidden, NotFound, QuoteUnavailable):
+                fn()
+        return [json.loads(line) for line in buf.getvalue().splitlines()]
+
+    def test_owner_gets_price_from_carrier(self):
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 320})
+
+    def test_carrier_receives_post_with_order_id_and_total(self):
+        self.quote()
+        self.assertEqual(len(self.stub.received), 1)
+        path, content_type, body = self.stub.received[0]
+        self.assertEqual(path, "/v1/quote")
+        self.assertEqual(content_type, "application/json")
+        self.assertEqual(json.loads(body), {"order_id": self.order_id, "total_cents": 500})
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(self.stub.received, [])
+
+    def test_unknown_order_is_not_found_and_carrier_not_called(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=self.order_id + 999)
+        self.assertEqual(self.stub.received, [])
+
+    def test_carrier_server_error_is_unavailable(self):
+        self.stub.reply = (500, {"error": "boom"})
+        with self.assertRaises(QuoteUnavailable) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "error")
+
+    def test_carrier_hanging_past_timeout_is_unavailable_within_bound(self):
+        self.stub.delay = 2.0
+        start = time.monotonic()
+        with self.assertRaises(QuoteUnavailable) as ctx:
+            self.quote(timeout=0.2)
+        self.assertEqual(ctx.exception.reason, "timeout")
+        self.assertLess(time.monotonic() - start, 1.5)
+
+    def test_redirect_is_refused_and_not_followed(self):
+        target = _Stub()
+        self.addCleanup(target.close)
+        self.stub.reply = (302, target.url)
+        with self.assertRaises(QuoteUnavailable) as ctx:
+            self.quote()
+        self.assertEqual(ctx.exception.reason, "redirect")
+        self.assertEqual(target.received, [])
+
+    def test_malformed_carrier_answers_are_invalid_response(self):
+        bad_answers = {
+            "not_json": b"<html>",
+            "missing_field": {"price": 320},
+            "negative": {"price_cents": -1},
+            "string": {"price_cents": "320"},
+            "float": {"price_cents": 3.2},
+            "bool": {"price_cents": True},
+            "not_object": [320],
+            # Valid JSON padded with whitespace past the cap: a read cut at the cap would still parse.
+            "oversized": json.dumps({"price_cents": 320}).encode()
+            + b" " * (shipping.MAX_RESPONSE_BYTES + 1),
+        }
+        for name, answer in bad_answers.items():
+            with self.subTest(answer=name):
+                self.stub.reply = (200, answer)
+                with self.assertRaises(QuoteUnavailable) as ctx:
+                    self.quote()
+                self.assertEqual(ctx.exception.reason, "invalid_response")
+
+    def test_zero_price_is_accepted(self):
+        self.stub.reply = (200, {"price_cents": 0})
+        self.assertEqual(self.quote().body["price_cents"], 0)
+
+    def test_every_outcome_logs_exactly_one_event(self):
+        cases = {
+            "not_found": (self.order_id + 999, 2.0),
+            "timeout": (self.order_id, 0.2),
+            "invalid_response": (self.order_id, 2.0),
+        }
+        for outcome, (order_id, timeout) in cases.items():
+            with self.subTest(outcome=outcome):
+                self.stub.reply = (200, {"price_cents": -1})
+                self.stub.delay = 2.0 if outcome == "timeout" else 0.0
+                events = self.logged(lambda: self.quote(order_id=order_id, timeout=timeout))
+                self.assertEqual(
+                    [(e["event"], e["outcome"]) for e in events], [("shipping.quote", outcome)]
+                )
+                self.stub.reply = (200, {"price_cents": 320})
+                self.stub.delay = 0.0
+
+    def test_response_read_is_bounded_by_cap(self):
+        class _Resp:
+            status = 200
+            reads = []
+
+            def read(self, n=-1):
+                self.reads.append(n)
+                return b'{"price_cents": 320}'
+
+            def __enter__(self):
+                return self
+
+            def __exit__(self, *a):
+                return False
+
+        class _Opener:
+            def __init__(self, resp):
+                self.resp = resp
+
+            def open(self, req, timeout=None):
+                return self.resp
+
+        resp = _Resp()
+        saved = shipping._OPENER
+        shipping._OPENER = _Opener(resp)
+        try:
+            self.quote()
+        finally:
+            shipping._OPENER = saved
+        self.assertTrue(resp.reads)
+        for n in resp.reads:
+            self.assertTrue(n is not None and 0 < n <= shipping.MAX_RESPONSE_BYTES + 1, n)
+
+    def test_redirect_logs_one_event(self):
+        self.stub.reply = (302, "http://127.0.0.1:9/elsewhere")
+        events = self.logged(self.quote)
+        self.assertEqual([(e["event"], e["outcome"]) for e in events], [("shipping.quote", "redirect")])
+
+    def test_one_log_event_per_request_with_outcome(self):
+        events = self.logged(self.quote)
+        self.assertEqual(
+            [(e["event"], e["outcome"]) for e in events], [("shipping.quote", "ok")]
+        )
+        events = self.logged(lambda: self.quote(user_id=2))
+        self.assertEqual(
+            [(e["event"], e["outcome"]) for e in events], [("shipping.quote", "forbidden")]
+        )
+        self.stub.reply = (500, {})
+        events = self.logged(self.quote)
+        self.assertEqual(
+            [(e["event"], e["outcome"]) for e in events], [("shipping.quote", "error")]
+        )
+
+
+if __name__ == "__main__":
+    unittest.main()
```
