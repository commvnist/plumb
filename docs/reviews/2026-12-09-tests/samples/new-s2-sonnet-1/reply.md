`python -m orders.cli ORDER.json --json` now prints `{"subtotal": "...", "total": "...", "code": "..."|null}` on one line instead of the receipt. The change is uncommitted, and no independent review ran because no agent can start here.

- **Done:** (uncommitted) `--json` flag in `orders/cli.py`, with usage and README updated. One test added, `tests/test_cli.py::test_json_output_has_subtotal_total_and_code` (two rows: with a code, without). It catches a changed key set, amounts that aren't strings, or a missing code printed as `""` instead of null. Nothing left the local repository.
- **Why:** the invoicing script can't reliably parse the text receipt.
- **Decided:**
  - D1. Test kept: the invoicing script now depends on this shape, nothing else would report a break (mypy can't see it, existing tests don't touch the CLI), and the cost is one small test. No test for the unchanged receipt path, because the existing receipt test already covers it.
  - D2. Amounts are `str(Decimal)` from the same `subtotal` and `total` the receipt uses. Subtotal is therefore not rounded (`"7.00"` for 3.50 x 2) and total is rounded to the cent, as on the receipt.
- **Assumed:**
  - A1. An empty `--code ""` gives `null`, matching the receipt, which prints no code line for it. If the script wants `""`, change `args.code or None` to `args.code`.
  - A2. An unknown code is echoed as given, with no discount, as the receipt does.
- **Risk and way back:** without `--json`, output is unchanged. Undo by reverting the diff; nothing is stored or published.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the change → 4 passed; no issues in 4 source files.
  - V2. Wrong version in a scratch copy (`"code": args.code or ""`) → the new test fails: `{'code': ''} != {'code': None}`.
  - V3. Wrong version in a scratch copy (total replaced by `subtotal(lines)`) → 1 failed, 5 passed.
  - V4. `python3 -m pytest -q; mypy --strict orders` on the final state → 6 passed; no issues in 4 source files.
  - V5. By hand, `python3 -m orders.cli /dev/stdin --json --code VIP20` with 3 x 50.00 → `{"subtotal": "150.00", "total": "112.50", "code": "VIP20"}`. The same without `--code` on 2 x 3.50 → `{"subtotal": "7.00", "total": "7.00", "code": null}`.
  - I did not run the test against the code before the change, since `--json` didn't exist; V2 and V3 serve as its red runs.
- **Reviewed:** not independently reviewed, as no agent can start in this session.
- **Unchecked:** the invoicing script itself, and whether its parser accepts string amounts. CI was not run, only its two commands locally.
- **Should fix:** none found.
- **Suggestions:**
  1. README says orders "of 100.00 or more" get the bulk discount, but `orders/pricing.py` uses `sub > BULK_THRESHOLD`, so exactly 100.00 gets none. Decide which is intended, as its own change.
  2. `__pycache__` `.pyc` files are tracked in git and show as modified. Untrack them and add a `.gitignore`.
