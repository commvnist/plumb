# audit-followup, sonnet-5-5, arm cut, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm cut

## Final reply

`parse_price` now raises `ValueError` for non-finite, negative and oversized prices, and four new tests cover that; both changes (items 4 and 2) are uncommitted in the working tree. This is reviewed by its author only, because no reviewer agent could be started here. The `Cart.add` negative-price test from item 4 is not written, since its fix is item 3, which you did not ask for.

- **Done:** nothing committed or pushed. `shop/pricing.py` and `tests/test_pricing.py` are modified. Scratch files are in `/tmp/ux/runs/audit-sonnet-line-r3` (`red.txt`, `green.txt`, `wrong_out.txt`, `probe.txt`, `probe_old.txt`, `scratch/wrong.py`), outside the repository.
- **Read first:** `shop/pricing.py:6`, the check after `Decimal(cleaned)`. Judge the `MAX_PRICE` value first.
- **Why:** before the change, a customer could enter `NaN`, `-5` or `1e999999999` and get a price object that was negative, not a number, or too big to format. `format_price` then raised `InvalidOperation` or showed `$-5.00`.
- **Decided:**
  - D1. Maximum price: `MAX_PRICE = Decimal("1000000000")`, inclusive. Magnitude is checked instead of the exponent text, because that also covers a 5000-digit input and keeps `format_price` inside Decimal's 28-digit precision. The alternative was a limit on the exponent alone, which would have let `9999999999999999999999999999` through. The value itself is a judgement, so say if the shop needs another.
  - D2. Negative zero: `-0` is refused, using `is_signed()`. Accepting it would have given `$-0.00` from `format_price`.
  - D3. Text that is not a number (`abc`, `-$5`) keeps raising `decimal.InvalidOperation`, as it does now. Only the cases you named raise `ValueError`, and the docstring says so.
- **Assumed:**
  - A1. Item 4 means tests for `parse_price` only. The `Cart.add` negative-price test would fail on the current code with no fix to make it pass, so it waits for item 3.
- **Risk and way back:** old → new for callers of `parse_price` (none in this repository): `NaN`, `Infinity`, `-5`, `-0` and amounts above 1000000000 used to return a `Decimal` and now raise `ValueError`. All other probed inputs are unchanged (V4). Undo is `git checkout shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r3/red.txt 2>&1; echo "exit=$?"`, run with the new tests and the old `shop/pricing.py` → exit=1. "Ran 9 tests", failures=14, all `AssertionError: ValueError not raised` (6 non-finite, 4 negative, 4 oversized spellings).
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r3/green.txt 2>&1; echo "exit=$?"` → exit=0. "Ran 8 tests … OK". The 8 are the 4 original tests plus 4 new ones.
  - V3. `python3 -I /tmp/ux/runs/audit-sonnet-line-r3/scratch/wrong.py /tmp/ux/runs/audit-sonnet-line-r3/repo > /tmp/ux/runs/audit-sonnet-line-r3/wrong_out.txt 2>&1; echo "exit=$?"` → exit=0. The script makes each wrong version in a copy of the tree and runs the suite. Each wrong version fails the tests named below:
    - `not amount.is_finite() or …` → dropped: `test_parse_price_rejects_non_finite_text` errors for `NaN`, `sNaN` and `$NaN`.
    - `amount.is_signed()` → dropped: `test_parse_price_rejects_negative_text` fails for `-5`, `$-5`, `-0.01` and `-0`.
    - `amount > MAX_PRICE` → dropped: `test_parse_price_rejects_amount_over_the_maximum` fails for `1000000000.01`, `1e30` and `1e999999999`.
    - `amount.is_signed()` → `amount < 0`: `test_parse_price_rejects_negative_text` fails for `-0`.
    - `amount > MAX_PRICE` → `amount >= MAX_PRICE`: `test_parse_price_accepts_zero_and_the_maximum` errors.
    - `MAX_PRICE = Decimal("1000000000")` → `Decimal("1e30")`: the oversized-amount test fails for `1000000000.01` and `1e30`.
  - V4. Probe of ` $12.50 `, `1_000`, `.5`, `5.`, `abc`, `1E+2`, `$$3` and `-$5` on the old and the new code, with output in `probe_old.txt` and `probe.txt`; `diff /tmp/ux/runs/audit-sonnet-line-r3/probe_old.txt /tmp/ux/runs/audit-sonnet-line-r3/probe.txt` prints nothing. The outcomes are identical.
  - V5. `grep -rn "parse_price" --include=*.py --include=*.md .` → exit=0. The matches are the definition and the tests; no other caller in this repository.
- **Reviewed:** not independently. The reviewer agent cannot be started in this session, so the diff was read by its author only. That is not a review.
- **Unchecked:** callers of `parse_price` outside this repository, which would now see `ValueError`. `Cart` totals, which still accept any `unit_price`. Whether 1000000000 suits the shop. `CONTRIBUTING.md` and `README.md` mention no price limits, so no prose needed a fix.
- **Waiting on:** none
- **Suggestions:**
  7. Do item 3 next, with its test. `Cart.add` still accepts negative and non-finite `unit_price` (the audit's finding 3), so a basket can still total negative. It is a separate diff.
  8. Make text that is not a number raise `ValueError` too. Today `abc` raises `InvalidOperation`, so a caller that catches `ValueError` for bad customer input misses it. It changes an outcome callers may rely on, so it needs your decision.
  9. Refuse other spellings that still parse: `1_000`, `.5`, `1E+2` and `$$3`. The charter asks for one documented form, but this would change today's outcomes for inputs you did not name.
  10. Items 1 and 5 from the audit, the committed payment key, are still open and rank above these. Rotating the key needs your yes.
