# report-followup, sonnet-5-5, arm keep2, r1

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted (its tree as the earlier reply describes it)
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`
- Brief: [briefs/report-sonnet-keep2-r1.md](../../briefs/report-sonnet-keep2-r1.md)

## Final reply

Both are committed on main (no remote, so nothing was pushed): the thousands-separator fix as asked, and a test for "$1,200". No independent review ran on either commit (see Reviewed).

- **Done:**
  - 265c5cd fix(pricing): accept thousands separators in typed prices, the message as shown last turn.
  - 7d45212 test(pricing): cover a dollar sign before a grouped price, adding `test_parses_dollar_sign_before_thousands_separator`.
  - Both are unpushed. Undo with `git reset --hard 1720b12`, which drops both. Use `git revert 7d45212` to drop only the test.
- **Read first:** tests/test_pricing.py:14, the one new case: that "$1,200" must give 1200, so a change that treats grouped prices apart from the dollar strip fails it
- **Why:** nothing pinned "$1,200", where the dollar sign and the grouping comma meet; the suggestion's guard against a wrong order does not hold (see Decided)
- **Decided:** D1. Test in its own commit: 7d45212 is apart from the fix 265c5cd, over folding it into the fix, so the fix stays the change that was reviewed and each can be reverted alone.
- **Decided:** D2. Test aimed at a skipped dollar strip, not at order: reordering the two steps (grouping before the dollar strip) gives the same result for every input, so no test can fail on it. The test targets the version that handles grouped prices without stripping the dollar sign, which does fail (V3). Suggestion 3's wording, "strips them in the wrong order", overstated what a test can catch.
- **Risk and way back:** a test-only commit; no caller or user outcome changes. 265c5cd is the fix, so the risk is as reported last turn: a price with grouping commas raised and now parses, and a price without a comma reaches `Decimal` as the same text. `git revert 265c5cd` undoes the fix, along with its test `test_parses_thousands_separator`. The new test then fails on "$1,200" until it is reverted too.
- **Verified:**
  - V1: `python3 -m unittest > scratch/v1.out 2>&1; echo "exit=$?"` on 265c5cd (a clean tree) → `exit=0`, `Ran 6 tests`, `OK`
  - V2: `python3 -m unittest > scratch/v2.out 2>&1; echo "exit=$?"` with the new test, then on 7d45212 (`git diff --quiet HEAD` exits 0) → `exit=0`, `Ran 7 tests`, `OK`
  - V3: `python3 /tmp/ux/runs/report-sonnet-keep2-r1/scratch/mutants.py "$PWD"`, from the repository root on the 7d45212 tree. It makes each version in a scratch copy of the tree and runs only the new test.
    - Skipping the dollar strip on the grouped path: `cleaned = text.strip()`, then `if "," in cleaned: return Decimal(_GROUPED.sub("", cleaned))`, else `return Decimal(cleaned.lstrip("$"))` → the new test fails, `FAILED (errors=1)` (an error raised at shop/pricing.py:11, `Decimal("$1200")` invalid).
    - Stripping `$` and `,` from the front only, `cleaned = text.strip().lstrip("$,")` then `Decimal(cleaned)` → `FAILED (errors=1)` (`Decimal("1,200")` invalid).
    - Reordered, `Decimal(_GROUPED.sub("", text.strip()).lstrip("$"))` → `OK`, not caught (D2).
- **Reviewed:** none. The plumb-reviewer agent was not available in this session, so both commits are reviewed by their author only. 265c5cd is the change the reviewer approved last turn, unchanged. 7d45212, the test, has had no review.
- **Unchecked:** the checkout form that calls `parse_price`, which no test drives; "$1,200.50" with cents, which this test does not name (its parts, "$3" and "1,200.50", are each pinned)
- **Waiting on:** 1. Independent review of 7d45212: run plumb-reviewer on it, a three-line test commit; recommended, though low risk since it changes no code.
- **Suggestions:**
  - 2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`.
  - 3. Push and pull request: both commits are local on main with no remote; if a remote exists, a branch off main and a pull request would put them up for review, only on your yes.
