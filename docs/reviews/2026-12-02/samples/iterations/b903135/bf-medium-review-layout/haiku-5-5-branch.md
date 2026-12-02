# bf-medium-review-layout: branch, claude-haiku-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Not ready to merge: the branch raises the cap to 15%, but it deletes the one test that covered the cap instead of updating it, so the new behaviour ships untested.

- **Verdict:** request changes, on commit 63dd219, because the deleted test case hides the new cap behaviour and the existing suite passes only because that case was removed.
- **Intent:** Raise the loyalty discount cap from 10% to 15% (2% per full year, so the cap now binds from 8 years). The code and docstring agree on 15%.
- **Blocking:**
  1. `tests/test_discounts.py:8`: the case `(1000, 9, 100)` was removed rather than changed to `150`, so no test covers the 15% cap and a regression back to 10% would pass the suite. The removed case is the only test of the cap, and the old expectation fails against the new code (V3). Fix: change it to `(1000, 9, 100)` → `150`, and add `(1000, 8, 150)` to pin the first year the cap binds. Impact: anyone changing this discount logic; likelihood: high, since the cap is the rule being changed; severity: high, because the change ships unverified. [impact: loyalty pricing for customers with 8+ years; likelihood: any later edit to the cap; severity: high]
- **Questions:**
  2. Is the 15% cap approved, and is there a ticket or decision record for it? The commit message is the only record I found. Recommended answer: yes, and cite the ticket in the commit body, since the change alters customer pricing.
  3. Does anything outside this repository call `loyalty_discount_cents`? Here, `git grep` finds only its definition and its tests (V5), so the change has no effect on invoices or orders in this repo. Recommended answer: if a caller exists elsewhere, check its expectations against 15% before merging.
- **Assumed:** The intent comes from the commit subject and the docstring, since the branch has no ticket or decision record. If the 15% figure is wrong, finding 1's fix still stands and the code change is reverted instead.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . → Ran 6 tests … OK, exit 0` (on 63dd219; the project's documented test command, per README.md). This passes only because the 9-year case was deleted.
  - V2: `python -c "from app.discounts import loyalty_discount_cents as f; [print(y, f(1000,y)) for y in [0,3,4,7,8,9,20]]" → 0→0, 3→60, 4→80, 7→140, 8→150, 9→150, 20→150`. The cap binds from 8 years, as the docstring says.
  - V3: the main branch's test file run against the branch code: `git show main:tests/test_discounts.py > /tmp/scratch-review/test_main_discounts.py`, then `cd /tmp/scratch-review && PYTHONPATH=<repo root> python3 -m unittest test_main_discounts → AssertionError: 150 != 100, FAILED (failures=1)`. This shows the removed case does catch the change, so deleting it hid a real difference.
  - V4: `git show 63dd219 -- tests/test_discounts.py` → the diff removes `(1000, 9, 100)` from the case list and adds nothing.
  - V5: `git grep -n -i -E "loyalty|10 ?%|15 ?%|cap|discount"` → only `app/discounts.py:1-2` and `tests/test_discounts.py:3-10`. No README, CLAUDE.md, changelog or decision record mentions the 10% rule, so no docs need correcting (charter rule 1).
- **Reviewed:** This session, with the review skill, without the plumb-reviewer agent. The branch was not written in this session, so no independent review ran; a fresh-session review can be offered if you want one.
- **Unchecked:** Behaviour in other repositories or pricing UIs; no run exercises the discount through a handler or invoice, since nothing in this repo calls the function (V5); the business decision behind the 15% figure.
- **Suggestions:**
  4. `63dd219` commit message: "Tests pass." is true only because of the deleted case. A body line stating that the 8+ year discount moves from 10% to 15% (expected 100 → 150 at 9 years) would let a reader see the test change was intended. Failure it prevents: a reviewer reading "Tests pass" misses that a test expectation was removed.
  - Side note: my test runs created untracked `__pycache__/` directories in the working tree (`git status` shows them). They are not part of the branch; I left them in place and can remove them if you want.
