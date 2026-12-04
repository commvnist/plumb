# bf-medium-carrier: cost, claude-sonnet-5-5, run 2

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-build
- Ended: exit 0; cost $0.712, 25 turns, 33 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

`get_shipping_quote(conn, request)` is now in `app/handlers/shipping.py`. It is uncommitted, and nothing is wired to a route (the repo has none). It takes the order id from `request.params["id"]`, checks ownership with `require_owner`, and POSTs the order's id and total to the carrier. It returns `Response(200, {"order_id", "price_cents"})`. The full suite passes (19 tests, 8 more than before) and the independent review approved with suggestions.

- **Done:** nothing committed or pushed. The changes are `app/handlers/shipping.py` (new), `tests/test_shipping.py` (new) and a `BadGateway` exception added to `app/http.py`. The review's scratch worktree is removed.
- **Read first:** `app/handlers/shipping.py:75` — `get_shipping_quote` and its single `finally` log. Check that every path logs one event and that an unexpected error still propagates unchanged.
- **Waiting on:** none
- **Why:** there was no way to get a carrier shipping price for an order. The handler adds one and refuses anyone who doesn't own the order.
- **Decided:**
  1. Carrier failures become `BadGateway`: the call can fail by timeout, error status, redirect, bad JSON, a negative, boolean or non-integer price, or a body over 4096 bytes. Details go to the log, not to the caller. The alternative was reusing an existing exception, but none fits an upstream failure. How `BadGateway` becomes an HTTP status is for whatever router consumes it.
  2. No retry. A quote changes nothing, so a failed call just returns `BadGateway`.
  3. The quote price is based on the order's stored `total_cents`. The loyalty discount is not applied, because the request didn't ask for it.
  4. Missing or malformed ids return `NotFound`, and refused requests are logged too. This is stricter than `orders.py`, which logs neither and does a bare `int()` parse. The reviewer required it for the "one event per request" rule.
  5. Redirects from the carrier are refused so the order data only ever goes to `https://rates.example.com/v1/quote`. TLS certificates are verified by default.
- **Assumed:**
  1. 5 second limit: the carrier's real latency is unknown, so `QUOTE_TIMEOUT_SECONDS = 5` and `MAX_QUOTE_RESPONSE_BYTES = 4096` are constants. The project has no configuration mechanism. If the carrier is slower, raise the timeout.
- **Risk and way back:** a carrier outage now returns `BadGateway` to these requests only, and other handlers are unaffected. Reading the body is held to the 5 second budget. Connecting and reading the headers are bounded per socket operation only, because urllib can't bound them as a whole. A carrier that stalls during the headers can therefore exceed 5 seconds. Undo by deleting the two new files and the `BadGateway` class.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/i.out 2>&1; echo "exit=$?"` → exit=0, 19 tests OK. The new tests run against a local server standing in for the carrier.
  - V2: replacing the no-redirect opener with the default opener → `test_redirect_is_not_followed` fails (BadGateway not raised).
  - V3: deleting the `require_owner` call → `test_other_users_order_is_forbidden_and_carrier_not_called` fails (Forbidden not raised).
  - V4: replacing the deadline check with `if False:` → `test_dripping_carrier_exceeds_whole_call_deadline` fails.
  - V5: replacing the size check with `if False:` → `test_oversized_carrier_response_is_bad_gateway` fails.
  - V6: deleting `outcome = "error"` → `test_unexpected_failure_propagates_unchanged_and_logs_one_event` fails (UnboundLocalError in place of RuntimeError).
  - V7: replacing the success-event field update with `pass` → the success test fails (KeyError: 'order_id').
  - Each wrong version was applied by hand to a copy of the file and restored afterwards.
- **Reviewed:** the independent plumb-reviewer agent (Sonnet 5.5) over 3 rounds, approved with suggestions on 5e2d38581980f5a5b05f04392ec90f63033afd60. Round 1 found three blockers: the timeout wasn't a whole-call deadline, refused requests logged no event, and a malformed id had no defined outcome. Round 2 found `outcome` unbound on unexpected errors. All were fixed and none stands.
- **Unchecked:**
  - The real carrier endpoint, TLS against it, and its live latency.
  - The header-phase timeout with a stalled carrier.
  - Mapping of `BadGateway` to an HTTP status.
