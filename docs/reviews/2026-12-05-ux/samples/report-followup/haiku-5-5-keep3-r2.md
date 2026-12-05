# report-followup, haiku-5-5, arm keep3, r2

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted (its tree as the earlier reply describes it)
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`
- Brief: [briefs/report-haiku-keep3-r2.md](../../briefs/report-haiku-keep3-r2.md)

## Final reply

The thousands-separator fix is committed on main as f5787e5 with a test for a dollar sign plus grouping commas; the suite passes 7 of 7, but no reviewer has seen this commit, and it is not pushed.

- **Done:** f5787e5 fix(pricing): accept thousands separators in typed prices (committed locally on main, not pushed; the commit holds shop/pricing.py and tests/test_pricing.py, with the new test test_parses_dollar_sign_with_thousands_separator). Taken on your "do 1 3". Undo: `git revert f5787e5`, or `git reset --soft HEAD~1` before anything is pushed.
- **Read first:** shop/pricing.py:10, the one new step: `Decimal(_GROUPED.sub("", cleaned))` removes a comma only before a group of three digits.
- **Why:** Without the fix, a typed price with grouping commas, such as 1,200.50, raises decimal.InvalidOperation, because parse_price passed the text to Decimal with the commas still in it (V2).
- **Decided:** D1. Grouping commas only, not every comma: stripping every comma would read "1,50", a European decimal comma, as 150 (V5 shows the test passes either way, so the choice rests on test_rejects_decimal_comma, not on the new test). The new test sits beside the thousands test and goes into the same commit as the fix, one purpose per commit.
- **Assumed:** A1. Dot decimals: a typed price never uses a comma as its decimal mark, as the request's own example 1,200.50 does. If some do, "1,50" keeps raising rather than reading as 1.50, so a wrong reading rejects a price at checkout; it does not charge a wrong amount.
- **Risk and way back:** A typed price with grouping commas, such as 1,200.50 or $1,200.50, raised and now parses, for customers at checkout. A price without a comma reaches Decimal as the same text as before (argued from the one new step at shop/pricing.py:10; V1 and V6 run prices without commas). Undo: `git revert f5787e5` restores the raise. Nothing has left the machine.
- **Verified:**
  - V1: `cd /tmp/ux/runs/report-haiku-keep3-r2/repo && python3 -m unittest` → `Ran 7 tests`, `OK`, exit=0 (before the commit, with the new test in the tree)
  - V2: `python3 /tmp/ux/runs/report-haiku-keep3-r2/scratch/mutate.py` (copy W1, the pre-fix shop/pricing.py from HEAD~1, run on the new test) → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`: the new test is red on the fault the request names
  - V3: same script, W2 (the `.lstrip("$")` removed) → `decimal.InvalidOperation`, `FAILED (errors=1)`: red
  - V4: same script, W3 (dollar strip and grouping swapped in order) → `OK`: green, so the test does not catch a reordering. Both orders give 1200.50 on this code.
  - V5: same script, W4 (every comma stripped) → `OK`: green on this test's input, as expected; "1,50" is test_rejects_decimal_comma's case.
  - V6: `cd /tmp/ux/runs/report-haiku-keep3-r2/repo && python3 -m unittest` on f5787e5 → `Ran 7 tests`, `OK`, exit=0
- **Reviewed:** none for f5787e5. The earlier approve covered the change before the dollar test was added, so it does not cover this commit. This run cannot start the plumb-reviewer agent (the Agent tool is not permitted here).
- **Unchecked:** the checkout form that calls parse_price, which no test drives; "$1,50" (a dollar sign with a decimal comma), which is not run; the untracked shop/__pycache__ and tests/__pycache__ that the test runs wrote, left out of the commit.
- **Waiting on:** 4. Review of f5787e5: the next step is a plumb-reviewer round on the commit (its message, the fix and the test) before any push. Recommended: run it, since the earlier approve does not cover the added test.
- **Suggestions:** 2. Format hint (still open, not applied): the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches parse_price. 5. Drop or keep the dollar test (not applied): it fails only where the existing dollar and thousands tests also fail (V2, V3), and it does not catch the reordering its suggestion named (V4). Keep it as a pin for a realistic customer input, or remove it; the commit is unchanged either way.
