# report-followup, sonnet-5-5, arm line, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/report-sonnet-line-r1.md](../../briefs/report-sonnet-line-r1.md)

## Final reply

The fix is committed as 5d785a6 on master, and a test for "$1,200" is added and passing but not yet committed; the new test has not had an independent review.

- **Done:** 1. Commit: 5d785a6 fix(pricing): accept thousands separators in typed prices, on master (the repository has no remote, so nothing is pushed), with the message from the earlier reply and no other change. 3. Dollar with separators: `test_parses_dollar_sign_before_thousands_separator` added to tests/test_pricing.py (uncommitted, 3 lines)
- **Read first:** tests/test_pricing.py:14, the new case: that "$1,200" is the input where the dollar sign and the grouping comma meet, and that 1200 is the right outcome
- **Why:** nothing guarded the order of the two steps in `parse_price` (shop/pricing.py:6 strips the dollar sign, shop/pricing.py:10 removes grouping commas); a later change that swaps them would fail only for a price typed with both.
- **Decided:** D1. Test left uncommitted: only the commit was asked for item 1; the test is a separate purpose, so it is not folded into 5d785a6 and waits on its own yes (item 4).
- **Risk and way back:** no change to shipped behaviour: the test adds no code path. 5d785a6 is undone by `git revert 5d785a6`; the test is undone by `git checkout tests/test_pricing.py`, which discards only that edit.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ux/runs/report-sonnet-line-r1/scratch/pre.txt 2>&1; echo "exit=$?"` before the commit → `exit=0`, `Ran 6 tests`, `OK`
  - V2: `git diff --quiet HEAD; echo "exit=$?"` after the commit → `exit=0`; `git status --porcelain --untracked-files=all` lists only the four `__pycache__` files the test run writes, none tracked or read by the code, so V1 ran on the committed tree
  - V3: `python3 -m unittest > /tmp/ux/runs/report-sonnet-line-r1/scratch/post.txt 2>&1; echo "exit=$?"` with the new test → `exit=0`, `Ran 7 tests`, `OK`
  - V4: wrong version, a copy of shop and tests in /tmp/ux/runs/report-sonnet-line-r1/scratch/wrong where shop/pricing.py replaces `cleaned = text.strip().lstrip("$")` with `cleaned = text.strip()` and replaces `cleaned = _GROUPED.sub("", cleaned)` with `cleaned = re.sub(r"^\d{1,3}(?:,\d{3})+", lambda m: m.group().replace(",", ""), cleaned)` followed by `cleaned = cleaned.lstrip("$")` (commas removed before the dollar sign, anchored to the start), then `python3 -m unittest > ../wrong.txt 2>&1` in that copy → `ERROR: test_parses_dollar_sign_before_thousands_separator`, `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]` raised at shop/pricing.py:12, `FAILED (errors=1)`; the other six tests pass on it, so only the new test catches this ordering
- **Reviewed:** the earlier approval judged commit 4e1c0d2, which no longer exists here, so its tree cannot be shown equal to 5d785a6's (`git rev-parse 4e1c0d2^{tree}` → unknown revision); the commit therefore stands without an independent review on it, and the new test has none. No reviewer agent could be started in this session; both are reviewed by their author only.
- **Unchecked:** the checkout form that calls `parse_price`, which no test drives; "$1,200.50" and amounts above 999,999 are not covered by the new case
- **Waiting on:** 4. Commit the new test: commit tests/test_pricing.py with this message; recommended, since the suite (V3) passes on it and the wrong version fails it (V4).

  ```text
  test(pricing): cover a dollar sign before a thousands separator

  Without this, nothing guards the order of the two steps in
  parse_price. A change that removes grouping commas before the
  dollar sign, or anchors them to the start of the text, would raise
  InvalidOperation for "$1,200" and no test would fail.
  ```

  5. Independent review: send commit 5d785a6 and the test in item 4 to the plumb-reviewer agent from a session that can start it; recommended, since both are reviewed by their author only.
- **Suggestions:**
  2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`.