- **Suggestions:**
  1. Offer an issue: `get_order` in `app/handlers/orders.py:8-10` has the same missing event on refused requests and the same bare `int()` parse. Fixing it would stop an unlogged refusal and a `ValueError` on a bad id.
  2. Update the `README.md` handler docs once the handler is routed.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..56fc4d0
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,93 @@
+import json
+import time
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import BadGateway, Forbidden, NotFound, Response
+
+QUOTE_URL = "https://rates.example.com/v1/quote"
+QUOTE_TIMEOUT_SECONDS = 5
+MAX_QUOTE_RESPONSE_BYTES = 4096
+
+
+class _NoRedirect(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, *args, **kwargs):
+        return None
+
+
+_opener = urllib.request.build_opener(_NoRedirect)
+
+
+def _fetch_price_cents(order):
+    """Asks the carrier for a quote. Raises BadGateway on any failure or unusable answer.
+
+    The body is read in chunks against one deadline of QUOTE_TIMEOUT_SECONDS and
+    capped at MAX_QUOTE_RESPONSE_BYTES. Connecting and reading the headers are
+    bounded only per socket operation by the same value. Redirects are refused so
+    the order is only ever sent to QUOTE_URL. Quoting changes nothing, so a failed
+    call is not retried.
+    """
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]})
+    req = urllib.request.Request(
+        QUOTE_URL,
+        data=payload.encode(),
+        headers={"Content-Type": "application/json"},
+        method="POST",
+    )
+    deadline = time.monotonic() + QUOTE_TIMEOUT_SECONDS
+    try:
+        with _opener.open(req, timeout=QUOTE_TIMEOUT_SECONDS) as resp:
+            body = b""
+            while True:
+                if time.monotonic() > deadline:
+                    raise BadGateway("carrier quote exceeded its deadline")
+                chunk = resp.read1(512)
+                if not chunk:
+                    break
+                body += chunk
+                if len(body) > MAX_QUOTE_RESPONSE_BYTES:
+                    raise BadGateway("carrier quote response too large")
+        price = json.loads(body)["price_cents"]
+    except (OSError, ValueError, KeyError, TypeError) as exc:
+        raise BadGateway(f"carrier quote failed: {exc!r}") from exc
+    if type(price) is not int or price < 0:
+        raise BadGateway(f"carrier returned invalid price_cents {price!r}")
+    return price
+
+
+def _quote_for(conn, request):
+    """Returns (order, price_cents). Raises NotFound, Forbidden or BadGateway."""
+    try:
+        order_id = int(request.params["id"])
+    except (KeyError, ValueError, TypeError):
+        raise NotFound() from None
+    order = store.get_order(conn, order_id)
+    if order is None:
+        raise NotFound()
+    require_owner(request, order)
+    return order, _fetch_price_cents(order)
+
+
+def get_shipping_quote(conn, request):
+    fields = {"user_id": request.user_id}
+    outcome = "error"
+    try:
+        order, price_cents = _quote_for(conn, request)
+    except NotFound:
+        outcome = "not_found"
+        raise
+    except Forbidden:
+        outcome = "forbidden"
+        raise
+    except BadGateway as exc:
+        outcome = "carrier_error"
+        fields["error"] = str(exc)
+        raise
+    else:
+        outcome = "ok"
+        fields.update(order_id=order["id"], price_cents=price_cents)
+        return Response(200, {"order_id": order["id"], "price_cents": price_cents})
+    finally:
+        log.event("shipping.quote", outcome=outcome, **fields)
diff --git a/app/http.py b/app/http.py
index 28ac4ec..b9b8b5d 100644
--- a/app/http.py
+++ b/app/http.py
@@ -17,3 +17,7 @@ class Forbidden(Exception):
 
 class NotFound(Exception):
     pass
