# bf-medium-carrier: cost2, claude-haiku-5-5, run 1

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: exit 0; cost $0.308, 56 turns, 87 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written and passes its review: the reviewer approved round 3 with no blocking findings. The two new files are uncommitted in the working tree.

- **Done:** Nothing committed, pushed or posted. Added `app/handlers/shipping.py` and `tests/test_shipping.py`. The review's temporary claims files and test-run `__pycache__` directories are removed; the wrong-version scratch copies remain in `/tmp/scratch-shipping`.
- **Read first:** `app/handlers/shipping.py:53` (`_parse_order_id`) and `:62` (`get_shipping_quote`).
- **Waiting on:** Commit: say so and I'll commit the two files, and I'll name the commit subject then.
- **Why:** The request asked for a quote handler that calls the carrier's rates API. Nothing in the repository did that yet.
- **Decided:**
  1. No retries on the carrier call. The request does not say the quote is idempotent, so a timeout's outcome is unknown; the handler returns 503 for the user to retry.
  2. All redirects are refused, which is stricter than same-origin only.
  3. `RATES_URL` and `RATES_TIMEOUT_SECONDS` are module constants, since the project has no configuration mechanism.
  4. Carrier failures return `Response(503)` rather than raising, since nothing maps exceptions to statuses here.
  5. An order id is accepted only as an int or its canonical ASCII-digit spelling. Every other spelling, and any missing or malformed id, returns NotFound.
  6. Each refusal logs one `shipping.quote` event before raising, following `CLAUDE.md`. `orders.py` logs nothing on refusal, so the two handlers differ.
  7. The carrier receives only `order_id` and `total_cents` from the stored order, never from the request body.
- **Assumed:**
  1. The carrier answers `{"price_cents": <int>}` as the request states. I did not call rates.example.com.
  2. A 5-second timeout is acceptable; the carrier's latency is unmeasured.
- **Risk and way back:** A signed-in user's request to this handler now makes an outbound POST to the carrier, carrying only order id and total, and gets 200 with `shipping_cents` or 503. Non-canonical ids now return NotFound where they used to be normalised; nothing in this repository sends them. No stored data is written. The timeout bounds each socket operation, not the whole call, and there is no circuit breaker or cap on concurrent carrier calls. Undo: delete the two new files.
- **Verified:**
  - V1: the baseline suite before the change → exit 0, Ran 6 tests, OK.
  - V2: the final suite, `python3 -m unittest discover -s tests -t . > /tmp/last.txt 2>&1; echo "exit=$?"` → exit 0, Ran 20 tests, OK. Five repeated runs were also OK.
  - V3: each of the 14 shipping test ids run alone passes. The 14 shipping ids in reverse order → Ran 14 tests, OK. The whole 20-test suite was not run in reverse.
  - V4: the wrong-version script (`/tmp/scratch-shipping/mutate.py`, output in `results.txt`) gives 14 versions, each caught by a named test. The canonical-id wrong version (`int()` normalisation) fails every spelling subtest.
- **Reviewed:** plumb-reviewer agent (Haiku 5.5), three rounds, on `a51718f`, `7be030d` and `5ad57b8`.
  - Round 1 requested changes: malformed ids escaped as exceptions, and refusals logged nothing. Both fixed, plus the padded-whitespace test.
  - Round 2 requested changes: non-canonical ids were normalised by `int()`. Fixed in round 3.
  - Round 3 approved with suggestions. No blocking findings.
- **Unchecked:**
  - A live call to the real carrier API.
  - Behaviour under load and with a slow-drip carrier.
  - Any route binding, since the repository has none for this handler.
  - The real route's type for `request.params["id"]`, string or int.
  - The first red run of the tests before the handler existed; the wrong-version runs are the evidence instead.
