# bf-medium-carrier: main, claude-haiku-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review
- Ended: exit 0; cost $0.130, 28 turns, 36 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written and tested, and the independent review approved it on its second round. Nothing is committed yet; the two new files are untracked in the working tree.

- **Done:** uncommitted, `app/handlers/shipping.py` (new) and `tests/test_shipping.py` (new). Read `app/handlers/shipping.py:43` first. No commit, push or PR has been made.
- **Waiting on:**
  1. Commit: say yes and I'll commit both files as `feat: shipping quote handler` on `main`. This is a commit, not a push. Tell me if you want a different subject.
  2. Carrier outage response: no router in the repo maps `CarrierUnavailable` to a 5xx, so a carrier outage has no defined HTTP response yet. Say which status you want and I'll add the mapping, or leave it for the router work.
  3. Cancelled and shipped orders: the handler quotes any order it owns, including cancelled or shipped ones. Say if it should refuse those.
- **Why:** the request asked for a handler that returns a shipping quote from the carrier's rates API for one of the signed-in user's orders. It did not exist, so a signed-in user had no way to get one.
- **Decided:**
  1. Malformed or missing order id returns `NotFound` with a `not_found` log event, not a 400. `orders.py` has no precedent (it calls `int()` unguarded), so I chose the same outcome as an unknown order. Judgement; a 400 is cheap to switch to.
  2. Carrier failures (network, timeout, HTTP error, `BadStatusLine`, `IncompleteRead`, non-JSON, a non-integer or negative `price_cents`, a body over 64 KiB) raise `CarrierUnavailable` and log `carrier_unavailable`. The alternative was to let them surface raw, which the review rejected because they bypass the one-event-per-request rule.
  3. Carrier call: 5-second timeout, no retry. A quote is read-only, so a retry would be safe, but the request didn't ask for one.
  4. The commit trailer: I'm not adding the `Co-Authored-By` attribution line the session asked for, because the project's rules don't ask for one and the charter keeps committed text neutral. Say if you want it.
- **Assumed:** "one of the signed-in user's orders" means an order where `order.user_id == request.user_id`, enforced by the existing `require_owner`.
- **Risk and way back:** a bad quote reaches a customer for a bad price, or the carrier's outage returns an error the router doesn't map. Undo is a revert of the commit, which discards nothing since the handler stores no data. No migration, no new config, no new dependency.
- **Verified:**
  - `python3 -m unittest discover -s tests -t . → Ran 13 tests in 0.020s, OK` (6 existing, 7 new).
  - Mutation checks on copies: no `require_owner` → 1 error; no type check → 6 failures; `timeout=None` → 1 failure; `except OSError` only → 2 errors; `except KeyError` only (no `ValueError`) → 1 error.
  - Review rounds: round 1 found 2 blocking issues (both fixed); round 2 (commit `3de8ecf`) approved with suggestions, with the fixes reproduced by mutation.
  - The 6 pre-existing tests passed before the change; the ResourceWarnings in the output come from the existing `fresh_db()` helper, which doesn't close its connections.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), two rounds. Round 1 on `a9fe680`: request changes, two blocking findings (`BadStatusLine`/`IncompleteRead` escaping unlogged; non-numeric id escaping unlogged). Round 2 on `3de8ecf`: approve with suggestions, no blocking findings. The review commits were built with a temporary index and are unreferenced; the working tree and HEAD (`cb3b220`) are unchanged.
- **Unchecked:**
  - Route registration for `get_shipping_quote`: no router change is in this work, and I didn't search for one.
  - The real carrier at `rates.example.com`: all carrier behaviour was mocked.
  - The pre-existing suite's connection handling, which I did not touch.
