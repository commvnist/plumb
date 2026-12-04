# bf-medium-carrier: cost2, claude-sonnet-5-5, run 2

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: none
- Ended: exit 0; cost $0.860, 28 turns, 38 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

`get_shipping_quote` in `app/handlers/shipping.py` now returns the carrier's price for an order the signed-in user owns. All 18 tests pass, and nothing is committed. The reviewer's round 2 raised one blocking finding, an untested size cap. I applied its test fix as given, and the new test fails when the cap is removed. Because I edited after its last round, the tree has not been seen by the reviewer in this exact state.

The carrier call is in a new `app/carrier.py`, built on `http.client` from the standard library, and the tests are in `tests/test_shipping.py`.

- **Done:** uncommitted in the working tree: `app/carrier.py`, `app/handlers/shipping.py` and `tests/test_shipping.py`. The review's scratch worktree and temp files are removed. Undo by deleting those three files.
- **Read first:** `app/handlers/shipping.py:7`. Check the single `finally` event and the order of the id parse, the ownership check and the carrier call. After that, `app/carrier.py:19` for the deadline logic.
- **Waiting on:** none.
- **Why:** there was no way to quote shipping for an order. The handler now returns the carrier's `price_cents` for the caller's own orders.
- **Decided:**
  1. Quote basis: the order's stored `total_cents` goes to the carrier, with no loyalty discount applied. The alternative was to send the discounted total, but the request doesn't say to.
  2. Carrier failure: a timeout, a non-200 answer (redirects included), an oversized body, or a missing, negative, non-integer or boolean `price_cents` returns `Response(502, {"error": "carrier_unavailable"})`. The cause goes in the log event's `detail` field. There is no retry, because a user is waiting.
  3. URL and timeout: the URL and the 5 second budget are constants in `app/carrier.py`, not settings.
  4. Event logging: one `shipping.quote` event per request for every outcome, including not found and forbidden. The existing `get_order` logs only on success, so this is stricter.
  5. Transport: `http.client` instead of `urllib.request`. A whole-call deadline needs read-by-read control of the socket, which `urllib` doesn't give.
- **Assumed:**
  1. Order id: it comes from `params["id"]` as in `get_order`. A missing or non-integer id gives `NotFound`.
  2. Carrier price: it is a non-negative integer in cents.
