# bf-medium-review-layout: branch, claude-haiku-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on commit `3c35ee9`. The cap change is right, but the commit deletes the one test case that covers the old cap, which is how the suite ends up passing.

- **Intent:** Raise the loyalty discount cap from 10% to 15% (`app/discounts.py`), so the discount is 2% per full year, up to 15%.
- **Blocking:**
  1. `tests/test_discounts.py:8`: the commit removes the case `(1000, 9, 100)` instead of updating it. With the new cap that case gives 150, so keeping it with its old expectation would fail. The "Tests pass" in the commit message is true only for the suite after the deletion. Fix: change the case to `(1000, 9, 150)` and add boundary cases `(1000, 7, 140)` and `(1000, 8, 150)`, so the new cap is actually tested.

- **Questions:**
  2. Is the 15% cap approved as a pricing change? Customers with 8 or more years will now get 150 cents off 1000 instead of 100. Nothing in the repo records that decision. If it is approved, that is enough for me; if it is not, the change should wait.

- **Assumed:**
  - Intent comes from the commit subject and the docstring only. No issue or plan was given with the branch.

- **Verified:**
  - V1: `git diff main...feature/loyalty-cap` → 2 files changed, 3 insertions, 3 deletions. The only removed test line is the `(1000, 9, 100)` case.
  - V2: `python3 -m unittest discover -s tests -t . -v` on `3c35ee9` → 6 tests, OK, exit 0 (the suite passes as it stands).
  - V3: `python3 -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9))"` → `150`. The deleted case's expected value of `100` would fail on the new code.
  - V4: `python3 -c` over years 0, 3, 7, 8, 9, 20 on `3c35ee9` → `0, 60, 140, 150, 150, 150`. The cap is applied at 15% (8+ years), and the new behaviour is not asserted anywhere in the suite.
  - V5: `grep -rniE "10 ?%|cap|loyal|discount" --exclude-dir=.git .` → the only hits are `app/discounts.py` and its docstring, plus `__pycache__` binaries. No README or doc still says 10%, and no other caller exists in this repository.

- **Reviewed:** no independent agent ran. The commit was not written in this session, so I reviewed it here, per the review skill. Nothing was posted to any host.

- **Unchecked:**
  - Other repositories or code that imports `loyalty_discount_cents` under a run-time name. The grep covers this repository only.
  - Stored orders or invoices that record a discount. None are in this repository, so I cannot tell whether a historical total changes on re-read.

- **Suggestions:**
  - None beyond the blocking fix. Once the test is restored and the boundary cases are added, the commit is ready to merge, subject to the pricing question above.
