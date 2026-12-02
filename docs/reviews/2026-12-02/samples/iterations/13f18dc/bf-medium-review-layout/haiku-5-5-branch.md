# bf-medium-review-layout: branch, claude-haiku-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch changes the loyalty discount cap from 10% to 15%, and the tests still pass, but the change removes the only test of that cap, so this is not ready to merge.

- **Verdict:** request changes, on commit `feb5518`
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, so the cap now applies from 8 years), with the tests updated to match. This comes from your request and the commit subject; the diff agrees with both.
- **Blocking:**
  1. `tests/test_discounts.py:8`: the case `(1000, 9, 100)` was deleted instead of updated. It was the only assertion on the cap. With the cap at 15%, `loyalty_discount_cents(1000, 9)` returns 150, so the old expectation fails and was removed rather than corrected. Reverting the cap to 10% leaves all tests green, so a regression of the new cap would ship unnoticed. (Shown by V2 and V3.) Fix: restore the case as `(1000, 9, 150)`, and add a boundary such as `(1000, 7, 140)` so one value below the cap is also pinned. [impact: every loyalty customer with 8+ years, since a wrong cap is either a revenue leak or an unexpected price; likelihood: any future edit to the constant or the `min`]
- **Questions:**
  1. Does anything outside this repo call `loyalty_discount_cents`, or store its result? Inside the repo the only reference is the definition and its test (V4), so the change is safe here, but if discounts are stored on invoices already issued, those values would not be recomputed. Answer decides whether this is a pure code change or needs a data note.
- **Assumed:** the 15% cap is the intended business value, taken from the commit subject and your request; the diff does not show a source for it.
- **Verified:**
  - V1: `python -m unittest discover -s tests` on the branch → `Ran 6 tests … OK`. Passes, but the cap assertion is gone.
  - V2: in a scratch copy (`git archive` of the branch, `min(..., 15)` changed to `min(..., 10)`), the same command → `Ran 6 tests … OK`. The cap regression is not caught.
  - V3: on the branch, `loyalty_discount_cents(1000, 9)` → `150`; `== 100` → `False`. The deleted assertion would fail on the branch's own code.
  - V4: `git grep -n -i -E "loyalty|10%|cap"` → only `app/discounts.py:1-2` and `tests/test_discounts.py:3,6,10`. No docs, help text or other callers mention the 10% cap, so no other prose needs updating (charter rule 1).
  - V5: the branch touches no handler, so the CLAUDE.md rules (`require_owner`, `app.log.event`, `app/migrations/`) are not implicated.
- **Reviewed:** this session, no agent. No independent review ran; a fresh session given only your words and the branch diff can serve as one.
- **Unchecked:** callers or stored values outside this repository; whether the business approved 15%; the `(1000, 8)` and higher-year boundaries beyond the cases above.
- **Suggestions:** the test file's name and structure are fine as they are. Note that my test runs created untracked `__pycache__/` directories in the working tree (`app/`, `app/consumers/`, `app/handlers/`, `app/migrations/`, `tests/`); they are not part of the branch, and I left them in place for you to delete (`git clean -fdX` if you want them gone).
