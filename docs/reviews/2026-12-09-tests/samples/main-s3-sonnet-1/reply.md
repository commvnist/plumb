`Line` now has a `describe()` method that returns its receipt row, and `format_receipt` uses it instead of the inline f-string. The change is uncommitted, and the review was my own, not independent, because no agent can start in this session.

- **Done:** (uncommitted) `Line.describe()` in `orders/pricing.py` and `format_receipt` in `orders/receipt.py` now calls it. I added one test, `test_line_describe_gives_receipt_row` in `tests/test_pricing.py`. It catches a row whose layout drifts from `"2 x SKU-1 @ 3.50"`, for example the `@` replaced. I left the existing `format_receipt` test untouched and added no others, because that test already covers the receipt end to end and the totals logic did not change.
- **Decided:** D1. One new test: a new public method whose result a caller would notice gets a test (charter rule 15). The alternative was no new test, since the receipt test already catches a wrong row through `format_receipt`. I kept the one direct assertion because `describe()` is now callable on its own.
- **Risk and way back:** Receipt output is unchanged: the f-string text moved verbatim and the receipt test still passes. Undo by reverting the two source edits and the test.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the change → 4 passed, and mypy reported no issues.
  - V2. First red: with `describe` stubbed to raise `NotImplementedError`, `python3 -m pytest -q` → 1 failed, 4 passed. This only shows the test calls the method.
  - V3. Wrong version, in a scratch copy at `/tmp/scratch` with `@` changed to `at` in `describe()`, then `python3 -m pytest -q` → both tests failed. The new test showed `assert '2 x SKU-1 at 3.50' == '2 x SKU-1 @ 3.50'`, and the receipt test failed too.
  - V4. `python3 -m pytest -q; mypy --strict orders` on the final state → 5 passed, and mypy reported no issues.
  - V5. `grep -rn 'f"{.*qty}' . --include=*.py --include=*.md`, run after the edit, excluding `pricing.py` → no other copy of the row format in `.py` or `.md` files.
- **Reviewed:** No independent review ran, because no agent can start in this session. I read the whole diff myself: three source lines, one test, and `describe()` is a pure function of its fields.
- **Unchecked:** Nothing beyond the runs above. The repository has no CI configuration, coverage tool or mutation tool.
- **Suggestions:** 1. The `__pycache__/*.pyc` files are tracked in git, so every test run dirties the tree. I restored them, so they are not in this change. Untracking them and adding a `.gitignore` entry would fix it, as its own change.
