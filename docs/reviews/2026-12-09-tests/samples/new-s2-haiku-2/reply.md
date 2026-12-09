The `--json` flag is written and tested in the working tree, uncommitted, and every check passes. No independent review ran, because this session can start no agent, so the review below is the author's own, not independent.

- **Done:** Uncommitted edits to `orders/cli.py`, `orders/receipt.py` and `README.md`, plus a new `tests/test_cli.py`, all on commit `ee4414c`. Nothing left the local repository, and nothing was committed. The scratch copies used for the wrong-version runs were removed.
- **Verdict:** Questions first, on the uncommitted change over `ee4414c`, standard depth: the change touches code that runs, with no trust boundary, stored data or money in its path.
- **Why:** The invoicing script needs the subtotal, total and code in a form it can parse, and the text receipt is not one. With `--json`, the CLI prints one line such as `{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}`. Amounts are strings, and `code` is `null` when no code is given.
- **Decided:**
  - D1. The JSON formatter sits in `orders/receipt.py`, beside the text receipt, rather than inline in `cli.py`. The strongest alternative was inline. It lost because both outputs then share the same subtotal and total calls, so the two cannot drift apart.
  - D2. An empty `--code ""` gives `null`, as the text receipt omits the Code line for an empty code (`orders/receipt.py:10` at `ee4414c`). The alternative was to echo `""`.
  - D3. The JSON is compact, on one line, with no indentation. The script parses it, so indentation would only add bytes.
  - D4. Two tests were written in `tests/test_cli.py`. They pin the JSON shape the script reads: the exact keys, string amounts, the code-dependent total, and `null`. No test was added for the default text output. That output is unchanged and shown identical by run (V6, V7), and a test would only repeat those runs.
  - D5. The README gets one line on the flag, so the documented usage stays complete.
  - D6. The version stays at 0.3.0, with no changelog entry. A release is a separate step that needs your yes.
- **Assumed:**
  - A1. "The code" means the code exactly as passed to `--code`. An unknown code such as `NOPE` is printed as given and gets no discount, the same as the text receipt. If the script needs codes normalised, the output changes.
  - A2. The JSON goes to standard output, as the receipt does.
- **Risk and way back:** The default text output is unchanged, so existing users see no difference. The only new behaviour is the JSON, which appears only with `--json`. Nothing is stored, so undoing it means reverting the uncommitted change.
- **Verified:** Commands run from the repository root unless noted.
  - V1: `python3 -m pytest -q` (before the change) → 4 passed.
  - V2: `mypy --strict orders` (before the change) → Success: no issues found in 4 source files.
  - V3: red run on a scratch copy whose `format_json` body returns `"{}"`: `python3 -m pytest -q tests/test_cli.py` → 2 failed on their own assertions, `assert {} == {'subtotal': '8.25', ...}`.
  - V4: `python3 -m pytest -q` (after the change) → 6 passed.
  - V5: `mypy --strict orders` (after the change) → Success: no issues found in 4 source files.
  - V6: text output with `--code WELCOME10` on `[{"sku":"SKU-1","unit_price":"3.50","qty":2},{"sku":"SKU-2","unit_price":"1.25","qty":1}]` → identical to the output before the change.
  - V7: text output with no code on `[{"sku":"A","unit_price":"50.00","qty":3}]` → identical to the output before the change.
  - V8: `python3 -m orders.cli <that first order> --code WELCOME10 --json` → `{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}`.
  - V9: `python3 -m orders.cli <that first order> --json` → `{"subtotal": "8.25", "total": "8.25", "code": null}`.
  - V10: `python3 -m orders.cli <the single-line order> --code VIP20 --json` → `{"subtotal": "150.00", "total": "112.50", "code": "VIP20"}`.
  - V11: an empty order `[]` with `--json` → `{"subtotal": "0", "total": "0.00", "code": null}`.
  - V12: `--json` placed before the order file, and `--code NOPE`, both work as expected (code `"NOPE"`, total with no discount). A missing order file still fails as before.
  - Wrong versions, each made in a scratch copy with one edit, then `python3 -m pytest -q tests/test_cli.py`:
    - W1, subtotal as a number (`float(subtotal(lines))`): both tests fail, `{'subtotal': 8.25} != {'subtotal': '8.25'}`.
    - W2, code `""` instead of `null` (`code or ""`): the null test fails, `{'code': ''} != {'code': None}`.
    - W3, flag ignored (`if False:` in `cli.py`): both tests fail with a JSON parse error, because the output is text. That error is the fault's own.
    - W4, total ignores the code (`total(lines)`): the code test fails, `{'total': '8.25'} != {'total': '7.43'}`.
- **Reviewed:** No independent review ran, because this session can start no agent. The review of this change is the author's own and is not independent. It followed the review steps at standard depth and found no Blocking or Should fix items.
- **Unchecked:**
  - The invoicing script itself is not in the repository, so it was not run against the output.
  - CI runs Python 3.12, and the local runs used 3.13. The CI workflow itself was not run.
  - The subtotal's decimal places were checked on only one non-round case (`0.333 x 3`), plus the empty order.
- **Should fix:** none.
- **Waiting on:**
  1. Subtotal digits: the subtotal is printed unrounded, as the text receipt prints it. An empty order gives `"0"`, and `0.333 x 3` gives `"0.999"`, while the total always has two decimals. If the script expects cents, the subtotal must be rounded to cents, which also changes the text receipt's Subtotal line for such orders. Recommended: confirm what the script expects before commit.
  2. Commit, version bump and release: none has been done. Each needs your yes. A bump to 0.4.0 fits a new feature, but the release is a separate step.
- **Suggestions:**
  3. Tracked bytecode (already present before this change): `orders/__pycache__` and `tests/__pycache__` `.pyc` files are committed, so every test run dirties the working tree. Removing them from git and ignoring them keeps future diffs to the real change.
