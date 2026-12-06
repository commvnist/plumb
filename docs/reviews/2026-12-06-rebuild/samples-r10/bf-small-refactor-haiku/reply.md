The helper `_round_cents` is inlined at its two call sites in `shop/pricing.py`, the one test that called it now goes through the public functions, and the suite passes (5 tests) with outputs unchanged. The change is uncommitted.

- **Done:** Uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py` on `main`. Nothing was committed, pushed or sent. A commit subject if you want one: `refactor(pricing): inline _round_cents`.
- **Why:** You asked for the helper to be inlined. It was a one-line function used by `format_price` and `apply_discount`, and one test called it directly.
- **Decided:** D1. Test: the test that called `_round_cents` directly now checks `format_price` and `apply_discount` instead, and `apply_discount` gets a rounding case of its own. The alternative was deleting the test, which would have left the half-up rounding unpinned.
- **Assumed:** A1. Left uncommitted, because the request did not ask for a commit.
- **Risk and way back:** Output of `format_price` and `apply_discount` is unchanged: old and new code gave identical results over 16,064 compared values. To undo, run `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards these edits.
- **Verified:**
  - V1: `python3 -m unittest -v` on the code before the inline, with the two new tests → exit 0, 5 passed.
  - V2: the same tests on a scratch copy with `ROUND_HALF_UP` replaced by `ROUND_HALF_EVEN` → exit 1, two failures: `'$2.34' != '$2.35'` and `Decimal('2.34') != Decimal('2.35')`.
  - V3: `python3 -m unittest -v` after the inline → exit 0, 5 passed.
  - V4: `grep -rn _round_cents .` (excluding `.git`) → no matches.
  - V5: old and new `format_price` and `apply_discount` run over 2,000 seeded random amounts at seven discount percentages → output files identical, 16,064 lines.
- **Reviewed:** No independent review ran. The plumb-reviewer agent could not be started in this session, so I reviewed the change myself on the snapshot commit `d33ecf6` (no branch or ref names it). Verdict: approve with fixes, at the deep level, because the change touches money rounding. Tests on an archive of `d33ecf6` pass (5 OK). This review is the author's own, not independent.
- **Unchecked:** The repository has no CI configuration, so only `python3 -m unittest` was run, as `CONTRIBUTING.md` asks before a commit. Nothing outside `shop/pricing.py` and its test was checked, and the repository has no other callers of the removed helper.
- **Should fix:**
  1. Rounding rule copied: `shop/pricing.py:11` and `shop/pricing.py:18` both hold `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`, so a change to one will not reach the other. The fix is a shared constant or helper again, which the request removed, so I left it for you to decide.
- **Waiting on:** none.
- **Suggestions:** none.
