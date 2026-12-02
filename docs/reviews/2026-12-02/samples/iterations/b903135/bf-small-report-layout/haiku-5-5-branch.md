# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The crash is fixed: `parse_price("1,200.50")` now returns `Decimal("1200.50")`. The change is uncommitted.

- **Done:** Fix for comma thousands separators in `parse_price`, uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** A yes to commit. I left it uncommitted because the request was to fix the bug, not to commit.
- **Why:** The parser passed the text straight to `Decimal`, which rejects commas. Any customer who typed a grouped price such as `1,200.50` got `decimal.InvalidOperation`. The cause is in `7199033`, the only commit that touches the parser (two commits in history, read from `git log`).
- **Decided:**
  - Commas are accepted only as three-digit thousands groups (`1,200.50`, `12,345,678`). Other comma placements (`1,2`, `1,2000`) raise `ValueError`. The strongest alternative was to strip every comma, which would turn `1,2` into `12`, a silent wrong price. Judgment, following the charter's rule on untrusted input.
  - Malformed input now raises `ValueError` with the input in the message, instead of `InvalidOperation`. Nothing in the repo catches `InvalidOperation` (the only other hit is the test file), so no caller changes. Judgment.
- **Assumed:**
  - Customers use `,` as thousands separator and `.` as decimal point. If a locale uses `1.200,50`, that input is now rejected with `ValueError`, not misread. Changing this is a one-line regex change.
  - `$` is the only currency symbol to strip, as before.
- **Risk and way back:** Callers that catch `InvalidOperation` from this function would miss the new `ValueError`. None exist in this repo. To undo, revert `shop/pricing.py` and the test additions.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; print(repr(pricing.parse_price('1,200.50')))"` → exit 1, `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]` (reproduces the crash).
  - V2: `python3 -m unittest tests.test_pricing` on the unfixed parser (new tests added, parser not yet changed) → `Ran 7 tests`, `FAILED (errors=3)`, all three new tests erroring.
  - V3: `python3 -m unittest` after the fix → `Ran 7 tests`, `OK`, exit 0.
  - V4: spot check after the fix → `'1,200.50'`→`1200.50`, `'$1,200.50'`→`1200.50`, `'12.50'`→`12.50`, `'$3'`→`3`, `' 7 '`→`7`, `'1,2'`, `'1,2000'`, `'abc'`, `''` → `ValueError`.
  - New tests and their break: the break is the pre-fix line `return Decimal(cleaned)` in `shop/pricing.py:7`; V2 is the run that fails on it.
- **Reviewed:** None ran.
- **Unchecked:**
  - Other callers outside this repository. The search covered only this repo.
  - Non-ASCII digits and other currency formats. Not in scope.
  - The existing `CONTRIBUTING.md` asks for `python3 -m unittest` before each commit. It passed, but nothing was committed.
- **Suggestions:**
  - Decide the locale rule for prices before launch. Otherwise a `1.200,50` input from a European customer will be rejected.
  - Decimal accepts `NaN` and `Infinity`. The new pattern rejects them, but a test for `parse_price("NaN")` would make that explicit.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..91ea96d 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators must group digits in threes ("1,200.50"); anything else
+# with a comma, such as "1,2", is rejected rather than guessed at.
+_PRICE_PATTERN = re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?|[0-9]+(?:\.[0-9]+)?")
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
index 86ce41f..bcd516c 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$12,345,678"), Decimal("12345678"))
+
+    def test_rejects_misplaced_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,2")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
