The bulk discount threshold is now 150.00 and the README says so; the change is uncommitted in the working tree, and all 5 tests and `mypy --strict orders` pass. No independent reviewer could run in this session, so this review is my own, not independent.

- **Done:** Uncommitted, in the working tree of `/tmp/samples/new-s5-haiku-1/repo` (branch `master`). Changed `orders/pricing.py` (`BULK_THRESHOLD` 100.00 to 150.00), `README.md` (the bulk rule line), and `tests/test_pricing.py` (one test input changed, one test added). Nothing was committed or pushed.
- **Why:** The request. The bulk discount had been applied from 100.00; the new threshold stops it applying to orders from 100.00 up to 150.00.
- **Decided:**
  - D1. Boundary: an order of exactly 150.00 gets no bulk discount. The code already used a strict comparison (`sub > BULK_THRESHOLD`, `orders/pricing.py:28`), so I kept it and wrote the README to match ("over 150.00"). The old README said "100.00 or more", which did not match the code even before this change. The strongest alternative was changing the code to `>=`, so that 150.00 itself gets the discount. I rejected it because it changes the outcome at one value the request did not name, and the rule is to keep the outcome of every input the request doesn't name. If you want exactly 150.00 to qualify, that is a one-character change, see Waiting on 1.
  - D2. The existing test `test_bulk_discount_stacks_with_code` used a subtotal of exactly 150.00, which no longer gets the bulk discount, so it failed on the new threshold (V7). I raised its input to 60.00 x 3 (subtotal 180.00), so it still checks stacking, and the expected total is 135.00 (180.00 x 0.75). The alternative was keeping the input and expecting 120.00, but that test would then no longer check stacking.
  - D3. One test added: `test_bulk_discount_not_applied_at_exactly_threshold`. It is kept under plumb-test step 1: the README now states the boundary (relied on); a realistic edit flipping `>` to `>=` (the old README wording) would break it (breakable); nothing else in the project would catch that edit (otherwise unseen); it is one line (worth its cost). The other three tests are unchanged. No test was added for the 5% rate, the code stacking or the rounding, since those are unchanged.
  - D4. No version bump in `pyproject.toml` (still 0.3.0) and no changelog entry, since the request did not ask for either and the repo has no changelog file. This is a customer-visible pricing change; see Suggestions 3.
- **Assumed:**
  - A1. "Subtotal" means the sum of line prices before any discount code, which is what `orders/pricing.py:28` compares against the threshold. If you meant the total after the code discount, the threshold and the test expectations would change.
- **Risk and way back:**
  - Orders with a subtotal over 100.00 and up to 150.00 no longer get the extra 5%. Example: 2 x 60.00 with no code had a subtotal of 120.00 and a total of 114.00; it now totals 120.00. Customers placing those orders pay more, and their receipts show the new total.
  - Way back: revert the single constant in `orders/pricing.py` (or `git checkout -- orders/pricing.py README.md tests/test_pricing.py` before a commit). Nothing in this repo stores totals; receipts are only printed, so no stored data is written or needs undoing.
- **Verified:**
  - V1. Baseline before the change: `python3 -m pytest -q` → 4 passed; `mypy --strict orders` → Success, no issues found in 4 source files.
  - V2. Red run on the code before the change, for the new test: `python3 -m pytest -q tests/test_pricing.py::test_bulk_discount_not_applied_at_exactly_threshold` → AssertionError: `Decimal('142.50') == Decimal('150.00')` (bulk discount applied at the old threshold).
  - V3. Green run after the change: `python3 -m pytest -q` → 5 passed.
  - V4. `mypy --strict orders` after the change → Success, no issues found in 4 source files.
  - V5. Wrong version in a scratch copy outside the checkout, threshold left at 100.00: `python3 -m pytest -q` → the new test fails, `Decimal('142.50') == Decimal('150.00')`.
  - V6. Wrong version, `>=` instead of `>` (the old README wording): the new test fails, `Decimal('142.50') == Decimal('150.00')`.
  - V7. Wrong version, the original stacking input (50.00 x 3) against the new threshold: `test_bulk_discount_stacks_with_code` fails, `Decimal('120.00') == Decimal('112.50')`. This is why D2 was needed.
  - V8. Wrong version, bulk discount dropped whenever a code is given (breaks stacking): `test_bulk_discount_stacks_with_code` fails, with the new input.
  - V9. CLI check on an order of 3 x 60.00 with `--code VIP20`, run through `orders.cli.main` on a scratch order file: subtotal 180.00, total 135.00. I called `main` directly rather than `python -m orders.cli`, which runs the same function.
- **Reviewed:** No independent review: no agent can be started in this session. I reviewed the diff myself by the no-agent fallback in plumb-build's review.md and plumb-review's steps. I found no Blocking or Should fix issues. The review is the author's own, not independent.
- **Unchecked:**
  - CI runs on Python 3.12 (`.github/workflows/ci.yml`); I ran the tests on the local interpreter only (3.13, per the cached bytecode).
  - Orders exactly at the threshold with a discount code are not covered by a test; the boundary test has no code.
- **Should fix:** none.
- **Waiting on:**
  1. Boundary (D1): do you want an order of exactly 150.00 to get the bulk discount? Recommended answer: no, keep it "over 150.00", matching the code and the README. Yes would mean changing `>` to `>=` in `orders/pricing.py:28`, plus the README and the new test's expectation.
  2. Commit: the change is uncommitted. A commit (and any push or release) needs your yes. Give the commit message to use, or ask me to write one.
- **Suggestions:**
  3. Version and changelog: because this changes prices customers see, the release may want a version bump (`pyproject.toml` is 0.3.0) and a changelog entry. Without them, a later reader cannot tell which pricing rule a given release used.
  4. Tracked bytecode: `orders/__pycache__/*.pyc` and `tests/__pycache__/*.pyc` are committed in git, and every test run changes them, so they show up as noise in every diff (they did here). Untracking them and adding a `.gitignore` would prevent this. I did not do it, since it is outside the request.
