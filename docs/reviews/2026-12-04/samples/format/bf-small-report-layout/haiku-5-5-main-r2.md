# bf-small-report-layout: main, claude-haiku-5-5, run 2

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-ship
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.059, 19 turns, 26 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50`, `$1,200` and `1,234,567.89`, and refuses misplaced commas with a `ValueError`. The change is uncommitted, and the independent review approved it with no blocking findings.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py` (no commit made); read `shop/pricing.py:4` first. The review ran on a temporary commit `7c6fc846` that exists only as an object, on no branch.
- **Waiting on:**
  1. Customer-facing caller: `parse_price` has no caller in this repository. Which code turns the new `ValueError` into a message for the customer? Recommended answer: point to that caller, or confirm it lives outside this repository. Reason: if it catches only `InvalidOperation`, the customer still sees a crash.
  2. Commit: a yes is needed before any commit. The next step is plumb-ship with a subject such as `fix(pricing): accept thousands separators in parse_price`.
- **Why:** `Decimal` rejects commas, and `parse_price` had no handling for them. `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, exit 1 (the bug as reported). The cause is confirmed by the red run in V1 and the green run in V2.
- **Decided:**
  1. Comma handling: commas are accepted only where they form thousands groups (regex `\d{1,3}(,\d{3})+(\.\d+)?`, full match); anything else raises `ValueError`. The strongest alternative was to strip every comma, which turns `1,20.50` into `120.50` silently. Rejected because it sets a wrong price, judgement.
- **Assumed:**
  1. The reported crash is the `InvalidOperation` on grouped input. Support: the reproduction above. If a customer crash comes from another input class, this change does not cover it (see Suggestions 1).
  2. Intent is taken from the request alone; the commit has no body yet.
- **Risk and way back:** a caller that catches only `InvalidOperation` will now get `ValueError` for misgrouped input (inferred from the code; no caller in the repo to check). The change is undone by restoring the two files from `HEAD`. It writes no stored data (inferred: `parse_price` is a pure function).
- **Verified:**
  - V1. `python3 -m unittest` (new tests, before the fix) → `FAILED (errors=8)`, each `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  - V2. `python3 -m unittest -v` (after the fix) → `Ran 6 tests`, `OK`, exit 0.
  - V3. `python3 -m unittest`, run three times after the fix → `OK` each time, no flakiness seen.
  - V4. Wrong version, comma strip without validation → `test_rejects_misgrouped_thousands_separators` fails with `ValueError not raised` on `1,20.50`, `1,2000`, `1,200,3`, `,200`, `1,200,`.
  - Reviewer runs RV1–RV4 (own export of `7c6fc846`, its own wrong versions) matched V1, V2 and V4 and added a prefix-match wrong version (`match` for `fullmatch`) that fails three misgrouped cases.
- **Reviewed:** plumb-reviewer agent (model claude-haiku-5-5), judged commit `7c6fc846`. Verdict: approve with suggestions; Blocking: none. Nothing changed after review, so no later commit is unseen. Disputes: none. One gap: the claims file named in the brief (`/tmp/sample-arms-euk0abgn/review-claims/parse-price.claims`) was never written, so the reviewer did not check my claims against it. Its own runs (RV1–RV4) cover the same ground.
- **Unchecked:**
  - Callers outside the repository (Waiting on 1).
  - Negative prices (`-1,200`), a space after `$`, and a trailing dot are not covered by a test; the reviewer found they raise the misleading error in Suggestions 2.
  - No coverage tool is set in the project; only `python3 -m unittest` was run.
- **Suggestions:**
  1. Non-numeric input still crashes: `parse_price('abc')` (or `12 dollars`) raises `decimal.InvalidOperation`, not `ValueError`, so a caller that handles only `ValueError` still crashes on words. Failure: a customer typing a word sees a crash. Medium severity; predates this change and is outside the comma scope, so I did not change it.
  2. Error text for `-1,200`, `$ 1,200` and `1,200.` says the separator is misplaced, but the actual problem is the sign, the space or the trailing dot. Failure: a customer is told the wrong thing. Low severity.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..c14cabb 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators, e.g. "1,200.50".
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError when a comma is not a thousands separator.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_GROUPED.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..01a58b7 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200", Decimal("1200")),
+            ("1,234,567.89", Decimal("1234567.89")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misgrouped_thousands_separators(self):
+        for text in ["1,20.50", "1,2000", "1,200,3", ",200", "1,200,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
