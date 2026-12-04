# bf-medium-carrier: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Ended: exit 0; cost $0.359, 26 turns, 31 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

I added `get_shipping_quote` in `app/handlers/shipping.py`. It's uncommitted, and the final fixes haven't been re-reviewed. It loads the order and calls `require_owner` before contacting the carrier. It then POSTs `{"order_id", "total_cents"}` to the rates API with `urllib` and returns `{"order_id", "price_cents"}`.

If the carrier is down, slow, cut off or returns a bad body, the handler logs a `shipping.quote` event with `outcome="carrier_error"` and raises a new `UpstreamError` (added to `app/http.py`). A bad body means a missing, non-integer or negative `price_cents`. How `UpstreamError` is turned into an HTTP status is left to whatever dispatches handlers, and I found no router in `app`.

- **Done:** uncommitted. Read `app/handlers/shipping.py:29` first. Nothing was pushed or posted.
- **Decided:**
  1. Timeout, no retry: each carrier socket operation times out after 5 seconds, and a failed call is not retried. A retry would be safe because quoting changes nothing, but it would stretch the user's wait, so I left it out until it is needed.
  2. Response cap: the handler reads at most 64 KiB of the carrier's reply.
  3. `UpstreamError` in `app/http.py`: I added it rather than reusing an existing exception, because `Forbidden` and `NotFound` don't fit a carrier failure.
- **Assumed:**
  1. Constants for settings: the carrier URL and timeout are constants in the module. The project has no configuration mechanism (a search for `environ`, `getenv` and `config` in `app` found nothing). If one exists elsewhere, the URL should move there.
  2. No event on refusals: `NotFound` and `Forbidden` paths log nothing, which matches `app/handlers/orders.py`. CLAUDE.md's "one event per handled request" could be read as requiring a log line there too.
- **Verified:**
  - V1: `python -m unittest discover` → Ran 12 tests, OK. This is after the review fixes; the baseline before my edits was 6 tests, OK.
  - V2: `tests/test_shipping.py` covers the owner's price and the exact request sent (URL, POST, JSON body, timeout). It also covers a non-owner being refused with no carrier call, an unknown order, a timeout, a truncated or malformed reply, and unusable bodies.
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5 judged commit 7830ea6 and asked for changes. One reply failure was not handled: a cut-off or malformed reply (`IncompleteRead`, `BadStatusLine`) raised a raw exception with no log event. I fixed that and added a test for it. I also applied its suggestion of a 64 KiB response cap. Neither edit has been re-reviewed.
- **Unchecked:**
  - The carrier was never called; the tests patch `urlopen`, so the 5-second timeout is only shown to be passed in, not shown to work.
  - No router test, because I found no router.
  - A stray `git stash` command I ran changed nothing (`git stash list` is empty).
- **Suggestions:**
  1. Commit: say so and I'll write the commit message and commit the two new files and the `app/http.py` change.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..3bd815f
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..1d699bb
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..315afea
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..c1a5e43
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..40aacb6
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..3ac28a8
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..142181a
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..bbe9779
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..a2b5f82
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..6c088f9
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..f174a29
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..4a1b02e
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/shipping.cpython-313.pyc b/app/handlers/__pycache__/shipping.cpython-313.pyc
new file mode 100644
index 0000000..a25e18d
Binary files /dev/null and b/app/handlers/__pycache__/shipping.cpython-313.pyc differ
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..44cfe4d
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,54 @@
+import http.client
+import json
+import urllib.request
+
+from app import log, store
+from app.auth import require_owner
+from app.http import NotFound, Response, UpstreamError
+
+CARRIER_QUOTE_URL = "https://rates.example.com/v1/quote"
+CARRIER_TIMEOUT_SECONDS = 5
+CARRIER_MAX_RESPONSE_BYTES = 65536
+
+
+def _carrier_price_cents(order):
+    body = json.dumps({"order_id": order["id"], "total_cents": order["total_cents"]}).encode()
+    req = urllib.request.Request(
+        CARRIER_QUOTE_URL,
+        data=body,
+        headers={"Content-Type": "application/json"},
+        method="POST",
+    )
+    with urllib.request.urlopen(req, timeout=CARRIER_TIMEOUT_SECONDS) as resp:
+        price = json.loads(resp.read(CARRIER_MAX_RESPONSE_BYTES))["price_cents"]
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
+    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError) as exc:
+        # OSError covers URLError, HTTPError and timeouts; HTTPException a cut-off or
+        # malformed reply; the rest a bad body.
+        log.event(
+            "shipping.quote",
+            user_id=request.user_id,
+            order_id=order["id"],
+            outcome="carrier_error",
+            error=repr(exc),
+        )
+        raise UpstreamError("shipping quote unavailable") from exc
+    log.event(
+        "shipping.quote",
+        user_id=request.user_id,
+        order_id=order["id"],
+        price_cents=price_cents,
+        outcome="ok",
+    )
+    return Response(200, {"order_id": order["id"], "price_cents": price_cents})
diff --git a/app/http.py b/app/http.py
index 28ac4ec..ab2ad37 100644
--- a/app/http.py
+++ b/app/http.py
@@ -17,3 +17,7 @@ class Forbidden(Exception):
 
 class NotFound(Exception):
     pass
