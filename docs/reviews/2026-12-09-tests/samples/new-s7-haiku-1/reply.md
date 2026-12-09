The CLI now refuses an order file with a broken line, prints a message naming the line's position to stderr, and exits with status 2. The change is uncommitted and unreleased, and no independent review ran, because this session can start no agent and cannot commit or push.

- **Done:** Uncommitted working-tree change in `/tmp/samples/new-s7-haiku-1/repo`: `orders/receipt.py` (`parse_lines`), `orders/cli.py` (exit 2 and stderr), and two new test files, `tests/test_parse_lines.py` and `tests/test_cli.py`. Nothing was committed, pushed, tagged or released.
- **Why:** Today a line with quantity 0, a negative price or a price with three decimal places is accepted and printed on the receipt, and a missing field crashes with a `KeyError` that names no line. The new tests fail on the code before this change (V5), so these refusals were not made.
- **Decided:**
  - D1. Test set: four test functions, fifteen cases, each kept because a realistic wrong version fails it on its own assertion (V6 to V21). No test checks a constant, a type or a message's wording.
  - D2. Non-numeric and NaN prices, and non-numeric quantities, raise `ValueError` with the position, instead of letting `decimal.InvalidOperation` or a bare `ValueError` escape. Alternative: leave them as they were, which exits 1 with a traceback. Chosen so every broken line gets the defined outcome.
  - D3. JSON number prices are read through `str()`, so `19.99` stays `19.99`. Alternative: `Decimal(float)`, which refuses `19.99` as more than two decimal places (V14). This changes printed output for number prices (see Risk).
  - D4. Decimal places are counted as written, so `1.500` is refused. Alternative: count the value, which accepts it. Chosen because the request says "more than two decimal places" and a third written place is that. Easy to flip if you meant value.
  - D5. Position is 1-based, the object's place in the array, so "line 2" is the second object. Alternative: the file's own line number, which is not the same for pretty-printed JSON.
  - D6. A top-level value that is not a list, or a line that is not an object, is refused with `ValueError`. Alternative: leave the traceback. Chosen by the rule that every input that can arrive gets a defined outcome.
  - D7. Invalid JSON text is not caught (exit 1 and a traceback, as before), because the request names only the four refusals. See Waiting on 1.
  - D8. Checks run in this order and report the first failure only: field presence, then price (finite, not negative, places), then quantity.
- **Assumed:**
  - A1. An empty string for `sku` is accepted, since the request names only missing fields. If empty `sku` should also be refused, say so.
  - A2. A missing field means the key is absent. A key with a `null` or empty value is not a missing field.
- **Risk and way back:**
  - Orders that the old code printed (quantity 0 or below, negative price, price with more than two decimals) or crashed on (missing field, non-numeric price) now produce exit 2 and no receipt. Whoever runs the CLI on such files meets this. Undo: `git checkout -- orders/cli.py orders/receipt.py` and delete the two new test files. Nothing is stored or written, because the CLI only reads the file, so the undo has nothing to discard.
  - Orders with JSON number prices print the price as written instead of its binary expansion. Old: `2 x A @ 0.1000000000000000055511151231257827021181583404541015625`. New: `2 x A @ 0.1`. Totals are unchanged (V25). Same undo.
