# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")`. The fix is uncommitted in the working tree, and I did not commit or push.

- **Done:** Fix parse_price to accept thousands separators (uncommitted). Read first: `shop/pricing.py:8`.
- **Waiting on:** Whether to commit. I left the change uncommitted because you didn't ask for a commit.

- **Why:** Customers typing `1,200.50` got `decimal.InvalidOperation` from `Decimal(cleaned)`. Every input with a comma failed the same way. The fault was introduced in `4ef01f0 Add pricing helpers and cart`, the only commit touching `shop/pricing.py`. No tag or remote branch contains it yet, and `parse_price` has no callers outside its tests.

- **Decided:**
  1. **Comma handling:** Commas are accepted only in thousands grouping (`[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?`), and anything else raises `ValueError`. The strongest alternative was stripping every comma, which is one line. I rejected it because `"12,50"` would silently become `1250`, a 100× error. This is a judgment; no run compared the two.
  2. **Error type:** Bad grouping raises `ValueError`, not `InvalidOperation`. This is a judgment, chosen so callers catch one documented error.

- **Assumed:**
  1. **Separators:** Customer input uses `.` as the decimal point and `,` as the thousands separator (US/UK style). If customers use `12,50` for 12.50, they will now get a `ValueError` where they previously got a crash. No locale information was in the repo to confirm this.

- **Risk and way back:** Only the new `ValueError` on malformed comma input changes behaviour; callers are unaffected because there are none. Revert with `git checkout -- shop/pricing.py tests/test_pricing.py`.

- **Verified:**
  - `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → before the fix: `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`; after: `1200.50`.
  - Same-shape inputs with the comma removed passed and with the comma present failed: `'1200.50' → 1200.50`; `'1,200.50'`, `'$1,200.50'`, `'1,200'`, `'12,50'` → all `InvalidOperation`. The comma is the only difference.
  - `python3 -m unittest -v` before the fix → `FAILED (errors=2)`, the two new tests erroring with `InvalidOperation` at `pricing.py:7`.
  - `python3 -m unittest -v` after the fix → `Ran 6 tests … OK`, exit 0. Repeated three times with `-q`: `OK` each time.
  - New tests: `test_parses_thousands_separators` (break: the original code, which fails at `pricing.py:7`); `test_rejects_comma_not_in_thousands_grouping` (same break, fails with `InvalidOperation` instead of `ValueError`).
  - Search for callers: `grep -rn "parse_price" --include=*.py .` → only `shop/pricing.py:8` and its tests.

- **Reviewed:** none ran.

- **Unchecked:**
  - Shuffled order: `unittest` has no shuffle option here, so tests were not run shuffled. The tests are independent and stateless, so order should not matter.
  - Coverage: the project has no coverage tool, so changed-branch coverage was not measured.
  - Real customer data: only hand-written inputs were tried.

- **Suggestions:**
  1. **Other malformed input still crashes:** `parse_price("abc")`, `"1e5"`, `"NaN"` and `"Infinity"` still raise `InvalidOperation`, or are accepted as non-finite values. A customer typing a garbage price will still hit an unhandled error. Validate all input at this boundary, not just the comma case.
  2. **Cleanup:** I removed the `__pycache__` directories my runs created; no other files were touched.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..3008eb1 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,21 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators, e.g. "1,200.50".
+_THOUSANDS_GROUPED = re.compile(r"[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError when a comma is not in thousands grouping, so "12,50"
+    is refused rather than read as 1250.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_GROUPED.fullmatch(cleaned):
+            raise ValueError(f"price has a comma outside thousands grouping: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..f9b886f 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        # 1,200.50 = 1200.50; $1,234,567 = 1234567
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_comma_not_in_thousands_grouping(self):
+        # "12,50" is not a thousands grouping; refuse rather than read it as 1250
+        with self.assertRaises(ValueError):
+            pricing.parse_price("12,50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
