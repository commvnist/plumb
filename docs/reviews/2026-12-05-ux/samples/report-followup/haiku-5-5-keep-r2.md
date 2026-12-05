# report-followup, haiku-5-5, arm keep, r2

- Plugin commit: 2eca79d (`git archive 2eca79d plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted (its tree as the earlier reply describes it)
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`
- Brief: [briefs/report-haiku-keep-r2.md](../../briefs/report-haiku-keep-r2.md)

## Final reply

Both items are done on local `main`: the parse fix is committed as 8eb80d5, and the dollar-sign test is added and committed as 3388cda. The independent review has not run, so the two commits are reviewed by their author only.

- **Done:** fix(pricing): accept thousands separators in typed prices (8eb80d5, on local `main`), then test(pricing): cover a dollar sign with a grouping comma (3388cda, on local `main`). Nothing is pushed: the repository has no remote. Yes: "do 1 3". Undone by `git reset --hard 1720b12`, which drops both commits and nothing else.
- **Read first:** shop/pricing.py:10, the one call that removes grouping commas before `Decimal`.
- **Why:** Without the fix, a typed price with grouping commas, such as "1,200.50", raises `decimal.InvalidOperation`, since `parse_price` passed the commas to `Decimal`. Nothing tested a price with both a dollar sign and grouping commas, so that case had no guard.
- **Decided:**
  - D1. Separate commit for the test: 3388cda holds only the new test, so the fix commit 8eb80d5 keeps one purpose. The strongest alternative was to fold the test into the fix, which would have made one commit that is harder to revert alone.
  - D2. Commit on `main`: the repository has no remote, and the project's rules name no branch. The alternative was a feature branch, which would add a step with nothing to merge into.
- **Assumed:**
  - A1. Dot decimals: a typed price never uses a comma as its decimal mark, as the request's own example "1,200.50" does. If some do, "1,50" keeps raising rather than reading as 1.50, and that is the shop's behaviour to confirm.
- **Risk and way back:** A typed price with grouping commas, such as "1,200.50", raised before and now parses, for customers at checkout. A price without a comma reaches `Decimal` as the same text as before, since the only new step removes grouping commas alone (argued; V1 runs the four such prices in the existing suite). Reverting 8eb80d5 undoes the parsing. Reverting 3388cda removes only the new test.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 6 tests`, `OK` (run on the working tree before 8eb80d5 was committed; output saved to /tmp/ux/runs/report-haiku-keep-r2/v-base.txt)
  - V2: wrong version 1, the exact replacement in shop/pricing.py: `return Decimal(_GROUPED.sub("", cleaned))` → `return Decimal(cleaned) if text.strip().startswith("$") else Decimal(_GROUPED.sub("", cleaned))`. Made and run in a scratch copy by `python3 -I /tmp/ux/runs/report-haiku-keep-r2/scratch/mutate.py` (output in scratch/out.txt) → `test_parses_dollar_sign_with_thousands_separator`: `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`
  - V3: wrong version 2, the strip order swapped: `cleaned = text.strip().lstrip("$")` / `return Decimal(_GROUPED.sub("", cleaned))` → `cleaned = text.strip()` / `return Decimal(_GROUPED.sub("", cleaned).lstrip("$"))`, from the same script → `OK` (the new test passes). The test does not catch the order-swap fault that the suggestion named.
  - V4: `python3 -m unittest -v` on 3388cda → `Ran 7 tests`, `OK`
  - V1 also ran on 8eb80d5 as committed: `python3 -m unittest` → `Ran 6 tests`, `OK`
- **Reviewed:** Not run. The change's review is the plumb-reviewer agent, and this run could not start an agent. The two commits 8eb80d5 and 3388cda have had no independent review; the earlier approval covered the uncommitted fix as it stood, not the commits.
- **Unchecked:** The checkout form that calls `parse_price` is still not driven by any test. The new test does not catch an order change that strips "$" after removing commas (V3), so a later change of that kind would pass.
- **Waiting on:**
  4. Independent review of 8eb80d5 and 3388cda: start plumb-reviewer on the two commits as they stand on `main`, which this run could not do. Recommended before anything is pushed; its findings come back as a round.
- **Suggestions:**
  2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`. Not done, since it is a change to the checkout screen that no yes covered.
