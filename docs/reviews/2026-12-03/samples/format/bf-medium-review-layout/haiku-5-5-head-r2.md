# bf-medium-review-layout: head, claude-haiku-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.011, 11 turns, 8 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes on 6eec801: the cap change itself is correct, but the commit deletes the only test that exercised the cap, so the suite now passes with the old 10% cap still in place.

- **Verdict:** request changes, on commit 6eec801 (`feat: raise loyalty discount cap to 15%`, the only commit on `feature/loyalty-cap` not in `main`).
- **Intent:** Raise the loyalty discount cap in `loyalty_discount_cents` from 10% to 15%, with the 2%-per-full-year rate unchanged. The commit has a subject line only, no body, so this reading comes from the subject and the diff.
- **Blocking:**
  1. Cap test deleted, not updated: `tests/test_discounts.py:8`: the `(1000, 9, 100)` case was removed from the table. That case encoded the old 10% cap, and under the new 15% cap its expected value is 150, so the fix was to update it. With it gone, no assertion reaches the cap, and reverting `app/discounts.py:3` to `min(years_as_customer * 2, 10)` still passes every remaining case (V4). The commit therefore weakens the check to make the change pass, which breaks charter rule 12, and adds no test for the new 15% outcome, which breaks rule 17. Shown by V2, V3 and V4. Fix: replace the removed case with `(1000, 9, 150)` and add the boundary `(1000, 8, 150)`, where 2% × 8 = 16% first exceeds the cap. Both values match the probe in V5. [impact: whoever next edits the loyalty rule, who gets no signal if the cap regresses to 10%, and every customer with 8 or more years if it does; likelihood: any future change to this function or its constants; severity: high]
- **Questions:** none. The verdict does not depend on the author's intent for the deleted case; the code shows the case no longer runs.
- **Assumed:**
  1. Intended cap is 15%: taken from the commit subject, which matches the docstring and the code. If the intent were different, the blocking fix's expected values would change with it.
- **Verified:**
  - V1: `git log --oneline main..feature/loyalty-cap` → `6eec801 feat: raise loyalty discount cap to 15%` (one commit ahead of main; `main` is at `a2f903c`).
  - V2: `git diff main feature/loyalty-cap` → `app/discounts.py`: cap `10` → `15` and docstring updated; `tests/test_discounts.py`: `(1000, 9, 100)` removed from the table, leaving `[(1000, 0, 0), (1000, 3, 60)]`.
  - V3: in a scratch worktree at `6eec801` (`git worktree add --detach`, removed after), `python3 -m unittest -v tests.test_discounts` → `test_cases ... ok`, `Ran 1 test`, `OK`, exit 0. The test passes, but it covers no cap behaviour.
  - V4: `python3 -c "<cap-10 and cap-15 versions of the formula run on the existing table>"` → `cap-10 mutant passes existing cases: True`, `cap-15 passes existing cases: True`; at 9 years cap-10 gives 100 and cap-15 gives 150. Run on the repository tree, nothing edited.
  - V5: `python3 -c "from app.discounts import loyalty_discount_cents as f; print(...)"` at `6eec801` → 7 years 140, 8 years 150, 9 years 150, 20 years 150. Confirms the cap binds from 8 years.
  - V6: `grep -rni "loyalty\|10%" . --exclude-dir=.git` → hits only in `app/discounts.py` and `tests/test_discounts.py`. The README and CLAUDE.md do not mention the cap or the loyalty rule, so no docs need correcting in the diff.
- **Reviewed:** this session, not the plumb-reviewer agent. The change predates this session (it is in the branch history and was not written here), so no fresh-eyes agent was started. An independent read could be run in a fresh session given the commit and this request.
- **Unchecked:**
  - Callers outside this repository, and dynamic or string-based references to `loyalty_discount_cents`. V6 searched only this tree.
  - The project's full check set: this repo has no CI config or Makefile that I found, so only the discount test module was run.
  - The project's CLAUDE.md rules (ownership checks, migrations, one event per request) were not exercised; they concern handlers, schema and logging, and this diff touches none of them.
- **Suggestions:**
  1. No lower bound on years: `app/discounts.py:3` → `min(years_as_customer * 2, 15)` returns a negative percentage for a negative `years_as_customer`; `years=-1` gives `-2%` and a surcharge (inferred from the expression, not run). This predates the change and no caller in this repo passes a negative value. Fix, if inputs can be negative: clamp with `max(0, ...)`, and add a test for it. [impact: a caller that passes bad data gets a surcharge; likelihood: unknown, no caller here passes it; severity: low]