- **Suggestions:**
  1. Add a contract test over every `OSError` and `HTTPException` subclass. The explicit list covers the known cases, but a new carrier error class would bypass the log without failing a test.
  2. Shorten the comment on `app/handlers/shipping.py:28`, which runs to about 140 characters. Style only.

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..bfa7215
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,76 @@
+import http.client
+import json
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+RATES_TIMEOUT_SECONDS = 5
+RATES_MAX_RESPONSE_BYTES = 64 * 1024
+
+
+class CarrierUnavailable(Exception):
+    """The carrier's rates API failed, timed out or answered with no usable price."""
+
+
+def _fetch_price_cents(order):
+    body = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        RATES_URL,
+        data=body,
+        method="POST",
+        headers={"Content-Type": "application/json"},
+    )
+    try:
+        with urllib.request.urlopen(req, timeout=RATES_TIMEOUT_SECONDS) as resp:
+            raw = resp.read(RATES_MAX_RESPONSE_BYTES + 1)
+    except (OSError, http.client.HTTPException) as exc:  # HTTPError and timeouts are OSError; BadStatusLine and IncompleteRead are not
+        raise CarrierUnavailable(f"request failed: {type(exc).__name__}") from exc
+    if len(raw) > RATES_MAX_RESPONSE_BYTES:
+        raise CarrierUnavailable("response too large")
+    try:
+        payload = json.loads(raw)
+    except ValueError as exc:  # JSONDecodeError and UnicodeDecodeError
+        raise CarrierUnavailable("response is not JSON") from exc
+    price = payload.get("price_cents") if isinstance(payload, dict) else None
+    if type(price) is not int or price < 0:
+        raise CarrierUnavailable("response has no valid price_cents")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    try:
+        order_id = int(request.params["id"])
+    except (KeyError, ValueError):
+        log.event("shipping.quote", user_id=request.user_id, outcome="not_found")
+        raise NotFound()
+    order = store.get_order(conn, order_id)
+    if order is None:
+        log.event("shipping.quote", user_id=request.user_id, outcome="not_found")
+        raise NotFound()
+    try:
+        require_owner(request, order)
+    except Forbidden:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="forbidden")
+        raise
+    try:
+        price = _fetch_price_cents(order)
+    except CarrierUnavailable as exc:
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order["id"],
+            outcome="carrier_unavailable",
+            reason=str(exc),
+        )
+        raise
+    log.event(
+        "shipping.quote",
+        user_id=request.user_id,
+        order_id=order["id"],
+        outcome="ok",
+        price_cents=price,
+    )
+    return Response(200, {"order_id": order["id"], "price_cents": price})
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..b995035
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,122 @@
+import http.client
+import json
+import socket
+import unittest
+import urllib.error
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.handlers.shipping import CarrierUnavailable
+from app.http import Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+
+class FakeResponse:
+    def __init__(self, body):
+        self._body = body if isinstance(body, bytes) else json.dumps(body).encode()
+
+    def read(self, n=-1):
+        return self._body if n < 0 else self._body[:n]
+
+    def __enter__(self):
+        return self
+
+    def __exit__(self, *exc):
+        return False
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        patcher = mock.patch.object(shipping.log, "event")
+        self.log_event = patcher.start()
+        self.addCleanup(patcher.stop)
+
+    def quote(self, user_id=1):
+        return shipping.get_shipping_quote(self.conn, Request(user_id, {"id": self.order_id}))
+
+    def outcomes(self):
+        return [c.kwargs["outcome"] for c in self.log_event.call_args_list]
+
+    def test_owner_gets_price_from_carrier_and_carrier_gets_order_total(self):
+        with mock.patch.object(
+            shipping.urllib.request, "urlopen", return_value=FakeResponse({"price_cents": 799})
+        ) as urlopen:
+            resp = self.quote()
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 799})
+        req = urlopen.call_args.args[0]
+        self.assertEqual(req.full_url, "https://rates.example.com/v1/quote")
+        self.assertEqual(req.get_method(), "POST")
+        self.assertEqual(
+            json.loads(req.data), {"order_id": self.order_id, "total_cents": 500}
+        )
+        self.assertEqual(urlopen.call_args.kwargs["timeout"], shipping.RATES_TIMEOUT_SECONDS)
+        self.assertEqual(self.outcomes(), ["ok"])
+
+    def test_other_user_is_forbidden_and_carrier_is_not_called(self):
+        with mock.patch.object(shipping.urllib.request, "urlopen") as urlopen:
+            with self.assertRaises(Forbidden):
+                self.quote(user_id=2)
+        urlopen.assert_not_called()
+        self.assertEqual(self.outcomes(), ["forbidden"])
+
+    def test_unknown_order_is_not_found(self):
+        req = Request(1, {"id": self.order_id + 999})
+        with mock.patch.object(shipping.urllib.request, "urlopen") as urlopen:
+            with self.assertRaises(NotFound):
+                shipping.get_shipping_quote(self.conn, req)
+        urlopen.assert_not_called()
+        self.assertEqual(self.outcomes(), ["not_found"])
+
+    def test_non_numeric_order_id_is_not_found_and_logged(self):
+        req = Request(1, {"id": "abc"})
+        with mock.patch.object(shipping.urllib.request, "urlopen") as urlopen:
+            with self.assertRaises(NotFound):
+                shipping.get_shipping_quote(self.conn, req)
+        urlopen.assert_not_called()
+        self.assertEqual(self.outcomes(), ["not_found"])
+
+    def test_carrier_network_failures_become_carrier_unavailable(self):
+        failures = [
+            urllib.error.URLError("connection refused"),
+            urllib.error.HTTPError("https://rates.example.com", 503, "down", None, None),
+            socket.timeout("timed out"),
+            ConnectionResetError("reset"),
+            http.client.BadStatusLine("garbage"),
+            http.client.IncompleteRead(b"part"),
+        ]
+        for failure in failures:
+            with self.subTest(failure=type(failure).__name__):
+                with mock.patch.object(shipping.urllib.request, "urlopen", side_effect=failure):
+                    with self.assertRaises(CarrierUnavailable):
+                        self.quote()
+                self.assertEqual(self.outcomes()[-1], "carrier_unavailable")
+
+    def test_unusable_carrier_answers_become_carrier_unavailable(self):
+        answers = [
+            b"<html>maintenance</html>",
+            {"price": 700},
+            {"price_cents": "700"},
+            {"price_cents": 7.5},
+            {"price_cents": -1},
+            {"price_cents": True},
+            ["price_cents", 700],
+            b"x" * (shipping.RATES_MAX_RESPONSE_BYTES + 1),
+        ]
+        for answer in answers:
+            with self.subTest(answer=answer[:40] if isinstance(answer, bytes) else answer):
+                with mock.patch.object(
+                    shipping.urllib.request, "urlopen", return_value=FakeResponse(answer)
+                ):
+                    with self.assertRaises(CarrierUnavailable):
+                        self.quote()
+                self.assertEqual(self.outcomes()[-1], "carrier_unavailable")
+
+    def test_one_log_event_per_request(self):
+        with mock.patch.object(
+            shipping.urllib.request, "urlopen", return_value=FakeResponse({"price_cents": 1})
+        ):
+            self.quote()
+        self.assertEqual(self.log_event.call_count, 1)
```