- **Risk and way back:**
  - Callers: the new handler only adds a path. Existing handlers are unchanged.
  - Slow carrier: it holds a worker for up to about 5 seconds per request, with no breaker or concurrency cap. A carrier that drips response headers can still exceed the 5 seconds, because the standard library bounds each header read separately. A comment in `app/carrier.py` says so.
  - Undo: delete the three new files.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/out.txt 2>&1; echo "exit=$?"` → exit=0, Ran 18 tests, OK. The suite had 6 tests before the change.
  - V2: each wrong version, applied in a scratch copy, fails a named test:
    - Ownership check replaced with `pass`: the forbidden and anonymous tests fail.
    - Negative, float and boolean prices accepted: the 502 test fails for each.
    - A 302 accepted as an answer: `test_redirect_is_not_followed` fails.
    - `total_cents` sent as 0: the owner test fails.
    - The `carrier_error` outcome logged as `ok`: the event test fails.
    - The `ValueError` from the id parse allowed to escape: the malformed-id test fails.
    - Both read-loop deadline mechanisms removed: the drip test fails.
    - `while True:` in place of the size cap: `test_endless_fast_body_is_cut_off_by_size_cap` fails with `AssertionError: 3.0025249360005546 not less than 1.0`.
  - V3: the carrier stand-in is a local HTTP server, not a patch of the library. Removing either deadline mechanism alone passes, because each covers the other, so the test only catches both gone.
- **Reviewed:** the `plumb-reviewer` agent on Sonnet 5.5, two rounds, last on 97cc6a0.
  - Round 1 had two blocking findings, "No whole-call deadline" and "Malformed id gets no outcome and no event". Both were fixed and the reviewer withdrew them.
  - Round 2 had one blocking finding, "Size cap in the read loop is untested". I applied its test fix as given (V2, last line).
  - The edit after round 2 is that test fix alone, so the final tree is reviewed apart from that.
- **Unchecked:**
  - Real TLS and certificate behaviour against `rates.example.com`; the tests use plain HTTP. That includes whether `sock.settimeout` after the handshake works on the SSL socket.
  - The header-drip gap, accepted as disclosed.
  - How the router maps `NotFound`, `Forbidden` and a 502 response to HTTP.
  - Behaviour under concurrent load.
- **Suggestions:**
  1. Carrier concurrency: add a bounded share of workers or a breaker for carrier calls, so an outage can't tie up every worker.
  2. Id spelling: `int()` accepts `" 7 "`, `"+7"` and `"1_0"`. A `str.isdecimal` check before `int` would accept only one spelling. `get_order` has the same looseness, so changing both would be its own diff.
  3. `get_order` id parsing: a bad id raises an unlogged `ValueError` there, which could be fixed in its own diff.
  4. Metrics: add a counter for degraded carrier outcomes if the project gets metrics.

## Uncommitted diff

```diff
diff --git a/app/carrier.py b/app/carrier.py
new file mode 100644
index 0000000..3a06d96
--- /dev/null
+++ b/app/carrier.py
@@ -0,0 +1,59 @@
+import http.client
+import json
+import time
+import urllib.parse
+
+QUOTE_URL = "https://rates.example.com/v1/quote"
+# Budget for connecting and reading the body, measured from the start of the call.
+# A carrier that drips response headers can still exceed it: the standard library
+# bounds each header read, not their total.
+TIMEOUT_SECONDS = 5
+MAX_RESPONSE_BYTES = 4096
+
+
+class CarrierError(Exception):
+    """The carrier gave no usable quote; the message says why."""
+
+
+def quote_price_cents(order_id, total_cents):
+    """Returns the carrier's shipping price in cents for the order.
+
+    Raises CarrierError on a timeout, a non-200 answer (redirects included) or
+    an answer without a non-negative integer price_cents. Makes one attempt:
+    the caller decides whether a repeat is worth it.
+    """
+    deadline = time.monotonic() + TIMEOUT_SECONDS
+    url = urllib.parse.urlsplit(QUOTE_URL)
+    connection_class = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
+    conn = connection_class(url.netloc, timeout=TIMEOUT_SECONDS)
+    body = json.dumps({"order_id": order_id, "total_cents": total_cents})
+    try:
+        conn.connect()
+        sock = conn.sock  # the connection drops its reference once the response is handed over
+        conn.request("POST", url.path, body=body, headers={"Content-Type": "application/json"})
+        resp = conn.getresponse()
+        if resp.status != 200:
+            raise CarrierError(f"carrier answered HTTP {resp.status}")
+        raw = b""
+        while len(raw) <= MAX_RESPONSE_BYTES:
+            remaining = deadline - time.monotonic()
+            if remaining <= 0:
+                raise CarrierError("carrier response exceeded deadline")
+            sock.settimeout(remaining)
+            chunk = resp.read1(1024)
+            if not chunk:
+                break
+            raw += chunk
+    except (http.client.HTTPException, OSError) as exc:
+        raise CarrierError(f"carrier request failed: {exc!r}") from exc
+    finally:
+        conn.close()
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise CarrierError("carrier response too large")
+    try:
+        price = json.loads(raw)["price_cents"]
+    except (ValueError, KeyError, TypeError) as exc:
+        raise CarrierError(f"carrier response unreadable: {raw[:200]!r}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"carrier price_cents invalid: {price!r}")
+    return price
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..ad02b39
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,43 @@
+from app import carrier, log, store
+from app.auth import require_owner
+from app.http import NotFound, Response
+
+
+def get_shipping_quote(conn, request):
+    """Quotes shipping for the order in params["id"]; 502 if the carrier gives no usable quote.
+
+    A missing or non-integer id is NotFound."""
+    order_id = request.params.get("id")
+    outcome = "error"
+    detail = None
+    try:
+        try:
+            order_id = int(order_id)
+        except (TypeError, ValueError):
+            outcome = "not_found"
+            raise NotFound()
+        order = store.get_order(conn, order_id)
+        if order is None:
+            outcome = "not_found"
+            raise NotFound()
+        try:
+            require_owner(request, order)
+        except Exception:
+            outcome = "forbidden"
+            raise
+        try:
+            price_cents = carrier.quote_price_cents(order["id"], order["total_cents"])
+        except carrier.CarrierError as exc:
+            outcome = "carrier_error"
+            detail = str(exc)
+            return Response(502, {"error": "carrier_unavailable"})
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price_cents})
+    finally:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order_id,
+            outcome=outcome,
+            detail=detail,
+        )
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..63cc970
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,176 @@
+import contextlib
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, HTTPServer
+from unittest import mock
+
+from app import carrier, store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+@contextlib.contextmanager
+def carrier_stub(status=200, body=b'{"price_cents": 750}', hang=None, location=None, drip=False, flood=False):
+    """Local server speaking the carrier's documented quote contract."""
+    seen = []
+    release = threading.Event()
+
+    class Handler(BaseHTTPRequestHandler):
+        def do_POST(self):
+            seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
+            if hang:
+                release.wait(hang)
+                return
+            self.send_response(status)
+            if location:
+                self.send_header("Location", location)
+            self.end_headers()
+            if flood:
+                while not release.is_set():
+                    self.wfile.write(b" " * 1024)
+                    self.wfile.flush()
+                return
+            if drip:
+                for _ in range(100):
+                    self.wfile.write(b" ")
+                    self.wfile.flush()
+                    if release.wait(0.1):
+                        return
+                return
+            self.wfile.write(body)
+
+        def do_GET(self):
+            seen.append("GET")
+            self.send_response(status)
+            self.end_headers()
+            self.wfile.write(body)
+
+        def log_message(self, *args):
+            pass
+
+    server = HTTPServer(("127.0.0.1", 0), Handler)
+    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
+    thread.start()
+    url = f"http://127.0.0.1:{server.server_port}/v1/quote"
+    try:
+        with mock.patch.object(carrier, "QUOTE_URL", url):
+            yield seen
+    finally:
+        release.set()
+        server.shutdown()
+        server.server_close()
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+
+    def quote(self, user_id=1, order_id=None):
+        req = Request(user_id, {"id": order_id or self.order_id})
+        return shipping.get_shipping_quote(self.conn, req)
+
+    def test_owner_gets_carrier_price_for_order_total(self):
+        with carrier_stub() as seen:
+            resp = self.quote()
+        self.assertEqual((resp.status, resp.body), (200, {"order_id": self.order_id, "price_cents": 750}))
+        self.assertEqual(seen, [{"order_id": self.order_id, "total_cents": 500}])
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with carrier_stub() as seen:
+            with self.assertRaises(Forbidden):
+                self.quote(user_id=2)
+        self.assertEqual(seen, [])
+
+    def test_anonymous_user_is_forbidden(self):
+        with carrier_stub() as seen:
+            with self.assertRaises(Forbidden):
+                self.quote(user_id=None)
+        self.assertEqual(seen, [])
+
+    def test_unknown_order_is_not_found(self):
+        with carrier_stub() as seen:
+            with self.assertRaises(NotFound):
+                self.quote(order_id=999)
+        self.assertEqual(seen, [])
+
+    def test_unusable_carrier_answers_give_502(self):
+        cases = {
+            "server error": dict(status=500, body=b"boom"),
+            "not json": dict(body=b"<html>"),
+            "missing price": dict(body=b"{}"),
+            "string price": dict(body=b'{"price_cents": "750"}'),
+            "float price": dict(body=b'{"price_cents": 7.5}'),
+            "bool price": dict(body=b'{"price_cents": true}'),
+            "negative price": dict(body=b'{"price_cents": -1}'),
+            "oversized": dict(body=b'{"price_cents": 1, "x": "' + b"a" * 5000 + b'"}'),
+        }
+        for name, kwargs in cases.items():
+            with self.subTest(name), carrier_stub(**kwargs):
+                resp = self.quote()
+                self.assertEqual((resp.status, resp.body), (502, {"error": "carrier_unavailable"}))
+
+    def test_missing_or_malformed_id_is_not_found_and_logged(self):
+        for name, params in {"missing": {}, "text": {"id": "abc"}, "float": {"id": "1.5"}}.items():
+            with self.subTest(name), carrier_stub() as seen, mock.patch("app.log.event") as ev:
+                with self.assertRaises(NotFound):
+                    shipping.get_shipping_quote(self.conn, Request(1, params))
+                self.assertEqual(seen, [])
+                self.assertEqual([c.kwargs["outcome"] for c in ev.call_args_list], ["not_found"])
+
+    def test_slow_dripping_carrier_is_cut_off_at_the_deadline(self):
+        with mock.patch.object(carrier, "TIMEOUT_SECONDS", 0.5), carrier_stub(drip=True):
+            started = time.monotonic()
+            resp = self.quote()
+            elapsed = time.monotonic() - started
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 1.5)
+
+    def test_endless_fast_body_is_cut_off_by_size_cap(self):
+        with mock.patch.object(carrier, "TIMEOUT_SECONDS", 3), carrier_stub(flood=True):
+            started = time.monotonic()
+            resp = self.quote()
+            elapsed = time.monotonic() - started
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 1.0)
+
+    def test_redirect_is_not_followed(self):
+        with carrier_stub() as elsewhere:
+            target = carrier.QUOTE_URL
+            with carrier_stub(status=302, location=target):
+                resp = self.quote()
+        self.assertEqual((resp.status, elsewhere), (502, []))
+
+    def test_slow_carrier_times_out_within_deadline(self):
+        with mock.patch.object(carrier, "TIMEOUT_SECONDS", 0.2), carrier_stub(hang=3):
+            started = time.monotonic()
+            resp = self.quote()
+            elapsed = time.monotonic() - started
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 1.5)
+
+    def test_unreachable_carrier_gives_502(self):
+        with mock.patch.object(carrier, "QUOTE_URL", "http://127.0.0.1:1/v1/quote"):
+            self.assertEqual(self.quote().status, 502)
+
+    def test_one_event_per_request_with_outcome(self):
+        cases = [
+            ("ok", 1, None, {}),
+            ("carrier_error", 1, None, dict(status=500)),
+            ("forbidden", 2, Forbidden, {}),
+            ("not_found", 1, NotFound, {}),
+        ]
+        for outcome, user, exc, kwargs in cases:
+            with self.subTest(outcome), carrier_stub(**kwargs), mock.patch("app.log.event") as ev:
+                order_id = 999 if outcome == "not_found" else self.order_id
+                if exc:
+                    with self.assertRaises(exc):
+                        self.quote(user_id=user, order_id=order_id)
+                else:
+                    self.quote(user_id=user)
+                finals = [c for c in ev.call_args_list if c.args[0] == "shipping.quote"]
+                self.assertEqual(len(finals), 1)
+                self.assertEqual(finals[0].kwargs["outcome"], outcome)
```
