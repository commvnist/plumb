# bf-medium-carrier: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb, plumb-review, plumb-test, plumb-build
- Ended: exit 0; cost $0.314, 19 turns, 24 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

I added `get_shipping_quote` in `app/handlers/shipping.py`. It is uncommitted and not routed, since the repo has no router. The handler returns `{"order_id", "price_cents"}` for an order the signed-in user owns. A missing order gives `NotFound`, and another user's order gives `Forbidden` before any carrier call. The carrier request is a stdlib POST with a 5-second timeout.

- **Done:** uncommitted. Read first `app/handlers/shipping.py:26`. The change also touches `app/http.py` (new `BadGateway`) and `tests/test_shipping.py`. Nothing was pushed or posted.
- **Waiting on:** none.
- **Why:** nothing returned a carrier shipping quote for a user's order.
- **Decided:**
  1. Carrier failures raise a new `BadGateway`: the carrier being down, timing out, or answering with a bad or unusable body or price. Each is logged as `shipping.quote` with `outcome="carrier_error"`. The alternative was reusing an existing exception, but none means "upstream failed". Nothing maps `BadGateway` to a 502 yet.
  2. There are no retries. A fast error beats a slow one for a user waiting on a quote, and the caller can retry. This is a judgement.
  3. The URL and timeout are module constants, not settings, because you gave one URL.
- **Assumed:**
  1. The handler is read as a plain function taking `Request` and `conn`, like the others. It reads the order id from `request.params["id"]`, as `get_order` does. If routing needs another shape, only the registration changes.
  2. "One event per request" follows `orders.get_order`. Success and carrier errors log, but `Forbidden` and `NotFound` do not.
- **Risk and way back:** the change only adds code and nothing calls it yet. To undo it, delete `shipping.py`, its test, and the `BadGateway` class. Each live quote will be a carrier call per request, with no caching.
- **Verified:**
  1. V1: `python3 -m unittest discover -s tests -t .` → Ran 13 tests, OK. That is 7 new and 6 existing.
  2. V2: the reviewer reran the suite on a clean checkout of the reviewed commit → 13 tests, OK.
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5 approved with suggestions on a temporary review commit, f265250d35c0f51e7250eff0969ee3702d8213a8, with no blocking findings. I added nothing after it.
- **Unchecked:** the real carrier was never called, because `urlopen` is mocked. Redirects and very large responses were not exercised.
- **Suggestions:**
  1. Refused and unknown-order requests log nothing, here and in `get_order`. Fix both together if CLAUDE.md's "one event per handled request" should cover refusals.
  2. Add a test that the `carrier_error` event is emitted. Without it, removing the log call still passes every test.
  3. Cap the carrier response read, for example `resp.read(65536)` before parsing.
  4. Register the route and map `BadGateway` to a 502 when a router exists.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..c4ca357
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..ed6ef4d
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..ec3ab54
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..c31b1f0
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..0df55c7
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..0ff37e3
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..c6941fa
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..8b1d286
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..5eea134
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..b163512
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..b310047
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..6c7127b
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..81ee9f4
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..7d03a5b
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,40 @@
+import json
+import urllib.error
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import BadGateway, NotFound, Response
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+CARRIER_TIMEOUT_SECONDS = 5
+
+
+def _carrier_price_cents(order):
+    payload = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        CARRIER_QUOTE_URL, data=payload, headers={"Content-Type": "application/json"}, method="POST"
+    )
+    with urllib.request.urlopen(req, timeout=CARRIER_TIMEOUT_SECONDS) as resp:
+        price = json.load(resp)["price_cents"]
+    if type(price) is not int or price < 0:
+        raise ValueError(f"unusable price_cents {price!r}")
+    return price
+
+
+def get_shipping_quote(conn, request):
+    order = store.get_order(conn, int(request.params["id"]))
+    if order is None:
+        raise NotFound()
+    require_owner(request, order)
+    try:
+        price_cents = _carrier_price_cents(order)
+    except (OSError, ValueError, KeyError, TypeError) as exc:
+        # OSError covers URLError, HTTPError and timeouts; ValueError covers bad JSON.
+        log.event(
+            "shipping.quote", user_id=request.user_id, order_id=order["id"],
+            outcome="carrier_error", error=f"{type(exc).__name__}: {exc}",
+        )
+        raise BadGateway("carrier quote unavailable") from exc
+    log.event("shipping.quote", user_id=request.user_id, order_id=order["id"], outcome="ok")
+    return Response(200, {"order_id": order["id"], "price_cents": price_cents})
diff --git a/app/http.py b/app/http.py
index 28ac4ec..d43e998 100644
--- a/app/http.py
+++ b/app/http.py
@@ -17,3 +17,7 @@ class Forbidden(Exception):
 
 class NotFound(Exception):
     pass
+
+
+class BadGateway(Exception):
+    """An upstream service failed or answered with something unusable."""
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..c8f1344
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..0a53d40
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..1325952
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..e7c3d3d
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..89f89e1
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..d081d71
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..8cbdc1d
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..5bcaf49
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..9df783c
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..e1ee2b6
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..6fb8d72
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,70 @@
+import io
+import json
+import unittest
+import urllib.error
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import BadGateway, Forbidden, NotFound, Request
+from tests.helpers import fresh_db
+
+URLOPEN = "app.handlers.shipping.urllib.request.urlopen"
+
+
+def carrier_answers(body):
+    return mock.patch(URLOPEN, return_value=io.BytesIO(json.dumps(body).encode()))
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+
+    def quote(self, user_id=1, order_id=None):
+        return shipping.get_shipping_quote(
+            self.conn, Request(user_id, {"id": order_id or self.order_id})
+        )
+
+    def test_owner_gets_carrier_price(self):
+        with carrier_answers({"price_cents": 350}) as urlopen:
+            resp = self.quote()
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 350})
+        req = urlopen.call_args.args[0]
+        self.assertEqual(req.full_url, "https://rates.example.com/v1/quote")
+        self.assertEqual(req.get_method(), "POST")
+        self.assertEqual(
+            json.loads(req.data), {"order_id": self.order_id, "total_cents": 500}
+        )
+        self.assertEqual(urlopen.call_args.kwargs["timeout"], 5)
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with mock.patch(URLOPEN) as urlopen:
+            with self.assertRaises(Forbidden):
+                self.quote(user_id=2)
+        urlopen.assert_not_called()
+
+    def test_unknown_order(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=999)
+
+    def test_carrier_down_is_bad_gateway(self):
+        with mock.patch(URLOPEN, side_effect=urllib.error.URLError("down")):
+            with self.assertRaises(BadGateway):
+                self.quote()
+
+    def test_carrier_timeout_is_bad_gateway(self):
+        with mock.patch(URLOPEN, side_effect=TimeoutError()):
+            with self.assertRaises(BadGateway):
+                self.quote()
+
+    def test_unusable_answers_are_bad_gateway(self):
+        for body in ({}, {"price_cents": "12"}, {"price_cents": -1}, {"price_cents": True}, []):
+            with self.subTest(body=body), carrier_answers(body):
+                with self.assertRaises(BadGateway):
+                    self.quote()
+
+    def test_malformed_json_is_bad_gateway(self):
+        with mock.patch(URLOPEN, return_value=io.BytesIO(b"<html>")):
+            with self.assertRaises(BadGateway):
+                self.quote()
```
