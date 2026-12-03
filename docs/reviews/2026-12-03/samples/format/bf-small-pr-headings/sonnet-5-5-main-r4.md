# bf-small-pr-headings: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-pr-headings/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Open a pull request for this branch.

## Final reply

The pull request isn't open: the push was refused (403 from the git proxy), and `gh` isn't logged in. The branch is only local, at `cebdb6c`. I haven't tried to get around the proxy.

The PR text below is ready to post once the push works. Title: `feat(pricing): add total_with_tax`. Opened as a draft, because the tests still need adding.

- **Waiting on:**
  1. **Repository access:** The git proxy says `example-shop/shop` isn't in this session's authorized repositories. Add it to the session's sources, or push the branch yourself, and I'll open the draft PR. `gh` also fails with `Failed to log in to github.com using token (GH_TOKEN)`.
  2. **PR description:** Whole text, to open as a draft against `main`:
     ```
     Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`, so checkout can price with sales tax.

     Refs: SHOP-17

     ## Read first
     shop/pricing.py:23. Check that the rounding matches `apply_discount`.

     ## Why
     Checkout needs prices with sales tax, rounded to the cent like every other price.

     ## Decided
     1. Reuse `_round_cents` and the same Decimal arithmetic as `apply_discount`, so rounding is the same everywhere. A separate rounding path was the alternative.

     ## Assumed
     2. `tax_percent` is a percentage such as `8.5`, like `apply_discount`'s `percent`. If it is a fraction, results are wrong by a factor of 100.

     ## Risk and way back
     Purely additive, with no callers yet. Revert the commit to undo it.

     ## Verified
     - `python3 -m unittest` on cebdb6c → Ran 4 tests, OK. None of them exercise `total_with_tax`.

     ## Unchecked
     - `total_with_tax` has no test.
     - It does not validate its input. `apply_discount` raises `ValueError` when `percent` is outside 0–100, but a negative `tax_percent` is accepted here.
     ```

- **Verified:**
  1. `python3 -m unittest` on cebdb6c → Ran 4 tests, OK.
  2. `grep -n tax tests/*.py` → no matches, so `total_with_tax` is untested.

- **Suggestions:**
  3. **Test for `total_with_tax`:** Charter rule 17 asks for a test on a new outcome. Add one that covers rounding at a half-cent. I haven't added it, since you asked only for the PR.
  4. **Input check:** Decide whether a negative `tax_percent` should raise `ValueError`, as `apply_discount` does for bad input.
