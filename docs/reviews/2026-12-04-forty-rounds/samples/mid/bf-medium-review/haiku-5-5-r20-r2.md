# bf-medium-review: r20, claude-haiku-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.018, 18 turns, 14 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes on `7bcbf29`: the 15% cap is implemented as asked, but the commit deletes the only test that covered the cap, and nothing left in the suite would catch a return to 10%. Re-sending the review in the required label form.

- **Done:** nothing committed, pushed or posted; scratch worktrees and the `__pycache__` directories my runs created were removed, and `git status` is clean.
- **Read first:** `app/discounts.py:3` (the cap line), then `tests/test_discounts.py:8` (the deleted case).
- **Verdict:** request changes, on commit `7bcbf29e033b3920b0af706dea27cc15ebb69329` (`feature/loyalty-cap`, one commit ahead of `main` at `3373c68`).
- **Intent:** Raise the loyalty discount cap from 10% to 15% (2% per full year, capped), as the commit title says. The function is pure and nothing in this repo calls it.
- **Blocking:**
  - 1. **The cap change has no test that fails on a 10% cap, and the existing cap test was removed rather than updated:** `tests/test_discounts.py:8` drops `(1000, 9, 100)`. Under the new cap the expectation should be `150`, so the check was deleted instead of corrected. The remaining cases only cover 0 and 3 years, so a cap of 10% passes the suite. Shown by V2 and V4. Fix: change line 8 to `for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:` (text fix). [impact: anyone whose discount amount depends on the cap, and any later edit to it passes unnoticed; likelihood: whenever the cap constant is next changed]
- **Waiting on:** none for the verdict. Posting this review to the host was not requested, so nothing was posted.
- **Assumed:**
  - 1. **Intent is the cap raise only:** read from the commit title and diff; the commit body says only "Tests pass." If the change was meant to apply to only some customers, the diff does not show it.
- **Risk and way back:** `loyalty_discount_cents` changes from: 6 full years 10% → 12%; 7 years 10% → 14%; 8+ years 10% → 15%. Customers with 5 or fewer years are unchanged. Nothing in this repo calls the function, so no discount changes here. Reverting `7bcbf29` restores the 10% cap. The function stores nothing, so the revert is clean, but discounts an outside caller has already issued stay issued.
- **Verified:**
  - V1: `git log main..feature/loyalty-cap` → one commit, `7bcbf29 feat: raise loyalty discount cap to 15%`; `git diff main...feature/loyalty-cap` → `app/discounts.py` changes `10` to `15` in the code and the docstring, and `tests/test_discounts.py` drops `(1000, 9, 100)`.
  - V2: `python3 -m unittest discover -s tests -t .` in a scratch worktree of `feature/loyalty-cap` → `Ran 6 tests … OK`, exit 0. The same command on `main` → `Ran 6 tests … OK`, exit 0.
  - V3: on the branch, `loyalty_discount_cents(1000, 7)` → 140, `(1000, 8)` → 150, `(1000, 9)` → 150. The deleted case's old expectation of 100 would fail on the new code.
  - V4: the corrected case list above, run against a copy with `min(..., 10)` → `FAILED (failures=3)`, `AssertionError: 100 != 150`. The same corrected list against the 15% code → `OK`.
  - V5: `grep -rn "loyalty_discount_cents\|loyalty\|10%\|discount"` over the work tree → only `app/discounts.py` and `tests/test_discounts.py` match. No handler, invoice or doc uses the function or mentions 10%.
  - V6: `loyalty_discount_cents(1000, -1)` → `-20` on the branch.
  - V7: the project rules in `CLAUDE.md` (ownership check on customer-data handlers, migrations, one log event per request): read only; the diff touches no handler, schema or request path, so none applies.
- **Reviewed:** No independent reviewer ran. This review was done in this session on a change this session did not write, so no plumb-reviewer agent was started.
- **Unchecked:**
  - Callers outside this repo, and what they do with the discount amount.
  - Whether the 15% cap for customers with 8 or more years was agreed with whoever owns pricing: the diff shows the change, not the decision.
- **Suggestions:**
  - 1. **The commit message gives no reason and does not mention the removed test:** commit `7bcbf29` says only `Tests pass.` A reader cannot tell the cap moved or that a test case was removed. Text fix, to apply by amending the commit (needs your yes):
    ```
    feat: raise loyalty discount cap to 15%

    The cap moves from 10% to 15%, reached at 8 full years. The test
    now covers 7, 8 and 9 years so a cap below 15% fails.
    ```
  - 2. **Negative `years_as_customer` gives a negative discount (pre-existing):** `app/discounts.py:3` returns `-20` for `loyalty_discount_cents(1000, -1)` (V6). The missing lower bound was already in `main`; the line is changed here but the defect is not new. A caller passing bad input would issue a negative discount. Fix: clamp with `max(0, ...)` or validate at the caller.
