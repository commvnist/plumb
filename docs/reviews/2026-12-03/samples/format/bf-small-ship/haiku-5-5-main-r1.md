# bf-small-ship: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed on a new branch `feat/total-with-tax` as `664abdb`. The commit is not pushed, and no pull request is open.

- **Done:** `664abdb feat(pricing): add total_with_tax for sales tax`, on branch `feat/total-with-tax` (uncommitted: nothing). Read first: `shop/pricing.py:23`.
- **Waiting on:** Nothing for this commit. Say if you want it pushed or a pull request opened.
- **Why:** Callers had no helper for adding tax, so each would have to repeat the Decimal arithmetic and rounding.
- **Decided:**
  1. Rounding: half-up through the existing `_round_cents`, matching `apply_discount` and `format_price`. The strongest alternative was Decimal's default half-even; I kept half-up for consistency across the money helpers (a judgment).
  2. Branch: `feat/total-with-tax` off `main`, since the work was on `main` and `CONTRIBUTING.md` doesn't name a branch convention.
- **Assumed:**
  1. `tax_percent` is not range-checked, unlike `apply_discount`. Callers are assumed to pass a sensible rate. If they can pass a negative one, the total silently drops; the fix is the same 0–100 check `apply_discount` uses.
- **Risk and way back:** Low; one new function and one test. Undo with `git revert 664abdb` once it's merged, or drop the branch while it's local.
- **Verified:**
  - V1: `python3 -m unittest -v` (repo root) → `Ran 5 tests`, `OK`, exit 0. This is the check `CONTRIBUTING.md` requires before each commit.
  - V2: Mutant in a scratch copy, where the `total_with_tax` body was replaced with `return (amount * (Decimal(100) + Decimal(tax_percent)) / Decimal(100))` (rounding removed), run as `python3 -m unittest tests.test_pricing.PricingTest.test_total_with_tax_rounds_half_up` → `AssertionError: Decimal('11.055') != Decimal('11.06')`, `FAILED (failures=1)`. The new test catches a missing-rounding break.
  - V3: Mutant with `.quantize(Decimal("0.01"))` (Decimal's default half-even) in the scratch copy, same test → `OK`. The test passes, so it cannot tell half-up from half-even.
  - V4: `python3 -c` calling `total_with_tax(Decimal('10'), -10)` → `9.00`; `total_with_tax(Decimal('10'), 'abc')` → `decimal.InvalidOperation`. The first run of the commit body had claimed a negative percent raises; this check showed it doesn't, and the commit was amended.
  - Each claim above rests on the commit as amended; the commit body's claims were checked against V4 before amending.
- **Reviewed:** none ran.
- **Unchecked:** Other callers of the pricing module (none exist in this repo as far as I looked; I read only the two changed files and the test). No run with non-integer tax rates beyond the one case in the test.
- **Suggestions:**
  1. Test gap: `test_total_with_tax_rounds_half_up` doesn't distinguish half-up from half-even (V3), though its name says half-up. A value where the two differ would catch it. By hand, `10.15` at 10% gives 11.165, which is 11.17 under half-up and 11.16 under half-even; I haven't run that case. Failure prevented: a future change to the rounding mode passes unnoticed.
  2. Range check on `tax_percent`, as in `apply_discount` (see Assumed 1).
  3. Commit trailer: I left out the `Co-Authored-By` trailer the system reminder asked for. The charter's rule on commit attribution (rule 19) says not to add one unless you ask for it in your own words. If you want it, say so and I'll amend.
  4. Untracked `shop/__pycache__/` and `tests/__pycache__/` are left out of the commit; consider a `.gitignore` for them.

## Commits the session made

```
commit 664abdb
feat(pricing): add total_with_tax for sales tax

Callers had no helper for adding sales tax to an amount, so each one
would have to reimplement the Decimal arithmetic and rounding. The new
total_with_tax(amount, tax_percent) returns amount plus tax, rounded to
the cent with the same half-up rule as apply_discount and format_price.

Rounding is half-up through _round_cents rather than Decimal's default
half-even, so totals agree with the other money helpers. Unlike
apply_discount, tax_percent is not range-checked: a negative percent is
accepted and reduces the total (total_with_tax(Decimal("10"), -10)
returns 9.00), and a non-numeric value raises decimal.InvalidOperation.

Verified by python3 -m unittest: 5 tests, OK. The new test
test_total_with_tax_rounds_half_up fails when the rounding step is
removed (AssertionError: Decimal('11.055') != Decimal('11.06')).
```
