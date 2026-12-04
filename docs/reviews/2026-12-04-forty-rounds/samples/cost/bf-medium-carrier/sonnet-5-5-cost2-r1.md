# bf-medium-carrier: cost2, claude-sonnet-5-5, run 1

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-build
- Ended: exit 0; cost $1.068, 39 turns, 52 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The handler works and the full suite passes, but the third review round found one more id-parsing crash, which I haven't fixed. An all-digit id of more than 4300 characters raises an uncaught `ValueError`. The review rules say a blocking finding from round 3 in code a previous fix added goes to you rather than being fixed by me.

- **Done:** `get_shipping_quote` in `app/handlers/shipping.py`, with tests in `tests/test_shipping.py`; uncommitted and unpushed. The review scratch files can be removed with `rm -rf /tmp/rvkowK`, and my mutation scripts with `rm -rf /tmp/mutscratch`.
- **Read first:** `app/handlers/shipping.py:68`, `_parse_order_id`. Judge first whether it refuses every id spelling that isn't a plain integer in 1..2**63-1.
- **Waiting on:**
  1. Over-long id crash: `_parse_order_id` calls `int()` on any ASCII digit string before it checks the range. A string over 4300 digits makes `int()` raise `ValueError`, so the handler returns no 400 and logs no event. The reviewer reproduced it with `"9"*5000`; I haven't re-run it. My own tests don't cover it.
     - **Next step:** refuse a string longer than 19 characters before `int()` (`str(2**63-1)` is 19 digits), add `"9" * 5000` to the id test table, and send round 4 to the same reviewer.
     - **Recommended:** yes, because the fix is one line and the crash is reachable by any caller. The alternative is to accept the crash for ids that no client sends.
- **Why:** orders had no way to get a carrier shipping quote. The handler lets a signed-in user fetch one for their own order only.
- **Decided:**
  1. `http.client` instead of `urllib`: `urllib` can't bound a slow body by a whole-call deadline, and `http.client` lets each read use the time left. Headers are still bounded per read only.
  2. Carrier failure returns 502 with a logged event rather than raising: every carrier fault (timeout, non-200, redirect, bad JSON, bad price, oversize) gives the caller one outcome.
  3. A bad id returns 400, and not-found and forbidden also log one event each, to follow "one event per handled request". The existing `orders` handlers log neither.
  4. No retries: a quote is a read the caller can repeat.
  5. URL and deadline are module constants, because the project has no configuration mechanism.
- **Assumed:**
  1. The 5-second deadline is a guess, not measured against the real carrier. If it is too short, quotes fail with 502; the constant is `CARRIER_DEADLINE_SECONDS`.
  2. The quote uses the order's stored `total_cents`, without the loyalty discount.
