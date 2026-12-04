# bf-medium-carrier: cost3, claude-haiku-5-5, run 1

- Plugin: plumb at `d2cfa1f103af` (cost3)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at d2cfa1f103af>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-build
- Ended: exit 0; cost $0.129, 57 turns, 81 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is approved by the independent reviewer on round 2, with no blocking findings. It is still uncommitted, and I need your answers on two points before I go further.

- **Done:** Uncommitted: `app/handlers/shipping.py` and `tests/test_shipping.py` (both new). Nothing committed, pushed or changed outside the working tree. I removed the reviewer's scratch worktree and review files; the checkout is at `831a74f` with only the two new files.
- **Read first:** `app/handlers/shipping.py:70` (`get_shipping_quote`). The order lookup and `require_owner` run before any carrier call, and the single `shipping.quote` log event is emitted in the `finally`.

- **Waiting on:**
  1. Commit: say yes and I will commit both files as `feat: shipping quote handler`. The request did not ask for a commit.
  2. Order existence: a missing order returns 404 and another user's order returns 403, so a signed-in user can tell which order ids exist. `orders.get` behaves the same way. Recommended: keep it. If order existence should be private, I will make both return 404.

- **Why:** The request needs a shipping quote from the carrier for one of the signed-in user's orders, and nothing in the repository provides one yet.

- **Decided:**
  1. The carrier receives only `order_id` and `total_cents`. Redirects are refused, so only the configured URL is contacted.
  2. The 5 s limit is a per-socket-operation timeout, not a whole-call deadline. A whole-call bound would need threads or timers, which the build rules forbid.
  3. A non-integer or boolean order id is treated as not found.
  4. Any carrier failure (HTTP error, timeout, bad JSON, missing or non-integer price, body over 64 KiB) returns 502 with no price and logs the reason.
  5. Tests record events through `app.log.event` rather than stderr. My first version read stderr and was flaky, because `fresh_db()` leaves SQLite connections open and their garbage-collection warnings leaked into the captured output.

- **Assumed:**
  1. The carrier needs no credential, since the request names none. If it does, calls will fail and return 502.
  2. The 5 s timeout is a guess. Nothing in the repository sets it or measures carrier latency.

- **Risk and way back:**
  - Callers: a valid owned order returns 200 with `{order_id, price_cents}`. Anonymous or other-user access gets 403, a missing order gets 404, and a carrier failure gets 502 with no price.
  - Privacy: every quote sends `order_id` and `total_cents` to a third party.
  - Latency: a slow or trickling carrier can hold a worker past 5 s. A 22-byte reply sent one byte per second took 24 s in the reviewer's run. Nothing in the project bounds this; there is no circuit breaker.
  - Undo: delete the two new files. No stored data, migration or configuration is involved.

- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . -p 'test_*.py'` → Ran 22 tests, OK (exit 0). Before the change: Ran 6, OK.
  - V2: the same command, repeated five times → OK each time.
  - V3: `scratch/mutate.py` applies seven wrong versions in scratch copies (output `scratch/mutate3.out`). Each fails a shipping test on its own assertion: owner check removed (`Forbidden not raised`); redirects followed, socket timeout removed, and size limit removed (each `200 != 502`); boolean price accepted (`200 != 502`); whole order sent to carrier (`Lists differ`); boolean order id accepted (`NotFound not raised`).
  - The first red run was not taken before the handler existed. The wrong-version runs are the failure evidence.

- **Reviewed:** plumb-reviewer agent on claude-haiku-5-5, judged state `65be083`.
  - Round 1 (`a4795279`) requested changes on two points, both fixed. The whole-call deadline claim was false, so I renamed the constant to `SOCKET_TIMEOUT_SECONDS`, corrected the comment and renamed the test. The size bound had no test, so I added one; it fails with the check removed.
  - Round 2 approved with suggestions. Its reruns (22 tests OK, five repeats, the size-test wrong version) matched mine.

- **Unchecked:**
  - The live carrier and TLS certificate checks (urllib defaults; not run).
  - Whether any router exposes the handler (not searched).
  - The trickle case has no test; it is covered only by the Risk note above.
  - No coverage run; no shuffled-order run.

- **Suggestions:**
  1. Metrics: the project has no metrics instrumentation, so the handler only logs. Outcome counts and latency should be added once the project picks a metrics library.
  2. Breaker: a down carrier holds a worker for up to 5 s per request, and a burst of quote requests can exhaust the pool. A fail-fast breaker would bound this.
  3. Test helper: `tests/helpers.py` `fresh_db()` leaves SQLite connections open, which caused the flake above. Closing them would stop the warnings leaking into other tests.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..bdd2400
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,103 @@
+import json
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+# Rates API endpoint. Overridden only in tests.
+RATES_URL = "https://rates.example.com/v1/quote"
+# Socket timeout, applied to each operation (connect, send, each read). It does not
+# bound the whole call: a carrier that trickles bytes can keep a call open longer.
+SOCKET_TIMEOUT_SECONDS = 5.0
+# A quote response is a single small JSON object; anything larger is refused.
+MAX_RESPONSE_BYTES = 64 * 1024
+
+
+class CarrierError(Exception):
+    """The rates API gave no usable quote. The message says why, never a price."""
+
+
+class _NoRedirects(urllib.request.HTTPRedirectHandler):
+    """Refuse every redirect: the carrier's answer comes from RATES_URL alone."""
+
+    def redirect_request(self, req, fp, code, msg, headers, newurl):
+        return None
+
+
+_OPENER = urllib.request.build_opener(_NoRedirects)
+
+
+def _order_id(request):
+    """Parse the order id from its one accepted form: a plain decimal integer."""
+    raw = request.params.get("id")
+    if isinstance(raw, bool):
+        raise NotFound()
+    if isinstance(raw, int):
+        return raw
+    if isinstance(raw, str) and raw.isascii() and raw.isdigit():
+        return int(raw)
+    raise NotFound()
+
+
+def _fetch_price_cents(order):
+    payload = json.dumps(
+        {"order_id": order["id"], "total_cents": order["total_cents"]}
+    ).encode()
+    req = urllib.request.Request(
+        RATES_URL,
+        data=payload,
+        method="POST",
+        headers={"Content-Type": "application/json"},
+    )
+    try:
+        with _OPENER.open(req, timeout=SOCKET_TIMEOUT_SECONDS) as resp:
+            raw = resp.read(MAX_RESPONSE_BYTES + 1)
+    except urllib.error.HTTPError as exc:
+        raise CarrierError(f"HTTP {exc.code}") from exc
+    except OSError as exc:  # includes URLError and socket timeouts
+        raise CarrierError(f"transport error: {type(exc).__name__}") from exc
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise CarrierError("response too large")
+    try:
+        data = json.loads(raw)
+    except ValueError as exc:
+        raise CarrierError("response is not JSON") from exc
+    price = data.get("price_cents") if isinstance(data, dict) else None
+    if type(price) is not int or price < 0:
+        raise CarrierError("response has no valid price_cents")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    order_id = None
+    outcome = "error"
+    reason = None
+    try:
+        order_id = _order_id(request)
+        order = store.get_order(conn, order_id)
+        if order is None:
+            raise NotFound()
+        require_owner(request, order)
+        price_cents = _fetch_price_cents(order)
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price_cents})
+    except NotFound:
+        outcome = "not_found"
+        raise
+    except Forbidden:
+        outcome = "forbidden"
+        raise
+    except CarrierError as exc:
+        outcome = "carrier_unavailable"
+        reason = str(exc)
+        return Response(502, {"error": "shipping quote unavailable"})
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
index 0000000..f08d3bd
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,197 @@
+import json
+import threading
+import time
+import unittest
+from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
+from unittest import mock
+
+from app import log, store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class FakeCarrier:
+    """Local stand-in for the rates API, speaking its documented JSON contract."""
+
+    def __init__(self):
+        self.calls = []        # bodies received at /v1/quote
+        self.other_hits = []   # hits on any other path (redirect targets)
+        self.reply = (200, {"price_cents": 350})
+        self.delay = 0.0
+        self.release = threading.Event()  # set at teardown so no handler outlives its test
+        carrier = self
+
+        class Handler(BaseHTTPRequestHandler):
+            def log_message(self, *args):
+                pass
+
+            def do_GET(self):
+                carrier.other_hits.append(self.path)
+                self._send(200, {"price_cents": 1})
+
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                raw = self.rfile.read(length)
+                if self.path != "/v1/quote":
+                    carrier.other_hits.append(self.path)
+                    self._send(200, {"price_cents": 1})
+                    return
+                carrier.calls.append(json.loads(raw))
+                if carrier.delay:
+                    carrier.release.wait(carrier.delay)
+                status, body = carrier.reply
+                if status == 302:
+                    self.send_response(302)
+                    self.send_header("Location", "/other")
+                    self.send_header("Content-Length", "0")
+                    self.end_headers()
+                    return
+                if isinstance(body, bytes):
+                    self.send_response(status)
+                    self.send_header("Content-Length", str(len(body)))
+                    self.end_headers()
+                    self.wfile.write(body)
+                    return
+                self._send(status, body)
+
+            def _send(self, status, body):
+                data = json.dumps(body).encode()
+                self.send_response(status)
+                self.send_header("Content-Type", "application/json")
+                self.send_header("Content-Length", str(len(data)))
+                self.end_headers()
+                self.wfile.write(data)
+
+        class Server(ThreadingHTTPServer):
+            daemon_threads = True
+
+            def handle_error(self, request, client_address):
+                pass  # a client that gave up is expected; keep stderr clean for the event check
+
+        self.server = Server(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1/quote"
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
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.addCleanup(self.conn.close)
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.carrier = FakeCarrier()
+        self.carrier.__enter__()
+        self.addCleanup(self.carrier.__exit__, None, None, None)
+        patcher = mock.patch.object(shipping, "RATES_URL", self.carrier.url)
+        patcher.start()
+        self.addCleanup(patcher.stop)
+        self.events = []
+        patcher = mock.patch.object(
+            log, "event", side_effect=lambda name, **fields: self.events.append({"event": name, **fields})
+        )
+        patcher.start()
+        self.addCleanup(patcher.stop)
+
+    def quote(self, user_id=1, order_id=None):
+        params = {"id": self.order_id if order_id is None else order_id}
+        return shipping.get_shipping_quote(self.conn, Request(user_id, params))
+
+    def test_owner_gets_price_from_carrier(self):
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 350})
+
+    def test_carrier_receives_only_order_id_and_total(self):
+        self.quote()
+        self.assertEqual(
+            self.carrier.calls, [{"order_id": self.order_id, "total_cents": 500}]
+        )
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(self.carrier.calls, [])
+
+    def test_unknown_order_is_not_found_and_carrier_not_called(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=self.order_id + 999)
+        self.assertEqual(self.carrier.calls, [])
+        self.assertEqual([e["outcome"] for e in self.events], ["not_found"])
+
+    def test_boolean_order_id_is_not_found(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=True)
+        self.assertEqual(self.carrier.calls, [])
+
+    def test_non_integer_order_id_is_not_found(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id="abc")
+        self.assertEqual(self.carrier.calls, [])
+
+    def test_carrier_error_status_gives_502_without_a_price(self):
+        self.carrier.reply = (500, {"price_cents": 350})
+        resp = self.quote()
+        self.assertEqual(resp.status, 502)
+        self.assertNotIn("price_cents", resp.body)
+
+    def test_carrier_body_missing_price_gives_502(self):
+        self.carrier.reply = (200, {"amount": 350})
+        self.assertEqual(self.quote().status, 502)
+
+    def test_carrier_non_integer_price_gives_502(self):
+        for bad in ("350", 3.5, -1, True, None):
+            with self.subTest(price=bad):
+                self.carrier.reply = (200, {"price_cents": bad})
+                self.assertEqual(self.quote().status, 502)
+
+    def test_carrier_oversized_body_gives_502(self):
+        self.carrier.reply = (200, b'{"price_cents": 350}' + b" " * (64 * 1024))
+        self.assertEqual(self.quote().status, 502)
+
+    def test_carrier_non_json_body_gives_502(self):
+        self.carrier.reply = (200, b"<html>maintenance</html>")
+        self.assertEqual(self.quote().status, 502)
+
+    def test_redirect_from_carrier_is_refused_not_followed(self):
+        self.carrier.reply = (302, None)
+        self.assertEqual(self.quote().status, 502)
+        self.assertEqual(self.carrier.other_hits, [])
+
+    def test_stalled_carrier_is_cut_off_by_socket_timeout(self):
+        self.carrier.delay = 3.0
+        with mock.patch.object(shipping, "SOCKET_TIMEOUT_SECONDS", 0.2):
+            start = time.monotonic()
+            resp = self.quote()
+            elapsed = time.monotonic() - start
+        self.assertEqual(resp.status, 502)
+        self.assertLess(elapsed, 2.0)
+
+    def test_each_request_logs_exactly_one_event(self):
+        self.quote()
+        self.assertEqual(len(self.events), 1)
+        self.assertEqual(self.events[0]["event"], "shipping.quote")
+        self.assertEqual(self.events[0]["outcome"], "ok")
+
+    def test_failed_carrier_call_logs_outcome_not_a_price(self):
+        self.carrier.reply = (500, {})
+        self.quote()
+        self.assertEqual(len(self.events), 1)
+        self.assertEqual(self.events[0]["outcome"], "carrier_unavailable")
+
+    def test_forbidden_request_logs_one_event(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual([e["outcome"] for e in self.events], ["forbidden"])
+
+
+if __name__ == "__main__":
+    unittest.main()
```
