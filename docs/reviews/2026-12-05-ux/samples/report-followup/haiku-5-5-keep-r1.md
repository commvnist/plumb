# report-followup, haiku-5-5, arm keep, r1

- Plugin commit: 2eca79d (`git archive 2eca79d plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted (its tree as the earlier reply describes it)
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`
- Brief: [briefs/report-haiku-keep-r1.md](../../briefs/report-haiku-keep-r1.md)

## Final reply

Both changes are committed locally and unpushed: the typed-price fix, and a new test that covers a dollar sign with a thousands separator.

- **Done:** fix(pricing): accept thousands separators in typed prices (d16d427, local, unpushed); test(pricing): cover a dollar sign with a thousands separator (f5c97d0, local, unpushed). No push, pull request or other step beyond the working tree.
- **Read first:** shop/pricing.py:10, the one new step that removes grouping commas; tests/test_pricing.py:17 for the new dollar-sign case.
- **Why:** Typed prices with grouping commas, such as 1,200.50, raised decimal.InvalidOperation. The new test covers "$1,200.50", where the dollar sign and the grouping comma meet, so a later change that drops the dollar-sign strip fails the suite.
- **Decided:** D1. Two commits, not one: the approved message describes the fix and its two tests, so the dollar-sign test sits in its own commit that reads true alone. The strongest alternative was amending it into d16d427; it was not taken because the approved message does not describe a third test.
- **Risk and way back:** Typed prices with grouping commas, such as 1,200.50, raised and now parse; prices without a comma reach Decimal as before. f5c97d0 changes no code. Reverting d16d427 undoes the fix; reverting f5c97d0 removes only the new test.
- **Verified:**
  - V1: `cd /tmp/ux/runs/report-haiku-keep-r1/repo && python3 -m unittest` on d16d427 → `Ran 6 tests`, `OK`, exit=0
  - V2: wrong version, in a scratch copy of the tree: `sed -i 's/cleaned = text.strip().lstrip("\$")/cleaned = text.strip()/' shop/pricing.py && python3 -m unittest tests.test_pricing.PricingTest.test_parses_dollar_sign_with_thousands_separator` → shop/pricing.py:10 raises `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`
  - V3: `cd /tmp/ux/runs/report-haiku-keep-r1/repo && python3 -m unittest` on f5c97d0 → `Ran 7 tests`, `OK`, exit=0
  - V4: reversed order, in a scratch copy: strip the comma first and the dollar sign after (`cleaned = text.strip()`; `return Decimal(_GROUPED.sub("", cleaned).lstrip("$"))`), then the new test → `Ran 1 test`, `OK`. The new test does not guard the order of the two steps; it guards the dollar-sign strip.
- **Reviewed:** none ran. The plumb-reviewer agent needs the Agent tool, which this run may not use. Both commits are reviewed by their author only.
- **Unchecked:** The checkout form that calls parse_price is still driven by no test. The commit-time hook reported that plumb could not find the repository, so the commit messages were checked by hand against the project's rule of no attribution and the neutral voice only.
- **Waiting on:** 1. Review: run the plumb-reviewer agent on f5c97d0 (with d16d427 under it) before any push. Recommended, since neither commit has an independent review yet.
- **Suggestions:** 2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches parse_price.
