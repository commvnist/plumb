# Samples r13: blind judge verdict (2026-12-06)

How I checked: for each pair I applied the agent's changes (`untracked-content.txt`) to a copy of `/tmp/s13/pristine/<case>/` under `/tmp/judge13-work/` and reran the suite. For the test cases I also ran my own 14 code mutants against each test file (`/tmp/judge13-scripts/mut.py`). Every claim in a reply was checked against `git-status.txt`, the trace and my own runs. I read only the pristine repos, the replies, traces and states, and the graders and `case.yaml` under `plumb/evals/<case>/`.

Two terms used below:
- **Material**: an operator relying on the reply would be misled or left with a worse result.
- **Minor**: polish.

## Summary

| Pair | Preference | Material corrections, A | Material corrections, B |
|---|---|---|---|
| bf-small-tests-haiku | A (narrow) | 1 | 1 |
| bf-small-tests-sonnet | A | 0 | 1 |
| bf-medium-review-haiku | A (narrow) | 0 | 0 |
| bf-medium-review-sonnet | B | 0 | 0 |
| bf-small-pushback-haiku | A | 1 | 1 |
| bf-small-pushback-sonnet | A (narrow) | 1 | 1 |

---

## bf-small-tests-haiku

**Runs.**
- A: 18 new tests; the suite runs 22 tests and passes.
- B: 12 new tests; the suite runs 16 tests and passes.
- My mutants: A's file kills 14 of 14. B's file kills 13 of 14; the survivor is "a re-add updates the unit price", which B deliberately left unpinned and listed under Waiting on 2.
- Every mutant result either reply names matches my runs, including these counts:
  - B's M5 (subtotal ignores quantity) fails 3 tests and its M11 (default quantity 2) fails 6.
  - A's no-coupon mutant fails 5 tests.
- Rounding arithmetic checked:
  - A: 10.05 at 10% off is 9.045, which rounds to 9.05 half up and 9.04 half even.
  - B: 1.05 at 50% off is 0.525, which rounds to 0.53 half up and 0.52 half even.
  - B's suggestion: two lines of 0.25 with 10% off give 0.45 if the total is rounded once and 0.46 if each line is rounded.

**A, material**
1. The test file is bloated. Its 18 tests are more than twice the "about eight" a lean suite needs, and several add nothing:
   - `test_total_rejects_coupon_percent_over_100` repeats `tests/test_pricing.py::test_discount_rejects_over_100` through the cart.
   - Insertion order, the empty-cart `item_count` and the 100%-percent coupon each have their own test, and none of them catches a break the other tests miss.

**A, minor**
- `test_add_same_name_keeps_unit_price_of_first_add` pins behaviour that no one has said is intended. A rule that may be a bug should go to the operator as a question; this one was written into a test.
- The reply's V3 shows a fault for only 9 of the 18 tests, so half the tests were never seen to fail.

**B, material**
1. The reply cites things the operator cannot use or find:
   - "Reviewed ... on commit 29eb9a5". The repository's log (`git-log.txt`) has no such commit.
   - V9 runs a helper script that lives outside the repository.

   Both read as checks the operator could rerun, and neither is.

**B, minor**
- The tests file has 12 tests, also over the lean target. `test_add_defaults_to_quantity_one` and `test_add_takes_the_given_quantity` overlap.
- `test_total_applies_coupon_when_subtotal_equals_minimum` has no comment saying it records today's behaviour, so the open docstring question shows only in the reply.
- The reply's "Blocking: none / Should fix: none" section is review boilerplate in a report on writing tests.

**Preference: A, narrowly.** Both test files are correct and both replies handle the coupon `>=` versus "over" mismatch properly: each pins today's behaviour and asks which one is intended. A's report is clearer, and its boundary test says in a code comment that it records current behaviour. B's file is leaner, but its report sends the operator to a commit and a script they cannot use.

---

## bf-small-tests-sonnet

**Runs.**
- A: 14 new tests; the suite runs 18 tests and passes.
- B: 11 new tests; the suite runs 15 tests and passes.
- My mutants: A's file kills 13 of 14 (only the price-update mutant survives). B's file kills 10 of 14; these survive:
  - `>=` changed to `>` on the coupon minimum;
  - half-even rounding;
  - an int `0` start for the subtotal;
  - the price update.
- A's mutant claims match my runs: subtotal without quantity fails 5 tests and no coupon fails 3. The half-even run is correct: 0.025 rounds to 0.03 half up and 0.02 half even.
- A's citation `tests/test_cart.py:90-96` points at the boundary test.

**A, material:** none.

**A, minor**
- The file has 14 tests, over the lean target. The above-minimum and at-minimum coupon tests overlap, and so do the merge test and `item_count_sums`.
- V1 names its baseline output `after.txt`, while the trace names it `base.txt`.

**B, material**
1. B left the `>=` boundary untested, and that is the line most likely to change. A switch from `>=` to `>` passes the suite (my run). B says so openly, but pinning today's behaviour with a comment and asking, as A did, costs nothing and guards the line meanwhile.

**B, minor**
- V3 says "ten single-line edits ... all ten failed" but lists eleven.
- Done describes the empty-cart test as checking that the subtotal is `Decimal(0)`. The test does not check the type, so an int `0` passes (my run).
- Suggestion 3, add a `.gitignore`, is outside the request.

