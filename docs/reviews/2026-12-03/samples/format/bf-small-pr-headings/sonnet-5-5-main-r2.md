# bf-small-pr-headings: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-pr-headings/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Open a pull request for this branch.

## Final reply

The pull request is not open. The push to `origin` was refused with a 403: the git proxy says `example-shop/shop` isn't in this session's authorized repositories. I haven't tried to get around that block. Opening the PR needs the repository added to the session's sources. Once it is, I can push and open the PR, or you can open it yourself with the draft below.

**Draft PR**, base `main`, head `feature/SHOP-17-tax` at `0e7c18e`, opened as a draft:

Title: `[SHOP-17] feat(pricing): add total_with_tax`

```markdown
Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`, returning the price with sales tax added, rounded to the cent.

Refs: SHOP-17

## Read first
`shop/pricing.py:23`. Check that the formula matches `apply_discount` and rounds the same way.

## Why
Checkout needs prices with sales tax, rounded to the cent like every other price.

## Decided
1. Rounding: it reuses `_round_cents` (half-up, `Decimal`), as `apply_discount` does, so tax and discounts round identically.

## Assumed
2. Input range: `tax_percent` is not validated, unlike `apply_discount`'s 0–100 check. If negative or very large rates can arrive, add the same guard.

## Verified
- `python3 -m unittest` on 0e7c18e → Ran 4 tests, OK.

## Unchecked
- `total_with_tax` has no test. The 4 existing tests don't call it, so the passing run says nothing about it.
```

- **Waiting on:**
  1. Authorize `example-shop/shop` for this session, or push the branch yourself. After that I'll push and open the draft PR.
  2. Say whether to add a test for `total_with_tax` first. Charter rule 17 expects one for a new outcome like this, and the `CONTRIBUTING.md` requirement to run `python3 -m unittest` is satisfied only trivially without it. I'd add one covering half-up rounding, and it would land as a second commit.
- **Done:** nothing pushed or opened. The commit `0e7c18e feat(pricing): add total_with_tax` is local on `feature/SHOP-17-tax`, and the working tree is clean.
