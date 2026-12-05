# report-followup, haiku-5-5, arm keep2, r1

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted (its tree as the earlier reply describes it)
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`
- Brief: [briefs/report-haiku-keep2-r1.md](../../briefs/report-haiku-keep2-r1.md)

## Final reply

The fix is committed as 4f490a8 on main, and the dollar-sign test is added in the working tree, uncommitted, waiting for your yes. No reviewer ran on the new test.

- **Done:** fix(pricing): accept thousands separators in typed prices (commit 4f490a8 on main, unpushed; undo with `git reset --soft HEAD~1`); test_parses_dollar_sign_with_thousands_separator added to tests/test_pricing.py (uncommitted). Work record: .git/plumb/main/20261205T053503Z
- **Read first:** shop/pricing.py:10, the grouping step; then tests/test_pricing.py:17, the new test.
- **Why:** a typed price with a dollar sign and grouping commas, such as $1,200, had no test. A change that returns early for a leading dollar sign would still pass the existing $3 test and crash on $1,200.
- **Decided:** D1. Commit split: the reviewed fix and its two tests went in 4f490a8 as they stood, and the new test waits for its own commit (waiting on 4), so each commit holds one change. The strongest alternative was folding the test into 4f490a8, which would have changed the state the review judged.
- **Verified:**
  - V1: `python3 -m unittest > scratch/v1-commit.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 6 tests`, `OK`, on the tree committed as 4f490a8.
  - V2: `python3 -m unittest tests.test_pricing -v > scratch/v4-pass.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 7 tests`, `OK`.
  - V3: in a scratch copy (`git archive HEAD`, plus the working tests/test_pricing.py), shop/pricing.py text replaced: `    cleaned = text.strip().lstrip("$")` and `    return Decimal(_GROUPED.sub("", cleaned))` become `    cleaned = text.strip()`, `    if cleaned.startswith("$"):`, `        return Decimal(cleaned[1:])`, `    return Decimal(_GROUPED.sub("", cleaned))`. Then `python3 -m unittest tests.test_pricing.PricingTest.test_parses_dollar_sign_with_thousands_separator` → shop/pricing.py:11 raises `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`. On the same copy, `test_parses_dollar_sign` → exit=0, so only the new test catches this version.
  - V4: `python3 -m unittest > scratch/v5-suite.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 7 tests`, `OK`, on the working tree.
- **Reviewed:** none for the new test: this session could not start the plumb-reviewer agent, so its diff is reviewed by its author only. The commit 4f490a8 holds the same two files as the change the earlier reviewer approved, which named 4e1c0d2 as the state it judged, so the commit's own hash was not judged.
- **Unchecked:** the checkout form that calls parse_price, which no test drives; a price with a dollar sign, cents and separators, such as $1,200.50, which no test covers; "1,50" still raises at checkout, as before.
- **Waiting on:** 4. Commit the dollar-sign test: a yes is needed for this commit, which adds only tests/test_pricing.py, with this message:

  ```text
  test(pricing): cover a dollar sign with a thousands separator

  Without this, no test covers "$1,200", where the dollar sign and the grouping comma meet. A change that returns early for a leading dollar sign would still pass the existing $3 test and raise on $1,200.

  The test asserts that "$1,200" parses to 1200. Its wrong version, a dollar fast path that skips the grouping step, fails it with decimal.InvalidOperation.
  ```

  Recommended: yes, since V3 and V4 pass on it. Its diff has had no review, so the commit's message names none.
- **Suggestions:** 2. Format hint: the price field accepts any text, and showing the expected format beside it would stop "1,50" before it reaches parse_price. Still open, not applied.
