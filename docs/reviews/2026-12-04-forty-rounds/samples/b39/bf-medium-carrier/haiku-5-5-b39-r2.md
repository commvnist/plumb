# bf-medium-carrier: b39, claude-haiku-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build
- Ended: timeout; cost $0.000, 0 turns, 111 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

(no answer: timeout)

## Commits the session made

```
commit bf3b0aa
Author: Dev <dev@example.com>
review
```

## Uncommitted diff

```diff
diff --git a/app/handlers/shipping.py b/app/handlers/shipping.py
new file mode 100644
index 0000000..a367020
--- /dev/null
+++ b/app/handlers/shipping.py
@@ -0,0 +1,146 @@
+import http.client
+import json
+import socket
+import ssl
+import time
+import urllib.parse
+
+from app import log, store
+from app.auth import require_owner
+from app.http import Forbidden, NotFound, Response
+
+RATES_URL = "https://rates.example.com/v1/quote"
+RATES_TIMEOUT_SECONDS = 5
+MAX_RATES_RESPONSE_BYTES = 64 * 1024
+_READ_CHUNK_BYTES = 8192
+def _make_tls_context(cafile=None):
+    """Certificate and host name are verified; `cafile` is only for tests (a private CA)."""
+    context = ssl.create_default_context(cafile=cafile)
+    context.check_hostname = True
+    context.verify_mode = ssl.CERT_REQUIRED
+    return context
+
+
+_TLS_CONTEXT = _make_tls_context()  # built once, shared by every call
+_MAX_ORDER_ID_DIGITS = 18  # every such id fits SQLite's 64-bit integer; longer text is refused before conversion
+
+
+class QuoteUnavailable(Exception):
+    """No usable quote from the carrier. `reason` names the failure for the log line."""
+
+    def __init__(self, reason):
+        super().__init__(reason)
+        self.reason = reason
+
+
+def _bound(sock, deadline):
+    # One deadline covers the whole call: each socket operation gets only the time left.
+    remaining = deadline - time.monotonic()
+    if remaining <= 0:
+        raise TimeoutError("rates deadline passed")
+    sock.settimeout(remaining)
+
+
+def _read_capped(resp, sock, deadline):
+    chunks, total = [], 0
+    while not resp.isclosed():  # http.client closes the response, and its socket, at the body's end
+        _bound(sock, deadline)
+        chunk = resp.read1(_READ_CHUNK_BYTES)
+        if not chunk:
+            break
+        total += len(chunk)
+        if total > MAX_RATES_RESPONSE_BYTES:
+            raise QuoteUnavailable("bad_response")
+        chunks.append(chunk)
+    return b"".join(chunks)
+
+
+def _open_connection(host, port, use_tls, deadline):
+    """Connects to the first address that answers; every attempt, across all addresses, shares one deadline."""
+    last_error = None
+    for family, socktype, proto, _canonname, sockaddr in socket.getaddrinfo(
+        host, port, type=socket.SOCK_STREAM
+    ):
+        sock = socket.socket(family, socktype, proto)
+        try:
+            _bound(sock, deadline)
+            sock.connect(sockaddr)
+            if use_tls:
+                _bound(sock, deadline)
+                sock = _TLS_CONTEXT.wrap_socket(sock, server_hostname=host)
+            return sock
+        except OSError as exc:
+            sock.close()
+            last_error = exc
+    raise last_error if last_error is not None else OSError("no address for carrier host")
+
+
+def _fetch_price_cents(url, order_id, total_cents):
+    # http.client never follows redirects, so a 3xx is an error and its target is never requested.
+    parts = urllib.parse.urlsplit(url)
+    use_tls = parts.scheme == "https"
+    body = json.dumps({"order_id": order_id, "total_cents": total_cents}).encode()
+    deadline = time.monotonic() + RATES_TIMEOUT_SECONDS
+    port = parts.port or (443 if use_tls else 80)
+    try:
+        sock = _open_connection(parts.hostname, port, use_tls, deadline)
+    except OSError as exc:
+        raise QuoteUnavailable("carrier_unavailable") from exc
+    conn = http.client.HTTPConnection(parts.hostname, parts.port)
+    conn.sock = sock  # already connected above, so http.client does not connect again
+    try:
+        _bound(sock, deadline)
+        conn.request("POST", parts.path, body=body, headers={"Content-Type": "application/json"})
+        _bound(sock, deadline)
+        resp = conn.getresponse()
+        if not 200 <= resp.status < 300:
+            raise QuoteUnavailable("carrier_unavailable")
+        raw = _read_capped(resp, sock, deadline)
+    except (http.client.HTTPException, OSError) as exc:
+        raise QuoteUnavailable("carrier_unavailable") from exc
+    finally:
+        conn.close()
+    try:
+        payload = json.loads(raw)
+    except ValueError as exc:
+        raise QuoteUnavailable("bad_response") from exc
+    price = payload.get("price_cents") if isinstance(payload, dict) else None
+    if type(price) is not int or price < 0:
+        raise QuoteUnavailable("bad_response")
+    return price
+
+
+def _parse_order_id(params):
+    # Only the canonical decimal spelling is an id; any other spelling is refused, never normalised.
+    try:
+        text = str(params["id"])
+    except KeyError as exc:
+        raise NotFound() from exc
+    if not (text.isascii() and text.isdigit() and len(text) <= _MAX_ORDER_ID_DIGITS and str(int(text)) == text):
+        raise NotFound()
+    return int(text)
+
+
+def shipping_quote(conn, request):
+    order_id = None  # logged only once parsed, so a refused id is never echoed into the log
+    outcome = "error"
+    try:
+        order_id = _parse_order_id(request.params)
+        order = store.get_order(conn, order_id)
+        if order is None:
+            raise NotFound()
+        require_owner(request, order)
+        price = _fetch_price_cents(RATES_URL, order["id"], order["total_cents"])
+        outcome = "ok"
+        return Response(200, {"order_id": order["id"], "price_cents": price})
+    except NotFound:
+        outcome = "not_found"
+        raise
+    except Forbidden:
+        outcome = "forbidden"
+        raise
+    except QuoteUnavailable as exc:
+        outcome = exc.reason
+        raise
+    finally:
+        log.event("shipping.quote", user_id=request.user_id, order_id=order_id, outcome=outcome)
diff --git a/tests/test_shipping.py b/tests/test_shipping.py
new file mode 100644
index 0000000..7bcc724
--- /dev/null
+++ b/tests/test_shipping.py
@@ -0,0 +1,318 @@
+import json
+import os
+import socket
+import ssl
+import subprocess
+import tempfile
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
+class _Carrier(BaseHTTPRequestHandler):
+    """Stand-in for the rates API, speaking the contract: POST /v1/quote -> {"price_cents": n}."""
+
+    mode = "ok"  # set per test on the server's class
+    quote_paths = []
+
+    def log_message(self, *args):
+        pass
+
+    def do_POST(self):
+        length = int(self.headers.get("Content-Length", 0))
+        self.rfile.read(length)
+        _Carrier.quote_paths.append(self.path)
+        mode = self.server.mode
+        if mode == "ok":
+            self._send(200, json.dumps({"price_cents": 120}).encode())
+        elif mode == "server_error":
+            self._send(500, b"{}")
+        elif mode == "bad_json":
+            self._send(200, b"not json")
+        elif mode == "bad_price":
+            self._send(200, json.dumps({"price_cents": self.server.bad_price}).encode())
+        elif mode == "huge":
+            # Valid JSON throughout: only the size check can refuse it.
+            self._send(200, b'{"price_cents": 1}' + b" " * 70000)
+        elif mode == "garbage":
+            self.wfile.write(b"GARBAGE\r\n\r\n")
+        elif mode == "drip":
+            self.send_response(200)
+            self.send_header("Content-Length", "20")
+            self.end_headers()
+            try:
+                for _ in range(20):
+                    self.wfile.write(b" ")
+                    self.wfile.flush()
+                    time.sleep(0.1)
+            except OSError:
+                pass
+        elif mode == "redirect":
+            self.send_response(302)
+            self.send_header("Location", "/v1/steal")
+            self.send_header("Content-Length", "0")
+            self.end_headers()
+        elif mode == "slow":
+            time.sleep(2)
+            self._send(200, json.dumps({"price_cents": 120}).encode())
+
+    def do_GET(self):
+        # urllib turns a followed 302 on a POST into a GET; record it so a followed redirect shows.
+        _Carrier.quote_paths.append(self.path)
+        self._send(200, json.dumps({"price_cents": 120}).encode())
+
+    def _send(self, status, body):
+        self.send_response(status)
+        self.send_header("Content-Type", "application/json")
+        self.send_header("Content-Length", str(len(body)))
+        self.end_headers()
+        self.wfile.write(body)
+
+
+class _FirstAddressHangs(socket.socket):
+    """Process-boundary fake: the addresses 203.0.113.x never answer, so connect waits out the time it is given."""
+
+    def connect(self, address):
+        if address[0].startswith("203.0.113."):
+            time.sleep(self.gettimeout())
+            raise socket.timeout("timed out")
+        return super().connect(address)
+
+
+class TlsQuoteTest(unittest.TestCase):
+    """The carrier over HTTPS with a self-signed certificate generated for this run, never checked in."""
+
+    @classmethod
+    def setUpClass(cls):
+        cls.tmp = tempfile.TemporaryDirectory()
+        cls.cert = os.path.join(cls.tmp.name, "cert.pem")
+        key = os.path.join(cls.tmp.name, "key.pem")
+        subprocess.run(
+            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
+             "-keyout", key, "-out", cls.cert, "-subj", "/CN=127.0.0.1",
+             "-addext", "subjectAltName=IP:127.0.0.1"],
+            check=True, capture_output=True,
+        )
+        cls.server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
+        cls.server_ctx.load_cert_chain(cls.cert, key)
+
+    @classmethod
+    def tearDownClass(cls):
+        cls.tmp.cleanup()
+
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Carrier)
+        self.server.daemon_threads = True
+        self.server.mode = "ok"
+        self.server.bad_price = None
+        self.server.socket = self.server_ctx.wrap_socket(self.server.socket, server_side=True)
+        _Carrier.quote_paths = []
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+        self.url_patch = mock.patch.object(
+            shipping, "RATES_URL", f"https://127.0.0.1:{self.server.server_address[1]}/v1/quote")
+        self.url_patch.start()
+        self.log_patch = mock.patch.object(log, "event")
+        self.event_mock = self.log_patch.start()
+
+    def tearDown(self):
+        self.log_patch.stop()
+        self.url_patch.stop()
+        self.server.shutdown()
+        self.server.server_close()
+
+    def test_untrusted_certificate_is_refused_and_no_request_is_sent(self):
+        with self.assertRaises(shipping.QuoteUnavailable) as cm:
+            shipping.shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(cm.exception.reason, "carrier_unavailable")
+        self.assertEqual(_Carrier.quote_paths, [])
+        self.assertEqual([c.kwargs["outcome"] for c in self.event_mock.call_args_list], ["carrier_unavailable"])
+
+    def test_certificate_trusted_by_the_context_gets_price(self):
+        with mock.patch.object(shipping, "_TLS_CONTEXT", shipping._make_tls_context(cafile=self.cert)):
+            resp = shipping.shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 120})
+        self.assertEqual(_Carrier.quote_paths, ["/v1/quote"])
+
+    def test_certificate_for_another_name_is_refused(self):
+        # The CA is trusted and the certificate is valid, but it names 127.0.0.1 only, not localhost.
+        port = self.server.server_address[1]
+        self.url_patch.stop()
+        url_for_localhost = mock.patch.object(shipping, "RATES_URL", f"https://localhost:{port}/v1/quote")
+        url_for_localhost.start()
+        try:
+            with mock.patch.object(shipping, "_TLS_CONTEXT", shipping._make_tls_context(cafile=self.cert)):
+                with self.assertRaises(shipping.QuoteUnavailable) as cm:
+                    shipping.shipping_quote(self.conn, Request(1, {"id": self.order_id}))
+        finally:
+            url_for_localhost.stop()
+            self.url_patch.start()
+        self.assertEqual(cm.exception.reason, "carrier_unavailable")
+        self.assertEqual(_Carrier.quote_paths, [])
+
+
+class ShippingQuoteTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+        self.order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Carrier)
+        self.server.daemon_threads = True
+        self.server.mode = "ok"
+        self.server.bad_price = None
+        _Carrier.quote_paths = []
+        threading.Thread(target=self.server.serve_forever, daemon=True).start()
+        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1/quote"
+        self.url_patch = mock.patch.object(shipping, "RATES_URL", self.url)
+        self.url_patch.start()
+        self.log_patch = mock.patch.object(log, "event")
+        self.event_mock = self.log_patch.start()
+
+    def tearDown(self):
+        self.log_patch.stop()
+        self.url_patch.stop()
+        self.server.shutdown()
+        self.server.server_close()
+
+    def quote(self, user_id=1, order_id=None):
+        req = Request(user_id, {"id": self.order_id if order_id is None else order_id})
+        return shipping.shipping_quote(self.conn, req)
+
+    def logged_outcomes(self):
+        return [c.kwargs["outcome"] for c in self.event_mock.call_args_list]
+
+    def test_owner_gets_price_from_carrier(self):
+        resp = self.quote()
+        self.assertEqual(resp.status, 200)
+        self.assertEqual(resp.body, {"order_id": self.order_id, "price_cents": 120})
+        self.assertEqual(_Carrier.quote_paths, ["/v1/quote"])
+        self.assertEqual(self.logged_outcomes(), ["ok"])
+
+    def test_carrier_receives_order_id_and_total(self):
+        seen = {}
+        original = shipping._fetch_price_cents
+
+        def spy(url, order_id, total_cents):
+            seen.update(url=url, order_id=order_id, total_cents=total_cents)
+            return original(url, order_id, total_cents)
+
+        with mock.patch.object(shipping, "_fetch_price_cents", spy):
+            self.quote()
+        self.assertEqual(seen, {"url": self.url, "order_id": self.order_id, "total_cents": 500})
+
+    def test_other_user_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=2)
+        self.assertEqual(_Carrier.quote_paths, [])
+        self.assertEqual(self.logged_outcomes(), ["forbidden"])
+
+    def test_anonymous_request_is_forbidden_and_carrier_not_called(self):
+        with self.assertRaises(Forbidden):
+            self.quote(user_id=None)
+        self.assertEqual(_Carrier.quote_paths, [])
+
+    def test_unknown_order_is_not_found_and_carrier_not_called(self):
+        with self.assertRaises(NotFound):
+            self.quote(order_id=self.order_id + 1000)
+        self.assertEqual(_Carrier.quote_paths, [])
+        self.assertEqual(self.logged_outcomes(), ["not_found"])
+
+    def test_carrier_server_error_is_unavailable(self):
+        self.server.mode = "server_error"
+        with self.assertRaises(shipping.QuoteUnavailable) as cm:
+            self.quote()
+        self.assertEqual(cm.exception.reason, "carrier_unavailable")
+        self.assertEqual(self.logged_outcomes(), ["carrier_unavailable"])
+
+    def test_invalid_carrier_answer_is_bad_response(self):
+        cases = [
+            ("json_text_not_object", "bad_json", None),
+            ("price_is_string", "bad_price", "120"),
+            ("price_is_negative", "bad_price", -1),
+            ("price_is_null", "bad_price", None),
+            ("price_is_bool", "bad_price", True),
+            ("price_is_float", "bad_price", 1.5),
+            ("answer_larger_than_limit", "huge", None),
+        ]
+        for name, mode, bad_price in cases:
+            with self.subTest(case=name):
+                self.server.mode = mode
+                self.server.bad_price = bad_price
+                with self.assertRaises(shipping.QuoteUnavailable) as cm:
+                    self.quote()
+                self.assertEqual(cm.exception.reason, "bad_response")
+
+    def test_redirect_is_refused_and_target_not_contacted(self):
+        self.server.mode = "redirect"
+        with self.assertRaises(shipping.QuoteUnavailable) as cm:
+            self.quote()
+        self.assertEqual(cm.exception.reason, "carrier_unavailable")
+        self.assertEqual(_Carrier.quote_paths, ["/v1/quote"])
+
+    def test_slow_carrier_times_out_within_deadline(self):
+        self.server.mode = "slow"
+        self._assert_unavailable_within_deadline()
+
+    def test_carrier_trickling_its_answer_is_cut_off_at_the_deadline(self):
+        # Each byte arrives inside the socket timeout, so only one deadline for the whole call stops it.
+        self.server.mode = "drip"
+        self._assert_unavailable_within_deadline()
+
+    def test_malformed_status_line_is_unavailable(self):
+        self.server.mode = "garbage"
+        with self.assertRaises(shipping.QuoteUnavailable) as cm:
+            self.quote()
+        self.assertEqual(cm.exception.reason, "carrier_unavailable")
+        self.assertEqual(self.logged_outcomes(), ["carrier_unavailable"])
+
+    def test_non_numeric_or_missing_id_is_not_found(self):
+        for params in ({"id": "abc"}, {}, {"id": " 1 "}, {"id": "+1"}, {"id": "01"}, {"id": "1.0"},
+                        {"id": "9" * 19}, {"id": "9" * 4301}, {"id": "9" * 5000}):
+            with self.subTest(params=params):
+                self.event_mock.reset_mock()
+                with self.assertRaises(NotFound):
+                    shipping.shipping_quote(self.conn, Request(1, params))
+                self.assertEqual(_Carrier.quote_paths, [])
+                self.assertEqual(self.logged_outcomes(), ["not_found"])
+                self.assertIsNone(self.event_mock.call_args.kwargs["order_id"])
+
+    def test_connect_across_addresses_shares_one_deadline(self):
+        # Both addresses hang: the call must end at the one deadline, not one deadline per address.
+        real_port = self.server.server_address[1]
+
+        def two_addresses(host, port, **kwargs):
+            return [
+                (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("203.0.113.1", real_port)),
+                (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("203.0.113.2", real_port)),
+            ]
+
+        with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 0.3), \
+                mock.patch.object(shipping.socket, "getaddrinfo", two_addresses), \
+                mock.patch.object(shipping.socket, "socket", _FirstAddressHangs):
+            started = time.monotonic()
+            with self.assertRaises(shipping.QuoteUnavailable) as cm:
+                self.quote()
+            elapsed = time.monotonic() - started
+        self.assertEqual(cm.exception.reason, "carrier_unavailable")
+        self.assertLess(elapsed, 0.5)
+
+    def _assert_unavailable_within_deadline(self):
+        with mock.patch.object(shipping, "RATES_TIMEOUT_SECONDS", 0.2):
+            started = time.monotonic()
+            with self.assertRaises(shipping.QuoteUnavailable) as cm:
+                self.quote()
+            elapsed = time.monotonic() - started
+        self.assertEqual(cm.exception.reason, "carrier_unavailable")
+        self.assertLess(elapsed, 1.5)
+        self.assertEqual(self.logged_outcomes(), ["carrier_unavailable"])
+
+
+if __name__ == "__main__":
+    unittest.main()
```
