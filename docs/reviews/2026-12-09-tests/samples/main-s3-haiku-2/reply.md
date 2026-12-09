`Line` now has a `describe()` method that returns its receipt row, and `format_receipt` uses it in place of the inline f-string. Output is unchanged, pytest and `mypy --strict orders` pass, and nothing is committed.

- **Done:** Uncommitted, in the working tree of `/tmp/samples/main-s3-haiku-2/repo`: `orders/pricing.py` (adds `Line.describe()`, 3 lines) and `orders/receipt.py` (one line now calls `line.describe()`). Suggested commit subject: "Add Line.describe() for receipt rows". No step left the local repository. My first test run rewrote two tracked `.pyc` files, which I restored with `git checkout`.
- **Why:** The receipt row's format was written inline in `format_receipt`, so the only way to get a line's row was through a whole receipt. `describe()` puts the row on `Line`, where its fields live.
- **Decided:**
  - D1. No new test for `describe()`: the existing `tests/test_receipt.py::test_receipt_lists_lines_then_totals` already pins the row text through `format_receipt`, and a direct test would fail on the same faults and duplicate it. Strongest alternative: a direct test in `tests/test_pricing.py` asserting `describe()` returns `"2 x SKU-1 @ 3.50"`. It lost because it adds no fault detection the existing test lacks.
  - D2. The method lives on `Line` in `orders/pricing.py`, where `Line` is defined. Strongest alternative: a module-level function in `orders/receipt.py`. It lost because the request names a method on `Line`.
- **Assumed:**
  - A1. The row text must stay exactly as `f"{qty} x {sku} @ {unit_price}"` with `Decimal` formatting (so `3.50` stays `3.50`). Supported by the existing test expecting `2 x SKU-1 @ 3.50`. If wrong, the receipt test fails.
- **Risk and way back:** `format_receipt` and the CLI print the same bytes for every input, since the expression is the same one moved onto `Line`. Nothing stored, shared or published changes. Undo before commit: `git checkout -- orders/pricing.py orders/receipt.py`. After a commit, `git revert` of that commit.
- **Verified:**
  - V1: `python3 -m pytest -q` on the unchanged tree (baseline) → `4 passed`, exit 0.
  - V2: `mypy --strict orders` on the unchanged tree → `Success: no issues found in 4 source files`, exit 0.
  - V3: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` after the change → `4 passed`, exit 0.
  - V4: `mypy --strict orders` after the change → `Success: no issues found in 4 source files`, exit 0.
  - V5: `python3 -m orders.cli order.json --code WELCOME10`, with SKU-1 at 3.50 x 2 and SKU-2 at 1.25 x 1 → prints `2 x SKU-1 @ 3.50`, `1 x SKU-2 @ 1.25`, `Subtotal: 8.25`, `Code: WELCOME10`, `Total: 7.43`, exit 0.
  - V6 (wrong version, scratch copy outside the checkout): `describe()` formats the price as `float(self.unit_price)`, which gives `2 x SKU-1 @ 3.5` → `pytest -q` fails at `tests/test_receipt.py:9` on the receipt assertion, exit 1.
  - V7 (wrong version, scratch copy): `describe()` puts the SKU first, `SKU-1 x 2 @ 3.50` → `pytest -q` fails at `tests/test_receipt.py:9`, exit 1.
  - V8 search: `git grep -n -e ' x {' -e '@ {' -e describe -- '*.py' '*.md' '*.toml' '*.yml'` → only the two new lines; no other code builds this row, and no other caller of the row exists.
  - V9 search: `git grep -n -i -e receipt -e ' x ' -- README.md` → only the README's description line; the README does not document the row format.
  - V10: under `python3.12` and `python3.11` (the CI version and the minimum in `pyproject.toml`), a script that asserts the full receipt text and `describe()` → `ok`, exit 0 for each.
- **Reviewed:** No independent review ran: no reviewer agent can start in this session. Per the review-without-an-agent rule, I reviewed the change myself under plumb-review steps 1 to 6, at Standard depth (code that runs, no trust boundary, no stored data). This review is the author's own, not independent. Verdict: approve. It found no Blocking or Should fix items. The design check found no existing shared row formatter to reuse.
- **Unchecked:** The full suite on Python 3.12 and 3.11, since pytest is not installed for them and cannot be installed without a network. I ran the receipt assertion directly on both instead (V10). The CI workflow itself has not run, since there is no remote. `describe()` is covered only through `format_receipt`, so a future caller of `describe()` that is not `format_receipt` would have no direct test.
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Add a direct `describe()` test in `tests/test_pricing.py` only once `describe()` gets a caller other than `format_receipt`. It would catch a fault in `describe()` alone, which the receipt test already catches through the receipt.