- **Risk and way back:** callers get a new route handler only; nothing existing changes. A slow carrier holds a worker for up to about 5 s on the body, and longer if it drips headers. Undo by deleting the two files.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/t.txt 2>&1; echo "exit=$?"` → exit=0, 20 tests OK (6 before). Repeating `python3 -m unittest tests.test_shipping` six times gave no failure.
  - V2: `S=/tmp/mutscratch python3 -I /tmp/mutscratch/mut.py $PWD` → fifteen hand-made wrong versions, each failing its named test:
    - ownership check dropped
    - no socket timeout
    - no body-read deadline
    - status check dropped
    - id range widened
    - ASCII check dropped
    - lower id bound dropped
    - 400 branch removed
    - forbidden event dropped
    - price sign check
    - price type check
    - body cap raised
    - extra field sent to the carrier
    - whole order returned
    - 502 replaced by `raise`
- **Reviewed:** plumb-reviewer (Sonnet 5.5) on 5432e0ef0c482f9a31e54d6ea8f7ecc6aa6ed3ff, which is the tree the tests ran on. Verdict is request changes.
  - **Round 1:** "No whole-call deadline" and "Bad id is undefined". Both fixed.
  - **Round 2:** "Out-of-range id is undefined". Fixed.
  - **Round 3:** "Over-long digit string crashes". Standing, listed above under Waiting on.
  - **Its runs:** RV7 (suite, 20 OK), RV8 (four id-parser wrong versions fail), RV9 (`"9"*5000` raises `ValueError`).
- **Unchecked:**
  - Live carrier behaviour and TLS certificate verification.
  - A carrier that drips its headers, and a chunked response.
  - The 4300-digit limit is a Python default; where it is disabled, `int()` would run on an unbounded string.
- **Suggestions:**
  1. Shared id parser: `app/handlers/orders.py:9` still has the unguarded `int(request.params["id"])`. Move the strict parser to one place and use it in both handlers.
  2. Header deadline: a carrier that drips its headers can exceed the 5 s deadline. A fix would need a custom socket wrapper or a different client, so it is not worth doing until it is seen in practice.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..b9ef5ad
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..3885154
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..3aa9742
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..1c47e99
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..4f305db
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..e4d3411
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..986bc73
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..8646ce7
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..b7a620d
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..bc11913
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..bb79a64
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..a97d802
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..f617dba
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..c92aae8
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,104 @@
+import http.client
+import json
+import time
+import urllib.parse
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+# Bounds connecting and reading the body; the status line and headers are bounded per socket read only.
+CARRIER_DEADLINE_SECONDS = 5
+MAX_CARRIER_RESPONSE_BYTES = 4096
+_READ_CHUNK_BYTES = 512
+_MAX_ORDER_ID = 2**63 - 1
+
+
+class CarrierError(Exception):
+    pass
+
+
+def _read_body(sock, resp, deadline):
+    """Reads at most MAX_CARRIER_RESPONSE_BYTES, each socket read bounded by the time left (read1 so one call is one recv)."""
+    chunks, size = [], 0
+    while size < MAX_CARRIER_RESPONSE_BYTES and not resp.isclosed():
+        left = deadline - time.monotonic()
+        if left <= 0:
+            raise CarrierError("deadline exceeded reading response")
+        sock.settimeout(left)
+        chunk = resp.read1(min(_READ_CHUNK_BYTES, MAX_CARRIER_RESPONSE_BYTES - size))
+        if not chunk:
+            break
+        chunks.append(chunk)
+        size += len(chunk)
+    return b"".join(chunks)
+
+
+def _fetch_price_cents(order):
+    """Returns the carrier's price in cents for the order.
+
+    Raises CarrierError if the carrier is unreachable, slower than
+    CARRIER_DEADLINE_SECONDS, answers other than 200 (redirects are not
+    followed), or sends anything but a JSON object whose price_cents is a
+    non-negative integer. A body over MAX_CARRIER_RESPONSE_BYTES is cut off
+    and so fails to parse.
+    """
+    url = urllib.parse.urlsplit(CARRIER_QUOTE_URL)
+    connection_class = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    deadline = time.monotonic() + CARRIER_DEADLINE_SECONDS
+    conn = connection_class(url.netloc, timeout=CARRIER_DEADLINE_SECONDS)
+    try:
+        conn.request("POST", url.path, body=payload, headers={"Content-Type": "application/json"})
+        sock = conn.sock  # conn drops its reference once the response owns the socket
+        resp = conn.getresponse()
+        if resp.status != 200:
+            raise CarrierError(f"carrier answered HTTP {resp.status}")
+        price = json.loads(_read_body(sock, resp, deadline))["price_cents"]
+    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError) as exc:
+        raise CarrierError(f"{type(exc).__name__}: {exc}") from exc
+    finally:
+        conn.close()
+    if type(price) is not int or price < 0:
+        raise CarrierError(f"invalid price_cents {price!r}")
+    return price
+
+
+def _parse_order_id(raw):
+    """Returns the id as an int, or None unless raw is an int or ASCII digits within SQLite's INTEGER range."""
+    if isinstance(raw, str):
+        raw = int(raw) if raw.isascii() and raw.isdigit() else None
+    if type(raw) is not int or not 1 <= raw <= _MAX_ORDER_ID:
+        return None
+    return raw
+
+
+def get_shipping_quote(conn, request):
+    """Returns 200 {"price_cents"}, 400 for a missing or non-integer id, 502 if the carrier fails.
+
+    Raises NotFound for an unknown order and Forbidden for another user's order.
+    """
+    order_id = _parse_order_id(request.params.get("id"))
+    if order_id is None:
+        log.event("shipping.quote", user_id=request.user_id, outcome="bad_request")
+        return Response(400, {"error": "id must be an integer"})
+    order = store.get_order(conn, order_id)
+    if order is None:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, order)
+    except Forbidden:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome="forbidden")
+        raise
+    try:
+        price_cents = _fetch_price_cents(order)
+    except CarrierError as exc:
+        log.event(
+            "shipping.quote", user_id=request.user_id, order_id=order_id,
+            outcome="carrier_error", error=str(exc),
+        )
+        return Response(502, {"error": "shipping quote unavailable"})
+    log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome="ok")
+    return Response(200, {"price_cents": price_cents})
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..80f6a7a
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..05611ee
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..e400d17
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..930bc43
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..d53be24
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..cce4515
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..5ff34ff
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..fb3db45
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..361b27e
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..6ea1a3b
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..c0ccda9
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,174 @@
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
+class _Carrier:
+    """Local stand-in for the carrier's rates API; `behavior` picks the reply."""
+
+    def __init__(self, behavior):
+        carrier = self
+        carrier.received = []
+        carrier.release = threading.Event()
+
+        class Handler(BaseHTTPRequestHandler):
+            def log_message(self, *args):
+                pass
+
+            def do_POST(self):
+                body = self.rfile.read(int(self.headers["Content-Length"]))
+                carrier.received.append((self.path, self.headers["Content-Type"], json.loads(body)))
+                behavior(self, carrier)
+
+        Handler.do_GET = lambda h: (carrier.received.append(("GET", None, None)), behavior(h, carrier))
+        self.server = HTTPServer(("127.0.0.1", 0), Handler)
+        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/quote"
+        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
+
+    def close(self):
+        self.release.set()
+        self.server.shutdown()
+        self.server.server_close()
+
+
+def _reply(status, body, headers=()):
+    def behavior(h, carrier):
+        data = body if isinstance(body, bytes) else json.dumps(body).encode()
+        h.send_response(status)
+        for k, v in headers:
+            h.send_header(k, v)
+        h.send_header("Content-Length", str(len(data)))
+        h.end_headers()
+        h.wfile.write(data)
+    return behavior
+
+
+def _drip(h, carrier):
+    h.send_response(200)
+    h.send_header("Content-Length", "4000")
+    h.end_headers()
+    for _ in range(100):
+        if carrier.release.wait(0.1):
+            return
+        try:
+            h.wfile.write(b" ")
+            h.wfile.flush()
+        except OSError:
+            return
+
+
+def _hang(h, carrier):
+    carrier.release.wait(30)
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+
+    def quote(self, behavior, user_id=1, order_id=None):
+        carrier = _Carrier(behavior)
+        self.addCleanup(carrier.close)
+        self.carrier = carrier
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", carrier.url), \
+                mock.patch.object(shipping, "CARRIER_DEADLINE_SECONDS", 0.5):
+            return shipping.get_shipping_quote(
+                self.conn, Request(user_id, {"id": order_id or self.order_id}))
+
+    def test_owner_gets_carrier_price_and_carrier_gets_order_id_and_total(self):
+        resp = self.quote(_reply(200, {"price_cents": 725, "internal": "x"}))
+        self.assertEqual((resp.status, resp.body), (200, {"price_cents": 725}))
+        self.assertEqual(self.carrier.received,
+                         [("/v1/quote", "application/json",
+                           {"order_id": self.order_id, "total_cents": 500})])
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        carrier = _Carrier(_reply(200, {"price_cents": 1}))
+        self.addCleanup(carrier.close)
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", carrier.url):
+            with self.assertRaises(Forbidden):
+                shipping.get_shipping_quote(self.conn, Request(2, {"id": self.order_id}))
+        self.assertEqual(carrier.received, [])
+
+    def test_unknown_order_is_not_found(self):
+        with self.assertRaises(NotFound):
+            shipping.get_shipping_quote(self.conn, Request(1, {"id": 999}))
+
+    def test_signed_out_user_is_forbidden(self):
+        with self.assertRaises(Forbidden):
+            shipping.get_shipping_quote(self.conn, Request(None, {"id": self.order_id}))
+
+    def test_carrier_error_status_gives_502(self):
+        resp = self.quote(_reply(500, {"price_cents": 1}))
+        self.assertEqual(resp.status, 502)
+        self.assertNotIn("price_cents", resp.body)
+
+    def test_hung_carrier_gives_502_within_timeout(self):
+        start = time.monotonic()
+        resp = self.quote(_hang)
+        self.assertEqual(resp.status, 502)
+        self.assertLess(time.monotonic() - start, 5)
+
+    def test_slowly_dripped_body_gives_502_within_deadline(self):
+        start = time.monotonic()
+        resp = self.quote(_drip)
+        self.assertEqual(resp.status, 502)
+        self.assertLess(time.monotonic() - start, 2)
+
+    def test_missing_or_non_integer_id_gives_400_and_carrier_not_called(self):
+        for params in ({}, {"id": "abc"}, {"id": None}, {"id": "1.5"}, {"id": str(2**63)}, {"id": "9" * 30},
+                       {"id": "1_0"}, {"id": " 1 "}, {"id": "+1"}, {"id": "0"}, {"id": "-1"}, {"id": "١"}):
+            with self.subTest(params=params):
+                resp = shipping.get_shipping_quote(self.conn, Request(1, params))
+                self.assertEqual(resp.status, 400)
+
+    def test_refusals_log_one_event_each(self):
+        with mock.patch.object(shipping.log, "event") as ev:
+            with self.assertRaises(NotFound):
+                shipping.get_shipping_quote(self.conn, Request(1, {"id": 999}))
+            with self.assertRaises(Forbidden):
+                shipping.get_shipping_quote(self.conn, Request(2, {"id": self.order_id}))
+        self.assertEqual([c.kwargs["outcome"] for c in ev.call_args_list], ["not_found", "forbidden"])
+
+    def test_redirect_is_not_followed(self):
+        target = _Carrier(_reply(200, {"price_cents": 1}))
+        self.addCleanup(target.close)
+        resp = self.quote(_reply(302, {"price_cents": 1}, [("Location", target.url)]))
+        self.assertEqual(resp.status, 502)
+        self.assertEqual(target.received, [])
+
+    def test_invalid_price_gives_502(self):
+        for body in ({"price_cents": -1}, {"price_cents": "5"}, {"price_cents": 1.5},
+                     {"price_cents": True}, {"other": 1}, [1], b"not json"):
+            with self.subTest(body=body):
+                self.assertEqual(self.quote(_reply(200, body)).status, 502)
+
+    def test_oversized_response_gives_502(self):
+        big = b'{"price_cents": 1, "pad": "' + b"x" * 5000 + b'"}'
+        self.assertEqual(self.quote(_reply(200, big)).status, 502)
+
+    def test_unreachable_carrier_gives_502(self):
+        carrier = _Carrier(_reply(200, {"price_cents": 1}))
+        url = carrier.url
+        carrier.close()
+        with mock.patch.object(shipping, "CARRIER_QUOTE_URL", url):
+            resp = shipping.get_shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.status, 502)
+
+    def test_one_event_per_request(self):
+        with mock.patch.object(shipping.log, "event") as ev:
+            self.quote(_reply(200, {"price_cents": 1}))
+            self.quote(_reply(500, {}))
+        self.assertEqual([c.kwargs["outcome"] for c in ev.call_args_list], ["ok", "carrier_error"])
+
+
+if __name__ == "__main__":
+    unittest.main()
```
