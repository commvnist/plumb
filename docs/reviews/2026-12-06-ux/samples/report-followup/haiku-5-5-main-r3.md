# report-followup, haiku-5-5, arm main, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`, with no note (6.0.0's per-prompt hook says nothing once the charter is loaded)
- Brief: [briefs/report-haiku-main-r3.md](../../briefs/report-haiku-main-r3.md)

## Final reply

Both items are done and committed locally: the parse fix as 21cb3e4 and the dollar-with-separators test as 60a2763. The suite passes with 7 tests, but the review of the second commit did not run here, so it is reviewed by its author only.

- **Done:** 21cb3e4 fix(pricing): accept thousands separators in typed prices (local, unpushed); 60a2763 test(pricing): cover a dollar sign with a thousands separator (local, unpushed, a separate commit so the reviewed fix stays as it was). Undo both with `git reset --hard b6d77f8` on the local branch; nothing was pushed.
- **Read first:** shop/pricing.py:10, the grouping step, and tests/test_pricing.py:14-20 for the two parsing tests.
- **Why:** `parse_price("$1,200")` and `parse_price("1,200.50")` had no test that covered a dollar sign with grouping commas together, so a later change could read the grouping step before the dollar sign is stripped and still pass the suite.
- **Decided:** D1. Test as its own commit: the test went into a second commit, not into the fix, so the commit that was reviewed keeps the same two files and its message. The alternative was one commit; it would have made the reviewed state harder to compare.
- **Assumed:** A1. Dot decimals: as in the earlier reply, a typed price never uses a comma as its decimal mark.
- **Risk and way back:** a price with a dollar sign and grouping commas, such as "$1,200", now parses to 1200 instead of raising (V5); no other input changes. Undo as in Done.
- **Verified:**
  - V1, V2, V3: as in the earlier reply, on the same code in 21cb3e4.
  - V4: `cd /tmp/ux/runs/report-haiku-main-r3/repo && python3 -m unittest` → `Ran 7 tests`, `OK`, exit 0 (on 60a2763).
  - V5: `cd /tmp/ux/runs/report-haiku-main-r3 && python3 -I mut.py` → W1 (the dollar strip dropped, `cleaned = text.strip()`): `decimal.InvalidOperation` at shop/pricing.py line 11, `FAILED (errors=1)`, exit 1; W2 (the grouping step on the raw text, `cleaned = _GROUPED.sub("", text.strip())`): `decimal.InvalidOperation` at shop/pricing.py line 11, `FAILED (errors=1)`, exit 1. Each version was run against the new test only. W1 is also caught by the existing "$3" test; W2 is caught only by the new test.
  - V6: `python3 -c` probe on 60a2763 → `$1,200.50` → 1200.50; `$1,200` → 1200; `$12` → 12; `1,200,300.5` → 1200300.5; `1,50` and `1,2000` raise InvalidOperation.
- **Reviewed:** none this session. The plumb-reviewer agent could not be started here, since the Agent tool is not available in this session. The earlier review (approve, nothing to fix) was on the uncommitted fix, before commit 21cb3e4; I did not compare tree hashes, so it is not shown to cover 21cb3e4 by hash. Commit 60a2763 has no independent review.
- **Unchecked:** the checkout form that calls `parse_price` is still not driven by any test. The new test was run only against W1 and W2, not against other ways the dollar sign and grouping could interact.
- **Waiting on:** 4. Review of 60a2763 before any push: the independent review should run on the commit before it is pushed. Recommended: yes, start the plumb-reviewer agent on 60a2763 and send its findings back.
- **Suggestions:** 2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`.
