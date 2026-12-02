# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes; it returns `Decimal("1200.50")`. The fix is uncommitted in the working tree.

- **Done:** Fix for `parse_price` crashing on comma thousands separators, uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** Nothing. I did not commit, since you asked for a fix and not a commit. Say if you want one under `fix: accept thousands separators in parse_price`.

- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects `,`. Any customer who typed a price with a thousands separator got an uncaught `decimal.InvalidOperation`. The fault came in with `e2bf5e7 Add pricing helpers and cart`, the only commit touching `shop/pricing.py`. No tag or remote branch carries it yet, so no release needs the fix.
- **Decided:**
  - Commas are accepted only as thousands groups (`\d{1,3}(,\d{3})+(\.\d+)?`). Strings like `1,2,3` raise `ValueError` rather than being silently read as `123`. Strongest alternative was stripping all commas, which is simpler but accepts malformed input. Judgment call.
  - Malformed input raises `ValueError` with the offending text, not `InvalidOperation`. Judgment call.
- **Assumed:** Customers use `,` only as a thousands separator, never as a decimal comma (so `12,50` stays an error). If European-style decimal commas are needed, this check rejects them and the parser needs a locale decision.
- **Risk and way back:** Previously-crashing inputs now parse; previously-valid inputs are unchanged. Inputs like `1,2,3` that used to crash with `InvalidOperation` now raise `ValueError`. Any caller catching `InvalidOperation` would miss it. The only callers are in `shop/pricing.py`'s tests; nothing else calls `parse_price`. Revert is a `git checkout` of the two files.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → before the fix: `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, exit 1; after: `1200.50`, exit 0.
  - V2: `python3 -m unittest tests.test_pricing` before the fix → `FAILED (errors=3)` (the three new tests).
  - V3: `python3 -m unittest tests.test_pricing -v` after the fix → `Ran 7 tests … OK`.
  - V4: `python3 -m unittest discover -s tests -t .` after the fix → `Ran 7 tests … OK`.
  - V5: spot-check after the fix: `'1,200.50'→1200.50`, `'$1,000,000'→1000000`, `'12.50'→12.50`, `'$3'→3`, `' 1,234 '→1234`.
  - New tests, each failing on the old code (break: the pre-fix `parse_price`, which passes the comma through to `Decimal`):
    - `test_parses_thousands_separator` → `InvalidOperation` at `shop/pricing.py:7`.
    - `test_parses_dollar_sign_with_thousands_separator` → same error (I didn't capture its line separately; it's in the same run as V2).
    - `test_rejects_misplaced_thousands_separator` → `InvalidOperation` at `shop/pricing.py:7`, where `ValueError` was expected.
- **Reviewed:** none ran.
- **Unchecked:**
  - Other callers outside this repo, if any (I searched this repo only; `shop/cart.py` takes already-parsed `Decimal`s).
  - Inputs with other separators or currency symbols (e.g. `€`, spaces inside numbers, `1,200.5.0`) raise the usual `InvalidOperation` from `Decimal`, which I did not change.
  - Decimal-comma locales.
- **Suggestions:**
  - Wrap the `Decimal(cleaned)` call so all malformed input raises one error type with the offending text (rule 11). It prevents callers from needing to catch both `ValueError` and `InvalidOperation`.
  - Add a property-style test over generated strings so malformed grouping can't slip through.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..aaa6261 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of exactly three digits.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_GROUPED.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..27555d4 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,2,3")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