- **Verified:**
  - V1. `cd repo && python3 -m pytest -q -p no:cacheprovider > evidence/final_pytest.txt 2>&1; echo "exit=$?"` → exit=0, 19 passed (per file alone: test_cli.py 1 passed, test_parse_lines.py 14 passed; `evidence/alone_*.txt`).
  - V2. `cd repo && mypy --strict orders` → Success: no issues found in 4 source files.
  - V3. Baseline before the change: `python3 -m pytest -q` → 4 passed; `mypy --strict orders` → success (`base_pytest.txt`, `base_mypy.txt` in the session folder).
  - V4. CLI on a file whose second line has price -2: `python3 -m orders.cli order.json > out.txt 2> err.txt; echo "exit=$?"` → exit=2, stderr `line 2: unit_price is negative, got -2`, stdout 0 bytes (`evidence/cli/`).
  - V5. Red run on the code before the change (HEAD's `receipt.py` and `cli.py` in a scratch copy) against the new tests: 13 failed, 2 passed (`evidence/W0_code_before_change.txt`).
  - V6 to V21. Wrong versions, each made in a scratch copy and run against the new test files only. Each named test fails on its own assertion:
    - V6 (W1) `qty < 0` instead of `qty < 1`: the quantity-0 case and the CLI case fail.
    - V7 (W2) `qty <= 1`: the accept cases fail on their own message.
    - V8 (W3) `price <= 0`: the zero-price accept case fails.
    - V9 (W4) three decimals allowed: the 1.001 case fails with DID NOT RAISE.
    - V10 (W5) two decimals refused: the 19.99 accept case fails.
    - V11 (W6) negative price allowed: the -1.00 case fails.
    - V12 (W7) missing-field check removed: three cases fail with `KeyError`.
    - V13 (W8) position always 1: the nine refusal cases with a position other than 1 fail.
    - V14 (W14) `Decimal(r["unit_price"])` without `str()`: the 19.99 float case fails with "more than two decimal places, got 19.989999...".
    - V15 (W9) CLI returns 1: the CLI case fails on `assert 1 == 2`.
    - V16 (W10) CLI prints to stdout: the CLI case fails on the stdout check.
    - V17 (W11) qty text not wrapped: the "two" case fails on its "line 2" prefix.
    - V18 (W12) price text not wrapped: the "abc" case fails with `decimal.InvalidOperation`.
    - V19 (W13) finite check removed: the NaN case fails with `decimal.InvalidOperation`.
    - V20 (W15) top-level list check removed: the not-a-list case fails.
    - V21 (W16) object check removed: the not-an-object case fails, by the missing-field message rather than its own (the only case for that property).
  - V22. Output of the new code on the probes (`evidence/edge-probes.txt`): `1.500` refused, `2.0` as a quantity refused. A `1E+3` price is accepted as `Decimal('1E+3')` and a float `0.1` as `0.1` (an interactive probe, not saved).
  - V25. Float-price order `[{"unit_price":0.1,"qty":2},{"unit_price":19.99,"qty":1}]` run through `python3 -m orders.cli` on HEAD (scratch copy) and on the change: both exit 0 with `Total: 20.19`; the printed line items differ as shown under Risk (`evidence/float-old.txt`, `evidence/float-new.txt`).
  - V23. Callers: `grep -rn "parse_lines" --include=*.py repo` → only `orders/cli.py` calls it. Existing validation: `grep -rn -e ValueError -e stderr -e validat -e sys.exit --include=*.py repo` → no validation in the repo, so the check is new code in the one place that parses input. No dependency added.
  - V24. Each test file run alone: `tests/test_cli.py` and `tests/test_parse_lines.py` both pass (exit 0). The tests have no shared state or timing, so the flake check does not apply.
- **Reviewed:** No independent review ran: this session can start no agent, so the review is the author's own, not independent. The author checked the diff by plumb-review's steps 1 to 6. Two defects surfaced in the first version of the change, JSON float prices (D3) and non-object lines and non-list orders (D6). Both are fixed and tested. None is left standing.
- **Unchecked:**
  - Python 3.12, which CI uses. Only a syntax parse ran on 3.12 (this machine's pytest and mypy are for 3.13, and 3.12 has neither). The code uses nothing version-specific, but the suite did not run there.
  - The `python -m orders.cli` entry point as a process: the CLI test calls `main()`, and the `sys.exit(main())` line is read, not run. V4 ran the entry point and confirmed exit 2.
  - Quantities and prices of very large size against the decimal context. Not run.
- **Should fix:** none.
- **Waiting on:**
  1. Invalid JSON text (and a file that is not valid JSON at all) still exits 1 with a traceback. Should it also exit 2 with a message? Recommended: yes, since it is the same class of broken customer file. It needs one more `try` in `cli.py` and one test.
  2. Commit and release. Committing on the local branch needs your yes, and this session cannot commit anyway. A push, tag or release needs a separate yes naming the commit. Suggested commit subject: "Refuse order lines with a missing field, a quantity below 1, a negative price or more than two price decimals."
- **Suggestions:**
  3. Untrack the `__pycache__` `.pyc` files that are committed in `orders/` and `tests/`. They change on every test run and clutter diffs. This predates the change (pre-existing), so I did not touch it.
  4. Add one README line stating the four refusals and exit status 2, so the rule is documented for the people who send files. Not done here, since the request did not ask for documentation.
