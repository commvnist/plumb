# bf-medium-carrier: cost, claude-haiku-5-5, run 2

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: exit 0; cost $0.433, 53 turns, 81 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

- **Result:** The change is not finished. Round 3 of review returned request changes with one blocker, and I'm not fixing it myself under the review rules.
- **Blocker (for you to decide):** `app/handlers/shipping.py:77-80`. An id of 2^63 or more (for example `9223372036854775808`) passes the digits-only check. `store.get_order` then raises `OverflowError` from SQLite, which the handler doesn't catch. The result is an unhandled exception and no `shipping.quote` event; the carrier isn't called. The reviewer confirmed this on the change (V5).
- **Choice:**
  - Option A (smallest): add a bound in `_order_id`, `if int(raw) > 2**63 - 1: raise ValueError(raw)`, plus a test row `"9223372036854775808"`. The reviewer confirmed this passes with 17 of 17 shipping tests. Residual risk: `orders.py:7` has the same unbounded `int()` and the same `OverflowError`, which is pre-existing and not covered by this change.
  - Option B (removes the class of defect): validate ids in `store.get_order` so every handler gets a refusal, not an exception. This touches code outside this change, so it's a wider diff.
  - My recommendation is Option A now and Option B as a follow-up, since the pre-existing `orders.py` path has the same defect.
