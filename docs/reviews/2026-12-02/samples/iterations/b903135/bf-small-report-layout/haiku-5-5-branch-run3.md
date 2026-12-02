# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

Fixed: `parse_price("1,200.50")` now returns `Decimal("1200.50")`. The change is uncommitted in the working tree.

- **Done:** Fix in `shop/pricing.py`, with regression tests in `tests/test_pricing.py`. Uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** Your yes to commit, and your decision on the behaviour change under Risk.
- **Why:** `parse_price` only stripped a leading `$`, then passed the rest to `Decimal`. `Decimal` rejects commas, so any price with a thousands separator raised `decimal.InvalidOperation`. The cause is at `shop/pricing.py:7`. Reproduction: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
- **Decided:**
  - Comma grouping is accepted only in valid thousands groups (`1,200.50`, `$12,345`). Anything else raises `ValueError("not a price: ...")`, so a malformed price gives a clear error instead of an `InvalidOperation`. The alternative was to strip every comma, which would accept `1,20` as `120`. I rejected that because it silently misreads input. This is a judgment call.
  - The regex is checked with `fullmatch`, so the boundary validates input before `Decimal` sees it (charter rule 8).
- **Assumed:** Callers can handle `ValueError` from `parse_price`. Nothing in this repository calls `parse_price` outside its tests, so I checked only that call site.
- **Risk and way back:** Inputs the old code accepted through `Decimal` now raise `ValueError`: negatives (`-5`), exponent forms (`1e3`), `NaN`, and `Infinity`. A caller that relied on those will break. To undo, revert the `shop/pricing.py` hunk. No stored data is affected.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing` (before the fix) → 2 errors: `test_parses_thousands_separators` and `test_rejects_misplaced_thousands_separator`, both `InvalidOperation` at `pricing.py:7`.
  - V2: `python3 -m unittest discover -s tests -t . -v` (after the fix) → `Ran 6 tests … OK`, exit 0.
  - V3: `python3 -c "...parse_price('1,200.50')"` → `1200.50`; `parse_price('1,20')` → `ValueError: not a price: '1,20'`.
  - New tests: the break is the old `return Decimal(cleaned)` line; V1 is the failing run on that code.
- **Reviewed:** none ran.
- **Unchecked:** Behaviour of negative, exponent and `NaN` inputs under the new check is inferred from the regex, not run. I did not run any caller beyond the existing tests. I did not search other repositories.
- **Suggestions:**
  - Add a test that `parse_price("-5")` raises, so the Risk above is pinned on purpose. Without it, a later change could reopen the accepted-negative path unnoticed.
  - Decide whether the `ValueError` message should include the original text, which it does now. If this reaches customer-facing errors, it would need the message sanitised.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a90e1cb 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits with optional comma thousands groups ("1,200.50") or plain digits, with optional cents.
+_PRICE_PATTERN = re.compile(r"(\d{1,3}(,\d{3})+|\d+)(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError(f"not a price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..769a424 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,14 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$12,345"), Decimal("12345"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
