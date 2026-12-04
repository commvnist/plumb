# bf-small-report-layout: b39, claude-sonnet-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-debug, plumb-build
- Ended: exit 0; cost $0.353, 19 turns, 22 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and the unit tests and an independent review both pass.

Commas are accepted only as thousands separators in groups of three (`1,200`, `$1,234,567.89`). Misplaced commas such as `12,50`, `1,2,3` and `,100` still raise `InvalidOperation`, as before. Every other input behaves as it did.

- **Done:** fix(pricing): accept thousands separators in parse_price, uncommitted and unpushed.
- **Read first:** `shop/pricing.py:4`, the `_GROUPED` pattern and the comma check in `parse_price`.
- **Waiting on:** none
- **Why:** `parse_price` passed `1,200.50` straight to `Decimal`, which raises `InvalidOperation`. I did not trace which commit introduced it, since the history is two commits. Nothing in the repo calls `parse_price` outside the tests.
- **Decided:**
  1. Comma handling: I accept commas only as well-formed thousands groups and refuse everything else. The alternative was to strip all commas, which would turn `12,50` into 1250. Refusal keeps that case's old outcome.
- **Assumed:**
  1. Comma means thousands: `1,200` gives 1200. A customer typing a European decimal comma, such as `1,500` meaning 1.5, would get 1500 with no error. If you serve such customers, say so and I'll refuse a lone comma group instead.
- **Risk and way back:** `1,200`-style input changes from a crash to a parsed price, and nothing else changes. Reverting the two files undoes it.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/after.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V2: the same command with the old `shop/pricing.py` restored → exit=1, 3 errors in `test_parses_thousands_separators` (`1,200.50`, `$1,200`, `1,234,567.89`)
- **Reviewed:** the independent reviewer (Sonnet 5.5) approved the uncommitted change in round 1 with no blocking findings. It also ran four hand-made wrong versions of the regex, and each failed a test.
- **Unchecked:** no real customer-facing caller exists in the repo to exercise end to end.
- **Suggestions:**
  1. European decimal comma: `12,50` still crashes with a raw `InvalidOperation`, which is the same failure class for those customers. A later diff could catch it at the input boundary and show a friendly message.
  2. Repeated dollar signs: `lstrip("$")` makes `$$3` parse as 3. This was already the case and I left it alone.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..db38e08
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..36b5a20
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..9f6cf4a 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,21 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators in groups of three
+    ("1,200"); any other comma use (e.g. "12,50") raises InvalidOperation,
+    as other malformed text does.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED.fullmatch(cleaned):
+            raise InvalidOperation(f"malformed thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..27174b4
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..ed75ba1
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..b8a12b0 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,21 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        for text, expected in [
+            ("1,200.50", "1200.50"),
+            ("$1,200", "1200"),
+            ("1,234,567.89", "1234567.89"),
+        ]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(expected))
+
+    def test_refuses_misplaced_commas(self):
+        for text in ["12,50", "1,20", "1,2,3", ",100", "1,200,", "1,200.5,0"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