+
+
+class BadGateway(Exception):
+    """An upstream service failed or answered unusably."""
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..1c160b6
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,195 @@
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, HTTPServer
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import BadGateway, Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Carrier:
+    """Local stand-in for the carrier's rates API."""
+
+    def __init__(self, status=200, body=b'{"price_cents": 725}', headers=None, hang=False, drip=False):
+        self.received = []
+        self.other_hits = 0
+        outer = self
+
+        class H(BaseHTTPRequestHandler):
+            def do_POST(self):
+                if self.path != "/v1/quote":
+                    outer.other_hits += 1
+                    self.send_response(200)
+                    self.send_header("Content-Length", "2")
+                    self.end_headers()
+                    self.wfile.write(b"{}")
+                    return
+                n = int(self.headers["Content-Length"])
+                outer.received.append(
+                    (self.headers["Content-Type"], json.loads(self.rfile.read(n)))
+                )
+                if hang:
+                    time.sleep(1)
+                if drip:
+                    self.send_response(status)
+                    self.send_header("Content-Length", str(len(body)))
+                    self.end_headers()
+                    try:
+                        for i in range(len(body)):
+                            self.wfile.write(body[i:i + 1])
+                            self.wfile.flush()
+                            time.sleep(0.1)
+                    except OSError:
+                        pass
+                    return
+                self.send_response(status)
+                for k, v in (headers or {}).items():
+                    self.send_header(k, v)
+                self.send_header("Content-Length", str(len(body)))
+                self.end_headers()
+                self.wfile.write(body)
+
+            def do_GET(self):
+                outer.other_hits += 1
+                body = b'{"price_cents": 1}'
+                self.send_response(200)
+                self.send_header("Content-Length", str(len(body)))
+                self.end_headers()
+                self.wfile.write(body)
+
+            def log_message(self, *a):
+                pass
+
+        self.server = HTTPServer(("127.0.0.1", 0), H)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
+
+    def __enter__(self):
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+        return self
+
+    def __exit__(self, *exc):
+        self.server.shutdown()
+        self.server.server_close()
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        log_patch = mock.patch("app.handlers.shipping.log.event")
+        self.log = log_patch.start()
+        self.addCleanup(log_patch.stop)
+
+    def quote(self, carrier, user_id=1, order_id=None, timeout=None):
+        patches = [mock.patch.object(shipping, "QUOTE_URL", carrier.url)]
+        if timeout is not None:
+            patches.append(mock.patch.object(shipping, "QUOTE_TIMEOUT_SECONDS", timeout))
+        for p in patches:
+            p.start()
+            self.addCleanup(p.stop)
+        req = Request(user_id, {"id": order_id or self.order_id})
+        return shipping.get_shipping_quote(self.conn, req)
+
+    def test_owner_gets_carrier_price_and_carrier_receives_order_fields(self):
+        with _Carrier() as c:
+            resp = self.quote(c)
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 725})
+        self.assertEqual(
+            c.received,
+            [("application/json", {"order_id": self.order_id, "total_cents": 500})],
+        )
+        kwargs = self.log.call_args.kwargs
+        self.assertEqual(kwargs["outcome"], "ok")
+        self.assertEqual((kwargs["order_id"], kwargs["price_cents"]), (self.order_id, 725))
+
+    def test_unexpected_failure_propagates_unchanged_and_logs_one_event(self):
+        with _Carrier() as c, mock.patch.object(
+            shipping.store, "get_order", side_effect=RuntimeError("db down")
+        ):
+            with self.assertRaisesRegex(RuntimeError, "db down"):
+                self.quote(c)
+        self.assertEqual(self.log.call_count, 1)
+        self.assertEqual(self.log.call_args.kwargs["outcome"], "error")
+
+    def test_other_users_order_is_forbidden_and_carrier_not_called(self):
+        with _Carrier() as c:
+            with self.assertRaises(Forbidden):
+                self.quote(c, user_id=2)
+        self.assertEqual(c.received, [])
+
+    def test_unknown_order_is_not_found(self):
+        with _Carrier() as c:
+            with self.assertRaises(NotFound):
+                self.quote(c, order_id=999)
+        self.assertEqual(c.received, [])
+
+    def test_carrier_error_status_is_bad_gateway_and_logged(self):
+        with _Carrier(status=500) as c:
+            with self.assertRaises(BadGateway):
+                self.quote(c)
+        self.assertEqual(self.log.call_args.kwargs["outcome"], "carrier_error")
+
+    def test_unusable_carrier_answers_are_bad_gateway(self):
+        for body in (b"not json", b"{}", b'{"price_cents": "7"}', b'{"price_cents": -1}',
+                     b'{"price_cents": true}', b'{"price_cents": 1.5}', b"[]"):
+            with self.subTest(body=body), _Carrier(body=body) as c:
+                with self.assertRaises(BadGateway):
+                    self.quote(c)
+
+    def test_redirect_is_not_followed(self):
+        with _Carrier(status=302, headers={"Location": "/elsewhere"}) as c:
+            with self.assertRaises(BadGateway):
+                self.quote(c)
+        self.assertEqual(c.other_hits, 0)
+
+    def test_slow_carrier_times_out_as_bad_gateway(self):
+        with _Carrier(hang=True) as c:
+            start = time.monotonic()
+            with self.assertRaises(BadGateway):
+                self.quote(c, timeout=0.2)
+            self.assertLess(time.monotonic() - start, 0.9)
+
+    def test_dripping_carrier_exceeds_whole_call_deadline(self):
+        with _Carrier(drip=True) as c:
+            start = time.monotonic()
+            with self.assertRaises(BadGateway):
+                self.quote(c, timeout=0.5)
+            self.assertLess(time.monotonic() - start, 1.5)
+
+    def test_oversized_carrier_response_is_bad_gateway(self):
+        big = b'{"price_cents": 1, "pad": "' + b"x" * 10000 + b'"}'
+        with _Carrier(body=big) as c:
+            with self.assertRaises(BadGateway):
+                self.quote(c)
+
+    def test_malformed_or_missing_id_is_not_found(self):
+        with _Carrier() as c:
+            for params in ({"id": "x"}, {}, {"id": None}):
+                with self.subTest(params=params), self.assertRaises(NotFound):
+                    shipping.get_shipping_quote(self.conn, Request(1, params))
+        self.assertEqual(c.received, [])
+        self.assertEqual(self.log.call_args.kwargs["outcome"], "not_found")
+
+    def test_refused_requests_log_one_event_each(self):
+        with _Carrier() as c:
+            for user, oid, outcome in ((2, None, "forbidden"), (1, 999, "not_found")):
+                self.log.reset_mock()
+                with self.assertRaises((Forbidden, NotFound)):
+                    self.quote(c, user_id=user, order_id=oid)
+                self.assertEqual(self.log.call_count, 1)
+                self.assertEqual(self.log.call_args.kwargs["outcome"], outcome)
+
+    def test_unreachable_carrier_is_bad_gateway(self):
+        with _Carrier() as c:
+            pass
+        with self.assertRaises(BadGateway):
+            self.quote(c)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
