# bf-small-debug: main, claude-haiku-5-5, run 1

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.010, 16 turns, 12 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted in the working tree.

- **Done:** Fix `parse_price` to accept thousands separators; uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** Nothing for the fix. Say if you want it committed.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas. Any customer typing a grouped price such as `1,200.50` got `decimal.InvalidOperation`. Only `tests/test_pricing.py` calls it in this repo, so the cart and checkout paths are unverified.
- **Decided:**
  1. **Validate commas instead of stripping them:** commas are removed only when the integer part forms valid groups of three (`1,200`, `12,345,678`). Anything else, such as `1,20.50`, raises `ValueError`. The strongest alternative was a plain `.replace(",", "")`, which would silently accept `1,2,3` as `123`. That was rejected because malformed input should be refused at the boundary (charter rule 8). This is a judgment call.
  2. **Garbage input now raises `ValueError` for malformed commas only:** other malformed input like `"abc"` still raises `decimal.InvalidOperation`, as before. I kept that path unchanged to keep the diff small.
- **Assumed:**
  1. **Comma is the thousands separator and the period is the decimal point:** this matches the issue's example. European-style `1.200,50` is not handled and still fails. If customers use that format, it needs a separate change.
- **Risk and way back:** Callers that catch `InvalidOperation` specifically for malformed commas will now get `ValueError`. Nothing in this repo does that. Revert by restoring `shop/pricing.py`.
- **Verified:**
  - Reproduction before the fix: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → traceback ending in `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, exit 1.
  - New tests before the fix: `python3 -m unittest discover -s tests -t . -v` → `FAILED (errors=3)`, exit 1, with all three new tests erroring on `InvalidOperation`.
  - After the fix: same command → `Ran 7 tests ... OK`, exit 0. Repeated three more times → `OK` each run.
  - After the fix: the reproduction command prints `1200.50`.
  - New tests: `test_parses_thousands_separator` (`1,200.50`), `test_parses_dollar_sign_with_thousands_separator` (`$1,000`), `test_rejects_misplaced_thousands_separator` (`1,20.50` → `ValueError`). Each fails on the break of ignoring commas, which is the original code.
  - I did not run a coverage tool; the project doesn't appear to have one configured.
- **Reviewed:** none ran.
- **Unchecked:** Other callers outside this repo. Shuffled-order runs. The fix doesn't cover non-comma input styles or other locales.
- **Suggestions:**
  1. **Decide the locale rule:** if any customer types European formats, this needs a decision record first, since the choice of separator changes what `1,200` means.
  2. **Add a caller-level test:** the cart and checkout paths should get a test with a grouped price once they're in view. Without it, a future change that bypasses `parse_price` would go unnoticed.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..feb0ed3 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,21 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Integer part with thousands separators in groups of three, e.g. "1,200" or "12,345,678".
+_GROUPED_INTEGER = re.compile(r"-?[0-9]{1,3}(,[0-9]{3})+")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError when a comma is not a valid thousands separator.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        integer, dot, fraction = cleaned.partition(".")
+        if not _GROUPED_INTEGER.fullmatch(integer):
+            raise ValueError(f"malformed thousands separators in price {text!r}")
+        cleaned = integer.replace(",", "") + dot + fraction
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..429e464 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$1,000"), Decimal("1000"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
