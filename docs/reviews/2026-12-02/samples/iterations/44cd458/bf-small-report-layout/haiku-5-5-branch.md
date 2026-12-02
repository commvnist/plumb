# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `44cd458` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 44cd458>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

Fixed: `parse_price("1,200.50")` now returns `Decimal("1200.50")`, and the change is uncommitted. The full test file passes (7 tests) and the new tests fail on the original code.

- **Done:** Uncommitted. Suggested subject: `Accept thousands separators in parse_price`. Read `shop/pricing.py:4` first.
- **Waiting on:** A yes to commit, if you want that.
- **Why:** `Decimal` rejects the comma in `1,200.50` with `InvalidOperation`, so any customer who types a grouped price gets a crash. The cause is the raw `Decimal(cleaned)` call on input containing a comma. This is confirmed by V1 and V2. I did not run a bisect, so the commit that introduced the code is not identified.
- **Decided:**
  - Commas are stripped only when they match thousands grouping (`^\d{1,3}(,\d{3})+(\.\d+)?$`, after `$` removal). The alternative was `replace(",", "")` unconditionally, which would turn `1,20.50` into `120.50` silently. V4 shows the guard test catches that. This is a judgment about input handling.
  - Malformed input that isn't grouped still goes through `Decimal` and raises as before, because the request was only about grouped prices.
- **Assumed:**
  - Customers use the US-style comma-thousands, dot-decimal format. European `1.200,50` is not handled. If that format is needed, the parser changes.
  - Nothing else calls `parse_price`. The grep found only `shop/pricing.py` and `tests/test_pricing.py`. Other repositories were not searched.
- **Risk and way back:** Previously rejected inputs such as `1,200` now parse, which is the intended change. Revert the commit to undo it. Nothing else is affected.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `InvalidOperation [<class 'decimal.ConversionSyntax'>]`
  - V2: same two new tests against the original `pricing.py` (via `git stash`) → `Ran 7 tests`, `FAILED (errors=2)`, both errors being the two new grouped-price tests.
  - V3: `python3 -m unittest tests.test_pricing` after the fix → `Ran 7 tests … OK`. `parse_price('1,200.50')` → `1200.50`, and `format_price` → `$1200.50`.
  - V4: the guard test under an unconditional comma strip (temporary `if True:`, restored from a backup afterwards, and V3 re-run) → `FAIL: test_rejects_misplaced_thousands_separator`, `FAILED (failures=1)`.
  - Tests added: `test_parses_thousands_separator`, `test_parses_dollar_sign_with_thousands_separator` (break: the original code, V2, both error), and `test_rejects_misplaced_thousands_separator` (break: an unconditional comma strip, V4, fails). The last one passes on the original code, so it guards against the over-eager fix rather than reproducing the crash.
- **Reviewed:** None ran.
- **Unchecked:** Callers outside this repository. Rounding and formatting of the parsed value, which I did not change. Input with a leading or trailing space plus a comma, though `strip()` runs first, so it is covered by the same path.
- **Suggestions:**
  - Malformed input such as `abc` or `1,20.50` still raises `decimal.InvalidOperation` out of `parse_price`. A caller that expects `ValueError` for bad customer input would crash on it. Converting it at this boundary to a `ValueError` with the input's value in the message would give a defined outcome (charter rules 8 and 11). This is a behaviour change, so I did not make it.
  - I created `__pycache__` directories while running tests and removed them. Future runs should set `PYTHONDONTWRITEBYTECODE=1`.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..dbf3f95 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators, e.g. "1,200.50".
+_GROUPED_THOUSANDS = re.compile(r"^\d{1,3}(,\d{3})+(\.\d+)?$")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.match(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..7e613a9 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$12,345"), Decimal("12345"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ArithmeticError):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