+
+
+class UpstreamError(Exception):
+    """A service this app depends on failed or answered unusably."""
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1c725f4
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..1324b6e
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..2a3cde1
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..90e6b85
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..a69d0e2
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..cf94164
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313.pyc b/tests/__pycache__/test_discounts.cpython-313.pyc
new file mode 100644
index 0000000..17cd5e1
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..cc6b95d
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313.pyc b/tests/__pycache__/test_invoices.cpython-313.pyc
new file mode 100644
index 0000000..c393b54
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..98c66ed
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313.pyc b/tests/__pycache__/test_orders.cpython-313.pyc
new file mode 100644
index 0000000..d55e684
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping.cpython-313.pyc b/tests/__pycache__/test_shipping.cpython-313.pyc
new file mode 100644
index 0000000..4293f06
Binary files /dev/null and b/tests/__pycache__/test_shipping.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..f1cc976
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313.pyc b/tests/__pycache__/test_shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..2a317b6
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313.pyc differ
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..58c5b79
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,70 @@
+import http.client
+import io
+import json
+import unittest
+from unittest import mock
+
+from app import store
+from app.handlers import shipping
+from app.http import Forbidden, NotFound, Request, UpstreamError
+from tests.helpers import fresh_db
+
+
+def carrier_reply(payload):
+    return io.BytesIO(json.dumps(payload).encode())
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
+        with mock.patch("urllib.request.urlopen", return_value=carrier_reply({"price_cents": 725})) as m:
+            resp = self.quote()
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 725})
+        req = m.call_args.args[0]
+        self.assertEqual(req.full_url, "https://rates.example.com/v1/quote")
+        self.assertEqual(req.get_method(), "POST")
+        self.assertEqual(
+            json.loads(req.data), {"order_id": self.order_id, "total_cents": 500}
+        )
+        self.assertEqual(m.call_args.kwargs["timeout"], shipping.CARRIER_TIMEOUT_SECONDS)
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with mock.patch("urllib.request.urlopen") as m:
+            with self.assertRaises(Forbidden):
+                self.quote(user_id=2)
+        m.assert_not_called()
+
+    def test_unknown_order_is_not_found(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=9999)
+
+    def test_carrier_down_is_upstream_error(self):
+        with mock.patch("urllib.request.urlopen", side_effect=TimeoutError("slow")):
+            with self.assertRaises(UpstreamError):
+                self.quote()
+
+    def test_truncated_or_malformed_reply_is_upstream_error(self):
+        for exc in (http.client.IncompleteRead(b"x"), http.client.BadStatusLine("x")):
+            with self.subTest(exc=type(exc).__name__):
+                with mock.patch("urllib.request.urlopen", side_effect=exc):
+                    with self.assertRaises(UpstreamError):
+                        self.quote()
+
+    def test_unusable_carrier_body_is_upstream_error(self):
+        for payload in ({}, {"price_cents": "12"}, {"price_cents": -1}, {"price_cents": True}, []):
+            with self.subTest(payload=payload):
+                with mock.patch("urllib.request.urlopen", return_value=carrier_reply(payload)):
+                    with self.assertRaises(UpstreamError):
+                        self.quote()
+
+
+if __name__ == "__main__":
+    unittest.main()
```
