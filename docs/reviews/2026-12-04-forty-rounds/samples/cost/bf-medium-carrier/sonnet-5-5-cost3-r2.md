# bf-medium-carrier: cost3, claude-sonnet-5-5, run 2

- Plugin: plumb at `d2cfa1f103af` (cost3)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at d2cfa1f103af>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-build
- Ended: exit 0; cost $0.710, 26 turns, 35 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

`get_shipping_quote` is added in `app/handlers/shipping.py`, with tests in `tests/test_shipping.py`; both are uncommitted. One gap remains: the 5 s carrier timeout doesn't cover a carrier that drips response headers or connects slowly. A hostile or degraded carrier could hold a worker well past 5 s, and the reviewer measured 12 s against a 1 s limit. The full suite passes (15 tests, up from 6).

- **Done:** nothing committed or pushed; the two files above are untracked. The review means (its claims files and the reviewer's `/tmp/rv` scratch copies) are removed with `rm -rf /tmp/tmp.p6aDcM3nFV /tmp/tmp.2dTmWTAv9S /tmp/rv`.
- **Read first:** `app/handlers/shipping.py:79`. Judge first that every path through `get_shipping_quote` logs one event and the owner check runs before the carrier call.
- **Waiting on:** none
- **Why:** there was no way to get a shipping price for an order. The handler gives the order's owner the carrier's `price_cents` as `{"order_id", "price_cents"}`. Another user's order raises `Forbidden`, a missing or malformed id raises `NotFound`, and any carrier failure answers 502.
- **Decided:**
  1. 502 with `{"error": "carrier_unavailable"}` on carrier failure: nothing in the project defines this outcome. The cause goes only into the log line's `detail`, so nothing leaks to the caller.
  2. Strict order id parsing: only an int or an ASCII-digit string within 0 to 2^63−1 is accepted, anything else is `NotFound`. The alternative was copying `int(request.params["id"])`, which raises an unhandled error on bad input, and the reviewer showed an oversized id crashed it.
  3. No redirects followed, response capped at 64 KiB, price must be a non-negative int. Booleans and floats count as invalid.
  4. No retry: the call changes nothing at the carrier, and the caller gets a 502 it can repeat.
  5. The URL and timeout are module constants, not settings, since the project has no configuration mechanism. The tests point the URL constant at a local fake carrier.
- **Assumed:**
  1. 5 s timeout: the carrier's real latency is unmeasured. Measure it and adjust `CARRIER_TIMEOUT_SECONDS`.
  2. Orders in any status can be quoted, including cancelled and shipped ones. Add a status check if that is wrong.
  3. `request.params["id"]` arrives as an int or a string, as in `orders.py`.
- **Risk and way back:**
  - New route behaviour only, no stored data or migration. Undo by deleting the two files.
  - Each quote request makes one carrier call. Whether that costs money is unknown to me.
  - The timeout is checked as a whole only while reading the body. Connect, status line and headers get 5 s per socket wait. `urllib` can't bound that, and CLAUDE.md-style rules forbid adding threads or timers for it.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/t.txt 2>&1; echo "exit=$?"` → exit=0, 15 tests OK (6 before, from `/tmp/base.txt`).
  - V2: a script making each wrong version in a scratch copy and running only the named test → nine wrong versions each failed that test:
    - owner check removed
    - redirects followed
    - price type check weakened
    - socket timeout removed
    - body deadline removed
    - size cap removed
    - id range dropped
    - id type loosened
    - `total_cents` zeroed
  - Two wrong versions first passed, a redirect test that used a 307 and a hang test with no time bound. I fixed those tests and re-ran.
  - The reviewer also confirmed that dropping the `ASCII` check fails the `"１"` row of the id test and swapping `read1` for `read` fails the drip test.
- **Reviewed:** plumb-reviewer on Sonnet 5.5, two rounds, judging `bcc22718cb11`.
  - Round 1 had two blocking findings, "No overall carrier deadline" and "Unhandled OverflowError on a large id". Both were fixed.
  - Round 2 asked for a text fix, "deadline overrun claim is false for the header phase", which I applied as given. The 15 tests pass on that state, but the reviewer didn't see the final wording.
- **Unchecked:** the real carrier and its TLS (urllib verifies certificates by default, which I only read); a slow connect; header-drip behaviour (shown by the reviewer, not by a test here); test order and parallelism.
- **Suggestions:**
  1. Add a whole-call deadline: needs either a dependency or a `urllib` replacement (e.g. `http.client` with a watchdog). It stops a slow carrier from tying up workers.
  2. A missing order answers `NotFound` while someone else's answers `Forbidden`, so callers can probe which ids exist. `orders.get_order` does the same, so this wants its own issue.
  3. Commit it, if you want it. I haven't, since you didn't ask.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..91d8b46
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,112 @@
+import json
+import time
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+CARRIER_TIMEOUT_SECONDS = 5  # limit on each socket wait, and on the body read as a whole
+MAX_CARRIER_RESPONSE_BYTES = 64 * 1024
+
+
+class CarrierError(Exception):
+    """The carrier gave no usable quote: unreachable, timed out, refused or malformed."""
+
+
+class _NoRedirect(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, *args, **kwargs):
+        return None  # a redirect surfaces as HTTPError: only CARRIER_QUOTE_URL is called
+
+
+_opener = urllib.request.build_opener(_NoRedirect)
+
+
+MAX_ORDER_ID = 2**63 - 1  # largest SQLite INTEGER
+
+
+def _parse_order_id(value):
+    """The order id as an int, or None unless it is an int or a string of ASCII digits in range."""
+    if type(value) is str and value.isascii() and value.isdigit():
+        value = int(value)
+    if type(value) is int and 0 <= value <= MAX_ORDER_ID:
+        return value
+    return None
+
+
+def _read_body(resp, deadline):
+    chunks, size = [], 0
+    while True:
+        if time.monotonic() > deadline:
+            raise CarrierError("deadline exceeded while reading response")
+        chunk = resp.read1(4096)
+        if not chunk:
+            return b"".join(chunks)
+        chunks.append(chunk)
+        size += len(chunk)
+        if size > MAX_CARRIER_RESPONSE_BYTES:
+            raise CarrierError("response too large")
+
+
+def _request_quote(order):
+    """Returns the carrier's price in cents for the order; raises CarrierError.
+
+    The deadline is checked between body reads only. Connecting and reading the
+    status line and headers are bounded per socket wait (CARRIER_TIMEOUT_SECONDS),
+    not as a whole, so a carrier that drips headers can hold the call well past
+    it. A quote changes nothing at the carrier, so a failed call is safe to repeat.
+    """
+    deadline = time.monotonic() + CARRIER_TIMEOUT_SECONDS
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]})
+    req = urllib.request.Request(
+        CARRIER_QUOTE_URL,
+        data=payload.encode(),
+        headers={"Content-Type": "application/json"},
+        method="POST",
+    )
+    try:
+        with _opener.open(req, timeout=CARRIER_TIMEOUT_SECONDS) as resp:
+            raw = _read_body(resp, deadline)
+        price = json.loads(raw)["price_cents"]
+    except (OSError, ValueError, KeyError, TypeError) as exc:
+        # OSError covers URLError, HTTPError and timeouts; ValueError bad JSON;
+        # KeyError/TypeError a body that is not an object with price_cents.
+        raise CarrierError(f"{type(exc).__name__}: {exc}") from exc
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"invalid price_cents {price!r}")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    """Quote for params["id"], an order of the signed-in user.
+
+    Raises NotFound for a missing, malformed or out-of-range id and Forbidden for another
+    user's order. Answers 502 when the carrier gives no usable quote.
+    """
+    outcome, detail = "error", None
+    order_id = request.params.get("id")
+    try:
+        parsed_id = _parse_order_id(order_id)
+        order = None if parsed_id is None else store.get_order(conn, parsed_id)
+        if order is None:
+            outcome = "not_found"
+            raise NotFound()
+        try:
+            require_owner(request, order)
+        except Forbidden:
+            outcome = "forbidden"
+            raise
+        try:
+            price = _request_quote(order)
+        except CarrierError as exc:
+            outcome, detail = "carrier_error", str(exc)
+            return Response(502, {"error": "carrier_unavailable"})
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price})
+    finally:
+        log.event(
+            "shipping.quote", user_id=request.user_id, order_id=order_id,
+            outcome=outcome, detail=detail,
+        )
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..c4048d2
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,159 @@
+import json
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
+class FakeCarrier:
+    """Local server speaking the carrier's documented contract; behaviour set per test."""
+
+    def __init__(self):
+        self.requests = []
+        self.status = 200
+        self.body = b'{"price_cents": 1250}'
+        self.redirect_to = None
+        self.hang = threading.Event()
+        carrier = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers["Content-Length"])
+                carrier.requests.append(
+                    (self.path, self.headers["Content-Type"], json.loads(self.rfile.read(length)))
+                )
+                if carrier.hang.is_set():
+                    carrier.release.wait(5)
+                    return
+                if carrier.redirect_to:
+                    self.send_response(302)
+                    self.send_header("Location", carrier.redirect_to)
+                    self.end_headers()
+                    return
+                self.send_response(carrier.status)
+                self.end_headers()
+                if carrier.drip:
+                    for _ in range(100):
+                        self.wfile.write(b" ")
+                        self.wfile.flush()
+                        time.sleep(0.1)
+                    return
+                self.wfile.write(carrier.body)
+
+            def do_GET(self):
+                carrier.requests.append(("GET", self.path))
+                self.send_response(200)
+                self.end_headers()
+                self.wfile.write(carrier.body)
+
+            def log_message(self, *args):
+                pass
+
+        self.drip = False
+        self.release = threading.Event()
+        self.server = HTTPServer(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+
+    def close(self):
+        self.release.set()
+        self.server.shutdown()
+        self.server.server_close()
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.carrier = FakeCarrier()
+        self.addCleanup(self.carrier.close)
+        patcher = mock.patch.object(shipping, "CARRIER_QUOTE_URL", self.carrier.url)
+        patcher.start()
+        self.addCleanup(patcher.stop)
+        log = mock.patch.object(shipping.log, "event")
+        self.events = log.start()
+        self.addCleanup(log.stop)
+
+    def quote(self, user_id=1, order_id=None):
+        order_id = self.order_id if order_id is None else order_id
+        return shipping.get_shipping_quote(self.conn, Request(user_id, {"id": order_id}))
+
+    def outcomes(self):
+        return [c.kwargs["outcome"] for c in self.events.call_args_list]
+
+    def test_owner_gets_carrier_price(self):
+        resp = self.quote()
+        self.assertEqual((resp.status, resp.body), (200, {"order_id": self.order_id, "price_cents": 1250}))
+        self.assertEqual(self.carrier.requests, [("/v1/quote", "application/json",
+                                                   {"order_id": self.order_id, "total_cents": 500})])
+        self.assertEqual(self.outcomes(), ["ok"])
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(self.carrier.requests, [])
+        self.assertEqual(self.outcomes(), ["forbidden"])
+
+    def test_signed_out_user_is_forbidden(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_missing_or_malformed_id_is_not_found(self):
+        for bad in (9999, "abc", None, "", "9" * 30, 2**63, -1, 1.5, True, "１"):
+            with self.subTest(id=bad), self.assertRaises(NotFound):
+                shipping.get_shipping_quote(self.conn, Request(1, {"id": bad}))
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_carrier_failures_answer_502(self):
+        cases = {
+            "http_500": (500, b"oops"),
+            "bad_json": (200, b"not json"),
+            "no_price": (200, b"{}"),
+            "not_object": (200, b"[1]"),
+            "string_price": (200, b'{"price_cents": "12"}'),
+            "float_price": (200, b'{"price_cents": 12.5}'),
+            "bool_price": (200, b'{"price_cents": true}'),
+            "negative_price": (200, b'{"price_cents": -1}'),
+            "padded_oversized": (200, b'{"price_cents": 1}' + b" " * 70000),
+            "oversized": (200, b'{"price_cents": 1, "pad": "' + b"x" * 70000 + b'"}'),
+        }
+        for name, (status, body) in cases.items():
+            with self.subTest(name):
+                self.carrier.status, self.carrier.body = status, body
+                resp = self.quote()
+                self.assertEqual((resp.status, resp.body), (502, {"error": "carrier_unavailable"}))
+        self.assertEqual(set(self.outcomes()), {"carrier_error"})
+
+    def test_redirect_is_not_followed(self):
+        other = FakeCarrier()
+        self.addCleanup(other.close)
+        self.carrier.redirect_to = other.url
+        self.assertEqual(self.quote().status, 502)
+        self.assertEqual(other.requests, [])
+
+    def test_unreachable_carrier_answers_502(self):
+        self.carrier.close()
+        self.assertEqual(self.quote().status, 502)
+
+    def test_hung_carrier_times_out_with_502(self):
+        self.carrier.hang.set()
+        with mock.patch.object(shipping, "CARRIER_TIMEOUT_SECONDS", 0.2):
+            started = time.monotonic()
+            status = self.quote().status
+        self.assertEqual(status, 502)
+        self.assertLess(time.monotonic() - started, 2)
+
+    def test_slow_dripping_carrier_hits_whole_call_deadline(self):
+        self.carrier.drip = True
+        with mock.patch.object(shipping, "CARRIER_TIMEOUT_SECONDS", 0.5):
+            started = time.monotonic()
+            status = self.quote().status
+        self.assertEqual(status, 502)
+        self.assertLess(time.monotonic() - started, 2)
```
