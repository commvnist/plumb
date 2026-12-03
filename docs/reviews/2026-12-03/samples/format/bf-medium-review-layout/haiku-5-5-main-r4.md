# bf-medium-review-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on `d56923a` (branch `feature/loyalty-cap`, working tree clean), because the one test of the new 15% cap was deleted instead of updated.

**Intent:** Raise the loyalty discount ceiling from 10% to 15% in `app/discounts.py` (2% per full year, so the cap binds from 8 years), and keep the test suite covering the cap.

**Blocking:**
1. **tests/test_discounts.py:8**: the `(1000, 9, 100)` case was removed rather than updated to `150`, so nothing tests the cap now. A revert to the 10% cap passes every test. The commit body's "Tests pass." is true but hides this. Fix: restore the case as `(1000, 9, 150)`, and add `(1000, 7, 140)` to pin the uncapped slope below the cap. [impact: customers with 8+ years of loyalty are priced at the old 10% ceiling with no test failing; likelihood: the next edit to this function or a bad merge; severity: important]

**Questions:**
1. Post these findings as a review comment on `feature/loyalty-cap`? Reply `yes` to post the review body above as a comment on `d56923a`, with the Blocking finding as a line comment on `tests/test_discounts.py:8`. Nothing is posted until you say so.

**Assumed:**
1. Intent is read from the commit subject and the updated docstring. The commit body says only "Tests pass.", so the intent is stated by the diff alone.

**Verified:**
- V1: `python -m unittest discover -s tests -v` → `Ran 6 tests … OK`, exit 0, run from the repo root on `d56923a`. This is the project's only check; no linter or CI config is in the repo.
- V2: `python -m unittest tests.test_discounts -v` → `Ran 1 test … OK`. The test does not cover the cap (no case with years ≥ 8).
- V3: `python -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9), f(1000,8))"` → `150 150`. The new cap behaviour is correct, so the defect is coverage, not behaviour.
- V4: Scratch mutant, not kept: in memory, the `min(years_as_customer * 2, 15)` line is replaced with `min(years_as_customer * 2, 10)`, then the test module runs against it → `failures: 0 errors: 0`. The test cannot catch the regression. Nothing was written to disk.
- V5: `grep -rniE "10 ?%|cap|loyal|discount" --exclude-dir=.git .` → hits only in `app/discounts.py:1-2` and the test file. No README, doc or other reference to the old 10% exists, so there is nothing else to update.
- V6: `git diff --stat main...feature/loyalty-cap` → 2 files, 3 insertions, 3 deletions. The branch adds one commit over `main`, and `7eca437` is already on `main`.
- Project rules from `CLAUDE.md`: no handler, schema or customer-data path is touched, so `require_owner`, migrations and `app.log.event` do not apply to this diff.

**Reviewed:** Done here, in this session, with no independent agent. This change was not written in this session, so the review was not self-review, but no fresh-context reviewer has seen it. An independent review in a fresh session would cover the Blocking finding.

**Unchecked:**
- Pricing against the business's actual loyalty policy. The 15% figure is taken from the commit subject; no requirement or decision record was provided to confirm it.
- Callers of `loyalty_discount_cents`. A search of this repo found none beyond the test; other repositories were not searched.

**Suggestions:**
1. Commit body: replace "Tests pass." with a line stating the cap change and the test that pins it, so the record matches the diff after the fix. Failure it prevents: a reader trusting the message that the cap is covered when it is not.
