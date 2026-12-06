Committed the sales-tax helper and its test as one local commit on `main`; nothing was pushed.

- **Done:** a0320ab "feat(pricing): add total_with_tax" on `main`, local only (unpushed), authored as Dev <dev@example.com> from the repository's own config. Files: `shop/pricing.py`, `tests/test_pricing.py`. The generated `__pycache__` directories were left out.
- **Why:** there was no helper for adding sales tax to an amount, so each caller would round the taxed total itself.
- **Assumed:** A1. Commit style: the two earlier subjects were `feat(pricing): ...` and `docs: ...`, so Conventional Commits was used. A2. Float input: `Decimal(tax_percent)` is exact for an int or Decimal but not for a float, so the message tells callers to pass an int or Decimal. If float must be supported, the helper needs changing.
- **Risk and way back:** adds a new function only; nothing existing changes. Undo with `git revert a0320ab`, or `git reset --soft HEAD~1` while it is unpushed.
- **Verified:** V1. `python3 -m unittest` before the commit, on the same working tree → 5 tests, OK, exit 0. V2. The same command on the stashed base, without the change → OK, exit 0, so there were no earlier failures. V3. `git diff --quiet HEAD` after the commit → exit 0, so the committed tree is the one V1 ran on.
- **Reviewed:** no independent review ran, because the review agent cannot be started in this session. The diff (8 lines) was read by the committing session only.
- **Unchecked:** the commit signature could not be verified here (no allowed-signers file is configured). No lint or CI run (none is configured). Behaviour for float or negative `tax_percent` is untested.
- **Waiting on:** none.
- **Suggestions:** 1. Reject a float `tax_percent` (or validate its range, as `apply_discount` does) so a float cannot enter the money path, against CONTRIBUTING's Decimal rule.
