# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The crash is fixed: `parse_price("1,200.50")` now returns `Decimal("1200.50")`. The change is uncommitted.

- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects commas. The fault was introduced in `b5668b5` ("Add pricing helpers and cart"), the only commit touching `shop/pricing.py`. It is in no tag and no remote branch.
- **Decided:** Commas are removed only when they form valid three-digit thousands groups (`1,200.50`, `$1,234,567`). The alternative, stripping every comma, would turn `1,2,3` into `123` and silently misprice. Judgment call, no run behind the comparison.
- **Assumed:** Customers use `,` as the thousands separator and `.` as the decimal point. A European-style `1.200,50` is not handled and still raises. If that input is expected, the reading is wrong.
- **Risk and way back:** Only inputs containing commas change behaviour. Revert the `shop/pricing.py` hunk to restore the old behaviour.

- **Verified:**
  - V1: `python3 -m unittest` before the fix → `FAILED (errors=3)`, each new case raising `InvalidOperation`.
  - V2: `python3 -m unittest` after the fix → `Ran 5 tests … OK`, exit 0; repeated 3 times, all `OK`.
  - V3: `python3 -c "...parse_price('1,2,3')..."` → raises `InvalidOperation`; `'1,20.50'` → raises `InvalidOperation`; `'1200.50'` → `Decimal('1200.50')`.
- **New test:** `tests/test_pricing.py::test_parses_thousands_separators`, covering `1,200.50`, `$1,200.50`, `1,234,567`. Break: the fix removed. Failing line: `tests/test_pricing.py` line 22 (`parse_price(text)` raising `InvalidOperation`).
- **Unchecked:**
  - No coverage tool is configured, so changed branches were not measured.
  - The test was not run in shuffled order, and the project's runner has no shuffle option I checked.
  - Malformed comma input (`1,2,3`, `1,20.50`) still raises `InvalidOperation`, as it did before. No contract for it exists in the repo.
- **Reviewed:** none ran.
- **Suggestions:**
  - Malformed prices still crash with `decimal.InvalidOperation`, which is not a clear error for the customer. Mapping that to a `ValueError` with the input in the message would be a separate change; it needs a yes because it alters the exception type callers see.
  - Commit when ready. Suggested subject: `Accept thousands separators in parse_price`. I have not committed, since you didn't ask.

Done: fix and test are uncommitted. Read `shop/pricing.py:4` first.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..62fc773 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators in groups of three digits.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c08d151 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,234,567", Decimal("1234567")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
