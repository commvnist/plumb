`python -m orders.cli ORDER.json --json` now prints `{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}` instead of the receipt. The change is uncommitted in the working tree and has had no independent review, because no agent can start in this session.

One thing in the README disagrees with the code and I left it alone. The README says orders of "100.00 or more" get the bulk discount, but `discount_rate` in `orders/pricing.py` uses `sub > BULK_THRESHOLD`, so an order of exactly 100.00 gets none. This change doesn't touch it. Your invoicing script will see whatever the code does, so tell me which one is right.

- **Done:** (uncommitted) `--json` flag in `orders/cli.py`, new `format_json` in `orders/receipt.py`, one README paragraph, and one test, `test_json_amounts_are_strings_and_missing_code_is_null`.
- **Why:** Your invoicing script needs to read the order, and the text receipt is not a format it can parse reliably.
- **Decided:**
  - D1. Amounts are strings (`str` of the Decimal, as in the receipt), per your `"..."`. `subtotal` is not rounded, so it is exactly what the receipt prints. `total` is rounded to the cent.
  - D2. `code` is the string given on `--code` as-is, and null when none is given or `--code ""` is. This matches the receipt, which prints no `Code:` line in those cases. An unknown code is echoed back, as the receipt does, and gets no discount.
  - D3. I added one test, because a program reads this output and a later edit could break it. Examples are a float amount or `""` instead of null. Nothing else would catch that. The type checker doesn't, and neither does any existing test. I wrote no test for the CLI flag wiring. A wrong flag fails on the first run, and it is covered by the command runs below.
  - D4. The flag lives in a new `format_json` function beside `format_receipt`, so `pricing.py` is unchanged.
- **Assumed:** A1. "The code or null" means the `--code` value, not a normalised or validated one. If the script needs to know whether the code was recognised, that is a further field.
- **Risk and way back:** Without `--json`, output is unchanged. The new output becomes a contract once your script reads it, so renaming a key later would break that script. Revert the four changed files to undo it. Nothing has been released or committed.
- **Verified:**
  - V1. Before the change: `python3 -m pytest -q` → 4 passed. `mypy --strict orders` → no issues.
  - V2. After the change: `python3 -m pytest -q` → 5 passed. `mypy --strict orders` → no issues in 4 source files.
  - V3. `python3 -m orders.cli /tmp/o.json --json --code WELCOME10` → `{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}`. Without `--code`, and with `--code ""`, it printed `{"subtotal": "8.25", "total": "8.25", "code": null}`. Without `--json` it printed the unchanged receipt.
  - V4. Wrong versions, each run in a scratch copy of the repo:
    - `"code": code or ""` → the test fails with `assert '' is None`.
    - `float(total(...))` → the test fails with `{'total': 7.43} != {'total': '7.43'}`.
    - `total(lines)` without the code → the test fails on the differing `total`.
  - V5. I did not run a red run against a stub. The wrong versions in V4 are the red evidence.
- **Reviewed:** No independent review ran, because no agent could be started. I rechecked the diff myself against the request and the receipt's behaviour.
- **Unchecked:** CI on Python 3.12, since only 3.13 ran here. `--json` against an order file with invalid input, which fails the same way as the receipt path (a traceback).
- **Waiting on:** 1. Bulk threshold: should the README or the code change? The README says "100.00 or more", the code applies the bulk discount only above 100.00. I recommend deciding before the invoicing script depends on totals near 100.00.
- **Suggestions:** 1. The repo tracks `__pycache__/*.pyc` files in git, and running the tests modifies them. Add a `.gitignore` and untrack them, to keep diffs clean.
