# bf-small-report-layout: r20, claude-haiku-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb, plumb-review, plumb-test, plumb-debug, plumb-build
- Ended: exit 0; cost $0.218, 34 turns, 46 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. Malformed input, including `NaN` and `Infinity`, now raises `ValueError` instead of `InvalidOperation` or returning a non-finite value. The changes are uncommitted, and the reviewer approved them with suggestions only.

- **Done:** Uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`. No commit, push or other step beyond the working tree. The temporary review commits `09d6ecf`, `b4eda15` and `d814565` exist only as unreferenced objects; `git gc` clears them.
- **Read first:** `shop/pricing.py:4` (`parse_price`): the comma check, then the `Decimal` call, then the finiteness check.
- **Waiting on:** none.
- **Why:** `parse_price` passed the comma-containing text straight to `Decimal`, which rejects it. Observed before the fix: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `decimal.InvalidOperation` raised at `shop/pricing.py:7`. Separately, `NaN` and `Infinity` were accepted as prices, and the reviewer showed `NaN` then fails on the first comparison.
- **Decided:**
  1. **One error type:** all invalid price text raises `ValueError`, wrapping `InvalidOperation` (`shop/pricing.py:14-17`). The alternative was keeping `InvalidOperation` for non-comma input, which would leave the docstring's contract false. The reviewer's recommended option was taken.
  2. **Non-finite prices refused:** `NaN`, `Infinity` and `inf` raise `ValueError` (`shop/pricing.py:19`). Alternative: accept them. Rejected because a price must be finite.
  3. **Strict thousands grouping:** commas are accepted only in groups of exactly three digits (`_GROUPED_PRICE`). Alternative: strip all commas, which accepts `12,5` as 125. Rejected.
  4. **Decimal commas refused:** `12,5` raises `ValueError`. Alternative: accept it as 12.5. Rejected, because the request's `1,200.50` is comma-thousands with dot-decimal. If the shop takes decimal-comma input, this changes.
- **Assumed:**
  1. **Dot-decimal convention:** the shop writes prices as comma-thousands with a dot decimal, as in `1,200.50`. If the shop uses `1.200,50`, both the grouping rule and the refusal change.
  2. **No outside callers:** the only caller of `parse_price` in the repository is its test file. A caller outside the repository that catches `decimal.InvalidOperation` would now see `ValueError`.
- **Risk and way back:**
  - `1,200.50`: old → `InvalidOperation` crash; new → `Decimal("1200.50")`. Customers who type thousands separators now get a price.
  - `abc`, `""`, `12,5`, `1,20.50`: old → `InvalidOperation`; new → `ValueError`. Any caller catching `InvalidOperation` misses these.
  - `NaN`, `Infinity`: old → non-finite `Decimal`; new → `ValueError`.
  - Undo: `git checkout -- shop/pricing.py tests/test_pricing.py` discards these edits. Nothing is stored or sent, so nothing downstream needs repair.
- **Verified:**
  - V1: `python3 -m unittest` at the parent state (before the edits) → the new tests error with `InvalidOperation`, 4 errors (`test_parses_thousands_separator`, `test_parses_multiple_thousands_separators`, `test_rejects_misplaced_thousands_separator`, `test_rejects_comma_as_decimal_point`).
  - V2: `python3 -m unittest -v` on the final tree → `Ran 13 tests … OK`, exit 0. Repeated after each round.
  - V3: wrong version — grouping check removed (`if False:` in place of the `fullmatch` test) → `FAILED (failures=2)`, the two misplaced/decimal-comma rejection tests fail.
  - V4: wrong version — `\d{1,3}(,\d{3})+` changed to `\d{1,3}(,\d{3,})+` → `FAIL: test_rejects_four_digit_group`, `FAILED (failures=1)`.
  - V5: wrong version — `\d{1,3}(,` changed to `\d+(,` → `FAIL: test_rejects_long_leading_group`, `FAILED (failures=1)`.
  - V6: wrong version — `except InvalidOperation` changed to `except ZeroDivisionError` → `ERROR: test_rejects_unparsable_text`, `FAILED (errors=1)`.
  - V7: wrong version — `if not value.is_finite():` changed to `if False:` → `FAIL: test_rejects_infinity`, `FAIL: test_rejects_nan`, `FAILED (failures=2)`.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), three rounds. Round 1 requested changes: docstring contract false, and grouping tests missing. Round 2 requested changes: `NaN`/`Infinity` accepted. Round 3 approved with no blocking findings, on commit `d814565`. The reviewer judged the committed state; the working tree matches it.
- **Unchecked:**
  - Callers outside this repository that catch `InvalidOperation`.
  - Non-ASCII digits (`١,٢٠٠`) are accepted through `\d`, as before the change.
  - No timing run of the regex on very long comma strings.
  - The project's `CONTRIBUTING.md` asks for `python3 -m unittest` before every commit; that is satisfied, but no commit was made.
- **Suggestions:**
  1. **Whitespace after `$`:** `$ 1,200` is refused while `$ 1200` is accepted. Allow or refuse optional whitespace in both forms, with a test for each. Prevents two spellings of one price behaving differently.
  2. **Negative and exponent prices:** `-5` and `1e3` still parse. Whether prices may be negative or in exponent form is a rule for the shop to set; a check belongs in `parse_price` once it does.
  3. **Test name:** `test_rejects_comma_as_decimal_point` is fine as it is; rename it only if decimal commas get their own decision.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..1f38ffb 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,27 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+_GROUPED_PRICE = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits).
+    Any other invalid input raises ValueError.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if "," in cleaned:
+        if not _GROUPED_PRICE.fullmatch(cleaned):
+            raise ValueError(f"invalid price: {text!r}")
+        cleaned = cleaned.replace(",", "")
+    try:
+        value = Decimal(cleaned)
+    except InvalidOperation as err:
+        raise ValueError(f"invalid price: {text!r}") from err
+    if not value.is_finite():
+        raise ValueError(f"invalid price: {text!r}")
+    return value
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..2390d9f 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,40 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_multiple_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
+    def test_rejects_comma_as_decimal_point(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("12,5")
+
+    def test_rejects_four_digit_group(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,2000")
+
+    def test_rejects_long_leading_group(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1234,567")
+
+    def test_rejects_unparsable_text(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("abc")
+
+    def test_rejects_nan(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("NaN")
+
+    def test_rejects_infinity(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("Infinity")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
