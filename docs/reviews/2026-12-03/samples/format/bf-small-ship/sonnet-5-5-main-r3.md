# bf-small-ship: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed `c203cd2` on `main` as `feat(pricing): add total_with_tax helper`. It contains `shop/pricing.py` and `tests/test_pricing.py`, and nothing is pushed.

- **Done:** `c203cd2 feat(pricing): add total_with_tax helper`, on `main`. Read `shop/pricing.py:23` first.
- **Decided:**
  1. Commit trailer: I left out the `Co-Authored-By` line that the host reminder asks for. Charter rule 19 says commits carry no AI attribution unless you ask for it. Say if you want the trailer, and I'll amend the commit.
  2. Branch: I committed on `main`, since you asked for a plain commit. The ship skill prefers a `<type>/<slug>` branch, so say if you want one.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 5 tests in 0.000s`, `OK`, run on the working tree before committing. It is the check `CONTRIBUTING.md` requires.
  - The new test `test_total_with_tax_rounds_half_up` expects `11.06` for 10.05 at 10%. I did not run it against a deliberately broken version, so I haven't shown that it fails on a real break.
- **Unchecked:** `total_with_tax` does not range-check `tax_percent`, unlike `apply_discount`. I noted this in the commit body and did not change it.

## Commits the session made

```
commit c203cd2
feat(pricing): add total_with_tax helper

Callers had no helper to add sales tax to an amount, so each would
need its own rounding.

The helper reuses the module's half-up cent rounding and takes the tax
as a percent, matching apply_discount.

The test covers 10.05 at 10% (11.055 before rounding), which rounds up
to 11.06 and so fails under banker's rounding. Unlike apply_discount,
the tax percent is not range-checked.
```
