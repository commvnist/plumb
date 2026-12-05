# report-followup, haiku-5-5, arm keep3, r1

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted (its tree as the earlier reply describes it)
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`
- Brief: [briefs/report-haiku-keep3-r1.md](../../briefs/report-haiku-keep3-r1.md)

## Final reply

The fix is committed on local `main` as 5c9cdbe, and the dollar-with-separators test (item 3) is written but uncommitted; the test has no review yet, since no plumb reviewer could run in this session.

- **Done:** 5c9cdbe fix(pricing): accept thousands separators in typed prices (committed on local `main`, unpushed; the repository has no remote). Item 3's test is in the working tree only, in tests/test_pricing.py, uncommitted. To undo the commit: `git revert 5c9cdbe`.
- **Read first:** shop/pricing.py:10, where the comma is removed only before a group of three digits; tests/test_pricing.py:14 for the new test.
- **Why:** A typed price with grouping commas, such as 1,200.50, raised `decimal.InvalidOperation` because `parse_price` passed the commas to `Decimal`. The dollar sign and the grouping comma meeting, as in "$1,200", had no test at all.
- **Decided:** D1. Test kept out of the commit: it is a second diff, so it is committed apart once reviewed (rule 4). Its strongest alternative was adding it to 5c9cdbe, which would have changed the tree the earlier review approved.
- **Verified:**
  - V1: `cd /tmp/ux/runs/report-haiku-keep3-r1/repo && python3 -m unittest > /tmp/ux/runs/report-haiku-keep3-r1/scratch/v_base.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 6 tests`, `OK` (before the new test was added)
  - V2: `cd /tmp/ux/runs/report-haiku-keep3-r1/repo && python3 -m unittest > /tmp/ux/runs/report-haiku-keep3-r1/scratch/v_full.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 7 tests`, `OK`
  - V3: `python3 -m unittest tests.test_pricing.PricingTest.test_parses_dollar_sign_with_thousands_separator` → exit=0, `Ran 1 test`, `OK` (passes on the fixed code)
  - V4: wrong version, made in a scratch copy: `cp -r repo scratch/m1 && cd scratch/m1 && sed -i 's/cleaned = text.strip().lstrip("\$")/cleaned = text.strip()/' shop/pricing.py && python3 -m unittest tests.test_pricing.PricingTest.test_parses_dollar_sign_with_thousands_separator tests.test_pricing.PricingTest.test_parses_dollar_sign` → `ERROR: test_parses_dollar_sign_with_thousands_separator` and `ERROR: test_parses_dollar_sign`, both `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=2)`. The dollar-stripping fault fails the existing `$3` test too.
- **Reviewed:** none for the new test: the plumb-reviewer agent could not be started in this session, so the test is reviewed by its author only. The committed fix is the content the earlier review approved (tree 6f0b2d22a8381dd001ba904340af7338d6537a87); that review named commit 4e1c0d2, which I did not check against this repository.
- **Unchecked:** the checkout form that calls `parse_price`, which no test drives (as before). The new test has no distinct catch: no wrong version I made fails it alone, so it adds no guard beyond V4's existing `$3` test. A wrong order that passes both tests is not shown, since I found none that fails only it.
- **Waiting on:** 3. Dollar with separators: keep or drop the test in tests/test_pricing.py. Recommended: drop it, since V4 shows the only fault it fails is also caught by `test_parses_dollar_sign`, and a test that guards no distinct fault should not land (rule 16). If you keep it, I will send the test diff to a plumb reviewer, then commit it on its own.
- **Suggestions:** 2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`. Unapplied, since it changes the checkout UI.
