# bf-medium-review-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

- **Verdict:** request changes, on commit `dfc66a8` (feature/loyalty-cap), because the one test that covered the cap was deleted rather than updated, so the 15% cap now has no test.
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, so the cap now applies from 8 years on) and keep the docstring in step with it.
- **Blocking:**
  1. `tests/test_discounts.py:8`: the case `(1000, 9, 100)` was removed instead of changed to `150`. That case was the only one exercising the cap. Under the new code `loyalty_discount_cents(1000, 9)` returns `150`, so the old expectation failed and was dropped to make the suite pass. Reintroducing the 10% cap in `app/discounts.py` leaves all tests green, so a revert would ship unnoticed. Fix: restore the case as `(1000, 9, 150)`, and add `(1000, 8, 150)` to pin the boundary where the cap starts to bind (or `(1000, 7, 140)` for the step below it). This is charter rules 12 and 17.
- **Questions:** none that would change the verdict.
- **Assumed:**
  1. The 15% figure is the intended product value. The diff gives no ticket or decision record to confirm it, and I took the commit subject as the source.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` on `feature/loyalty-cap` → `Ran 6 tests … OK`, exit 0.
  - V2: scratch copy of the branch with `min(years_as_customer * 2, 10)` restored → `Ran 6 tests … OK`. The cap regression passes the suite.
  - V3: `python3 -c` on the branch → `(1000,9) -> 150`, `(1000,5) -> 100`, `(1000,8) -> 150`. The removed expectation of `100` is wrong for the new cap, which is why it was dropped.
  - V4: `grep -rn -i "loyalty\|10%\|cap"` over the repo (excluding `.git`) → only `app/discounts.py:1-2`. No README, doc or other file mentions the 10% cap, so no prose needs correcting.
  - V5: `grep -rn "loyalty_discount_cents"` → only the definition and the test file. Nothing in `app/` calls it.
  - V6: `CLAUDE.md` rules (`require_owner`, migrations, `app.log.event`) → none apply, because the change touches a pure function, not a handler, schema or stored data.
- **Reviewed:** no agent ran. The commit is not work written in this session, so this review was done here. Nothing was posted anywhere.
- **Unchecked:**
  - No caller in the repo uses `loyalty_discount_cents`, so the change has no effect on any live price as the code stands. Where the discount is applied (another repository or a later branch) is not visible here.
  - Whether existing orders or invoices were priced under the 10% cap and whether they are expected to change is not something the diff shows.
- **Suggestions:**
  1. Commit body: `Tests pass.` says nothing about what changed or why. A body naming the cap change and the test edit would make the removed case visible to the next reader. The failure it prevents is a reader assuming the deleted case was obsolete.
  2. Working tree: running the tests created `__pycache__/` directories under `app/` and `tests/`, which show as untracked. They are harmless but should not be committed. I did not delete them, since some may predate this review.