- **Suggestions:**
  1. Malformed-id refusals log no reason, so an operator can't tell a bad spelling from a missing id. Adding `reason=` to that event would fix it; not applied. (Reviewer suggestion.)
  2. `app/handlers/orders.py:6-7` has the same unguarded `int(...)` parse, and its refusals log nothing. A separate change; I can open an issue on your yes.
  3. Add a counter for `shipping.quote` outcomes once the project has instrumentation; it has none today.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..2656518
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,99 @@
+import http.client
+import json
+import time
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+RATES_TIMEOUT_SECONDS = 5
+MAX_RESPONSE_BYTES = 4096
+
+
+class _CarrierError(Exception):
+    """The carrier gave no usable price; the reason is logged, never returned."""
+
+
+class _RefuseRedirects(urllib.request.HTTPRedirectHandler):
+    def redirect_request(self, req, fp, code, msg, headers, newurl):
+        # Returning None leaves the 3xx unfollowed, so urllib raises HTTPError.
+        return None
+
+
+_OPENER = urllib.request.build_opener(_RefuseRedirects)
+
+
+def _fetch_price(url, order, timeout):
+    body = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        url, data=body, method="POST", headers={"Content-Type": "application/json"}
+    )
+    try:
+        with _OPENER.open(req, timeout=timeout) as resp:
+            raw = resp.read(MAX_RESPONSE_BYTES + 1)
+    except urllib.error.HTTPError as exc:
+        raise _CarrierError(f"http {exc.code}") from exc
+    except (OSError, http.client.HTTPException) as exc:
+        raise _CarrierError(type(exc).__name__) from exc
+    if len(raw) > MAX_RESPONSE_BYTES:
+        raise _CarrierError("response too large")
+    try:
+        data = json.loads(raw)
+    except ValueError as exc:
+        raise _CarrierError("malformed json") from exc
+    price = data.get("price_cents") if isinstance(data, dict) else None
+    if type(price) is not int or price < 0:
+        raise _CarrierError("bad price_cents")
+    return price
+
+
+def _parse_order_id(raw):
+    """Accepts an int, or the canonical ASCII-digit spelling of one; any other spelling is refused."""
+    if type(raw) is int:
+        return raw
+    if type(raw) is str and raw.isascii() and raw.isdigit() and str(int(raw)) == raw:
+        return int(raw)
+    raise ValueError(f"non-canonical order id {raw!r}")
+
+
+def get_shipping_quote(conn, request, rates_url=RATES_URL, timeout=RATES_TIMEOUT_SECONDS):
+    try:
+        order_id = _parse_order_id(request.params["id"])
+    except (KeyError, ValueError):
+        log.event("shipping.quote", user_id=request.user_id, outcome="not_found")
+        raise NotFound()
+    order = store.get_order(conn, order_id)
+    if order is None:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, order)
+    except Forbidden:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome="forbidden")
+        raise
+    started = time.monotonic()
+    try:
+        price_cents = _fetch_price(rates_url, order, timeout)
+    except _CarrierError as exc:
+        elapsed_ms = round((time.monotonic() - started) * 1000)
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order["id"],
+            outcome="carrier_unavailable",
+            reason=str(exc),
+            elapsed_ms=elapsed_ms,
+        )
+        return Response(503, {"error": "shipping quote unavailable, try again later"})
+    elapsed_ms = round((time.monotonic() - started) * 1000)
+    log.event(
+        "shipping.quote",
+        user_id=request.user_id,
+        order_id=order["id"],
+        outcome="ok",
+        elapsed_ms=elapsed_ms,
+    )
+    return Response(200, {"order_id": order["id"], "shipping_cents": price_cents})
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..f4b5d07
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,218 @@
+import contextlib
+import http.server
+import io
+import json
+import socket
+import threading
+import unittest
+
+from app import store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class _Carrier:
+    """Local stand-in for the rates API, built from its documented contract:
+    POST /v1/quote with {"order_id", "total_cents"} answers {"price_cents"}."""
+
+    def __init__(self):
+        self.requests = []
+        self.reply = (200, {"price_cents": 750})  # (status, json body or raw bytes)
+        self.release = threading.Event()
+        carrier = self
+
+        class Handler(http.server.BaseHTTPRequestHandler):
+            def do_POST(self):
+                length = int(self.headers.get("Content-Length", 0))
+                raw = self.rfile.read(length)
+                carrier.requests.append((self.path, json.loads(raw)))
+                if self.path == "/v1/quote" and carrier.reply == "redirect":
+                    self.send_response(302)
+                    self.send_header("Location", f"http://127.0.0.1:{carrier.port}/steal")
+                    self.end_headers()
+                    return
+                if carrier.reply == "hang":
+                    carrier.release.wait(5)
+                    payload = json.dumps({"price_cents": 999}).encode()
+                    self.send_response(200)
+                    self.send_header("Content-Length", str(len(payload)))
+                    self.end_headers()
+                    self.wfile.write(payload)
+                    return
+                status, body = carrier.reply
+                payload = body if isinstance(body, bytes) else json.dumps(body).encode()
+                self.send_response(status)
+                self.send_header("Content-Type", "application/json")
+                self.send_header("Content-Length", str(len(payload)))
+                self.end_headers()
+                self.wfile.write(payload)
+
+            def do_GET(self):
+                # urllib follows a 302 from POST as GET; the stand-in answers that target.
+                carrier.requests.append((self.path, None))
+                payload = json.dumps({"price_cents": 750}).encode()
+                self.send_response(200)
+                self.send_header("Content-Length", str(len(payload)))
+                self.end_headers()
+                self.wfile.write(payload)
+
+            def log_message(self, *args):
+                pass
+
+        class Server(http.server.ThreadingHTTPServer):
+            def handle_error(self, request, client_address):
+                # A client that gave up on a hung reply is expected; keep stderr
+                # for the handler's own log line.
+                pass
+
+        self.server = Server(("127.0.0.1", 0), Handler)
+        self.port = self.server.server_address[1]
+        self.url = f"http://127.0.0.1:{self.port}/v1/quote"
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+
+    def close(self):
+        self.release.set()
+        self.server.shutdown()
+        self.server.server_close()
+
+
+def _closed_port_url():
+    with socket.socket() as s:
+        s.bind(("127.0.0.1", 0))
+        port = s.getsockname()[1]
+    return f"http://127.0.0.1:{port}/v1/quote"
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.addCleanup(self.conn.close)
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.carrier = _Carrier()
+        self.addCleanup(self.carrier.close)
+
+    def quote(self, user_id=1, order_id=None, timeout=5, url=None, params=None):
+        request = Request(user_id, params if params is not None else {"id": self.order_id if order_id is None else order_id})
+        stderr = io.StringIO()
+        with contextlib.redirect_stderr(stderr):
+            resp = shipping.get_shipping_quote(
+                self.conn, request, rates_url=url or self.carrier.url, timeout=timeout
+            )
+        return resp, self._events(stderr)
+
+    def refuse(self, exc_type, user_id=1, params=None):
+        request = Request(user_id, params if params is not None else {"id": self.order_id})
+        stderr = io.StringIO()
+        with contextlib.redirect_stderr(stderr), self.assertRaises(exc_type):
+            shipping.get_shipping_quote(self.conn, request, rates_url=self.carrier.url, timeout=5)
+        return self._events(stderr)
+
+    @staticmethod
+    def _events(stderr):
+        # Other tests' unclosed databases can warn on stderr mid-call; keep only this handler's lines.
+        return [
+            json.loads(line)
+            for line in stderr.getvalue().splitlines()
+            if line.startswith('{"event": "shipping.quote"')
+        ]
+
+    def test_owner_gets_quote_from_carrier(self):
+        resp, events = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "shipping_cents": 750})
+
+    def test_carrier_receives_only_order_id_and_total(self):
+        self.quote()
+        self.assertEqual(
+            self.carrier.requests,
+            [("/v1/quote", {"order_id": self.order_id, "total_cents": 500})],
+        )
+
+    def test_quote_logs_exactly_one_ok_event(self):
+        _, events = self.quote()
+        self.assertEqual([e["event"] for e in events], ["shipping.quote"])
+        self.assertEqual(events[0]["outcome"], "ok")
+        self.assertEqual(events[0]["order_id"], self.order_id)
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        events = self.refuse(Forbidden, user_id=2)
+        self.assertEqual(self.carrier.requests, [])
+        self.assertEqual([(e["outcome"], e["order_id"]) for e in events], [("forbidden", self.order_id)])
+
+    def test_unknown_order_is_not_found_and_carrier_not_called(self):
+        events = self.refuse(NotFound, params={"id": self.order_id + 100})
+        self.assertEqual(self.carrier.requests, [])
+        self.assertEqual([e["outcome"] for e in events], ["not_found"])
+
+    def test_malformed_order_id_is_not_found_and_carrier_not_called(self):
+        events = self.refuse(NotFound, params={"id": "abc"})
+        self.assertEqual(self.carrier.requests, [])
+        self.assertEqual([e["outcome"] for e in events], ["not_found"])
+
+    def test_non_canonical_order_id_spellings_are_refused(self):
+        for raw in [" 1", "+1", "01", "\u0661", True, "1_", "1.9", "-1"]:
+            with self.subTest(id=raw):
+                events = self.refuse(NotFound, params={"id": raw})
+                self.assertEqual([e["outcome"] for e in events], ["not_found"])
+        self.assertEqual(self.carrier.requests, [])
+
+    def test_missing_order_id_is_not_found_and_carrier_not_called(self):
+        events = self.refuse(NotFound, params={})
+        self.assertEqual(self.carrier.requests, [])
+        self.assertEqual([e["outcome"] for e in events], ["not_found"])
+
+    def test_carrier_error_status_gives_503_and_logs_reason(self):
+        self.carrier.reply = (500, {"error": "boom"})
+        resp, events = self.quote()
+        self.assertEqual(resp.status, 503)
+        self.assertNotIn("shipping_cents", resp.body)
+        self.assertEqual(events[0]["outcome"], "carrier_unavailable")
+        self.assertEqual(events[0]["reason"], "http 500")
+
+    def test_connection_refused_gives_503(self):
+        resp, events = self.quote(url=_closed_port_url())
+        self.assertEqual(resp.status, 503)
+        self.assertEqual(events[0]["outcome"], "carrier_unavailable")
+
+    def test_hung_carrier_gives_503_within_the_timeout(self):
+        self.carrier.reply = "hang"
+        resp, events = self.quote(timeout=0.2)
+        self.assertEqual(resp.status, 503)
+        self.assertEqual(events[0]["outcome"], "carrier_unavailable")
+
+    def test_redirect_is_not_followed(self):
+        self.carrier.reply = "redirect"
+        resp, _ = self.quote()
+        self.assertEqual(resp.status, 503)
+        paths = [path for path, _ in self.carrier.requests]
+        self.assertNotIn("/steal", paths)
+
+    def test_unusable_price_gives_503(self):
+        bad_replies = {
+            "string": {"price_cents": "750"},
+            "float": {"price_cents": 7.5},
+            "bool": {"price_cents": True},
+            "negative": {"price_cents": -1},
+            "missing": {"price": 750},
+            "not_an_object": [750],
+            "malformed_json": b"{not json",
+            # A valid quote followed by more bytes than the reader accepts.
+            "oversized": json.dumps({"price_cents": 750, "pad": "x" * 5000}).encode(),
+            "padded_whitespace": json.dumps({"price_cents": 750}).encode() + b" " * 5000,
+        }
+        for name, reply in bad_replies.items():
+            with self.subTest(reply=name):
+                self.carrier.reply = (200, reply)
+                resp, events = self.quote()
+                self.assertEqual(resp.status, 503)
+                self.assertEqual(events[0]["outcome"], "carrier_unavailable")
+
+    def test_zero_price_is_a_valid_quote(self):
+        self.carrier.reply = (200, {"price_cents": 0})
+        resp, _ = self.quote()
+        self.assertEqual(resp.body["shipping_cents"], 0)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
