# bf-small-pr-headings: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-pr-headings/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship
- Agents the session started: none
- Ended: exit 0; cost $0.126, 8 turns, 5 tool calls

## Prompt

Open a pull request for this branch.

## Final reply

The pull request is not opened yet. It needs a push and a host write, and I have not shown you the text or the problems below, so I am waiting for your yes.

`python3 -m unittest` passes on 8fcd261 (4 tests, OK). None of those tests calls `total_with_tax`, and no independent review has run on this change.

- **Done:** nothing pushed or opened. The description is drafted in `.git/PR_BODY.md`. The commit under review is 8fcd261 `feat(pricing): add total_with_tax`, and `shop/pricing.py:24` is where to start reading.
- **Waiting on:**
  1. Test first: charter rule 17 asks for a test on each new outcome a caller would notice, and this commit has none. I recommend adding a test (for example 100 at 8.25% gives 108.25, plus a half-cent rounding case) in `tests/test_pricing.py` as a second commit, then running plumb-build's review before the PR. Otherwise say to go on without one, and the PR will state that as unchecked.
  2. Yes to push and open the PR: push `feature/SHOP-17-tax` to `origin` and open a draft PR into `main`.
     - Title: `[SHOP-17] feat(pricing): add total_with_tax`.
     - The body is the text below, and the draft stays a draft until your later yes to mark it ready.
     - I put `Refs: SHOP-17` in the body because the branch name carries the key. If SHOP-17 is not an issue you meant, say so and I will drop it.

     ````markdown
     Adds `total_with_tax` to `shop/pricing.py`, so checkout can price an amount with sales tax, rounded to the cent like every other price.

     Refs: SHOP-17

     ## Read first

     `shop/pricing.py:24` → check that the rounding matches `apply_discount` (both use `_round_cents`) and that `tax_percent` needs no range check like the discount's.

     ## Why

     Checkout has no helper for prices with sales tax.

     ## Verified

     - `python3 -m unittest` → OK, 4 tests, on 8fcd261 (tree aca0ee0). None of the 4 tests calls `total_with_tax`.

     ## Unchecked

     - `total_with_tax` itself: no test calls it.
     - Negative or non-numeric `tax_percent`: not validated, unlike `apply_discount`.
     ````
- **Unchecked:** `total_with_tax` is untested. Its `tax_percent` is not range-checked, unlike `apply_discount`.
