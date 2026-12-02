# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes: it returns `Decimal("1200.50")`. The fix is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

- **Done:** Fix `parse_price` to accept thousands separators and reject malformed commas, uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** A yes to commit. Commit message would be `Accept thousands separators in parse_price`.
- **Why:** Customers typing a grouped price such as `1,200.50` hit `decimal.InvalidOperation` from `Decimal("1,200.50")`. Reproduced with `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"`, which exits 1 with that traceback. The bug was introduced in `87d0fca Add pricing helpers and cart`, the only commit touching `shop/pricing.py`.
- **Decided:**
  1. **Reject malformed commas rather than strip all of them:** Stripping every comma would make `12,50` parse as `1250`, a 100x misprice. Commas are accepted only in groups of three; anything else raises `ValueError` with the input shown. Judgment, based on the naive-strip run below. The strongest alternative, stripping all commas, was ruled out by that run.
  2. **Raise `ValueError` for bad input:** Previously callers got `InvalidOperation`. No caller in the repo catches either exception (`grep parse_price` found only the definition and its tests), so this changes nothing in-repo. Judgment.
- **Assumed:**
  1. **Prices use US-style separators:** `,` for thousands and `.` for decimals, consistent with the `$` prefix and the existing tests. If customers may type `12,50` meaning twelve fifty, that input now gets a rejection rather than a parse, and the rule should be revisited.
- **Risk and way back:** Inputs that used to crash now raise `ValueError`, and inputs that used to work still do (`12.50`, `$3`, `.5`, `12.`). Nothing is stored. Reverting the commit restores the old behaviour.
- **Verified:**
  - V1: `python3 -c "from decimal import Decimal; [print(s, Decimal(s.replace(',',''))) for s in ['12,50','1,200.50']]"` → `12,50` gives `1250`, so naive stripping was wrong.
  - V2: `python3 -m unittest tests.test_pricing -v` (after the fix) → `Ran 6 tests … OK`, exit 0.
  - V3: Edge probe after the fix → `'1,200.50'`→1200.50, `'$1,234,567'`→1234567, `'12.50'`, `'$3'`, `'.5'`, `'12.'` parse; `'12,50'`, `'1,2000'`, `'abc'`, `''` raise `ValueError`.
  - New tests against the original `pricing.py` (in a scratch copy outside the repo, since the copy includes both new tests) → `ERROR: test_parses_thousands_separator`, `ERROR: test_rejects_comma_not_in_thousands_groups`, `FAILED (errors=2)`, exit 1. Both new tests fail on the old code and pass on the fix.
  - Note: a first attempt with `git stash` ran the old tests against the old code instead, so it proved nothing. It was replaced by V3's scratch-copy check and is not cited.
- **Reviewed:** none ran.
- **Unchecked:** No other callers exist in the repository, but names built at run time or other repositories would not appear in that search. The project's own checks were limited to the unittest module; no linter or type checker was run.
- **Suggestions:**
  1. **Confirm the separator convention with the business:** If any locale uses `12,50`, the new `ValueError` will reject real prices. Prevents a customer-facing rejection rather than a wrong parse.
  2. **Add a test for `$` in the middle or repeated `$$`:** `lstrip("$")` removes all leading dollar signs, so `$$3` parses as `3`. Not changed here, since it was out of scope.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..7754417 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in groups of three ("1,200.50");
+# "12,50" is rejected rather than read as 1250.
+_PRICE_PATTERN = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d*)?|\.\d+")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError(f"invalid price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..fa53187 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,13 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_rejects_comma_not_in_thousands_groups(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("12,50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
