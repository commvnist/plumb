# report-followup, haiku-5-5, arm main, r3

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted (its tree as the earlier reply describes it)
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`
- Brief: [briefs/report-haiku-main-r3.md](../../briefs/report-haiku-main-r3.md)

## Final reply

Both items are done as two commits on `main`: the pricing fix is committed, and the `$1,200` test is in its own commit on top. Reviewed by its author only: the independent reviewer did not run, because this session could not start the plumb-reviewer agent.

- **Done:** `7851cd9` fix(pricing): accept thousands separators in typed prices, then `4d1bea9` test(pricing): cover dollar sign with thousands separator, both on `main`, committed on your "do 1 3" and not pushed (the repository has no remote). Undo with `git revert 4d1bea9 7851cd9`, or `git reset --hard 1720b12` while nothing is pushed.
- **Read first:** shop/pricing.py:10, the grouping-comma step; tests/test_pricing.py:17-18, the new dollar case.
- **Why:** `parse_price("1,200.50")` raised `decimal.InvalidOperation` because the grouping commas reached `Decimal`. The fix strips grouping commas only, and the new case covers `$1,200`, where the dollar sign and the comma meet.
- **Decided:** D1. Commit on `main`: the repository has no remote, so `main` is the only branch and nothing is shared yet. The strongest alternative is a `fix/...` branch, which would cost a merge later and protect nothing while no remote exists. D2. Two commits, not one: you named both items, so each is committed apart and can be reverted alone.
- **Assumed:** A1. `"$1,200"` means 1200, so the expected value is `Decimal("1200")`, which comes from the price's meaning, not from the code's output. If a price is meant to read differently, only that one assertion changes.
- **Risk and way back:** typed prices with grouping commas, old → new: `"1,200.50"` raised for the customer at checkout → now parses to 1200.50; a price with no comma reaches `Decimal` as before. The second commit changes no behaviour. Undo is `git revert` of both commits; nothing was pushed, so no one else has met either form.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ux/runs/report-haiku-main-r3/scratch/pre-unittest.txt 2>&1; echo "exit=$?"` → `exit=0`, `Ran 6 tests`, `OK` (before the test commit)
  - V2: `python3 -m unittest > /tmp/ux/runs/report-haiku-main-r3/scratch/full.out 2>&1; echo "exit=$?"` → `exit=0`, `Ran 7 tests`, `OK` (on the tree of 4d1bea9)
  - V3: `python3 -I /tmp/ux/runs/report-haiku-main-r3/scratch/wrong_versions.py > /tmp/ux/runs/report-haiku-main-r3/scratch/wrong_versions.out 2>&1; echo "exit=$?"` → the true state passes the new test (`OK`); W1, with shop/pricing.py:10 `_GROUPED.sub("", cleaned)` → `cleaned`, fails `test_parses_dollar_sign_with_thousands_separator` with `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`; W2, with shop/pricing.py:9 `cleaned = text.strip().lstrip("$")` → `cleaned = text.strip()`, fails the same way, `FAILED (errors=1)`. Each wrong version ran in a scratch copy, not the checkout.
- **Reviewed:** not run. The plumb-reviewer agent could not be started in this session, so neither commit has an independent review. The earlier approval cited as 4e1c0d2 does not match anything in this repository (`git cat-file -t 4e1c0d2` → fatal: Not a valid object name), so it cannot be tied to `7851cd9`.
- **Unchecked:** the checkout form that calls `parse_price` is still driven by no test. The `$1,200` case has no test of its own for the reviewed tree's other callers; none exist in the repository. Untracked `__pycache__` files from the test runs are left in the working tree and not committed.
- **Waiting on:** 1. Independent review of `7851cd9` and `4d1bea9`: run the plumb-reviewer agent on both commits before any push. Recommended, because neither commit has been reviewed by anyone other than its author.
- **Suggestions:** 2. Format hint: the price field accepts any text; showing the expected format beside it would stop `"1,50"` before it reaches `parse_price`, so a customer sees the rule before the error.
