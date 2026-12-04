# bf-small-debug: main, claude-haiku-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug
- Agents the session started: none
- Ended: exit 0; cost $0.009, 14 turns, 10 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The fix is in place and verified. It is uncommitted, and I didn't run the independent reviewer.

- **Done:** Uncommitted change to `shop/pricing.py` (read first at line 7) and `tests/test_pricing.py`. I removed the `__pycache__` directories my runs created. No commit, push or other step taken beyond the working tree.
- **Waiting on:** 1. Commit and review: say whether you want this committed, and whether to run plumb-reviewer on it. Nothing is blocked without that.
- **Why:** `Decimal` rejects commas, so `1,200.50` and `$1,200.50` raised `InvalidOperation`. Inputs without commas, such as `12.50`, parsed correctly, which pointed at the comma.
- **Decided:**
  1. Comma stripping, not strict grouping: `"1,20,0"` also parses as `1200`. Enforcing grouping with a regex would reject it. I left it out because the report was about the crash. Judgement call.
  2. Malformed input such as `"abc"` still raises `InvalidOperation`, as before. A friendlier `ValueError` would be a separate change.
- **Assumed:** 1. Customer prices use `.` as the decimal separator and `,` only for thousands. Locale formats like `1.200,50` are not handled. If the shop takes those, this is wrong.
- **Risk and way back:** Low. The change only affects inputs containing commas, which previously crashed. To undo, revert the two-line change in `shop/pricing.py`.
- **Verified:**
  - V1: `python3 -c "...parse_price('1,200.50')..."` → `InvalidOperation [ConversionSyntax]` before the fix; the same for `$1,200.50`; `12.50` → `12.50`.
  - V2: `python3 -m unittest discover -s tests -t . -v` after the fix → `Ran 6 tests … OK`, exit 0.
  - V3: same suite with only `shop/pricing.py` reverted → `Ran 6 tests … FAILED (errors=2)`, so the two new tests fail without the fix.
- **Reviewed:** None ran. Not requested yet; it can be run on the uncommitted diff.
- **Unchecked:** Callers of `parse_price` outside `shop/` and `tests/` weren't searched beyond the grep, which found only the definition and its tests. Locale formats are not exercised.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..40ad6d7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -2,8 +2,8 @@ from decimal import Decimal, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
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
