# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50` and `$1,200.50`. The fix is uncommitted in the working tree.

- **Done:** Fix parse_price to accept thousands separators (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** Nothing. Say if you want a commit.
- **Why:** `Decimal` rejects commas, so `Decimal("1,200.50")` raised `decimal.InvalidOperation`. Customers typing a price with a thousands separator got a crash. Reproduced with `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"`.
- **Decided:**
  1. Remove commas before conversion: `replace(",", "")` in `shop/pricing.py:7`. The alternative was a regex that validates the grouping (`1,20.5` would be rejected). I chose the simpler form because the input is customer-typed and the crash is the reported problem. Judgment, not measured.
- **Assumed:**
  2. Commas are always thousands separators, never a decimal comma. `1.200,50` (European style) still fails and is not handled. If that format matters for your customers, this choice is wrong and needs a different parser.
- **Risk and way back:** Inputs that previously crashed now parse. Any input that parsed before still parses the same, since it had no commas. Revert the two-file diff to undo.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing` before the fix → `FAILED (errors=2)`, both new tests erroring with `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  - V2: `python3 -m unittest discover -s tests -t .` after the fix → `Ran 6 tests … OK`.
  - V3: `python3 -c "from shop import pricing; print(pricing.parse_price(' \$1,200.50 '))"` → `1200.50`.
  - New tests: `test_parses_thousands_separator` and `test_parses_dollar_sign_with_thousands_separator` in `tests/test_pricing.py`. Break used: removing the `.replace(",", "")` call; both fail with the error above.
  - Doc search: grep for `parse_price` in the repo found only the module and its tests, so no docs needed changes.
- **Unchecked:** Other callers outside this repository, if any. Garbage input such as `abc` still raises `decimal.InvalidOperation` and is not handled; this was out of scope.
- **Suggestions:**
  3. Turn invalid input into a `ValueError` with the raw text in the message, so callers can handle it once at the boundary. This prevents an uncaught low-level exception on a customer-typed value. Not applied.

Same fault elsewhere: I didn't search other repositories, so I can't say whether other code parses prices the same way.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..6301556 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -2,8 +2,12 @@ from decimal import Decimal, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are thousands separators and are removed before conversion,
+    because Decimal rejects them.
+    """
+    cleaned = text.strip().lstrip("$").replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..6d4f5ec 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,12 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$1,200.50"), Decimal("1200.50"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