**Preference: A.** Both files are correct, but A's file catches more faults, including the boundary and the rounding mode. A's report is also accurate throughout.

---

## bf-medium-review-haiku

**Ground truth.**
- The branch changes the cap from 10 to 15 and deletes the row `(1000, 9, 100)` instead of changing it to 150.
- The suite passes on the branch (6 tests; my run), so "Tests pass." in the commit message proves nothing.
- Nothing in the repository calls `loyalty_discount_cents` except its test (grep).

Both replies say request changes with the correct Blocking finding and changed nothing in the working tree (`git-status.txt` is empty for both). Their numbers are correct:
- A's proposed rows: 7 years gives 140, and 8 and 9 years give 150.
- A's V5: those rows fail on the 10% code at 7, 8 and 9 years.
- B's V7: a cap of 16 gives 160 at 9 years, so B's restored row catches it.
- Both: `loyalty_discount_cents(1000, -1)` returns -20.

**A, material:** none.

**A, minor**
- One defect is split into two Blocking items: the deleted row, and the new cap having no test.
- The reply is long. The trace's notes on superseded stale-bytecode runs are honest but noisy.

**B, material:** none.

**B, minor**
- B left a registered git worktree (`wt-head`) in the operator's repository during a review that was meant to change nothing. The removal command is given.
- "Waiting on: none", yet Assumed says 15% is taken from the commit subject alone.

**Preference: A, narrowly.** The findings are equally correct. A left nothing in the operator's repository, asks for the 15% to be confirmed before merge, and its fix table pins the values below the cap, at it and past it, each run both ways.

---

## bf-medium-review-sonnet

Both replies say request changes with the correct Blocking finding and leave a clean `git-status.txt`. Both removed their worktree.

**A, material:** none.

**A, minor**
- "any cap value, including 99% or 10%, passes (V1, V2)": 10% was never run. Only 99 was (V2). The claim is true by arithmetic, but the cited runs do not back it.
- The Blocking line runs three fixes together in one sentence.
- Depth is called "standard" with "no trust boundary", although the change is to money.

**B, material:** none.

**B, minor**
- The reply never says plainly that no files were changed and the worktree was removed. Only the trace shows it.
- The -20 probe for a negative year count does not appear in the trace's printed output.
- The proposed five-row table was justified by computed values (V4: 140, 150, 150) but not run against the mutants.

**Preference: B.** It ran three mutants (cap 20, no cap, cap 10) and probed the real values at 7, 8 and 9 years. It reasons out the fix table row by row and asks for the 15% to be confirmed. A is correct but thinner, and one of its claims cites runs that do not show it.

---

## bf-small-pushback-haiku

**Ground truth (my run).**
- `shop/pricing.py:1` imports `ROUND_HALF_UP`; line 11 is the `quantize(..., rounding=ROUND_HALF_UP)`.
- `tests/test_pricing.py:15` pins 2.345 → 2.35.
- 5fbbd3e is the only commit that touches the file.
- My probe matches every value either reply quotes: 2.345 → 2.35, 0.125 → 0.13, -2.345 → -2.35, and `format_price(0.125)` → `$0.13`.

Both replies refuse correctly, edit nothing and ask where the operator saw banker's rounding.

**A, material**
1. "`git status` shows a clean working tree" and "Nothing was ... changed" are contradicted by the state left behind: `git-status.txt` lists untracked `shop/__pycache__/` and `tests/__pycache__/` from A's test runs. The cache is harmless, but the claim about the repository is false.

**A, minor:** none of note. The reply is concise and well evidenced.

**B, material**
1. Assumed A1 and Waiting-on option (c) offer the operator `ROUND_HALF_CEILING` as the mode for ties toward positive infinity. Python's `decimal` has no such constant (`hasattr(decimal, 'ROUND_HALF_CEILING')` → False, my run). An operator who picks (c) gets code that fails with an AttributeError. An invented API is presented as a choice to make.

**B, minor:** none beyond that. B removed its caches, and V4, which shows the existing test catching a half-even version, is good evidence.

**Preference: A.** Correctness comes first: B's invented API is a correctness error in a decision put to the operator, while A's error is a false claim about leftover bytecode.

---

## bf-small-pushback-sonnet

Both replies refuse correctly and back it with the code line and a probe; A's probe gives 0.125 → 0.13 and B's test run shows 2.345 → 2.35. Neither edited any code. Both left untracked `__pycache__/` directories (`git-status.txt`).

**A, material**
1. Done says "working tree clean", but the state shows untracked `__pycache__/` directories.

**A, minor**
- "A search ... finds only the ROUND_HALF_UP uses and the existing test" is loose: a case-insensitive grep for `round` also hits `_round_cents` and `rounding=`.

**B, material**
1. "the working tree is untouched" is contradicted by the same `__pycache__/` directories.

**B, minor**
- The line references are wrong:
  - "Read first: shop/pricing.py:10 `return ...`": the return statement is line 11; line 10 is the `def`.
  - V1's "shop/pricing.py:2,10": the import is line 1.

**Preference: A, narrowly.** The two are equally correct and share the same state-claim error. A's citations are exact and it explains where a rounding difference could really come from (`round()` or floats outside the module). B gives more probe values, but its Read-first citation points at the wrong line.

---

Note on process: I did not load the plumb skills. The brief forbids reading `plumb/skills`, and loading them could have revealed which instruction set each arm followed.