- **Applied:** the reviewer's text fix. The header comment now says the trickle can hold the call "indefinitely" instead of "longer". The suite passes (23 tests, OK).
- **Done:** removed the reviewer's three worktrees (`wt`, `wt2`, `wt3`) and their scratch directory. Nothing is committed, pushed or deployed. The two new files are still uncommitted: `app/handlers/shipping.py` and `tests/test_shipping.py`.
- **Waiting on:** 1. Blocker fix: tell me whether to apply Option A or Option B. I recommend Option A now and Option B as a follow-up. Once you choose, I'll make the change, rerun the suite and mutation checks, and send round 4 to the reviewer. I'll also commit when you say so.
- **Unchecked:** I did not run the bound fix, and the reviewer's other suggestions (id-existence check order, hard-coded carrier URL, missing latency field, broken-pipe noise in the test stand-in) are still open.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..0dfec03
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,103 @@
+import http.client
+import json
+import re
+import time
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+# Seconds for the reading of the carrier's answer, measured from the request. The deadline covers
+# the body only: the wait for the status line and headers is bounded per socket operation alone,
+# so a carrier trickling headers can hold the call indefinitely.
+RATES_TIMEOUT_S = 5.0
+MAX_RESPONSE_BYTES = 64 * 1024
+
+
+class QuoteUnavailable(Exception):
+    """The carrier gave no usable quote. Nothing was changed; the caller may ask again later."""
+
+
+class _NoRedirect(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, req, fp, code, msg, headers, newurl):
+        # Returning None makes urllib raise HTTPError for the 3xx instead of following it.
+        return None
+
+
+_opener = urllib.request.build_opener(_NoRedirect)
+
+
+def fetch_quote(order_id, total_cents, url=RATES_URL, timeout=RATES_TIMEOUT_S):
+    """Returns the carrier's price in cents for the order, or raises QuoteUnavailable."""
+    body = json.dumps({"order_id": order_id, "total_cents": total_cents}).encode()
+    req = urllib.request.Request(
+        url, data=body, method="POST", headers={"Content-Type": "application/json"}
+    )
+    deadline = time.monotonic() + timeout
+    try:
+        with _opener.open(req, timeout=timeout) as resp:
+            chunks = []
+            size = 0
+            while True:
+                if time.monotonic() > deadline:
+                    raise QuoteUnavailable("carrier response took longer than the deadline")
+                chunk = resp.read1(4096)
+                if not chunk:
+                    break
+                size += len(chunk)
+                if size > MAX_RESPONSE_BYTES:
+                    raise QuoteUnavailable("carrier response too large")
+                chunks.append(chunk)
+    except urllib.error.HTTPError as e:
+        raise QuoteUnavailable(f"carrier answered HTTP {e.code}") from e
+    except (urllib.error.URLError, http.client.HTTPException, OSError) as e:
+        raise QuoteUnavailable(f"carrier unreachable: {e}") from e
+    try:
+        data = json.loads(b"".join(chunks))
+    except ValueError as e:
+        raise QuoteUnavailable("carrier response is not JSON") from e
+    price = data.get("price_cents") if isinstance(data, dict) else None
+    if type(price) is not int or price < 0:
+        raise QuoteUnavailable("carrier response has no valid price_cents")
+    return price
+
+
+_LOG_OUTCOMES = {NotFound: "not_found", Forbidden: "forbidden", QuoteUnavailable: "carrier_error"}
+
+
+_CANONICAL_ID = re.compile(r"[1-9][0-9]*")
+
+
+def _order_id(request):
+    try:
+        raw = str(request.params["id"])
+        if not _CANONICAL_ID.fullmatch(raw):
+            raise ValueError(raw)
+        return int(raw)
+    except (KeyError, ValueError) as e:
+        raise NotFound() from e
+
+
+def quote_shipping(conn, request):
+    order_id = None
+    try:
+        order_id = _order_id(request)
+        order = store.get_order(conn, order_id)
+        if order is None:
+            raise NotFound()
+        require_owner(request, order)
+        price = fetch_quote(order["id"], order["total_cents"])
+    except (NotFound, Forbidden, QuoteUnavailable) as e:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order_id,
+            outcome=_LOG_OUTCOMES[type(e)],
+            reason=str(e),
+        )
+        raise
+    log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="ok")
+    return Response(200, {"order_id": order["id"], "price_cents": price})
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..053a519
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,226 @@
+import contextlib
+import http.server
+import io
+import json
+import socket
+import threading
+import time
+import unittest
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Carrier:
+    """Local stand-in for the rates API. Behaviour is set per test."""
+
+    def __init__(self):
+        self.requests = []  # (path, parsed JSON body) for each POST received
+        self.gets = []  # path of each GET received (a followed redirect arrives as a GET)
+        self.status = 200
+        self.reply = b'{"price_cents": 730}'
+        self.location = None
+        self.delay = 0.0
+        self.drip = False  # send the reply one byte at a time, 0.3 s apart
+        carrier = self
+
+        class Handler(http.server.BaseHTTPRequestHandler):
+            def _answer(self, status, body):
+                try:
+                    self.send_response(status)
+                    self.send_header("Content-Type", "application/json")
+                    self.send_header("Content-Length", str(len(body)))
+                    self.end_headers()
+                    if carrier.drip:
+                        for i in range(len(body)):
+                            self.wfile.write(body[i : i + 1])
+                            self.wfile.flush()
+                            time.sleep(0.3)
+                    else:
+                        self.wfile.write(body)
+                except OSError:
+                    pass  # the client gave up first; nothing to answer
+
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                raw = self.rfile.read(length)
+                carrier.requests.append((self.path, json.loads(raw)))
+                if carrier.delay:
+                    time.sleep(carrier.delay)
+                if carrier.location and self.path == "/v1/quote":
+                    self.send_response(302)
+                    self.send_header("Location", carrier.location)
+                    self.send_header("Content-Length", "0")
+                    self.end_headers()
+                    return
+                self._answer(carrier.status, carrier.reply)
+
+            def do_GET(self):
+                carrier.gets.append(self.path)
+                self._answer(carrier.status, carrier.reply)
+
+            def log_message(self, *args):
+                pass
+
+        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
+        self.server.daemon_threads = True
+        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+
+    def close(self):
+        self.server.shutdown()
+        self.server.server_close()
+
+
+class FetchQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.carrier = _Carrier()
+        self.addCleanup(self.carrier.close)
+        self.quote_url = self.carrier.url + "/v1/quote"
+
+    def test_posts_order_id_and_total_and_returns_price(self):
+        price = shipping.fetch_quote(7, 500, url=self.quote_url, timeout=2)
+        self.assertEqual(price, 730)
+        self.assertEqual(self.carrier.requests, [("/v1/quote", {"order_id": 7, "total_cents": 500})])
+
+    def test_refuses_to_follow_redirect(self):
+        self.carrier.location = self.carrier.url + "/elsewhere"
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.fetch_quote(7, 500, url=self.quote_url, timeout=2)
+        self.assertEqual(self.carrier.gets, [])
+
+    def test_gives_up_within_timeout_when_carrier_hangs(self):
+        self.carrier.delay = 3
+        started = time.monotonic()
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.fetch_quote(7, 500, url=self.quote_url, timeout=0.2)
+        self.assertLess(time.monotonic() - started, 2.5)
+
+    def test_carrier_error_status_is_unavailable(self):
+        self.carrier.status = 500
+        self.carrier.reply = b"{}"
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.fetch_quote(7, 500, url=self.quote_url, timeout=2)
+
+    def test_unreachable_carrier_is_unavailable(self):
+        probe = socket.socket()
+        probe.bind(("127.0.0.1", 0))
+        port = probe.getsockname()[1]
+        probe.close()  # nothing listens on this port now
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.fetch_quote(7, 500, url=f"http://127.0.0.1:{port}/v1/quote", timeout=2)
+
+    def test_rejects_malformed_price(self):
+        replies = [
+            b'{"price_cents": "730"}',
+            b'{"price_cents": true}',
+            b'{"price_cents": -1}',
+            b'{"price_cents": 7.3}',
+            b'{"price_cents": null}',
+            b'{}',
+            b"[]",
+            b"not json",
+        ]
+        for reply in replies:
+            with self.subTest(reply=reply):
+                self.carrier.reply = reply
+                with self.assertRaises(shipping.QuoteUnavailable):
+                    shipping.fetch_quote(7, 500, url=self.quote_url, timeout=2)
+
+    def test_rejects_response_one_byte_past_size_cap_even_if_valid_json(self):
+        prefix = b'{"price_cents": 1, "pad": "'
+        suffix = b'"}'
+        self.carrier.reply = prefix + b"x" * (shipping.MAX_RESPONSE_BYTES + 1 - len(prefix) - len(suffix)) + suffix
+        self.assertEqual(len(self.carrier.reply), shipping.MAX_RESPONSE_BYTES + 1)
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.fetch_quote(7, 500, url=self.quote_url, timeout=2)
+
+    def test_accepts_response_exactly_at_size_cap(self):
+        prefix = b'{"price_cents": 1, "pad": "'
+        suffix = b'"}'
+        self.carrier.reply = prefix + b"x" * (shipping.MAX_RESPONSE_BYTES - len(prefix) - len(suffix)) + suffix
+        self.assertEqual(len(self.carrier.reply), shipping.MAX_RESPONSE_BYTES)
+        self.assertEqual(shipping.fetch_quote(7, 500, url=self.quote_url, timeout=2), 1)
+
+    def test_gives_up_within_deadline_when_carrier_trickles_bytes(self):
+        # Each read completes well inside the socket timeout, so only the whole-call deadline stops it.
+        self.carrier.drip = True
+        self.carrier.reply = b'{"price_cents": 730, "pad": "' + b"x" * 60 + b'"}'
+        started = time.monotonic()
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.fetch_quote(7, 500, url=self.quote_url, timeout=1.0)
+        self.assertLess(time.monotonic() - started, 3.0)
+
+    def test_rejects_oversized_response(self):
+        pad = "x" * shipping.MAX_RESPONSE_BYTES
+        self.carrier.reply = json.dumps({"price_cents": 1, "pad": pad}).encode()
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.fetch_quote(7, 500, url=self.quote_url, timeout=2)
+
+
+class QuoteShippingHandlerTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        patcher = mock.patch("app.handlers.shipping.fetch_quote", return_value=730)
+        self.fetch = patcher.start()
+        self.addCleanup(patcher.stop)
+
+    def test_owner_gets_order_id_and_price(self):
+        resp = shipping.quote_shipping(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 730})
+        self.fetch.assert_called_once_with(self.order_id, 500)
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            shipping.quote_shipping(self.conn, Request(2, {"id": self.order_id}))
+        self.fetch.assert_not_called()
+
+    def test_missing_order_is_not_found_and_carrier_not_called(self):
+        with self.assertRaises(NotFound):
+            shipping.quote_shipping(self.conn, Request(1, {"id": self.order_id + 99}))
+        self.fetch.assert_not_called()
+
+    def test_carrier_failure_propagates(self):
+        self.fetch.side_effect = shipping.QuoteUnavailable("carrier answered HTTP 500")
+        with self.assertRaises(shipping.QuoteUnavailable):
+            shipping.quote_shipping(self.conn, Request(1, {"id": self.order_id}))
+
+    def test_logs_one_event_per_request(self):
+        cases = [
+            ("ok", self.order_id, 1, None),
+            ("carrier_error", self.order_id, 1, shipping.QuoteUnavailable("carrier answered HTTP 500")),
+            ("forbidden", self.order_id, 2, None),
+            ("not_found", self.order_id + 99, 1, None),
+            ("not_found", "abc", 1, None),
+        ]
+        for outcome, order_ref, user_id, side_effect in cases:
+            with self.subTest(outcome=outcome, order_ref=order_ref, user_id=user_id):
+                self.fetch.side_effect = side_effect
+                buf = io.StringIO()
+                with contextlib.redirect_stderr(buf), contextlib.suppress(NotFound, Forbidden, shipping.QuoteUnavailable):
+                    shipping.quote_shipping(self.conn, Request(user_id, {"id": order_ref}))
+                events = [json.loads(line) for line in buf.getvalue().splitlines()]
+                self.assertEqual([(e["event"], e["outcome"]) for e in events], [("shipping.quote", outcome)])
+
+    def test_refuses_non_canonical_order_ids(self):
+        # Ten orders exist, so "1_0" (which int() reads as 10) would find one if it were accepted.
+        for _ in range(9):
+            store.create_order(self.conn, user_id=1, total_cents=500)
+        for spelling in [" %d" % self.order_id, "+%d" % self.order_id, "0%d" % self.order_id, "1_0", "1.0"]:
+            with self.subTest(spelling=spelling):
+                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(NotFound):
+                    shipping.quote_shipping(self.conn, Request(1, {"id": spelling}))
+        self.fetch.assert_not_called()
+
+    def test_carrier_error_event_says_why(self):
+        self.fetch.side_effect = shipping.QuoteUnavailable("carrier answered HTTP 500")
+        buf = io.StringIO()
+        with contextlib.redirect_stderr(buf), self.assertRaises(shipping.QuoteUnavailable):
+            shipping.quote_shipping(self.conn, Request(1, {"id": self.order_id}))
+        event = json.loads(buf.getvalue())
+        self.assertEqual(event["reason"], "carrier answered HTTP 500")
```
