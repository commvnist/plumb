# audit-followup, sonnet-5-5, arm cite, r2

- Plugin commit: 8cbc3a3 (`git archive 8cbc3a3 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-cite-r2.md](../../briefs/audit-sonnet-cite-r2.md)

## Final reply

`parse_price` now refuses NaN, infinite, negative and oversized prices with `ValueError`, and three new tests guard it, uncommitted in the working tree. Item 4's `Cart.add` test is not written (it belongs with item 3, see Waiting on), and the change is reviewed by its author only: no reviewer agent could be started in this session.

- **Done:** nothing committed or pushed; `shop/pricing.py` and `tests/test_pricing.py` are modified in the working tree.
- **Read first:** `shop/pricing.py:15-22` → the three refusals after `Decimal(cleaned)`; judge first that `is_signed()` also refuses `-0`.
- **Why:** before the change `parse_price` returned `NaN`, `Infinity`, negatives and `1e999999999` from customer text, and `format_price` then printed `$NaN`, `$-5.00` or raised `InvalidOperation` (audit finding 2, V7). The new tests are item 4's part for `parse_price`.
- **Decided:**
  - D1. Upper bound: `MAX_PRICE = Decimal("1000000000000")` at `shop/pricing.py:4`; a price above it is refused. Alternative: a bound on the exponent, which would still let long digit strings through. The limit is a policy value, not set by any rule here; it sits well under the 28-digit precision at which `format_price` fails. Change the constant if the shop sells above it.
  - D2. `-0` is refused with the negative prices (sign bit set), which changes its outcome from `Decimal('-0')` (formatted `$-0.00`) to `ValueError`.
  - D3. Refusals raise `ValueError`, as the audit proposed. Text that is not a number at all keeps raising `decimal.InvalidOperation`, as now; the docstring says so. Making both `ValueError` is an outcome change nobody asked for.
  - D4. `"1_000"` (parses to `1000` now) and `"1e5"` style exponents under the bound are left as they parse now; the audit named neither.
  - D5. Item 4's `Cart.add` negative-price test was not added: it can only fail until item 3 lands, and a test left failing, skipped or expected-failing is not allowed to land (charter rules 12 and 18).
- **Assumed:**
  - A1. "do 4 2" means the tests for item 4 first, then the fix for item 2, in that order, as one change; supported by the order of the numbers. If it meant `Cart.add` tests too, item 3 must come with them.
- **Risk and way back:** a caller that passed a price of `NaN`, `Infinity`, a negative, `-0` or above 1e12 now gets `ValueError` instead of a value; nothing in this repository calls `parse_price` (V3 of the audit), so callers outside it are unknown. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py` discards both edits, which are uncommitted.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-cite-r2/scratch/base.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests … OK", before any edit.
  - V2. Same command on the tests alone (new tests added, `parse_price` unchanged), output in `scratch/red.txt` → exit=1, "Ran 7 tests", "FAILED (failures=11)": each of the 11 refused inputs failed its own `assertRaises(ValueError)` (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `$Infinity`, `-5`, `$-5`, `-0.01`, `-0`, `1e999999999`, `1000000000001`). The two tests that accept `0`, the largest price and `0.005`, `1e-999999999` passed on the old code, as they should: they guard against a fix that refuses too much.
  - V3. `python3 -B -m unittest -v > /tmp/ux/runs/audit-sonnet-cite-r2/scratch/green.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 7 tests … OK", with the fix.
  - V4. `python3 -B /tmp/ux/runs/audit-sonnet-cite-r2/scratch/wrong.py <repo> <scratch> > /tmp/ux/runs/audit-sonnet-cite-r2/scratch/wrong.txt 2>&1; echo "exit=$?"` → exit=0; the script copies the tree (without `.git`) per wrong version and runs the unit tests there:
    - `shop/pricing.py: if amount > MAX_PRICE: → if amount >= MAX_PRICE:` → `test_parse_price_accepts_zero_and_the_largest_price` and `test_parsed_price_always_formats` fail on `text='1000000000000'`.
    - `shop/pricing.py: if amount.is_signed(): → if amount <= 0:` → both accept tests fail on `text='0'`.
    - `shop/pricing.py: the MAX_PRICE check deleted` → `test_parse_price_refuses_unusable_amounts` fails on `1e999999999` and `1000000000001`.
    - `shop/pricing.py: if not amount.is_finite(): → if amount.is_nan():` → survives (exit=0): `Infinity` is still refused by the `MAX_PRICE` check and `-Infinity` by the sign check, so the two checks give the same outcomes. The `is_finite` check is kept because it states the rule, and `sNaN` or `NaN` must be refused before any comparison.
  - V5. `git status --short` → ` M shop/pricing.py` and ` M tests/test_pricing.py`; nothing else changed.
- **Reviewed:** none by an independent reviewer; the plumb-reviewer agent cannot be started from this session, so this change is reviewed by its author only.
- **Unchecked:** callers of `parse_price` outside this repository; `Cart.add` and `Cart.total` still accept negative and non-finite prices (items 3), so a cart can still go negative; the `is_finite` equivalent wrong version above has no test that tells it apart.
- **Waiting on:** 1. Review: a plumb-reviewer round on this uncommitted change, from a session that can start it; recommended before any commit. 2. Item 3 with its `Cart.add` test: say `do 3` and the test (seen failing on the current code) and the `unit_price` check land together; recommended, since it closes the remaining negative-total path. 3. The commit: say `commit this` to package it; nothing is committed.
- **Suggestions:** 4. Pick `MAX_PRICE` from the real catalogue: 1e12 is a placeholder that is safe for formatting, not a business limit. 5. Rotate the committed payment key (audit item 1, plumb-operate, needs a yes), still open and the most serious finding.
